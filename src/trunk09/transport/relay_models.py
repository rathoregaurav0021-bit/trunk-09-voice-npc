"""Pydantic v2 discriminated wire schemas for Twilio ConversationRelay JSON WebSocket."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class RelayBaseIn(BaseModel):
    model_config = ConfigDict(extra="ignore")


class RelaySetupEvent(RelayBaseIn):
    type: Literal["setup"]
    sessionId: str
    callSid: str
    from_: str = Field(alias="from")  # Immediately HMAC-hashed and discarded!
    to: str
    callType: str | None = None
    direction: str | None = None
    customParameters: dict[str, str] = Field(default_factory=dict)
    connectionType: Literal["initial", "reconnect"] | None = None
    reconnectAttempt: int | None = Field(default=None, ge=0, le=5)


class RelayPromptEvent(RelayBaseIn):
    type: Literal["prompt"]
    voicePrompt: str
    lang: str | None = None
    last: bool = True
    turnState: Literal["start", "interim", "end"] | None = None


class RelayDtmfEvent(RelayBaseIn):
    type: Literal["dtmf"]
    digit: str = Field(pattern=r"^[0-9*#]$")


class RelayInterruptEvent(RelayBaseIn):
    type: Literal["interrupt"]
    utteranceUntilInterrupt: str = ""
    durationUntilInterruptMs: int = Field(default=0, ge=0)


class RelayInfoEvent(RelayBaseIn):
    type: Literal["info"]
    name: str
    value: dict[str, object] | str | None = None


class RelayErrorEvent(RelayBaseIn):
    type: Literal["error"]
    description: str
    code: str | int | None = None


RelayInboundMessage = Annotated[
    RelaySetupEvent
    | RelayPromptEvent
    | RelayDtmfEvent
    | RelayInterruptEvent
    | RelayInfoEvent
    | RelayErrorEvent,
    Field(discriminator="type"),
]


class RelayTextCmd(BaseModel):
    type: Literal["text"] = "text"
    token: str
    last: bool
    lang: str | None = None
    interruptible: bool = True
    preemptible: bool = False


class RelayPlayCmd(BaseModel):
    type: Literal["play"] = "play"
    source: str
    loop: int = Field(default=1, ge=1)  # loop=0 repeats 1,000x in Twilio — strictly forbidden!
    preemptible: bool = False
    interruptible: bool = True


class RelaySendDigitsCmd(BaseModel):
    type: Literal["sendDigits"] = "sendDigits"
    digits: str = Field(pattern=r"^[0-9w*#]+$")


class RelayLanguageCmd(BaseModel):
    type: Literal["language"] = "language"
    ttsLanguage: str | None = None
    transcriptionLanguage: str | None = None


class RelayHintsCmd(BaseModel):
    type: Literal["hints"] = "hints"
    hints: str


class RelayConfigCmd(BaseModel):
    type: Literal["config"] = "config"
    ttsLanguage: str | None = None
    transcriptionLanguage: str | None = None
    hints: str | None = None
    voice: str | None = None
    speechModel: str | None = None
    turnDetection: bool | None = None
    interruptSensitivity: Literal["high", "medium", "low"] | None = None


class RelayEndCmd(BaseModel):
    type: Literal["end"] = "end"
    handoffData: str | None = None

