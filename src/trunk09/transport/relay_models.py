"""Pydantic v2 discriminated wire schemas for Twilio ConversationRelay JSON WebSocket."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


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
    model_config = ConfigDict(extra="forbid")

    type: Literal["language"] = "language"
    ttsLanguage: str | None = None
    transcriptionLanguage: str | None = None
    hints: str | None = None
    ttsProvider: str | None = None
    voice: str | None = None
    transcriptionProvider: str | None = None
    speechModel: str | None = None

    @model_validator(mode="after")
    def validate_language_fields(self) -> RelayLanguageCmd:
        has_tts = bool(self.ttsLanguage and self.ttsLanguage.strip())
        has_stt = bool(self.transcriptionLanguage and self.transcriptionLanguage.strip())
        if self.ttsLanguage is not None and not has_tts:
            raise ValueError("ttsLanguage cannot be empty")
        if self.transcriptionLanguage is not None and not has_stt:
            raise ValueError("transcriptionLanguage cannot be empty")
        if not has_tts and not has_stt:
            raise ValueError("language command requires ttsLanguage or transcriptionLanguage")
        if not has_stt and any(
            v is not None for v in (self.hints, self.transcriptionProvider, self.speechModel)
        ):
            raise ValueError(
                "hints, transcriptionProvider, and speechModel require transcriptionLanguage"
            )
        if not has_tts and any(v is not None for v in (self.ttsProvider, self.voice)):
            raise ValueError("ttsProvider and voice require ttsLanguage")
        return self


class RelayHintsCmd(BaseModel):
    type: Literal["hints"] = "hints"
    hints: str


class RelayConfigLanguage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = "current"
    ttsProvider: str | None = None
    voice: str | None = None
    transcriptionProvider: str | None = None
    speechModel: str | None = None
    hints: str | None = None

    def has_setting(self) -> bool:
        return any(v is not None for k, v in self.model_dump().items() if k != "code")


class RelayConfigSession(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ttsLanguage: str | None = None
    transcriptionLanguage: str | None = None
    interruptSensitivity: Literal["high", "medium", "low"] | None = None
    interruptible: Literal["any", "none", "speech", "dtmf"] | bool | None = None
    echoPromptFiltering: bool | None = None
    ignoreBackchannel: bool | None = None
    turnDetection: bool | None = None
    turnMinSilence: int | None = Field(default=None, ge=100, le=2000)
    eotThreshold: float | None = Field(default=None, ge=0.5, le=0.9)
    speechTimeout: int | None = Field(default=None, ge=600, le=5000)
    dtmfDetection: bool | None = None


class RelayConfigCmd(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["config"] = "config"
    language: RelayConfigLanguage | list[RelayConfigLanguage] | None = None
    session: RelayConfigSession | None = None

    @model_validator(mode="after")
    def require_non_empty_update(self) -> RelayConfigCmd:
        lang_ok = False
        if isinstance(self.language, list):
            if not self.language:
                raise ValueError("config.language list cannot be empty")
            seen_codes: set[str] = set()
            for item in self.language:
                if not item.has_setting():
                    raise ValueError(
                        f"config.language entry '{item.code}' must include at least one setting besides code"
                    )
                if item.code in seen_codes:
                    raise ValueError(f"duplicate config.language code '{item.code}'")
                seen_codes.add(item.code)
            lang_ok = True
        elif self.language is not None:
            if not self.language.has_setting():
                raise ValueError(
                    f"config.language entry '{self.language.code}' must include at least one setting besides code"
                )
            lang_ok = True

        sess_ok = False
        if self.session is not None:
            if not any(v is not None for v in self.session.model_dump().values()):
                raise ValueError("config.session cannot be empty")
            sess_ok = True

        if not lang_ok and not sess_ok:
            raise ValueError("config command must include at least one language or session setting")
        return self


class RelayEndCmd(BaseModel):
    type: Literal["end"] = "end"
    handoffData: str | None = None

