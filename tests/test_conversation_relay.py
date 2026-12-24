"""Tests for TwiML builder, ConversationRelay wire models, and WebSocket call runner."""

import json

import httpx
import pytest
from pydantic import ValidationError
from tests.conftest import TEST_JWT_SECRET, TEST_PEPPER

from trunk09.admission import AdmissionController
from trunk09.config import AppSettings
from trunk09.db import InMemoryCallerStore, InMemoryMetricsStore, InMemoryNonceStore
from trunk09.fsm import MysteryStateMachine
from trunk09.llm import LLMRouter, OpenAIProvider
from trunk09.security import hash_call_sid, mint_ws_jwt
from trunk09.telemetry import TelemetryCollector
from trunk09.transport import (
    CallSessionRunner,
    RelayPlayCmd,
    build_conversation_relay_twiml,
    build_static_say_twiml,
)


class _FakeWebSocket:
    def __init__(self, inbound: list[dict[str, object]]) -> None:
        self._inbound = [json.dumps(item) for item in inbound]
        self.sent: list[dict[str, object]] = []
        self.closed_code: int | None = None

    async def receive_text(self) -> str:
        if not self._inbound:
            from fastapi import WebSocketDisconnect

            raise WebSocketDisconnect()
        return self._inbound.pop(0)

    async def send_text(self, data: str) -> None:
        self.sent.append(json.loads(data))

    async def close(self, code: int = 1000) -> None:
        self.closed_code = code


def test_twiml_contains_conversation_relay_and_zero_raw_pii(test_settings: AppSettings) -> None:
    xml = build_conversation_relay_twiml(
        test_settings,
        auth_jwt="jwt-token-xyz",
        call_sid_hash="a" * 64,
    )
    assert "<ConversationRelay" in xml
    assert "wss://trunk09.example.test/ws/relay" in xml
    assert 'transcriptionLanguage="multi"' in xml
    assert 'dtmfDetection="true"' in xml
    assert 'echoPromptFiltering="true"' in xml
    assert 'ignoreBackchannel="true"' in xml
    assert 'applicationReconnect="true"' in xml
    assert 'name="auth_jwt"' in xml
    assert 'name="From"' not in xml

    maint = build_static_say_twiml("Exchange <closed> & down.")
    assert "&lt;closed&gt;" in maint and "&amp;" in maint


def test_relay_play_cmd_forbids_loop_zero() -> None:
    with pytest.raises(ValidationError):
        RelayPlayCmd(source="https://trunk09.example.test/sfx/relay_click.mp3", loop=0)


async def test_session_runner_setup_prompt_dtmf_and_jwt_replay(test_settings: AppSettings) -> None:
    call_sid = "CA999"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    def llm_handler(_: httpx.Request) -> httpx.Response:
        body = (
            b'data: {"choices":[{"delta":{"content":"Line crackling in the rain."},"finish_reason":"stop"}]}\n\n'
            b"data: [DONE]\n\n"
        )
        return httpx.Response(200, content=body, headers={"content-type": "text/event-stream"})

    router = LLMRouter([OpenAIProvider(api_key="k", model="gpt-4.1-mini", transport=httpx.MockTransport(llm_handler))])
    nonces = InMemoryNonceStore()
    callers = InMemoryCallerStore()
    metrics = InMemoryMetricsStore()
    runner = CallSessionRunner(
        settings=test_settings,
        caller_store=callers,
        metrics_store=metrics,
        nonce_store=nonces,
        admission=AdmissionController(),
        telemetry=TelemetryCollector(),
        fsm=MysteryStateMachine(),
        llm_router=router,
    )

    ws1 = _FakeWebSocket(
        [
            {
                "type": "setup",
                "sessionId": "VX_1",
                "callSid": call_sid,
                "from": "+14155550199",
                "to": "+14155550100",
                "customParameters": {"auth_jwt": jwt_tok},
                "connectionType": "initial",
            },
            {"type": "prompt", "voicePrompt": "Who is calling?", "lang": "en", "last": True},
            {"type": "dtmf", "digit": "*"},
            {"type": "dtmf", "digit": "0"},
        ]
    )
    await runner.run(ws1)  # type: ignore[arg-type]
    texts = [m["token"] for m in ws1.sent if m["type"] == "text"]
    assert any("Interactive AI mystery" in str(t) for t in texts)
    assert any("Line crackling" in str(t) for t in texts)
    assert any("File erased" in str(t) for t in texts)
    assert ws1.sent[-1]["type"] == "end"

    # Replay of same jti MUST be rejected with WS close 4401
    ws_replay = _FakeWebSocket(
        [
            {
                "type": "setup",
                "sessionId": "VX_2",
                "callSid": call_sid,
                "from": "+14155550199",
                "to": "+14155550100",
                "customParameters": {"auth_jwt": jwt_tok},
                "connectionType": "initial",
            }
        ]
    )
    await runner.run(ws_replay)  # type: ignore[arg-type]
    assert ws_replay.closed_code == 4401
    await router.aclose()
