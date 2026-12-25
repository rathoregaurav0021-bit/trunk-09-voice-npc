"""Admission controller enforcing maintenance mode, concurrency, rate, and spend caps."""

from __future__ import annotations

import asyncio
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from trunk09.telemetry import log_event
from trunk09.types import CallerHash, CallSidHash

if TYPE_CHECKING:
    from trunk09.db.protocol import MetricsStore

AdmissionReason = Literal[
    "OK",
    "MAINTENANCE_ACTIVE",
    "CONCURRENCY_CAP",
    "RATE_LIMIT_HOURLY",
    "RATE_LIMIT_DAILY",
    "SPEND_CAP_REACHED",
]


@dataclass(frozen=True)
class AdmissionDecision:
    allowed: bool
    reason: AdmissionReason
    active_calls: int
    daily_spend_usd: Decimal


class AdmissionController:
    """In-process atomic admission gate with UTC-day spend tracking."""

    def __init__(
        self,
        *,
        maintenance_mode: bool = False,
        max_concurrent_calls: int = 15,
        max_calls_per_hour: int = 5,
        max_calls_per_day: int = 15,
        daily_spend_cap_usd: Decimal = Decimal("1.50"),
        lease_ttl_sec: int = 300,
        max_tracked_callers: int = 10000,
        metrics_store: MetricsStore | None = None,
    ) -> None:
        self._maintenance_mode = maintenance_mode
        self._max_concurrent = max_concurrent_calls
        self._max_per_hour = max_calls_per_hour
        self._max_per_day = max_calls_per_day
        self._daily_spend_cap = daily_spend_cap_usd
        self._lease_ttl = timedelta(seconds=lease_ttl_sec)
        self._max_tracked_callers = max_tracked_callers
        self._metrics_store = metrics_store
        self._boot_at = datetime.now(UTC)
        self._lock = asyncio.Lock()
        self._active_calls: dict[str, datetime] = {}
        self._caller_timestamps: dict[str, deque[datetime]] = defaultdict(deque)
        self._spend_day = datetime.now(UTC).date()
        self._daily_spend = Decimal("0")

    def _roll_day_if_needed(self, now: datetime) -> None:
        if now.date() != self._spend_day:
            self._spend_day = now.date()
            self._daily_spend = Decimal("0")

    def _sweep_expired(self, now: datetime) -> None:
        lease_cutoff = now - self._lease_ttl
        expired_calls = [k for k, started in self._active_calls.items() if started < lease_cutoff]
        for k in expired_calls:
            self._active_calls.pop(k, None)
        if len(self._caller_timestamps) > self._max_tracked_callers:
            cutoff_day = now - timedelta(hours=24)
            stale_callers = [
                k for k, dq in self._caller_timestamps.items() if not dq or dq[-1] < cutoff_day
            ]
            for k in stale_callers:
                self._caller_timestamps.pop(k, None)

    def _prune_caller(self, caller_key: str, now: datetime) -> deque[datetime]:
        cutoff_day = now - timedelta(hours=24)
        bucket = self._caller_timestamps[caller_key]
        while bucket and bucket[0] < cutoff_day:
            bucket.popleft()
        return bucket

    def _check_global_gates(self, call_key: str) -> AdmissionDecision | None:
        active_count = len(self._active_calls)
        if self._maintenance_mode:
            return AdmissionDecision(False, "MAINTENANCE_ACTIVE", active_count, self._daily_spend)
        if self._daily_spend >= self._daily_spend_cap:
            return AdmissionDecision(False, "SPEND_CAP_REACHED", active_count, self._daily_spend)
        if call_key in self._active_calls:
            return AdmissionDecision(True, "OK", active_count, self._daily_spend)
        if active_count >= self._max_concurrent:
            return AdmissionDecision(False, "CONCURRENCY_CAP", active_count, self._daily_spend)
        return None

    async def hydrate(self, *, now: datetime | None = None) -> Decimal:
        """Seed the UTC-day spend from completed calls so a restart cannot zero the cap.

        Call once at startup, before the first call is admitted. Never raises: a database
        that is unreachable at boot must not stop the service from answering.
        """
        if self._metrics_store is None:
            return self._daily_spend
        ts = datetime.now(UTC) if now is None else now
        start_of_day = ts.replace(hour=0, minute=0, second=0, microsecond=0)
        try:
            persisted = await self._metrics_store.sum_cost_since(start_of_day)
        except Exception:
            log_event("admission_hydrate_failed", level="WARNING")
            return self._daily_spend
        async with self._lock:
            self._roll_day_if_needed(ts)
            self._daily_spend = max(self._daily_spend, persisted)
            return self._daily_spend

    async def _history_counts(
        self,
        caller_hash: CallerHash,
        hour_cutoff: datetime,
        day_cutoff: datetime,
    ) -> tuple[int, int]:
        """Calls this caller completed strictly before boot, inside each rolling window.

        Uses [cutoff, boot_at) so pre-boot calls are counted once and post-boot calls
        (already tracked in memory) are never counted twice. Skips DB once uptime exceeds
        each window.
        """
        if self._metrics_store is None:
            return 0, 0
        try:
            hour_count = (
                await self._metrics_store.count_caller_calls_since(
                    caller_hash, hour_cutoff, before=self._boot_at
                )
                if hour_cutoff < self._boot_at
                else 0
            )
            day_count = (
                await self._metrics_store.count_caller_calls_since(
                    caller_hash, day_cutoff, before=self._boot_at
                )
                if day_cutoff < self._boot_at
                else 0
            )
        except Exception:
            log_event("admission_history_unavailable", level="WARNING")
            return 0, 0
        return hour_count, day_count

    async def is_spend_capped(self, *, now: datetime | None = None) -> bool:
        ts = datetime.now(UTC) if now is None else now
        async with self._lock:
            self._roll_day_if_needed(ts)
            return self._daily_spend >= self._daily_spend_cap

    async def check_and_reserve(
        self,
        caller_hash: CallerHash,
        call_sid_hash: CallSidHash,
        *,
        now: datetime | None = None,
    ) -> AdmissionDecision:
        ts = datetime.now(UTC) if now is None else now
        call_key = str(call_sid_hash)
        hour_cutoff = ts - timedelta(hours=1)
        day_cutoff = ts - timedelta(hours=24)

        async with self._lock:
            self._roll_day_if_needed(ts)
            self._sweep_expired(ts)
            early = self._check_global_gates(call_key)
            if early is not None:
                return early

        history_hour, history_day = await self._history_counts(caller_hash, hour_cutoff, day_cutoff)

        async with self._lock:
            self._roll_day_if_needed(ts)
            self._sweep_expired(ts)
            gate_decision = self._check_global_gates(call_key)
            if gate_decision is not None:
                return gate_decision

            active_count = len(self._active_calls)
            caller_key = str(caller_hash)
            bucket = self._prune_caller(caller_key, ts)
            recent_hour = sum(1 for item in bucket if item >= hour_cutoff) + history_hour
            if recent_hour >= self._max_per_hour:
                return AdmissionDecision(False, "RATE_LIMIT_HOURLY", active_count, self._daily_spend)
            if len(bucket) + history_day >= self._max_per_day:
                return AdmissionDecision(False, "RATE_LIMIT_DAILY", active_count, self._daily_spend)

            self._active_calls[call_key] = ts
            bucket.append(ts)
            return AdmissionDecision(True, "OK", len(self._active_calls), self._daily_spend)

    async def release(self, call_sid_hash: CallSidHash) -> None:
        async with self._lock:
            self._active_calls.pop(str(call_sid_hash), None)

    async def record_spend(self, amount_usd: Decimal, *, now: datetime | None = None) -> Decimal:
        ts = datetime.now(UTC) if now is None else now
        async with self._lock:
            self._roll_day_if_needed(ts)
            if amount_usd > Decimal("0"):
                self._daily_spend += amount_usd
            return self._daily_spend

    async def snapshot(self, *, now: datetime | None = None) -> dict[str, object]:
        ts = datetime.now(UTC) if now is None else now
        async with self._lock:
            self._roll_day_if_needed(ts)
            return {
                "activeCalls": len(self._active_calls),
                "maxConcurrentCalls": self._max_concurrent,
                "maintenanceMode": self._maintenance_mode,
                "dailySpendUsd": f"{self._daily_spend:.5f}",
                "dailySpendCapUsd": f"{self._daily_spend_cap:.5f}",
            }

