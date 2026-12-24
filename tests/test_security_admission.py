"""Tests for HMAC hashing, Twilio HTTP/WS signature validation, JWT, and admission caps."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from tests.conftest import TEST_JWT_SECRET, TEST_PEPPER, TEST_PUBLIC_URL, TEST_TWILIO_TOKEN
from twilio.request_validator import RequestValidator

from trunk09.admission import AdmissionController
from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.security import (
    hash_call_sid,
    hash_caller,
    mint_ws_jwt,
    verify_twilio_http_signature,
    verify_twilio_ws_signature,
    verify_ws_jwt,
)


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
