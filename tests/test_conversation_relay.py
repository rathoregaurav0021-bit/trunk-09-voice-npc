"""Tests for TwiML builder, ConversationRelay wire models, and WebSocket call runner."""

import asyncio
import contextlib
import json
from collections.abc import AsyncIterator, Callable

import httpx
import pytest
from fastapi import WebSocketDisconnect
from pydantic import ValidationError
from tests.conftest import TEST_JWT_SECRET, TEST_PEPPER

from trunk09.admission import AdmissionController
from trunk09.config import AppSettings
from trunk09.db import InMemoryCallerStore, InMemoryMetricsStore, InMemoryNonceStore
from trunk09.fsm import MysteryStateMachine
from trunk09.llm import LLMRequest, LLMRouter, LLMStreamChunk, LLMUsage, OpenAIProvider
from trunk09.security import hash_call_sid, hash_caller, mint_ws_jwt
from trunk09.telemetry import TelemetryCollector
from trunk09.transport import (
    CallSessionRunner,
    RelayPlayCmd,
    build_conversation_relay_twiml,
    build_static_say_twiml,
)
from trunk09.types import CallerState, EndedReason, EndingId, NodeId, ProviderKind


class _FakeWebSocket:
    def __init__(self, inbound: list[dict[str, object]]) -> None:
        self._inbound = [json.dumps(item) for item in inbound]
        self.sent: list[dict[str, object]] = []
        self.closed_code: int | None = None

    async def receive_text(self) -> str:
        if not self._inbound:
            raise WebSocketDisconnect()
        return self._inbound.pop(0)

    async def send_text(self, data: str) -> None:
        self.sent.append(json.loads(data))

    async def close(self, code: int = 1000) -> None:
        self.closed_code = code


class _GatedWebSocket:
    """Scripted WebSocket with deterministic asyncio.Event gates on inbound frames."""

    def __init__(
        self,
        steps: list[tuple[asyncio.Event | None, dict[str, object]]],
        *,
        on_send: Callable[[dict[str, object]], None] | None = None,
        on_receive: Callable[[dict[str, object]], None] | None = None,
        disconnect_gate: asyncio.Event | None = None,
        step_timeout: float = 2.0,
    ) -> None:
        self._steps = list(steps)
        self._on_send = on_send
        self._on_receive = on_receive
        self._disconnect_gate = disconnect_gate
        self._step_timeout = step_timeout
        self.sent: list[dict[str, object]] = []
        self.closed_code: int | None = None

    async def receive_text(self) -> str:
        if not self._steps:
            if self._disconnect_gate is not None:
                await asyncio.wait_for(self._disconnect_gate.wait(), timeout=self._step_timeout)
            raise WebSocketDisconnect()
        gate, payload = self._steps.pop(0)
        if gate is not None:
            await asyncio.wait_for(gate.wait(), timeout=self._step_timeout)
        if self._on_receive is not None:
            self._on_receive(payload)
        return json.dumps(payload)

    async def send_text(self, data: str) -> None:
        msg = json.loads(data)
        self.sent.append(msg)
        if self._on_send is not None:
            self._on_send(msg)

    async def close(self, code: int = 1000) -> None:
        self.closed_code = code


class _ScriptedLLMProvider:
    """Deterministic LLMProvider double controlled purely by asyncio.Event signals."""

    def __init__(
        self,
        handler: Callable[[int, LLMRequest], AsyncIterator[LLMStreamChunk]],
    ) -> None:
        self.provider = ProviderKind.OPENAI
        self.model = "gpt-4.1-mini"
        self._handler = handler
        self.requests: list[LLMRequest] = []

    async def stream_chat(self, request: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        idx = len(self.requests)
        self.requests.append(request)
        async for chunk in self._handler(idx, request):
            yield chunk

    async def aclose(self) -> None:
        return None


def _setup_frame(call_sid: str, jwt_tok: str, session_id: str = "VX_1") -> dict[str, object]:
    return {
        "type": "setup",
        "sessionId": session_id,
        "callSid": call_sid,
        "from": "+14155550199",
        "to": "+14155550100",
        "customParameters": {"auth_jwt": jwt_tok},
        "connectionType": "initial",
    }


def _make_runner(
    settings: AppSettings,
    router: LLMRouter,
    *,
    callers: InMemoryCallerStore | None = None,
    metrics: InMemoryMetricsStore | None = None,
    nonces: InMemoryNonceStore | None = None,
) -> tuple[CallSessionRunner, InMemoryCallerStore, InMemoryMetricsStore, InMemoryNonceStore]:
    c = callers or InMemoryCallerStore()
    m = metrics or InMemoryMetricsStore()
    n = nonces or InMemoryNonceStore()
    runner = CallSessionRunner(
        settings=settings,
        caller_store=c,
        metrics_store=m,
        nonce_store=n,
        admission=AdmissionController(),
        telemetry=TelemetryCollector(),
        fsm=MysteryStateMachine(),
        llm_router=router,
    )
    return runner, c, m, n


async def _run_bounded(
    runner: CallSessionRunner,
    ws: _GatedWebSocket,
    *,
    timeout: float = 2.0,
) -> None:
    task = asyncio.create_task(runner.run(ws))  # type: ignore[arg-type]
    try:
        await asyncio.wait_for(task, timeout=timeout)
    except TimeoutError:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await task
        raise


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
    runner, _, _, nonces = _make_runner(test_settings, router)

    first_reply_sent = asyncio.Event()

    def _on_send(msg: dict[str, object]) -> None:
        if msg.get("type") == "text" and "Line crackling" in str(msg.get("token", "")):
            first_reply_sent.set()

    ws1 = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (None, {"type": "prompt", "voicePrompt": "Who is calling?", "lang": "en", "last": True}),
            (first_reply_sent, {"type": "dtmf", "digit": "*"}),
            (None, {"type": "dtmf", "digit": "0"}),
        ],
        on_send=_on_send,
    )
    await _run_bounded(runner, ws1)
    texts = [m["token"] for m in ws1.sent if m["type"] == "text"]
    assert any("Interactive AI mystery" in str(t) for t in texts)
    assert any("Line crackling" in str(t) for t in texts)
    assert any("File erased" in str(t) for t in texts)
    assert ws1.sent[-1]["type"] == "end"

    # Replay of same jti MUST be rejected with WS close 4401
    ws_replay = _FakeWebSocket([_setup_frame(call_sid, jwt_tok, session_id="VX_2")])
    await runner.run(ws_replay)  # type: ignore[arg-type]
    assert ws_replay.closed_code == 4401
    await router.aclose()


async def test_interrupt_mid_ttft_cancels_turn1_and_passes_heard_prefix(
    test_settings: AppSettings,
) -> None:
    call_sid = "CA101"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    turn1_started = asyncio.Event()
    turn1_cancelled = asyncio.Event()
    never_set = asyncio.Event()

    async def handler(idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        if idx == 0:
            turn1_started.set()
            try:
                await never_set.wait()
                yield LLMStreamChunk(
                    delta="SHOULD_NOT_EMIT",
                    is_final=True,
                    provider=ProviderKind.OPENAI,
                    model="gpt-4.1-mini",
                )
            except asyncio.CancelledError:
                turn1_cancelled.set()
                raise
        yield LLMStreamChunk(
            delta="Second reply after barge-in.",
            is_final=True,
            usage=LLMUsage(prompt_tokens=20, completion_tokens=5),
            provider=ProviderKind.OPENAI,
            model="gpt-4.1-mini",
        )

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    runner, _, metrics, _ = _make_runner(test_settings, router)

    heard_prefix = "Meera wait I heard"
    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (None, {"type": "prompt", "voicePrompt": "Hello Meera", "lang": "en", "last": True}),
            (
                turn1_started,
                {"type": "interrupt", "utteranceUntilInterrupt": heard_prefix},
            ),
            (
                turn1_cancelled,
                {"type": "prompt", "voicePrompt": "Wait, are you still there?", "lang": "en", "last": True},
            ),
        ]
    )
    await _run_bounded(runner, ws)

    texts = [str(m["token"]) for m in ws.sent if m["type"] == "text"]
    assert turn1_cancelled.is_set()
    assert not any("SHOULD_NOT_EMIT" in t for t in texts)
    assert any("Second reply after barge-in." in t for t in texts)
    assert not any(
        m.get("type") == "play" and "relay_click.mp3" in str(m.get("source", "")) for m in ws.sent
    )
    assert len(provider.requests) == 2
    assert heard_prefix in provider.requests[1].messages[1].content
    records = metrics._records_only()
    assert len(records) == 1
    assert records[0].interrupt_flushes == 1
    await router.aclose()


async def test_prompt_mid_ttft_without_interrupt_cancels_turn1(
    test_settings: AppSettings,
) -> None:
    call_sid = "CA102"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    turn1_started = asyncio.Event()
    turn1_cancelled = asyncio.Event()
    never_set = asyncio.Event()

    async def handler(idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        if idx == 0:
            turn1_started.set()
            try:
                await never_set.wait()
                yield LLMStreamChunk(
                    delta="STALE_TURN1_TOKEN",
                    is_final=True,
                    provider=ProviderKind.OPENAI,
                    model="gpt-4.1-mini",
                )
            except asyncio.CancelledError:
                turn1_cancelled.set()
                raise
        yield LLMStreamChunk(
            delta="Turn two answer.",
            is_final=True,
            usage=LLMUsage(prompt_tokens=18, completion_tokens=4),
            provider=ProviderKind.OPENAI,
            model="gpt-4.1-mini",
        )

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    runner, _, metrics, _ = _make_runner(test_settings, router)

    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (None, {"type": "prompt", "voicePrompt": "First question", "lang": "en", "last": True}),
            (
                turn1_started,
                {"type": "prompt", "voicePrompt": "Actually second question", "lang": "en", "last": True},
            ),
        ]
    )
    await _run_bounded(runner, ws)

    texts = [str(m["token"]) for m in ws.sent if m["type"] == "text"]
    assert turn1_cancelled.is_set()
    assert not any("STALE_TURN1_TOKEN" in t for t in texts)
    assert any("Turn two answer." in t for t in texts)
    records = metrics._records_only()
    assert len(records) == 1
    assert records[0].interrupt_flushes == 1
    await router.aclose()


async def test_empty_or_zero_width_prompt_mid_ttft_does_not_cancel_turn1(
    test_settings: AppSettings,
) -> None:
    call_sid = "CA103"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    turn1_started = asyncio.Event()
    turn1_cancelled = asyncio.Event()
    allow_turn1_finish = asyncio.Event()
    turn1_sent = asyncio.Event()
    empty_prompts_seen = 0

    async def handler(idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        assert idx == 0
        turn1_started.set()
        try:
            await allow_turn1_finish.wait()
        except asyncio.CancelledError:
            turn1_cancelled.set()
            raise
        yield LLMStreamChunk(
            delta="Turn one completes.",
            is_final=True,
            usage=LLMUsage(prompt_tokens=15, completion_tokens=3),
            provider=ProviderKind.OPENAI,
            model="gpt-4.1-mini",
        )

    def _on_receive(payload: dict[str, object]) -> None:
        nonlocal empty_prompts_seen
        if payload.get("type") == "prompt" and payload.get("voicePrompt") != "Valid question":
            empty_prompts_seen += 1
            # Once the second empty prompt is pulled, the first empty prompt has been processed
            # by sanitize_inbound() and ignored without cancelling Turn 1.
            if empty_prompts_seen >= 2:
                allow_turn1_finish.set()

    def _on_send(msg: dict[str, object]) -> None:
        if msg.get("type") == "text" and "Turn one completes." in str(msg.get("token", "")):
            turn1_sent.set()

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    runner, _, metrics, _ = _make_runner(test_settings, router)

    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (None, {"type": "prompt", "voicePrompt": "Valid question", "lang": "en", "last": True}),
            (
                turn1_started,
                {"type": "prompt", "voicePrompt": " \u200b\u200c\n\t ", "lang": "en", "last": True},
            ),
            (
                turn1_started,
                {"type": "prompt", "voicePrompt": "\u200b", "lang": "en", "last": True},
            ),
        ],
        on_receive=_on_receive,
        on_send=_on_send,
        disconnect_gate=turn1_sent,
    )
    await _run_bounded(runner, ws)

    texts = [str(m["token"]) for m in ws.sent if m["type"] == "text"]
    assert not turn1_cancelled.is_set()
    assert any("Turn one completes." in t for t in texts)
    records = metrics._records_only()
    assert len(records) == 1
    assert records[0].interrupt_flushes == 0
    assert records[0].turns == 1
    await router.aclose()


async def test_star_zero_dtmf_mid_ttft_cancels_turn1_and_erases_caller(
    test_settings: AppSettings,
) -> None:
    call_sid = "CA104"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    caller_hash = hash_caller(TEST_PEPPER, "+14155550199")
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    turn1_started = asyncio.Event()
    turn1_cancelled = asyncio.Event()
    never_set = asyncio.Event()

    async def handler(_idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        turn1_started.set()
        try:
            await never_set.wait()
            yield LLMStreamChunk(
                delta="MUST_NOT_LEAK",
                is_final=True,
                provider=ProviderKind.OPENAI,
                model="gpt-4.1-mini",
            )
        except asyncio.CancelledError:
            turn1_cancelled.set()
            raise

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    runner, callers, metrics, _ = _make_runner(test_settings, router)

    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (None, {"type": "prompt", "voicePrompt": "Tell me everything", "lang": "en", "last": True}),
            (turn1_started, {"type": "dtmf", "digit": "*"}),
            (None, {"type": "dtmf", "digit": "0"}),
        ]
    )
    await _run_bounded(runner, ws)

    texts = [str(m["token"]) for m in ws.sent if m["type"] == "text"]
    assert turn1_cancelled.is_set()
    assert not any("MUST_NOT_LEAK" in t for t in texts)
    assert any("File erased" in t for t in texts)
    assert ws.sent[-1]["type"] == "end"
    assert await callers.get(caller_hash) is None
    records = metrics._records_only()
    assert len(records) == 1
    assert records[0].ended_reason == EndedReason.RESET
    await router.aclose()


async def test_max_call_duration_expiry_mid_ttft_cancels_hung_stream(
    test_settings: AppSettings,
) -> None:
    call_sid = "CA105"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)
    short_settings = test_settings.model_copy(update={"max_call_duration_sec": 2})

    turn1_started = asyncio.Event()
    turn1_cancelled = asyncio.Event()
    never_set = asyncio.Event()

    async def handler(_idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        turn1_started.set()
        try:
            await never_set.wait()
            yield LLMStreamChunk(
                delta="EXPIRED_TOKEN",
                is_final=True,
                provider=ProviderKind.OPENAI,
                model="gpt-4.1-mini",
            )
        except asyncio.CancelledError:
            turn1_cancelled.set()
            raise

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    runner, _, metrics, _ = _make_runner(short_settings, router)

    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (None, {"type": "prompt", "voicePrompt": "Hold on", "lang": "en", "last": True}),
        ],
        disconnect_gate=never_set,
        step_timeout=2.5,
    )
    await _run_bounded(runner, ws, timeout=2.5)

    texts = [str(m["token"]) for m in ws.sent if m["type"] == "text"]
    assert turn1_cancelled.is_set()
    assert not any("EXPIRED_TOKEN" in t for t in texts)
    assert any(
        m.get("type") == "play" and "battery_warning.mp3" in str(m.get("source", ""))
        for m in ws.sent
    )
    assert ws.sent[-1]["type"] == "end"
    records = metrics._records_only()
    assert len(records) == 1
    assert records[0].ended_reason == EndedReason.CAP_240S
    await router.aclose()


async def test_final_choice_ending_turn_speaks_complete_reply_before_end(
    test_settings: AppSettings,
) -> None:
    call_sid = "CA106"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    caller_hash = hash_caller(TEST_PEPPER, "+14155550199")
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    callers = InMemoryCallerStore()
    await callers.upsert(
        CallerState(
            caller_hash=str(caller_hash),
            call_count=3,
            current_node=NodeId.C3_FINAL_CHOICE,
        )
    )

    never_set = asyncio.Event()

    async def handler(_idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        yield LLMStreamChunk(
            delta="The presses ",
            provider=ProviderKind.OPENAI,
            model="gpt-4.1-mini",
        )
        yield LLMStreamChunk(
            delta="are rolling tonight.",
            is_final=True,
            usage=LLMUsage(prompt_tokens=25, completion_tokens=6),
            provider=ProviderKind.OPENAI,
            model="gpt-4.1-mini",
        )

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    runner, callers, metrics, _ = _make_runner(test_settings, router, callers=callers)

    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (
                None,
                {
                    "type": "prompt",
                    "voicePrompt": "Publish the truth in the newspaper.",
                    "lang": "en",
                    "last": True,
                },
            ),
        ],
        disconnect_gate=never_set,
        step_timeout=2.0,
    )
    await _run_bounded(runner, ws)

    reply_idx = next(
        i
        for i, m in enumerate(ws.sent)
        if m.get("type") == "text" and "The presses are rolling tonight." in str(m.get("token", ""))
    )
    end_idx = next(i for i, m in enumerate(ws.sent) if m.get("type") == "end")
    assert reply_idx < end_idx
    handoff = json.loads(str(ws.sent[end_idx]["handoffData"]))
    assert handoff["reason"] == EndedReason.NORMAL.value
    records = metrics._records_only()
    assert len(records) == 1
    assert records[0].ended_reason == EndedReason.NORMAL
    updated = await callers.get(caller_hash)
    assert updated is not None
    assert updated.ending_reached == EndingId.TRUTH
    await router.aclose()


async def test_ending_turn_completing_during_spend_check_still_emits_end(
    test_settings: AppSettings,
) -> None:
    """Regression test for b1: do not drop pending_end_reason across is_spend_capped()."""
    call_sid = "CA107"
    call_hash = hash_call_sid(TEST_PEPPER, call_sid)
    caller_hash = hash_caller(TEST_PEPPER, "+14155550199")
    jwt_tok, _, _ = mint_ws_jwt(TEST_JWT_SECRET, call_hash, ttl_sec=60)

    callers = InMemoryCallerStore()
    await callers.upsert(
        CallerState(
            caller_hash=str(caller_hash),
            call_count=3,
            current_node=NodeId.C3_FINAL_CHOICE,
        )
    )

    turn1_started = asyncio.Event()
    release_turn1 = asyncio.Event()
    turn1_finished = asyncio.Event()
    never_set = asyncio.Event()
    calls_seen = 0

    class _RaceAdmission(AdmissionController):
        def __init__(self) -> None:
            super().__init__()
            self._checks = 0

        async def is_spend_capped(self) -> bool:
            self._checks += 1
            if self._checks == 2:
                # Simulate the ending turn finishing while awaiting is_spend_capped().
                release_turn1.set()
                await asyncio.wait_for(turn1_finished.wait(), timeout=2.0)
                await asyncio.sleep(0)
            return await super().is_spend_capped()

    async def handler(_idx: int, _req: LLMRequest) -> AsyncIterator[LLMStreamChunk]:
        nonlocal calls_seen
        calls_seen += 1
        if calls_seen == 1:
            turn1_started.set()
            await asyncio.wait_for(release_turn1.wait(), timeout=2.0)
            yield LLMStreamChunk(
                delta="Truth published.",
                is_final=True,
                usage=LLMUsage(prompt_tokens=20, completion_tokens=4),
                provider=ProviderKind.OPENAI,
                model="gpt-4.1-mini",
            )
            turn1_finished.set()
            return
        yield LLMStreamChunk(
            delta="SHOULD_NOT_RUN",
            is_final=True,
            provider=ProviderKind.OPENAI,
            model="gpt-4.1-mini",
        )

    provider = _ScriptedLLMProvider(handler)
    router = LLMRouter([provider])
    admission = _RaceAdmission()
    runner = CallSessionRunner(
        settings=test_settings,
        caller_store=callers,
        metrics_store=InMemoryMetricsStore(),
        nonce_store=InMemoryNonceStore(),
        admission=admission,
        telemetry=TelemetryCollector(),
        fsm=MysteryStateMachine(),
        llm_router=router,
    )

    ws = _GatedWebSocket(
        [
            (None, _setup_frame(call_sid, jwt_tok)),
            (
                None,
                {
                    "type": "prompt",
                    "voicePrompt": "Publish the truth in the newspaper.",
                    "lang": "en",
                    "last": True,
                },
            ),
            (
                turn1_started,
                {"type": "prompt", "voicePrompt": "Wait another question", "lang": "en", "last": True},
            ),
        ],
        disconnect_gate=never_set,
        step_timeout=2.0,
    )
    await _run_bounded(runner, ws)

    texts = [str(m["token"]) for m in ws.sent if m["type"] == "text"]
    assert any("Truth published." in t for t in texts)
    assert not any("SHOULD_NOT_RUN" in t for t in texts)
    assert calls_seen == 1
    assert ws.sent[-1]["type"] == "end"
    handoff = json.loads(str(ws.sent[-1]["handoffData"]))
    assert handoff["reason"] == EndedReason.NORMAL.value
    await router.aclose()
