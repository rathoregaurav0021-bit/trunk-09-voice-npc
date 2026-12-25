"""Tests for HMAC hashing, Twilio HTTP/WS signature validation, JWT, and admission caps."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from tests.conftest import TEST_JWT_SECRET, TEST_PEPPER, TEST_PUBLIC_URL, TEST_TWILIO_TOKEN
from twilio.request_validator import RequestValidator

from trunk09.admission import AdmissionController
from trunk09.db import InMemoryMetricsStore
from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.security import (
    hash_call_sid,
    hash_caller,
    mint_ws_jwt,
    verify_twilio_http_signature,
    verify_twilio_ws_signature,
    verify_ws_jwt,
)
from trunk09.types import CallerHash, CallMetricRecord, EndedReason


def test_hash_caller_deterministic_and_no_raw_pii() -> None:
    h1 = hash_caller(TEST_PEPPER, "+1 (415) 555-0199")
    h2 = hash_caller(TEST_PEPPER, "+14155550199")
    assert h1 == h2
    assert len(h1) == 64
    assert "4155550199" not in h1


def test_hash_caller_rejects_invalid_e164() -> None:
    with pytest.raises(Trunk09Error) as exc:
        hash_caller(TEST_PEPPER, "not-a-number")
    assert exc.value.code == ErrorCode.VALIDATION_ERROR


def test_twilio_http_and_ws_signatures() -> None:
    validator = RequestValidator(TEST_TWILIO_TOKEN)
    params = {"CallSid": "CA123", "From": "+14155550199"}
    http_sig = validator.compute_signature(f"{TEST_PUBLIC_URL}/twiml", params)
    assert verify_twilio_http_signature(TEST_TWILIO_TOKEN, TEST_PUBLIC_URL, "/twiml", params, http_sig)
    assert not verify_twilio_http_signature(TEST_TWILIO_TOKEN, TEST_PUBLIC_URL, "/twiml", params, "bad")
    assert not verify_twilio_http_signature(TEST_TWILIO_TOKEN, TEST_PUBLIC_URL, "/twiml", params, None)

    ws_url = TEST_PUBLIC_URL.replace("https://", "wss://", 1) + "/ws/relay"
    ws_sig = validator.compute_signature(ws_url, {})
    assert verify_twilio_ws_signature(TEST_TWILIO_TOKEN, TEST_PUBLIC_URL, "/ws/relay", {}, ws_sig)
    assert not verify_twilio_ws_signature(TEST_TWILIO_TOKEN, TEST_PUBLIC_URL, "/ws/relay", {}, "bad")


def test_jwt_mint_verify_expiry_and_call_binding() -> None:
    call_a = hash_call_sid(TEST_PEPPER, "CA_A")
    call_b = hash_call_sid(TEST_PEPPER, "CA_B")
    token, jti, _ = mint_ws_jwt(TEST_JWT_SECRET, call_a, ttl_sec=60)
    claims = verify_ws_jwt(TEST_JWT_SECRET, token, call_a)
    assert claims.jti == str(jti)

    with pytest.raises(Trunk09Error) as wrong_call:
        verify_ws_jwt(TEST_JWT_SECRET, token, call_b)
    assert wrong_call.value.code == ErrorCode.INVALID_JWT

    expired_token, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_a, ttl_sec=60, now=1_700_000_000)
    with pytest.raises(Trunk09Error) as expired:
        verify_ws_jwt(TEST_JWT_SECRET, expired_token, call_a)
    assert expired.value.code == ErrorCode.INVALID_JWT
    # Reconnect path verifies signature + call binding even after initial 60s exp
    reconn_claims = verify_ws_jwt(TEST_JWT_SECRET, expired_token, call_a, allow_expired=True)
    assert reconn_claims.call_sid_hash == str(call_a)


async def test_admission_maintenance_and_concurrency_caps() -> None:
    caller = hash_caller(TEST_PEPPER, "+14155550100")
    maint = AdmissionController(maintenance_mode=True)
    res = await maint.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_M"))
    assert not res.allowed and res.reason == "MAINTENANCE_ACTIVE"

    gate = AdmissionController(max_concurrent_calls=2, max_calls_per_hour=10, max_calls_per_day=20)
    c1, c2, c3 = (hash_call_sid(TEST_PEPPER, f"CA_{i}") for i in range(3))
    assert (await gate.check_and_reserve(caller, c1)).allowed
    assert (await gate.check_and_reserve(caller, c2)).allowed
    blocked = await gate.check_and_reserve(caller, c3)
    assert not blocked.allowed and blocked.reason == "CONCURRENCY_CAP"
    await gate.release(c1)
    assert (await gate.check_and_reserve(caller, c3)).allowed


async def test_admission_rate_and_spend_breakers() -> None:
    now = datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
    caller = hash_caller(TEST_PEPPER, "+14155550101")
    gate = AdmissionController(
        max_concurrent_calls=15,
        max_calls_per_hour=2,
        max_calls_per_day=3,
        daily_spend_cap_usd=Decimal("1.50"),
    )
    assert (await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA1"), now=now)).allowed
    assert (await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA2"), now=now)).allowed
    hourly = await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA3"), now=now)
    assert not hourly.allowed and hourly.reason == "RATE_LIMIT_HOURLY"

    later = now + timedelta(hours=2)
    assert (await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA3"), now=later)).allowed
    daily = await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA4"), now=later)
    assert not daily.allowed and daily.reason == "RATE_LIMIT_DAILY"

    await gate.record_spend(Decimal("1.50"), now=later)
    other = hash_caller(TEST_PEPPER, "+14155550102")
    spend = await gate.check_and_reserve(other, hash_call_sid(TEST_PEPPER, "CA5"), now=later)
    assert not spend.allowed and spend.reason == "SPEND_CAP_REACHED"


class _StubMetricsStore:
    """Records hydration and pre-boot window queries and answers with canned counts."""

    def __init__(
        self,
        *,
        cost: Decimal = Decimal("0"),
        hour_calls: int = 0,
        day_calls: int = 0,
        boom: bool = False,
    ) -> None:
        self._cost = cost
        self._hour_calls = hour_calls
        self._day_calls = day_calls
        self._boom = boom
        self.cost_since: datetime | None = None
        self.count_queries: list[tuple[datetime, datetime | None]] = []

    async def sum_cost_since(self, since: datetime) -> Decimal:
        if self._boom:
            raise RuntimeError("database unavailable")
        self.cost_since = since
        return self._cost

    async def count_caller_calls_since(
        self,
        caller_hash: CallerHash,
        since: datetime,
        *,
        before: datetime | None = None,
    ) -> int:
        if self._boom:
            raise RuntimeError("database unavailable")
        self.count_queries.append((since, before))
        return self._hour_calls if len(self.count_queries) == 1 else self._day_calls


async def test_hydrate_restores_spend_across_a_restart() -> None:
    now = datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
    store = _StubMetricsStore(cost=Decimal("1.50"))
    gate = AdmissionController(daily_spend_cap_usd=Decimal("1.50"), metrics_store=store)  # type: ignore[arg-type]
    assert await gate.is_spend_capped(now=now) is False
    assert await gate.hydrate(now=now) == Decimal("1.50")
    assert await gate.is_spend_capped(now=now) is True
    caller = hash_caller(TEST_PEPPER, "+14155550103")
    blocked = await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_R1"), now=now)
    assert not blocked.allowed and blocked.reason == "SPEND_CAP_REACHED"
    assert store.cost_since == datetime(2026, 12, 25, 0, 0, tzinfo=UTC)


async def test_hydrate_never_raises_when_the_store_is_down() -> None:
    gate = AdmissionController(metrics_store=_StubMetricsStore(boom=True))  # type: ignore[arg-type]
    assert await gate.hydrate() == Decimal("0")
    caller = hash_caller(TEST_PEPPER, "+14155550104")
    assert (await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_R2"))).allowed


async def test_rate_limits_include_calls_completed_before_boot() -> None:
    now = datetime.now(UTC)
    caller = hash_caller(TEST_PEPPER, "+14155550105")
    busy = AdmissionController(
        max_calls_per_hour=5,
        max_calls_per_day=15,
        metrics_store=_StubMetricsStore(hour_calls=5),  # type: ignore[arg-type]
    )
    hourly = await busy.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_R3"), now=now)
    assert not hourly.allowed and hourly.reason == "RATE_LIMIT_HOURLY"

    daily = AdmissionController(
        max_calls_per_hour=5,
        max_calls_per_day=15,
        metrics_store=_StubMetricsStore(day_calls=15),  # type: ignore[arg-type]
    )
    daily_decision = await daily.check_and_reserve(
        caller, hash_call_sid(TEST_PEPPER, "CA_R4"), now=now
    )
    assert not daily_decision.allowed and daily_decision.reason == "RATE_LIMIT_DAILY"

    quiet = AdmissionController(
        max_calls_per_hour=5,
        max_calls_per_day=15,
        metrics_store=_StubMetricsStore(hour_calls=4),  # type: ignore[arg-type]
    )
    assert (await quiet.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_R5"), now=now)).allowed


async def test_history_counts_use_pre_boot_upper_bound_and_skip_after_window() -> None:
    store = _StubMetricsStore(hour_calls=1, day_calls=1)
    gate = AdmissionController(metrics_store=store)  # type: ignore[arg-type]
    caller = hash_caller(TEST_PEPPER, "+14155550106")
    now = gate._boot_at + timedelta(minutes=5)
    assert (
        await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_R6"), now=now)
    ).allowed
    assert store.count_queries == [
        (now - timedelta(hours=1), gate._boot_at),
        (now - timedelta(hours=24), gate._boot_at),
    ]

    # Once uptime exceeds both rolling windows, DB history queries are skipped completely.
    store.count_queries.clear()
    later = gate._boot_at + timedelta(hours=25)
    assert (
        await gate.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_R7"), now=later)
    ).allowed
    assert store.count_queries == []


async def test_in_memory_store_counts_pre_boot_without_double_counting_post_boot() -> None:
    store = InMemoryMetricsStore()
    caller_pre = hash_caller(TEST_PEPPER, "+14155550107")
    caller_fresh = hash_caller(TEST_PEPPER, "+14155550108")
    gate = AdmissionController(max_calls_per_hour=5, max_calls_per_day=15, metrics_store=store)
    boot = gate._boot_at

    # 5 calls completed strictly before boot -> caller_pre is immediately capped after restart.
    for i in range(5):
        store._records.append(
            (
                CallMetricRecord(
                    call_sid_hash=str(hash_call_sid(TEST_PEPPER, f"CA_PRE_{i}")),
                    caller_hash=str(caller_pre),
                    duration_sec=60,
                    turns=2,
                    est_cost_usd=Decimal("0.01"),
                    ended_reason=EndedReason.NORMAL,
                ),
                boot - timedelta(minutes=10 - i),
            )
        )
    blocked = await gate.check_and_reserve(
        caller_pre, hash_call_sid(TEST_PEPPER, "CA_PRE_BLOCK"), now=boot + timedelta(minutes=1)
    )
    assert not blocked.allowed and blocked.reason == "RATE_LIMIT_HOURLY"

    # Fresh caller completes 3 calls after boot (both in RAM and persisted) -> NOT double-counted.
    for i in range(3):
        ts = boot + timedelta(minutes=i + 1)
        sid = hash_call_sid(TEST_PEPPER, f"CA_FRESH_{i}")
        assert (await gate.check_and_reserve(caller_fresh, sid, now=ts)).allowed
        store._records.append(
            (
                CallMetricRecord(
                    call_sid_hash=str(sid),
                    caller_hash=str(caller_fresh),
                    duration_sec=60,
                    turns=2,
                    est_cost_usd=Decimal("0.01"),
                    ended_reason=EndedReason.NORMAL,
                ),
                ts,
            )
        )
    # Calls 4 and 5 are allowed; call 6 hits the 5/hour cap.
    assert (
        await gate.check_and_reserve(
            caller_fresh, hash_call_sid(TEST_PEPPER, "CA_FRESH_3"), now=boot + timedelta(minutes=5)
        )
    ).allowed
    assert (
        await gate.check_and_reserve(
            caller_fresh, hash_call_sid(TEST_PEPPER, "CA_FRESH_4"), now=boot + timedelta(minutes=6)
        )
    ).allowed
    sixth = await gate.check_and_reserve(
        caller_fresh, hash_call_sid(TEST_PEPPER, "CA_FRESH_5"), now=boot + timedelta(minutes=7)
    )
    assert not sixth.allowed and sixth.reason == "RATE_LIMIT_HOURLY"


async def test_global_gates_skip_history_queries() -> None:
    caller = hash_caller(TEST_PEPPER, "+14155550109")
    maint_store = _StubMetricsStore()
    maint = AdmissionController(maintenance_mode=True, metrics_store=maint_store)  # type: ignore[arg-type]
    res = await maint.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_G1"))
    assert not res.allowed and res.reason == "MAINTENANCE_ACTIVE"
    assert maint_store.count_queries == []

    cap_store = _StubMetricsStore()
    capped = AdmissionController(daily_spend_cap_usd=Decimal("1.50"), metrics_store=cap_store)  # type: ignore[arg-type]
    await capped.record_spend(Decimal("1.50"))
    res2 = await capped.check_and_reserve(caller, hash_call_sid(TEST_PEPPER, "CA_G2"))
    assert not res2.allowed and res2.reason == "SPEND_CAP_REACHED"
    assert cap_store.count_queries == []
