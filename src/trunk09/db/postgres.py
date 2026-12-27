"""Neon Postgres (PgBouncer txn-pool safe) store with transparent in-memory fallback."""

from __future__ import annotations

import json
import time
import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import asyncpg

from trunk09.db.memory import InMemoryCallerStore, InMemoryMetricsStore, InMemoryNonceStore
from trunk09.telemetry import log_event
from trunk09.types import (
    CallerHash,
    CallerState,
    CallMetricRecord,
    CallSidHash,
    ClueId,
    EndingId,
    Jti,
    LanguageMode,
    NodeId,
    SessionId,
)

_MIGRATIONS_DIR = Path(__file__).resolve().parents[3] / "migrations"
_MIGRATION_PATHS = (
    _MIGRATIONS_DIR / "001_init.sql",
    _MIGRATIONS_DIR / "002_authored_endings.sql",
)
_PURGE_EXPIRED_QUERIES = (
    "DELETE FROM caller_state WHERE ctid IN "
    "(SELECT ctid FROM caller_state WHERE expires_at < now() LIMIT 1000)",
    "DELETE FROM call_metrics WHERE ctid IN "
    "(SELECT ctid FROM call_metrics WHERE expires_at < now() LIMIT 1000)",
    "DELETE FROM jwt_nonces WHERE ctid IN "
    "(SELECT ctid FROM jwt_nonces WHERE expires_at < now() LIMIT 1000)",
)


class PostgresStore:
    """Unified asyncpg repository implementing CallerStore, MetricsStore, and NonceStore."""

    def __init__(
        self,
        database_url: str,
        *,
        pool_min: int = 1,
        pool_max: int = 5,
        retention_days: int = 30,
        fallback_caller: InMemoryCallerStore | None = None,
        fallback_metrics: InMemoryMetricsStore | None = None,
        fallback_nonce: InMemoryNonceStore | None = None,
    ) -> None:
        self._database_url = database_url
        self._pool_min = pool_min
        self._pool_max = pool_max
        self._retention_days = retention_days
        self._pool: asyncpg.Pool | None = None
        self._fallback_caller = fallback_caller or InMemoryCallerStore(retention_days=retention_days)
        self._fallback_metrics = fallback_metrics or InMemoryMetricsStore()
        self._fallback_nonce = fallback_nonce or InMemoryNonceStore()

    async def connect(self, *, run_migrations: bool = False) -> bool:
        try:
            self._pool = await asyncpg.create_pool(
                dsn=self._database_url,
                min_size=self._pool_min,
                max_size=self._pool_max,
                max_inactive_connection_lifetime=240.0,
                timeout=5.0,
                command_timeout=3.0,
                statement_cache_size=0,  # Required for Neon PgBouncer transaction mode
                ssl="require",
            )
            if run_migrations:
                async with self._pool.acquire() as conn:
                    locked = await conn.fetchval("SELECT pg_try_advisory_lock(904709)")
                    if locked:
                        try:
                            for migration_path in _MIGRATION_PATHS:
                                if migration_path.exists():
                                    sql = migration_path.read_text(encoding="utf-8")
                                    await conn.execute(sql)
                        finally:
                            await conn.execute("SELECT pg_advisory_unlock(904709)")
            return True
        except (OSError, TimeoutError, asyncpg.PostgresError):
            self._pool = None
            log_event("db_connect_fallback", error_code="DB_UNAVAILABLE")
            return False

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None

    async def warm_up(self) -> float:
        t0 = time.perf_counter()
        if self._pool is None:
            return await self._fallback_caller.warm_up()
        try:
            async with self._pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return round((time.perf_counter() - t0) * 1000.0, 2)
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_warmup_failed", error_code="DB_UNAVAILABLE")
            return round((time.perf_counter() - t0) * 1000.0, 2)

    async def get(self, caller_hash: CallerHash) -> CallerState | None:
        if self._pool is None:
            return await self._fallback_caller.get(caller_hash)
        try:
            async with self._pool.acquire() as conn:
                row = await conn.fetchrow(
                    """
                    SELECT caller_hash, call_count, current_node, trust_level, tension_level,
                           unlocked_clues, choices_flags, rolling_summary, ending_reached,
                           preferred_lang
                    FROM caller_state
                    WHERE caller_hash = $1 AND expires_at > now()
                    """,
                    str(caller_hash),
                )
            if row is None:
                return None
            flags = row["choices_flags"]
            if isinstance(flags, str):
                flags = json.loads(flags)
            ending = EndingId(row["ending_reached"]) if row["ending_reached"] else None
            raw_node = row["current_node"]
            if raw_node == "C3_ENDING_OTHER":
                raw_node = (
                    NodeId.C3_ENDING_BETRAYAL.value
                    if ending is EndingId.BETRAYAL
                    else NodeId.C3_ENDING_COVERUP.value
                )
            return CallerState(
                caller_hash=row["caller_hash"],
                call_count=row["call_count"],
                current_node=NodeId(raw_node),
                trust_level=row["trust_level"],
                tension_level=row["tension_level"],
                unlocked_clues=tuple(ClueId(c) for c in row["unlocked_clues"]),
                choices_flags=dict(flags or {}),
                rolling_summary=row["rolling_summary"],
                ending_reached=ending,
                preferred_lang=LanguageMode(row["preferred_lang"]),
            )
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_get_fallback", error_code="DB_UNAVAILABLE")
            return await self._fallback_caller.get(caller_hash)

    async def upsert(self, state: CallerState) -> None:
        if self._pool is None:
            await self._fallback_caller.upsert(state)
            return
        expires_at = datetime.now(UTC) + timedelta(days=self._retention_days)
        try:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO caller_state (
                        caller_hash, call_count, current_node, trust_level, tension_level,
                        unlocked_clues, choices_flags, rolling_summary, ending_reached,
                        preferred_lang, updated_at, expires_at
                    ) VALUES ($1,$2,$3,$4,$5,$6,$7::jsonb,$8,$9,$10,now(),$11)
                    ON CONFLICT (caller_hash) DO UPDATE SET
                        call_count = EXCLUDED.call_count,
                        current_node = EXCLUDED.current_node,
                        trust_level = EXCLUDED.trust_level,
                        tension_level = EXCLUDED.tension_level,
                        unlocked_clues = EXCLUDED.unlocked_clues,
                        choices_flags = EXCLUDED.choices_flags,
                        rolling_summary = EXCLUDED.rolling_summary,
                        ending_reached = EXCLUDED.ending_reached,
                        preferred_lang = EXCLUDED.preferred_lang,
                        updated_at = now(),
                        expires_at = EXCLUDED.expires_at
                    """,
                    state.caller_hash,
                    state.call_count,
                    state.current_node.value,
                    state.trust_level,
                    state.tension_level,
                    [c.value for c in state.unlocked_clues],
                    json.dumps(state.choices_flags),
                    state.rolling_summary[:400],
                    state.ending_reached.value if state.ending_reached else None,
                    state.preferred_lang.value,
                    expires_at,
                )
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_upsert_fallback", error_code="DB_UNAVAILABLE")
            await self._fallback_caller.upsert(state)

    async def delete(self, caller_hash: CallerHash) -> bool:
        deleted_local = await self._fallback_caller.delete(caller_hash)
        if self._pool is None:
            return deleted_local
        try:
            async with self._pool.acquire() as conn:
                tag = await conn.execute(
                    "DELETE FROM caller_state WHERE caller_hash = $1",
                    str(caller_hash),
                )
            return deleted_local or tag.endswith(" 1")
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_delete_fallback", error_code="DB_UNAVAILABLE")
            return deleted_local

    async def purge_expired(self) -> int:
        total = await self._fallback_caller.purge_expired()
        total += await self._fallback_nonce.purge_expired()
        if self._pool is None:
            return total
        try:
            async with self._pool.acquire() as conn:
                for query in _PURGE_EXPIRED_QUERIES:
                    while True:
                        tag = await conn.execute(query)
                        deleted = int(tag.split()[-1])
                        total += deleted
                        if deleted < 1000:
                            break
            return total
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_purge_failed", error_code="DB_UNAVAILABLE")
            return total

    async def record(self, metric: CallMetricRecord) -> None:
        await self._fallback_metrics.record(metric)
        if self._pool is None:
            return
        expires_at = datetime.now(UTC) + timedelta(days=self._retention_days)
        try:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO call_metrics (
                        call_sid_hash, caller_hash, transport_mode, duration_sec, turns,
                        p50_e2e_ms, p95_e2e_ms, interrupt_flushes, guardrail_blocks,
                        canary_tripwire, est_cost_usd, ended_reason, expires_at
                    ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13)
                    """,
                    metric.call_sid_hash,
                    metric.caller_hash,
                    metric.transport_mode.value,
                    metric.duration_sec,
                    metric.turns,
                    metric.p50_e2e_ms,
                    metric.p95_e2e_ms,
                    metric.interrupt_flushes,
                    metric.guardrail_blocks,
                    metric.canary_tripwire,
                    metric.est_cost_usd,
                    metric.ended_reason.value,
                    expires_at,
                )
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_metric_fallback", error_code="DB_UNAVAILABLE")

    async def count_caller_calls_since(
        self,
        caller_hash: CallerHash,
        since: datetime,
        *,
        before: datetime | None = None,
    ) -> int:
        if self._pool is None:
            return await self._fallback_metrics.count_caller_calls_since(
                caller_hash, since, before=before
            )
        try:
            async with self._pool.acquire() as conn:
                if before is None:
                    count = await conn.fetchval(
                        "SELECT COUNT(*) FROM call_metrics WHERE caller_hash = $1 AND created_at >= $2",
                        str(caller_hash),
                        since,
                    )
                else:
                    count = await conn.fetchval(
                        "SELECT COUNT(*) FROM call_metrics "
                        "WHERE caller_hash = $1 AND created_at >= $2 AND created_at < $3",
                        str(caller_hash),
                        since,
                        before,
                    )
            return int(count or 0)
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_count_calls_fallback", level="WARNING", error_code="DB_UNAVAILABLE")
            return await self._fallback_metrics.count_caller_calls_since(
                caller_hash, since, before=before
            )

    async def sum_cost_since(self, since: datetime) -> Decimal:
        if self._pool is None:
            return await self._fallback_metrics.sum_cost_since(since)
        try:
            async with self._pool.acquire() as conn:
                total = await conn.fetchval(
                    "SELECT COALESCE(SUM(est_cost_usd), 0) FROM call_metrics WHERE created_at >= $1",
                    since,
                )
            return Decimal(str(total or "0"))
        except (OSError, TimeoutError, asyncpg.PostgresError):
            log_event("db_sum_cost_fallback", level="WARNING", error_code="DB_UNAVAILABLE")
            return await self._fallback_metrics.sum_cost_since(since)

    async def summary_snapshot(self) -> dict[str, object]:
        if self._pool is None:
            return await self._fallback_metrics.summary_snapshot()
        cutoff = datetime.now(UTC) - timedelta(hours=24)
        try:
            async with self._pool.acquire() as conn:
                row = await conn.fetchrow(
                    """
                    SELECT
                        COUNT(*) FILTER (WHERE created_at >= $1) AS calls_24h,
                        COALESCE(SUM(canary_tripwire), 0) AS canary_total,
                        COALESCE(SUM(guardrail_blocks), 0) AS guardrail_total
                    FROM call_metrics
                    """,
                    cutoff,
                )
            return {
                "callsLast24h": int(row["calls_24h"] or 0),
                "canaryTripwireTotal": int(row["canary_total"] or 0),
                "guardrailBlocksTotal": int(row["guardrail_total"] or 0),
            }
        except (OSError, TimeoutError, asyncpg.PostgresError):
            return await self._fallback_metrics.summary_snapshot()

    async def claim_initial(
        self,
        jti: Jti,
        call_sid_hash: CallSidHash,
        session_id: SessionId,
        expires_at: datetime,
    ) -> bool:
        if self._pool is None:
            if self._database_url.strip():
                log_event("nonce_claim_fail_closed", level="ERROR", error_code="DB_UNAVAILABLE")
                return False
            return await self._fallback_nonce.claim_initial(jti, call_sid_hash, session_id, expires_at)
        try:
            async with self._pool.acquire() as conn:
                claimed = await conn.fetchval(
                    """
                    INSERT INTO jwt_nonces (jti, call_sid_hash, session_id, reconnect_count, expires_at)
                    VALUES ($1, $2, $3, 0, $4)
                    ON CONFLICT (jti) DO NOTHING
                    RETURNING jti
                    """,
                    uuid.UUID(str(jti)),
                    str(call_sid_hash),
                    str(session_id),
                    expires_at,
                )
            return claimed is not None
        except (OSError, TimeoutError, asyncpg.PostgresError, ValueError):
            # Security invariant (M-1): fail closed on replay-guard errors when Postgres is configured.
            log_event("nonce_claim_error_fail_closed", level="ERROR", error_code="DB_UNAVAILABLE")
            return False

    async def verify_reconnect(
        self,
        jti: Jti,
        call_sid_hash: CallSidHash,
        session_id: SessionId,
        reconnect_attempt: int,
    ) -> bool:
        if not (1 <= reconnect_attempt <= 5):
            return False
        if self._pool is None:
            if self._database_url.strip():
                log_event("nonce_reconnect_fail_closed", level="ERROR", error_code="DB_UNAVAILABLE")
                return False
            return await self._fallback_nonce.verify_reconnect(
                jti, call_sid_hash, session_id, reconnect_attempt
            )
        try:
            async with self._pool.acquire() as conn:
                updated = await conn.fetchval(
                    """
                    UPDATE jwt_nonces
                    SET reconnect_count = reconnect_count + 1
                    WHERE jti = $1 AND call_sid_hash = $2 AND session_id = $3
                      AND reconnect_count < 5 AND expires_at > now()
                    RETURNING reconnect_count
                    """,
                    uuid.UUID(str(jti)),
                    str(call_sid_hash),
                    str(session_id),
                )
            return updated is not None
        except (OSError, TimeoutError, asyncpg.PostgresError, ValueError):
            log_event("nonce_reconnect_error_fail_closed", level="ERROR", error_code="DB_UNAVAILABLE")
            return False

