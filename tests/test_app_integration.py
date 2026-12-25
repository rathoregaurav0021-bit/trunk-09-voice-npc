"""Integration tests for FastAPI app routes, zero-PII logging, /metrics auth, and Noir /status UI."""

import json
import logging
from datetime import datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from tests.conftest import (
    TEST_JWT_SECRET,
    TEST_METRICS_TOKEN,
    TEST_PEPPER,
    TEST_PUBLIC_URL,
    TEST_TWILIO_TOKEN,
)
from twilio.request_validator import RequestValidator

from trunk09.config import AppSettings
from trunk09.main import create_app
from trunk09.telemetry import format_log_event, percentile


def test_zero_pii_log_filter_and_percentile() -> None:
    line = format_log_event(
        "turn_completed",
        call_id_hash="a" * 64,
        e2e_ms=850,
        from_e164="+14155550199",
        transcript="secret spoken words",
        api_key="sk-secret",
    )
    parsed = json.loads(line)
    assert parsed["e2e_ms"] == 850
    assert "from_e164" not in parsed
    assert "transcript" not in parsed
    assert "api_key" not in parsed
    assert percentile([100, 200, 300, 400], 50) == 200
    assert percentile([100, 200, 300, 400], 95) == 400
    assert percentile([], 50) is None


def test_app_health_metrics_status_sfx_and_twiml(test_settings: AppSettings) -> None:
    app = create_app(settings=test_settings)
    client = TestClient(app)

    assert client.get("/healthz").json()["status"] == "ok"
    assert client.get("/readyz").status_code == 200

    # /metrics & /api/status require bearer token
    assert client.get("/metrics").status_code == 401
    ok = client.get("/metrics", headers={"Authorization": f"Bearer {TEST_METRICS_TOKEN}"})
    assert ok.status_code == 200
    assert ok.json()["maxConcurrentCalls"] == 15

    # Noir /status UI serves cleanly with zero secrets
    status_html = client.get("/status")
    assert status_html.status_code == 200
    assert "TRUNK 09" in status_html.text
    assert TEST_METRICS_TOKEN not in status_html.text

    # SFX allowlist & traversal check
    assert client.get("/sfx/relay_click.mp3").status_code == 200
    assert client.get("/sfx/unknown.mp3").status_code == 404

    # Signed POST /twiml returns ConversationRelay XML; bad signature returns 403
    params = {"CallSid": "CA_INT_1", "From": "+14155550188"}
    assert client.post("/twiml", data=params).status_code == 403
    sig = RequestValidator(TEST_TWILIO_TOKEN).compute_signature(f"{TEST_PUBLIC_URL}/twiml", params)
    res = client.post("/twiml", data=params, headers={"X-Twilio-Signature": sig})
    assert res.status_code == 200
    assert "<ConversationRelay" in res.text


def test_maintenance_mode_returns_static_twiml_and_blocks_ws(test_settings: AppSettings) -> None:
    maint_cfg = test_settings.model_copy(update={"maintenance_mode": True})
    app = create_app(settings=maint_cfg)
    client = TestClient(app)
    params = {"CallSid": "CA_MAINT", "From": "+14155550188"}
    sig = RequestValidator(TEST_TWILIO_TOKEN).compute_signature(f"{TEST_PUBLIC_URL}/twiml", params)
    res = client.post("/twiml", data=params, headers={"X-Twilio-Signature": sig})
    assert res.status_code == 200
    assert "maintenance" in res.text.lower()
    assert "<ConversationRelay" not in res.text


def test_ws_relay_rejects_missing_signature_header_on_public_url() -> None:
    cfg = AppSettings(
        env="dev",
        public_base_url="https://trunk09.fly.dev",
        twilio_auth_token=TEST_TWILIO_TOKEN,
        jwt_secret=TEST_JWT_SECRET,
        caller_hmac_pepper=TEST_PEPPER,
        metrics_bearer_token=TEST_METRICS_TOKEN,
    )
    client = TestClient(create_app(settings=cfg))
    with pytest.raises(WebSocketDisconnect) as exc, client.websocket_connect("/ws/relay") as ws:
        ws.receive_text()
    assert exc.value.code == 4403


def test_lifespan_hydrates_the_daily_spend_cap(
    test_settings: AppSettings,
    caplog: pytest.LogCaptureFixture,
) -> None:
    class _Store:
        async def sum_cost_since(self, since: datetime) -> Decimal:
            return Decimal("1.50")

        async def count_caller_calls_since(
            self,
            caller_hash: str,
            since: datetime,
            *,
            before: datetime | None = None,
        ) -> int:
            return 0

        async def summary_snapshot(self) -> dict[str, object]:
            return {}

    app = create_app(settings=test_settings, metrics_store=_Store())  # type: ignore[arg-type]
    with caplog.at_level(logging.INFO, logger="trunk09"), TestClient(app) as client:
        snapshot = client.get(
            "/metrics", headers={"Authorization": f"Bearer {TEST_METRICS_TOKEN}"}
        ).json()
    assert snapshot["dailySpendUsd"] == "1.50000"
    payloads = [json.loads(rec.getMessage()) for rec in caplog.records]
    hydrated_log = next(p for p in payloads if p.get("event") == "admission_hydrated")
    assert hydrated_log["daily_spend_usd"] == "1.50000"
