"""Twilio ConversationRelay WebSocket adapter and real-time call session runner."""

from __future__ import annotations

import asyncio
import contextlib
import json
import time
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Literal

from fastapi import WebSocket, WebSocketDisconnect
from pydantic import TypeAdapter, ValidationError

from trunk09.admission import AdmissionController
from trunk09.config import AppSettings
from trunk09.db.protocol import CallerStore, MetricsStore, NonceStore
from trunk09.errors import ErrorCode, Trunk09Error
from trunk09.fsm.engine import FSMTransition, MysteryStateMachine
from trunk09.fsm.prompts import PromptPayload
from trunk09.guardrails.inbound import sanitize_inbound
from trunk09.guardrails.outbound import (
    UNIFORM_BUG_FALLBACK,
    StreamingOutboundSanitizer,
    sanitize_outbound,
)
from trunk09.llm.protocol import (
    LLMMessage,
    LLMRequest,
    LLMUsage,
    approx_token_count,
    estimate_cost_for_model,
)
from trunk09.llm.router import LLMRouter
from trunk09.security import hash_call_sid, hash_caller, verify_ws_jwt
from trunk09.sfx.cues import SILENCE_CUE_THRESHOLD_MS, get_cue_url
from trunk09.telemetry import TelemetryCollector, log_event
from trunk09.transport.protocol import TurnEvent
from trunk09.transport.relay_models import (
    RelayConfigCmd,
    RelayConfigSession,
    RelayEndCmd,
    RelayHintsCmd,
    RelayInboundMessage,
    RelayLanguageCmd,
    RelayPlayCmd,
    RelaySendDigitsCmd,
    RelaySetupEvent,
    RelayTextCmd,
)
from trunk09.types import (
    CallerHash,
    CallerState,
    CallMetricRecord,
    CallSidHash,
    EndedReason,
    Jti,
    LanguageMode,
    SessionId,
    SfxCueId,
    TransportMode,
)

_INBOUND_ADAPTER: TypeAdapter[RelayInboundMessage] = TypeAdapter(RelayInboundMessage)
_DISCLOSURE_LINE = (
    "Interactive AI mystery — no raw audio recorded. Press star zero anytime to erase."
)
_LLM_FALLBACK_LINE = (
    "[clears throat] Static on the line... say that again for me?"
)
_MAX_CALL_HISTORY_MESSAGES = 12
# Hinglish has no Twilio language code; None omits `lang` so the call default voice applies.
_UTTERANCE_LANG: dict[LanguageMode, str | None] = {
    LanguageMode.EN_IN: "en-IN",
    LanguageMode.HINGLISH: None,
    LanguageMode.HI_IN: "hi-IN",
}


class ConversationRelayAdapter:
    """Thin JSON WebSocket adapter implementing VoiceTransportAdapter for Twilio ConversationRelay."""

    def __init__(self, websocket: WebSocket, public_base_url: str) -> None:
        self._ws = websocket
        self._public_base_url = public_base_url
        self._active_task: asyncio.Task[None] | None = None
        self._send_lock = asyncio.Lock()

    async def _send_json(self, payload: dict[str, object]) -> None:
        async with self._send_lock:
            await self._ws.send_text(json.dumps(payload, separators=(",", ":")))

    async def receive_events(self) -> AsyncIterator[TurnEvent]:
        while True:
            raw = await self._ws.receive_text()
            ts_ms = int(time.time() * 1000)
            try:
                data = json.loads(raw)
                msg = _INBOUND_ADAPTER.validate_python(data)
            except (json.JSONDecodeError, ValidationError) as exc:
                raise Trunk09Error(
                    ErrorCode.INVALID_WIRE_MESSAGE,
                    "Invalid ConversationRelay message",
                    ws_close_code=1007,
                ) from exc
            if msg.type == "prompt" and msg.last:
                yield TurnEvent(
                    type="prompt",
                    text=msg.voicePrompt,
                    detected_lang=msg.lang,
                    digits=None,
                    heard_prefix=None,
                    ts_ms=ts_ms,
                )
            elif msg.type == "dtmf":
                yield TurnEvent(
                    type="dtmf",
                    text=None,
                    detected_lang=None,
                    digits=msg.digit,
                    heard_prefix=None,
                    ts_ms=ts_ms,
                )
            elif msg.type == "interrupt":
                yield TurnEvent(
                    type="interrupt",
                    text=None,
                    detected_lang=None,
                    digits=None,
                    heard_prefix=msg.utteranceUntilInterrupt,
                    ts_ms=ts_ms,
                )
            elif msg.type == "error":
                log_event("relay_twilio_error", level="WARNING", error_code=str(msg.code))

    def set_active_stream_task(self, task: asyncio.Task[None] | None) -> None:
        self._active_task = task

    async def send_tts_chunk(
        self,
        text: str,
        lang_hint: str | None = None,
        *,
        last: bool = False,
    ) -> None:
        cmd = RelayTextCmd(token=text, last=last, lang=lang_hint)
        await self._send_json(cmd.model_dump(exclude_none=True))

    async def clear_playback(self) -> None:
        task = self._active_task
        self._active_task = None
        if task is not None and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task

    async def play_sfx(self, cue_id: SfxCueId) -> None:
        url = get_cue_url(cue_id, self._public_base_url)
        cmd = RelayPlayCmd(source=url, loop=1, preemptible=True, interruptible=True)
        await self._send_json(cmd.model_dump())

    async def set_ambience_duck(self, ducked: bool) -> None:
        # ConversationRelay plays sequential stingers only; ambience ducking is a no-op.
        _ = ducked

    async def update_hints(self, hints: list[str]) -> None:
        if not hints:
            return
        cmd = RelayHintsCmd(hints=",".join(hints))
        await self._send_json(cmd.model_dump())

    async def update_config(
        self,
        *,
        interrupt_sensitivity: Literal["high", "medium", "low"] | None = None,
    ) -> None:
        if interrupt_sensitivity is None:
            return
        cmd = RelayConfigCmd(
            session=RelayConfigSession(interruptSensitivity=interrupt_sensitivity)
        )
        await self._send_json(cmd.model_dump(exclude_none=True))

    async def switch_language(
        self,
        *,
        tts_language: str | None = None,
        transcription_language: str | None = None,
        hints: list[str] | None = None,
    ) -> None:
        cmd = RelayLanguageCmd(
            ttsLanguage=tts_language,
            transcriptionLanguage=transcription_language,
            hints=",".join(hints) if hints else None,
        )
        await self._send_json(cmd.model_dump(exclude_none=True))

    async def send_digits(self, digits: str) -> None:
        cmd = RelaySendDigitsCmd(digits=digits)
        await self._send_json(cmd.model_dump())

    async def end_call(
        self,
        reason: str,
        handoff_data: dict[str, object] | None = None,
    ) -> None:
        payload = {"reason": reason, **(handoff_data or {})}
        cmd = RelayEndCmd(handoffData=json.dumps(payload, separators=(",", ":")))
        await self._send_json(cmd.model_dump())


class CallSessionRunner:
    """Orchestrates one live ConversationRelay call end-to-end with strict security & caps."""

    def __init__(
        self,
        *,
        settings: AppSettings,
        caller_store: CallerStore,
        metrics_store: MetricsStore,
        nonce_store: NonceStore,
        admission: AdmissionController,
        telemetry: TelemetryCollector,
        fsm: MysteryStateMachine,
        llm_router: LLMRouter | None,
    ) -> None:
        self._settings = settings
        self._caller_store = caller_store
        self._metrics_store = metrics_store
        self._nonce_store = nonce_store
        self._admission = admission
        self._telemetry = telemetry
        self._fsm = fsm
        self._llm_router = llm_router

    async def _authenticate_setup(
        self,
        websocket: WebSocket,
    ) -> tuple[RelaySetupEvent, CallerHash, CallSidHash]:
        raw = await asyncio.wait_for(websocket.receive_text(), timeout=10.0)
        try:
            msg = _INBOUND_ADAPTER.validate_python(json.loads(raw))
        except (json.JSONDecodeError, ValidationError) as exc:
            raise Trunk09Error(
                ErrorCode.INVALID_WIRE_MESSAGE, "Invalid setup message", ws_close_code=1007
            ) from exc
        if msg.type != "setup":
            raise Trunk09Error(
                ErrorCode.INVALID_WIRE_MESSAGE, "First frame must be setup", ws_close_code=1007
            )

        token = msg.customParameters.get("auth_jwt", "")
        if not token:
            raise Trunk09Error(
                ErrorCode.INVALID_JWT, "Missing auth_jwt parameter", ws_close_code=4401
            )

        pepper = self._settings.caller_hmac_pepper.get_secret_value()
        call_sid_hash = hash_call_sid(pepper, msg.callSid)
        caller_hash = hash_caller(pepper, msg.from_)

        is_reconnect = msg.connectionType == "reconnect"
        claims = verify_ws_jwt(
            self._settings.jwt_secret.get_secret_value(),
            token,
            call_sid_hash,
            allow_expired=is_reconnect,
        )
        session_id = SessionId(msg.sessionId)
        jti = Jti(claims.jti)

        if is_reconnect:
            attempt = msg.reconnectAttempt or 1
            ok = await self._nonce_store.verify_reconnect(jti, call_sid_hash, session_id, attempt)
            if not ok:
                raise Trunk09Error(
                    ErrorCode.JWT_REPLAY, "Reconnect rejected", ws_close_code=4401
                )
        else:
            exp_dt = datetime.now(UTC) + timedelta(seconds=self._settings.max_call_duration_sec + 60)
            claimed = await self._nonce_store.claim_initial(jti, call_sid_hash, session_id, exp_dt)
            if not claimed:
                raise Trunk09Error(
                    ErrorCode.JWT_REPLAY, "JWT jti already consumed", ws_close_code=4401
                )
        return msg, caller_hash, call_sid_hash

    def _build_llm_request(
        self,
        prompt_payload: PromptPayload,
        user_text: str,
        *,
        history: tuple[LLMMessage, ...] = (),
    ) -> LLMRequest:
        return LLMRequest(
            messages=(
                LLMMessage(role="system", content=prompt_payload.system),
                LLMMessage(role="system", content=prompt_payload.model_dump_json(include={"scene", "memory"})),
                *history,
                LLMMessage(role="user", content=user_text),
            ),
            max_tokens=self._settings.llm_max_output_tokens,
            temperature=self._settings.llm_temperature,
            ttft_timeout_ms=self._settings.llm_ttft_timeout_ms,
        )

    async def run(self, websocket: WebSocket) -> None:
        started_at = time.monotonic()
        call_sid_hash: CallSidHash | None = None
        caller_hash: CallerHash | None = None
        ended_reason = EndedReason.NORMAL
        turns = 0
        interrupt_flushes = 0
        guardrail_blocks = 0
        canary_tripwires = 0
        total_cost = Decimal("0")
        e2e_samples: list[int] = []
        last_heard_prefix: str | None = None
        dtmf_buffer = ""
        call_history: list[LLMMessage] = []
        adapter = ConversationRelayAdapter(websocket, self._settings.public_base_url)
        next_event_task: asyncio.Task[TurnEvent] | None = None
        active_turn_task: asyncio.Task[None] | None = None
        pending_end_reason: EndedReason | None = None
        active_node: str | None = None
        last_hints: tuple[str, ...] = ()
        last_interrupt_sensitivity: Literal["high", "medium", "low"] = "medium"

        async def _apply_relay_controls(tx: FSMTransition) -> None:
            nonlocal last_hints, last_interrupt_sensitivity
            if tx.stt_hints and tx.stt_hints != last_hints:
                await adapter.update_hints(list(tx.stt_hints))
                last_hints = tx.stt_hints
            if (
                tx.interrupt_sensitivity is not None
                and tx.interrupt_sensitivity != last_interrupt_sensitivity
            ):
                await adapter.update_config(interrupt_sensitivity=tx.interrupt_sensitivity)
                last_interrupt_sensitivity = tx.interrupt_sensitivity
            if tx.dtmf_cue:
                await adapter.send_digits(tx.dtmf_cue)

        async def _move_active_node(new_node: str | None) -> None:
            nonlocal active_node
            if new_node == active_node:
                return
            await self._telemetry.set_active_node(active_node, new_node)
            active_node = new_node

        try:
            _, caller_hash, call_sid_hash = await self._authenticate_setup(websocket)
            # Fire async DB warm-up concurrently with initial disclosure playback.
            warmup_task = asyncio.create_task(self._caller_store.warm_up())
            await adapter.send_tts_chunk(_DISCLOSURE_LINE, last=True)
            await warmup_task

            existing = await self._caller_store.get(caller_hash)
            state = existing or CallerState(caller_hash=str(caller_hash))
            start_tx = self._fsm.on_call_start(state, self._settings.max_call_duration_sec)
            state = start_tx.next_state
            await _move_active_node(state.current_node.value)
            if start_tx.sfx_cue:
                await adapter.play_sfx(start_tx.sfx_cue)
            await _apply_relay_controls(start_tx)
            if start_tx.should_persist:
                await self._caller_store.upsert(state)

            if start_tx.direct_utterance:
                await adapter.send_tts_chunk(start_tx.direct_utterance, last=True)

            async def _stream_turn(
                prompt_payload: PromptPayload,
                user_text: str,
                node_value: str,
                lang_value: str,
                turn_idx: int,
                *,
                history: tuple[LLMMessage, ...] = (),
                is_injection_flagged: bool = False,
                ending_reached: str | None = None,
            ) -> None:
                nonlocal canary_tripwires, guardrail_blocks, total_cost
                if self._llm_router is None:
                    await adapter.send_tts_chunk(_LLM_FALLBACK_LINE, last=True)
                    return

                turn_lang = _UTTERANCE_LANG.get(LanguageMode(lang_value))
                turn_t0 = time.perf_counter()
                ttft_ms: int | None = None
                first_phrase_ms: int | None = None
                click_sent = False
                collected: list[str] = []
                emitted_parts: list[str] = []
                req = self._build_llm_request(prompt_payload, user_text, history=history)
                canary_tokens = self._settings.parsed_canary_tokens()
                sanitizer = StreamingOutboundSanitizer(canary_tokens)
                sent_any_token = False
                sent_last = False
                aborted_on_canary = False
                fallback_stripped = False

                async def _emit_canary_abort() -> None:
                    nonlocal aborted_on_canary, sent_any_token, sent_last, canary_tripwires
                    aborted_on_canary = True
                    sent_any_token = True
                    sent_last = True
                    canary_tripwires += 1
                    log_event(
                        "canary_tripwire",
                        level="ERROR",
                        call_id_hash=str(call_sid_hash),
                        error_code=ErrorCode.CRITICAL_PROMPT_BUG.value,
                        fsm_node=node_value,
                    )
                    await adapter.send_tts_chunk(UNIFORM_BUG_FALLBACK, last=True)

                async def _silence_cue() -> None:
                    nonlocal click_sent
                    await asyncio.sleep(SILENCE_CUE_THRESHOLD_MS / 1000.0)
                    if not click_sent and ttft_ms is None:
                        click_sent = True
                        await adapter.play_sfx(SfxCueId.RELAY_CLICK)

                cue_task = asyncio.create_task(_silence_cue())
                used_provider = self._llm_router.primary.provider.value
                used_model = self._llm_router.primary.model
                usage_recorded = False
                cancelled = False
                try:
                    async for chunk in self._llm_router.stream_with_fallback(req):
                        used_provider = chunk.provider.value
                        used_model = chunk.model
                        if chunk.is_final and chunk.usage is not None and not usage_recorded:
                            usage_recorded = True
                            cost = estimate_cost_for_model(used_model, chunk.usage)
                            total_cost += cost
                            await self._admission.record_spend(cost)
                        if sent_last:
                            continue
                        pending = []
                        if chunk.delta:
                            if ttft_ms is None:
                                ttft_ms = int((time.perf_counter() - turn_t0) * 1000.0)
                                cue_task.cancel()
                            collected.append(chunk.delta)
                            pending.extend(sanitizer.feed(chunk.delta))
                        if chunk.is_final and not any(p.canary_tripwire for p in pending):
                            tail = sanitizer.finish()
                            if tail is not None:
                                pending.append(tail)
                        for idx, phrase in enumerate(pending):
                            if phrase.canary_tripwire:
                                await _emit_canary_abort()
                                break
                            if phrase.safe_text:
                                if first_phrase_ms is None:
                                    first_phrase_ms = int(
                                        (time.perf_counter() - turn_t0) * 1000.0
                                    )
                                is_final_token = chunk.is_final and idx == len(pending) - 1
                                await adapter.send_tts_chunk(
                                    phrase.safe_text,
                                    lang_hint=turn_lang,
                                    last=is_final_token,
                                )
                                emitted_parts.append(phrase.safe_text)
                                sent_any_token = True
                                if is_final_token:
                                    sent_last = True
                        if aborted_on_canary:
                            break

                    if not aborted_on_canary and not sent_last:
                        tail = sanitizer.finish()
                        if tail is not None and tail.canary_tripwire:
                            await _emit_canary_abort()
                        elif tail is not None and tail.safe_text:
                            if first_phrase_ms is None:
                                first_phrase_ms = int((time.perf_counter() - turn_t0) * 1000.0)
                            await adapter.send_tts_chunk(
                                tail.safe_text,
                                lang_hint=turn_lang,
                                last=True,
                            )
                            emitted_parts.append(tail.safe_text)
                            sent_any_token = True
                            sent_last = True
                        elif sent_any_token:
                            await adapter.send_tts_chunk("", last=True)
                            sent_last = True
                        else:
                            fallback_out = sanitize_outbound(_LLM_FALLBACK_LINE, canary_tokens)
                            fallback_stripped = fallback_out.stripped_markup
                            await adapter.send_tts_chunk(fallback_out.safe_text, last=True)
                            sent_last = True

                    assistant_text = "".join(emitted_parts).strip()
                    if (
                        assistant_text
                        and not aborted_on_canary
                        and not is_injection_flagged
                        and not cancelled
                    ):
                        call_history.append(LLMMessage(role="user", content=user_text))
                        call_history.append(LLMMessage(role="assistant", content=assistant_text))
                        if len(call_history) > _MAX_CALL_HISTORY_MESSAGES:
                            del call_history[:-_MAX_CALL_HISTORY_MESSAGES]

                    e2e_ms = int((time.perf_counter() - turn_t0) * 1000.0)
                    e2e_samples.append(e2e_ms)
                    await self._telemetry.record_turn(
                        e2e_ms=e2e_ms,
                        llm_ttft_ms=ttft_ms,
                        first_phrase_ms=first_phrase_ms,
                        fsm_node=node_value,
                        ending_reached=ending_reached,
                        canary_tripwire=aborted_on_canary,
                        guardrail_block=sanitizer.stripped_markup or fallback_stripped,
                        provider=used_provider,
                        model=used_model,
                    )
                    log_event(
                        "turn_completed",
                        call_id_hash=str(call_sid_hash),
                        turn_idx=turn_idx,
                        transport=TransportMode.CONVERSATION_RELAY.value,
                        provider=used_provider,
                        model=used_model,
                        llm_ttft_ms=ttft_ms,
                        first_phrase_ms=first_phrase_ms,
                        e2e_ms=e2e_ms,
                        fsm_node=node_value,
                        language_mode=lang_value,
                        canary_tripwire=aborted_on_canary,
                    )
                except asyncio.CancelledError:
                    cancelled = True
                    raise
                except Trunk09Error as exc:
                    await self._telemetry.record_turn(error=True)
                    log_event(
                        "llm_turn_failed",
                        level="WARNING",
                        call_id_hash=str(call_sid_hash),
                        error_code=exc.code.value,
                    )
                    if not sent_last:
                        await adapter.play_sfx(SfxCueId.LINE_STATIC)
                        fallback_text = (" " if sent_any_token else "") + _LLM_FALLBACK_LINE
                        await adapter.send_tts_chunk(fallback_text, last=True)
                        sent_last = True
                finally:
                    if sanitizer.stripped_markup or fallback_stripped:
                        guardrail_blocks += 1
                    cue_task.cancel()
                    with contextlib.suppress(asyncio.CancelledError, Exception):
                        await cue_task
                    # Record conservative partial-turn usage if cancelled on barge-in (L-1).
                    if not usage_recorded and (collected or cancelled):
                        est_usage = LLMUsage(
                            prompt_tokens=approx_token_count(
                                prompt_payload.model_dump_json()
                                + "".join(m.content for m in history)
                                + user_text
                            ),
                            completion_tokens=(
                                approx_token_count("".join(collected)) if collected else 0
                            ),
                        )
                        est_cost = estimate_cost_for_model(used_model, est_usage)
                        total_cost += est_cost
                        await self._admission.record_spend(est_cost)

            async def _cancel_active_turn() -> int:
                nonlocal active_turn_task, pending_end_reason
                flush_t0 = time.perf_counter()
                await adapter.clear_playback()
                active_turn_task = None
                pending_end_reason = None
                return int((time.perf_counter() - flush_t0) * 1000.0)

            async def _harvest_finished_turn() -> bool:
                """Collect completed active_turn_task; return True if call should end."""
                nonlocal active_turn_task, ended_reason, pending_end_reason
                assert active_turn_task is not None
                finished_turn = active_turn_task
                active_turn_task = None
                adapter.set_active_stream_task(None)
                turn_cancelled = finished_turn.cancelled()
                if not turn_cancelled:
                    turn_exc = finished_turn.exception()
                    if turn_exc is not None:
                        raise turn_exc
                if pending_end_reason is not None and not turn_cancelled:
                    ended_reason = pending_end_reason
                    pending_end_reason = None
                    await adapter.end_call(ended_reason.value)
                    return True
                pending_end_reason = None
                return False

            event_iter = adapter.receive_events()
            while True:
                elapsed = time.monotonic() - started_at
                remaining = max(0, int(self._settings.max_call_duration_sec - elapsed))
                if remaining <= 0:
                    if active_turn_task is not None:
                        await _cancel_active_turn()
                    ended_reason = EndedReason.CAP_240S
                    await adapter.play_sfx(SfxCueId.BATTERY_WARNING)
                    await adapter.end_call(ended_reason.value)
                    break

                wait_budget = (
                    min(remaining, self._settings.initial_silence_timeout_sec)
                    if turns == 0
                    else remaining
                )
                if next_event_task is None:
                    next_event_task = asyncio.create_task(event_iter.__anext__())

                wait_set: set[asyncio.Task[TurnEvent] | asyncio.Task[None]] = {next_event_task}
                if active_turn_task is not None:
                    wait_set.add(active_turn_task)
                done, _ = await asyncio.wait(
                    wait_set,
                    timeout=wait_budget,
                    return_when=asyncio.FIRST_COMPLETED,
                )
                if not done:
                    if active_turn_task is not None:
                        await _cancel_active_turn()
                    ended_reason = (
                        EndedReason.SILENCE_TIMEOUT if turns == 0 else EndedReason.CAP_240S
                    )
                    if ended_reason == EndedReason.CAP_240S:
                        await adapter.play_sfx(SfxCueId.BATTERY_WARNING)
                    await adapter.end_call(ended_reason.value)
                    break

                if active_turn_task is not None and active_turn_task in done:
                    if await _harvest_finished_turn():
                        break
                    if next_event_task not in done:
                        continue

                ev_task = next_event_task
                next_event_task = None
                try:
                    event = ev_task.result()
                except StopAsyncIteration:
                    break

                if await self._admission.is_spend_capped():
                    if active_turn_task is not None:
                        await _cancel_active_turn()
                    ended_reason = EndedReason.CIRCUIT_BREAK
                    await adapter.end_call(ended_reason.value)
                    break

                # An ending turn may have completed normally while awaiting is_spend_capped().
                if (
                    active_turn_task is not None
                    and active_turn_task.done()
                    and await _harvest_finished_turn()
                ):
                    break

                ev_type = event["type"]
                if ev_type == "interrupt":
                    flush_ms = await _cancel_active_turn()
                    interrupt_flushes += 1
                    last_heard_prefix = event["heard_prefix"]
                    await self._telemetry.record_turn(interrupt_flush_ms=flush_ms)
                    continue

                if ev_type == "dtmf" and event["digits"]:
                    dtmf_buffer = (dtmf_buffer + event["digits"])[-8:]
                    if dtmf_buffer.endswith("*0") or dtmf_buffer.endswith("#"):
                        if active_turn_task is not None:
                            await _cancel_active_turn()
                        tx = self._fsm.on_dtmf(state, dtmf_buffer, remaining)
                        dtmf_buffer = ""
                        state = tx.next_state
                        if tx.sfx_cue:
                            await adapter.play_sfx(tx.sfx_cue)
                        if tx.erase_caller:
                            call_history.clear()
                            await self._caller_store.delete(caller_hash)
                        else:
                            await _move_active_node(state.current_node.value)
                            if not tx.should_end:
                                await _apply_relay_controls(tx)
                            if tx.should_persist:
                                await self._caller_store.upsert(state)
                        if tx.direct_utterance:
                            await adapter.send_tts_chunk(tx.direct_utterance, last=True)
                        if tx.should_end:
                            ended_reason = tx.ended_reason or EndedReason.NORMAL
                            await adapter.end_call(ended_reason.value)
                            break
                    continue

                if ev_type == "prompt" and event["text"] is not None:
                    inbound = sanitize_inbound(event["text"])
                    if not inbound.cleaned_text:
                        continue
                    if active_turn_task is not None and not active_turn_task.done():
                        flush_ms = await _cancel_active_turn()
                        interrupt_flushes += 1
                        await self._telemetry.record_turn(interrupt_flush_ms=flush_ms)
                    elif active_turn_task is not None and await _harvest_finished_turn():
                        break

                    turns += 1
                    if inbound.is_injection_flagged:
                        guardrail_blocks += 1
                    prev_ending = state.ending_reached
                    tx = self._fsm.on_utterance(
                        state,
                        inbound,
                        detected_lang=event["detected_lang"],
                        last_heard_prefix=last_heard_prefix,
                        time_remaining_sec=remaining,
                    )
                    last_heard_prefix = None
                    state = tx.next_state
                    if tx.erase_caller:
                        call_history.clear()
                        await self._caller_store.delete(caller_hash)
                        if tx.direct_utterance:
                            await adapter.send_tts_chunk(tx.direct_utterance, last=True)
                        ended_reason = EndedReason.RESET
                        await adapter.end_call(ended_reason.value)
                        break
                    await _move_active_node(state.current_node.value)
                    newly_reached_ending = (
                        state.ending_reached.value
                        if prev_ending is None and state.ending_reached is not None
                        else None
                    )
                    if tx.sfx_cue:
                        await adapter.play_sfx(tx.sfx_cue)
                    if not tx.should_end:
                        await _apply_relay_controls(tx)
                    if tx.should_persist:
                        await self._caller_store.upsert(state)

                    pending_end_reason = (
                        (tx.ended_reason or EndedReason.NORMAL) if tx.should_end else None
                    )
                    history_snapshot = tuple(call_history[-_MAX_CALL_HISTORY_MESSAGES:])
                    active_turn_task = asyncio.create_task(
                        _stream_turn(
                            tx.prompt_payload,
                            inbound.cleaned_text,
                            state.current_node.value,
                            state.preferred_lang.value,
                            turns,
                            history=history_snapshot,
                            is_injection_flagged=inbound.is_injection_flagged,
                            ending_reached=newly_reached_ending,
                        )
                    )
                    adapter.set_active_stream_task(active_turn_task)

        except WebSocketDisconnect:
            pass
        except Trunk09Error as exc:
            ended_reason = EndedReason.ERROR
            log_event(
                "ws_session_rejected",
                level="WARNING",
                call_id_hash=str(call_sid_hash) if call_sid_hash else None,
                error_code=exc.code.value,
            )
            with contextlib.suppress(Exception):
                await websocket.close(code=exc.ws_close_code or 1008)
        finally:
            if next_event_task is not None:
                if not next_event_task.done():
                    next_event_task.cancel()
                with contextlib.suppress(
                    asyncio.CancelledError,
                    StopAsyncIteration,
                    WebSocketDisconnect,
                    Trunk09Error,
                    Exception,
                ):
                    await next_event_task
            await _move_active_node(None)
            await adapter.clear_playback()
            if call_sid_hash is not None:
                duration_sec = min(600, max(0, int(time.monotonic() - started_at)))
                ordered = sorted(e2e_samples)
                p50 = ordered[len(ordered) // 2] if ordered else None
                p95 = ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))] if ordered else None
                await self._metrics_store.record(
                    CallMetricRecord(
                        call_sid_hash=str(call_sid_hash),
                        caller_hash=str(caller_hash) if caller_hash else None,
                        transport_mode=TransportMode.CONVERSATION_RELAY,
                        duration_sec=duration_sec,
                        turns=turns,
                        p50_e2e_ms=p50,
                        p95_e2e_ms=p95,
                        interrupt_flushes=interrupt_flushes,
                        guardrail_blocks=guardrail_blocks,
                        canary_tripwire=canary_tripwires,
                        est_cost_usd=total_cost,
                        ended_reason=ended_reason,
                    )
                )
                await self._admission.release(call_sid_hash)
