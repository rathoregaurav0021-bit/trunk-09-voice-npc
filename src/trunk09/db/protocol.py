"""Storage protocols for caller state, call metrics, and JWT replay nonces."""

from datetime import datetime
from decimal import Decimal
from typing import Protocol

from trunk09.types import CallerHash, CallerState, CallMetricRecord, CallSidHash, Jti, SessionId


class CallerStore(Protocol):
    async def warm_up(self) -> float: ...
    async def get(self, caller_hash: CallerHash) -> CallerState | None: ...
    async def upsert(self, state: CallerState) -> None: ...
    async def delete(self, caller_hash: CallerHash) -> bool: ...
    async def purge_expired(self) -> int: ...


class MetricsStore(Protocol):
    async def record(self, metric: CallMetricRecord) -> None: ...
    async def count_caller_calls_since(
        self,
        caller_hash: CallerHash,
        since: datetime,
        *,
        before: datetime | None = None,
    ) -> int: ...
    async def sum_cost_since(self, since: datetime) -> Decimal: ...
    async def summary_snapshot(self) -> dict[str, object]: ...


class NonceStore(Protocol):
    async def claim_initial(
        self,
        jti: Jti,
        call_sid_hash: CallSidHash,
        session_id: SessionId,
        expires_at: datetime,
    ) -> bool: ...

    async def verify_reconnect(
        self,
        jti: Jti,
        call_sid_hash: CallSidHash,
        session_id: SessionId,
        reconnect_attempt: int,
    ) -> bool: ...

    async def purge_expired(self) -> int: ...

