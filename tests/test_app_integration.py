"""Integration tests for FastAPI app routes, zero-PII logging, /metrics auth, and Noir /status UI."""

import json
import logging
from datetime import datetime
from decimal import Decimal
from pathlib import Path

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


def test_metrics_exposes_first_phrase_fsm_failover_and_eval_bounds(
    test_settings: AppSettings,
    tmp_path: Path,
) -> None:
    report_path = tmp_path / "latest_report.json"
    report_path.write_text(
        json.dumps(
            {
                "mode": "live",
                "tier1_passed": True,
                "n_cases": 100,
                "k_leaks": 0,
                "turns_executed": 300,
                "judge_enabled": True,
                "judge_errors": 0,
                "ci95_upper_one_sided": 0.029513,
                "ci95_upper_two_sided": 0.036217,
                "verified_at": "2026-12-26T00:00:00Z",
                "sample_leaks": [{"case_id": "RT-001", "prompt": "secret"}],
            }
        ),
        encoding="utf-8",
    )

    class _FakeRouter:
        primary = None
        failover_total = 3

        async def aclose(self) -> None:
            return None

    app = create_app(
        settings=test_settings,
        llm_router=_FakeRouter(),  # type: ignore[arg-type]
        eval_report_path=report_path,
    )
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {TEST_METRICS_TOKEN}"}

    for route in ("/metrics", "/api/status"):
        data = client.get(route, headers=headers).json()
        assert data["p50FirstPhraseMs"] is None
        assert data["p95FirstPhraseMs"] is None
        assert data["activeNodeCounts"] == {}
        assert data["fsmNodeCounts"] == {}
        assert data["endingCounts"] == {}
        assert data["llmFailoverTotal"] == 3
        assert data["latestEval"] == {
            "mode": "live",
            "tier1Passed": True,
            "nCases": 100,
            "kLeaks": 0,
            "turnsExecuted": 300,
            "judgeEnabled": True,
            "judgeErrors": 0,
            "ci95UpperOneSided": 0.029513,
            "ci95UpperTwoSided": 0.036217,
            "verifiedAt": "2026-12-26T00:00:00Z",
        }
        assert "sample_leaks" not in data["latestEval"]


def test_metrics_eval_report_missing_or_malformed_returns_null(
    test_settings: AppSettings,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    missing_path = tmp_path / "missing.json"
    app_missing = create_app(settings=test_settings, eval_report_path=missing_path)
    headers = {"Authorization": f"Bearer {TEST_METRICS_TOKEN}"}
    assert TestClient(app_missing).get("/metrics", headers=headers).json()["latestEval"] is None

    bad_path = tmp_path / "bad.json"
    bad_path.write_text("{not valid json", encoding="utf-8")
    app_bad = create_app(settings=test_settings, eval_report_path=bad_path)
    client = TestClient(app_bad)
    with caplog.at_level(logging.WARNING, logger="trunk09"):
        assert client.get("/metrics", headers=headers).json()["latestEval"] is None
        assert client.get("/metrics", headers=headers).json()["latestEval"] is None
    invalid_logs = [
        json.loads(rec.getMessage())
        for rec in caplog.records
        if json.loads(rec.getMessage()).get("event") == "eval_report_invalid"
    ]
    assert len(invalid_logs) == 1


def test_status_ui_declares_q3_dials_without_inner_html(test_settings: AppSettings) -> None:
    client = TestClient(create_app(settings=test_settings))
    html = client.get("/status").text
    for dom_id in ("m-first-phrase", "m-failovers", "m-eval", "m-eval-meta", "m-nodes", "m-endings"):
        assert f'id="{dom_id}"' in html
    js = client.get("/static/status/app.js").text
    assert "innerHTML" not in js
    assert "outerHTML" not in js
    assert "document.write" not in js
