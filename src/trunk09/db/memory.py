"""Bounded in-memory fallback stores for local dev, tests, and DB outage degradation."""

from __future__ import annotations

import asyncio
import time
from collections import OrderedDict, deque
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from trunk09.types import CallerHash, CallerState, CallMetricRecord, CallSidHash, Jti, SessionId


@dataclass
class _NonceEntry:
    call_sid_hash: str
    session_id: str
    reconnect_count: int
    expires_at: datetime


class InMemoryCallerStore:
    def __init__(self, *, max_entries: int = 5000, retention_days: int = 30) -> None:
        self._max_entries = max_entries
        self._retention_days = retention_days
        self._lock = asyncio.Lock()
        self._rows: OrderedDict[str, tuple[CallerState, datetime]] = OrderedDict()

    async def warm_up(self) -> float:
        t0 = time.perf_counter()
        return round((time.perf_counter() - t0) * 1000.0, 2)

    async def get(self, caller_hash: CallerHash) -> CallerState | None:
        key = str(caller_hash)
        async with self._lock:
            entry = self._rows.get(key)
            if entry is None:
                return None
            state, expires_at = entry
            if expires_at <= datetime.now(UTC):
                self._rows.pop(key, None)
                return None
            self._rows.move_to_end(key)
            return state

    async def upsert(self, state: CallerState) -> None:
        key = state.caller_hash
        expires_at = datetime.now(UTC) + timedelta(days=self._retention_days)
        async with self._lock:
            self._rows[key] = (state, expires_at)
            self._rows.move_to_end(key)
            while len(self._rows) > self._max_entries:
                self._rows.popitem(last=False)

    async def delete(self, caller_hash: CallerHash) -> bool:
        async with self._lock:
            return self._rows.pop(str(caller_hash), None) is not None

    async def purge_expired(self) -> int:
        now = datetime.now(UTC)
        async with self._lock:
            expired = [k for k, (_, exp) in self._rows.items() if exp <= now]
            for k in expired:
                self._rows.pop(k, None)
            return len(expired)


class InMemoryMetricsStore:
    def __init__(self, *, max_entries: int = 5000) -> None:
        self._lock = asyncio.Lock()
        self._records: deque[tuple[CallMetricRecord, datetime]] = deque(maxlen=max_entries)

    async def record(self, metric: CallMetricRecord) -> None:
        async with self._lock:
            self._records.append((metric, datetime.now(UTC)))

    async def count_caller_calls_since(
        self,
        caller_hash: CallerHash,
        since: datetime,
        *,
        before: datetime | None = None,
    ) -> int:
        target = str(caller_hash)
        async with self._lock:
            return sum(
                1
                for rec, ts in self._records
                if ts >= since and (before is None or ts < before) and rec.caller_hash == target
            )

    async def sum_cost_since(self, since: datetime) -> Decimal:
        async with self._lock:
            return sum(
                (rec.est_cost_usd for rec, ts in self._records if ts >= since),
                Decimal("0"),
            )

    async def summary_snapshot(self) -> dict[str, object]:
        cutoff = datetime.now(UTC) - timedelta(hours=24)
        async with self._lock:
            recent = [rec for rec, ts in self._records if ts >= cutoff]
            return {
                "callsLast24h": len(recent),
                "canaryTripwireTotal": sum(rec.canary_tripwire for rec in self._records_only()),
                "guardrailBlocksTotal": sum(rec.guardrail_blocks for rec in self._records_only()),
            }

    def _records_only(self) -> list[CallMetricRecord]:
        return [rec for rec, _ in self._records]


class InMemoryNonceStore:
    def __init__(self, *, max_entries: int = 10000) -> None:
        self._max_entries = max_entries
        self._lock = asyncio.Lock()
        self._nonces: OrderedDict[str, _NonceEntry] = OrderedDict()

    async def claim_initial(
        self,
        jti: Jti,
        call_sid_hash: CallSidHash,
        session_id: SessionId,
        expires_at: datetime,
    ) -> bool:
        key = str(jti)
        now = datetime.now(UTC)
        async with self._lock:
            existing = self._nonces.get(key)
            if existing is not None and existing.expires_at > now:
                return False
            self._nonces[key] = _NonceEntry(
                call_sid_hash=str(call_sid_hash),
                session_id=str(session_id),
                reconnect_count=0,
                expires_at=expires_at,
            )
            self._nonces.move_to_end(key)
            while len(self._nonces) > self._max_entries:
                self._nonces.popitem(last=False)
            return True

    async def verify_reconnect(
        self,
        jti: Jti,
        call_sid_hash: CallSidHash,
        session_id: SessionId,
        reconnect_attempt: int,
    ) -> bool:
        if not (1 <= reconnect_attempt <= 5):
            return False
        now = datetime.now(UTC)
        async with self._lock:
            entry = self._nonces.get(str(jti))
            if entry is None or entry.expires_at <= now:
                return False
            if entry.call_sid_hash != str(call_sid_hash):
                return False
            if entry.session_id != str(session_id):
                return False
            if entry.reconnect_count >= 5:
                return False
            entry.reconnect_count += 1
            return True

    async def purge_expired(self) -> int:
        now = datetime.now(UTC)
        async with self._lock:
            expired = [k for k, v in self._nonces.items() if v.expires_at <= now]
            for k in expired:
                self._nonces.pop(k, None)
            return len(expired)

