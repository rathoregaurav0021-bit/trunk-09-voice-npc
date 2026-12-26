"""Abstract VoiceTransportAdapter protocol decoupling FSM/LLM from telephony wire format."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Literal, Protocol, TypedDict

from trunk09.types import SfxCueId


class TurnEvent(TypedDict):
    type: Literal["prompt", "dtmf", "interrupt", "connected", "closed"]
    text: str | None
    detected_lang: str | None
    digits: str | None
    heard_prefix: str | None
    ts_ms: int


class VoiceTransportAdapter(Protocol):
    async def receive_events(self) -> AsyncIterator[TurnEvent]: ...
    async def send_tts_chunk(
        self,
        text: str,
        lang_hint: str | None = None,
        *,
        last: bool = False,
    ) -> None: ...
    async def clear_playback(self) -> None: ...
    async def play_sfx(self, cue_id: SfxCueId) -> None: ...
    async def set_ambience_duck(self, ducked: bool) -> None: ...
    async def update_hints(self, hints: list[str]) -> None: ...
    async def update_config(
        self,
        *,
        interrupt_sensitivity: Literal["high", "medium", "low"] | None = None,
    ) -> None: ...
    async def switch_language(
        self,
        *,
        tts_language: str | None = None,
        transcription_language: str | None = None,
        hints: list[str] | None = None,
    ) -> None: ...
    async def send_digits(self, digits: str) -> None: ...
    async def end_call(
        self,
        reason: str,
        handoff_data: dict[str, object] | None = None,
    ) -> None: ...

