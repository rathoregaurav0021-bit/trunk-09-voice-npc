"""Tests for Postgres DDL, in-memory fallback stores, and PostgresStore outage degradation."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock, patch

from tests.conftest import TEST_PEPPER

from trunk09.db import InMemoryCallerStore, InMemoryMetricsStore, InMemoryNonceStore, PostgresStore
from trunk09.security import hash_call_sid, hash_caller
from trunk09.types import CallerState, CallMetricRecord, EndedReason, Jti, NodeId, SessionId


def test_migration_sql_has_tables_indexes_and_checks() -> None:
    sql = Path("migrations/001_init.sql").read_text(encoding="utf-8")
    for token in (
        "CREATE TABLE IF NOT EXISTS caller_state",
        "CREATE TABLE IF NOT EXISTS call_metrics",
        "CREATE TABLE IF NOT EXISTS jwt_nonces",
        "jti               UUID PRIMARY KEY",
        "INCLUDE (est_cost_usd)",
        "C3_ENDING_COVERUP",
        "C3_ENDING_BETRAYAL",
        "idx_caller_state_expires_at",
    ):
        assert token in sql
    # Avoid blank-padded CHAR(64)
    assert "CHAR(64)" not in sql

    mig2 = Path("migrations/002_authored_endings.sql").read_text(encoding="utf-8")
    assert "UPDATE caller_state" in mig2
    assert "WHERE current_node = 'C3_ENDING_OTHER'" in mig2
    assert "DROP CONSTRAINT IF EXISTS caller_state_current_node_check" in mig2
    assert "'C3_ENDING_COVERUP','C3_ENDING_BETRAYAL'" in mig2
    assert "'C3_ENDING_OTHER'" not in mig2.split("ADD CONSTRAINT", 1)[1]


async def test_in_memory_caller_store_crud_and_erasure() -> None:
    store = InMemoryCallerStore(max_entries=2)
    h1 = hash_caller(TEST_PEPPER, "+14155550111")
    h2 = hash_caller(TEST_PEPPER, "+14155550112")
    h3 = hash_caller(TEST_PEPPER, "+14155550113")

    assert await store.get(h1) is None
    await store.upsert(CallerState(caller_hash=str(h1), call_count=1, current_node=NodeId.C1_TIFFIN_CLUE))
    await store.upsert(CallerState(caller_hash=str(h2), call_count=2))
    await store.upsert(CallerState(caller_hash=str(h3), call_count=1))
    # Bounded LRU evicted h1
    assert await store.get(h1) is None
    assert (await store.get(h2)).call_count == 2  # type: ignore[union-attr]
    assert await store.delete(h2)
    assert await store.get(h2) is None
    assert not await store.delete(h2)


async def test_in_memory_nonce_atomic_claim_and_reconnect() -> None:
    store = InMemoryNonceStore()
    jti = Jti("12345678-1234-5678-1234-567812345678")
    call = hash_call_sid(TEST_PEPPER, "CA_NONCE")
    other_call = hash_call_sid(TEST_PEPPER, "CA_OTHER")
    sess = SessionId("VX_1")
    exp = datetime.now(UTC) + timedelta(minutes=2)

    assert await store.claim_initial(jti, call, sess, exp)
    # Replay rejected
    assert not await store.claim_initial(jti, call, sess, exp)
    # Valid reconnect 1..5
    assert not await store.verify_reconnect(jti, other_call, sess, 1)
    assert not await store.verify_reconnect(jti, call, SessionId("WRONG"), 1)
    for attempt in range(1, 6):
        assert await store.verify_reconnect(jti, call, sess, attempt)
    # 6th reconnect rejected
    assert not await store.verify_reconnect(jti, call, sess, 5)


async def test_in_memory_metrics_store() -> None:
    store = InMemoryMetricsStore()
    caller = hash_caller(TEST_PEPPER, "+14155550115")
    await store.record(
        CallMetricRecord(
            call_sid_hash=str(hash_call_sid(TEST_PEPPER, "CA_M1")),
            caller_hash=str(caller),
            duration_sec=120,
            turns=4,
            p50_e2e_ms=800,
            est_cost_usd=Decimal("0.00250"),
            ended_reason=EndedReason.NORMAL,
        )
    )
    since = datetime.now(UTC) - timedelta(hours=1)
    assert await store.count_caller_calls_since(caller, since) == 1
    assert await store.sum_cost_since(since) == Decimal("0.00250")
    snap = await store.summary_snapshot()
    assert snap["callsLast24h"] == 1


async def test_postgres_store_falls_back_gracefully_on_connect_error() -> None:
    repo = PostgresStore("postgresql://invalid:invalid@127.0.0.1:5432/none")
    with patch("trunk09.db.postgres.asyncpg.create_pool", new=AsyncMock(side_effect=OSError("down"))):
        connected = await repo.connect()
    assert not connected
    caller = hash_caller(TEST_PEPPER, "+14155550120")
    await repo.upsert(CallerState(caller_hash=str(caller), call_count=1))
    loaded = await repo.get(caller)
    assert loaded is not None and loaded.call_count == 1
    assert await repo.delete(caller)
    assert await repo.get(caller) is None
    # M-1 regression: nonce replay guards MUST fail closed when configured Postgres is unreachable.
    jti = Jti("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
    call = hash_call_sid(TEST_PEPPER, "CA_FAIL_CLOSED")
    sess = SessionId("VX_FC")
    exp = datetime.now(UTC) + timedelta(minutes=2)
    assert not await repo.claim_initial(jti, call, sess, exp)
    assert not await repo.verify_reconnect(jti, call, sess, 1)


async def test_postgres_purge_expired_uses_static_batched_queries() -> None:
    src = Path("src/trunk09/db/postgres.py").read_text(encoding="utf-8")
    assert 'f"DELETE FROM {' not in src
    assert "# nosemgrep" not in src

    executed_queries: list[str] = []
    tags = iter(["DELETE 1000", "DELETE 2", "DELETE 5", "DELETE 0"])

    class _FakeConn:
        async def execute(self, query: str) -> str:
            executed_queries.append(query)
            return next(tags)

    class _AcquireCtx:
        async def __aenter__(self) -> _FakeConn:
            return _FakeConn()

        async def __aexit__(self, *_: object) -> None:
            return None

    class _FakePool:
        def acquire(self) -> _AcquireCtx:
            return _AcquireCtx()

    repo = PostgresStore("postgresql://invalid:invalid@127.0.0.1:5432/none")
    repo._pool = _FakePool()  # type: ignore[assignment]

    deleted = await repo.purge_expired()
    assert deleted == 1007
    assert len(executed_queries) == 4
    # First table looped after DELETE 1000 until DELETE 2 (< 1000)
    assert executed_queries[0] == executed_queries[1]
    assert "DELETE FROM caller_state " in executed_queries[0]
    assert "DELETE FROM call_metrics " in executed_queries[2]
    assert "DELETE FROM jwt_nonces " in executed_queries[3]
    for query in executed_queries:
        assert "WHERE ctid IN" in query
        assert "LIMIT 1000" in query


async def test_metrics_store_count_respects_before_bound_and_logs_db_errors() -> None:
    store = InMemoryMetricsStore()
    caller = hash_caller(TEST_PEPPER, "+14155550116")
    base = datetime.now(UTC)
    before_boot = base - timedelta(minutes=20)
    after_boot = base + timedelta(minutes=1)

    for idx, ts in enumerate((before_boot, after_boot)):
        store._records.append(
            (
                CallMetricRecord(
                    call_sid_hash=str(hash_call_sid(TEST_PEPPER, f"CA_B{idx}")),
                    caller_hash=str(caller),
                    duration_sec=60,
                    turns=2,
                    est_cost_usd=Decimal("0.01"),
                    ended_reason=EndedReason.NORMAL,
                ),
                ts,
            )
        )

    since = base - timedelta(hours=1)
    assert await store.count_caller_calls_since(caller, since) == 2
    assert await store.count_caller_calls_since(caller, since, before=base) == 1
    assert await store.count_caller_calls_since(caller, since, before=before_boot) == 0

    class _BoomConn:
        async def fetchval(self, *_: object) -> object:
            raise OSError("boom")

    class _BoomAcquire:
        async def __aenter__(self) -> _BoomConn:
            return _BoomConn()

        async def __aexit__(self, *_: object) -> None:
            return None

    class _BoomPool:
        def acquire(self) -> _BoomAcquire:
            return _BoomAcquire()

    repo = PostgresStore("postgresql://invalid:invalid@127.0.0.1:5432/none")
    repo._pool = _BoomPool()  # type: ignore[assignment]
    with patch("trunk09.db.postgres.log_event") as mock_log:
        assert await repo.count_caller_calls_since(caller, since, before=base) == 0
        assert await repo.sum_cost_since(since) == Decimal("0")
    events = [call.args[0] for call in mock_log.call_args_list]
    assert "db_count_calls_fallback" in events
    assert "db_sum_cost_fallback" in events


async def test_postgres_get_maps_legacy_ending_other_rows() -> None:
    caller = hash_caller(TEST_PEPPER, "+14155550117")
    rows = iter(
        [
            {
                "caller_hash": str(caller),
                "call_count": 3,
                "current_node": "C3_ENDING_OTHER",
                "trust_level": 45,
                "tension_level": 50,
                "unlocked_clues": [],
                "choices_flags": {},
                "rolling_summary": "",
                "ending_reached": "ENDING_BETRAYAL",
                "preferred_lang": "hinglish",
            },
            {
                "caller_hash": str(caller),
                "call_count": 3,
                "current_node": "C3_ENDING_OTHER",
                "trust_level": 55,
                "tension_level": 40,
                "unlocked_clues": [],
                "choices_flags": {},
                "rolling_summary": "",
                "ending_reached": "ENDING_COVERUP",
                "preferred_lang": "hinglish",
            },
        ]
    )

    class _FakeConn:
        async def fetchrow(self, *_: object) -> dict[str, object]:
            return next(rows)

    class _AcquireCtx:
        async def __aenter__(self) -> _FakeConn:
            return _FakeConn()

        async def __aexit__(self, *_: object) -> None:
            return None

    class _FakePool:
        def acquire(self) -> _AcquireCtx:
            return _AcquireCtx()

    repo = PostgresStore("postgresql://invalid:invalid@127.0.0.1:5432/none")
    repo._pool = _FakePool()  # type: ignore[assignment]

    betrayal = await repo.get(caller)
    coverup = await repo.get(caller)
    assert betrayal is not None and betrayal.current_node is NodeId.C3_ENDING_BETRAYAL
    assert coverup is not None and coverup.current_node is NodeId.C3_ENDING_COVERUP
