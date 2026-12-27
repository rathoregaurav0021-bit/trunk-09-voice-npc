"""Shared branded IDs, enums, and Pydantic v2 boundary models."""

from decimal import Decimal
from enum import StrEnum
from typing import NewType

from pydantic import BaseModel, ConfigDict, Field

# Branded IDs prevent mixing raw PII with HMAC-SHA256 hashed identifiers.
CallerHash = NewType("CallerHash", str)  # 64 lowercase hex chars
CallSidHash = NewType("CallSidHash", str)  # 64 lowercase hex chars
SessionId = NewType("SessionId", str)
Jti = NewType("Jti", str)

HEX64_PATTERN = r"^[0-9a-f]{64}$"


class LanguageMode(StrEnum):
    EN_IN = "en-IN"
    HI_IN = "hi-IN"
    HINGLISH = "hinglish"


class DetectedLang(StrEnum):
    EN = "en"
    HI = "hi"
    MULTI = "multi"


class TransportMode(StrEnum):
    CONVERSATION_RELAY = "conversation_relay"
    MEDIA_STREAMS = "media_streams"


class EndedReason(StrEnum):
    NORMAL = "normal"
    CAP_240S = "cap_240s"
    RESET = "reset"
    ERROR = "error"
    CIRCUIT_BREAK = "circuit_break"
    MAINTENANCE = "maintenance"
    SILENCE_TIMEOUT = "silence_timeout"


class EndingId(StrEnum):
    TRUTH = "ENDING_TRUTH"
    COVERUP = "ENDING_COVERUP"
    BETRAYAL = "ENDING_BETRAYAL"


class NodeId(StrEnum):
    # Call 1 — The Wrong Trunk (5 nodes)
    C1_HOOK = "C1_HOOK"
    C1_MISTAKEN_ID = "C1_MISTAKEN_ID"
    C1_TIFFIN_CLUE = "C1_TIFFIN_CLUE"
    C1_TAPE_FRAGMENT = "C1_TAPE_FRAGMENT"
    C1_CLIFFHANGER = "C1_CLIFFHANGER"
    # Call 2 — The Ledger Crack (5 nodes)
    C2_RETURN_GREETING = "C2_RETURN_GREETING"
    C2_TRUST_CHECK = "C2_TRUST_CHECK"
    C2_TAPE_CLUE = "C2_TAPE_CLUE"
    C2_SUSPECT_CONFRONT = "C2_SUSPECT_CONFRONT"
    C2_LOCKER_HINT = "C2_LOCKER_HINT"
    # Call 3 — Vault 09 (5 nodes)
    C3_VAULT_ENTRY = "C3_VAULT_ENTRY"
    C3_FINAL_CHOICE = "C3_FINAL_CHOICE"
    C3_ENDING_TRUTH = "C3_ENDING_TRUTH"
    C3_ENDING_COVERUP = "C3_ENDING_COVERUP"
    C3_ENDING_BETRAYAL = "C3_ENDING_BETRAYAL"


class ClueId(StrEnum):
    CLUE_TIFFIN = "CLUE_TIFFIN"
    CLUE_TAPE_NUM = "CLUE_TAPE_NUM"
    CLUE_TIMETABLE = "CLUE_TIMETABLE"
    CLUE_CONDUCTOR = "CLUE_CONDUCTOR"


class SfxCueId(StrEnum):
    DISCLOSURE_EN_HI = "disclosure_en_hi"
    RAIN_INTRO = "rain_intro"
    RELAY_CLICK = "relay_click"
    PAPER_RUSTLE = "paper_rustle"
    LINE_STATIC = "line_static"
    VAULT_CHIME = "vault_chime"
    TAPE_STINGER = "tape_stinger"
    BATTERY_WARNING = "battery_warning"
    CORRIDOR_FOOTSTEPS = "corridor_footsteps"
    TRUNK_RING = "trunk_ring"


class ProviderKind(StrEnum):
    OPENAI = "openai"
    GOOGLE_GEMINI = "google_gemini"
    ANTHROPIC = "anthropic"
    OPENAI_COMPATIBLE = "openai_compatible"


class CallerState(BaseModel):
    model_config = ConfigDict(frozen=True)

    caller_hash: str = Field(pattern=HEX64_PATTERN)
    call_count: int = Field(default=0, ge=0)
    current_node: NodeId = NodeId.C1_HOOK
    trust_level: int = Field(default=20, ge=0, le=100)
    tension_level: int = Field(default=30, ge=0, le=100)
    unlocked_clues: tuple[ClueId, ...] = ()
    choices_flags: dict[str, bool | str | int] = Field(default_factory=dict)
    rolling_summary: str = Field(default="", max_length=400)
    ending_reached: EndingId | None = None
    preferred_lang: LanguageMode = LanguageMode.EN_IN


class CallMetricRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    call_sid_hash: str = Field(pattern=HEX64_PATTERN)
    caller_hash: str | None = Field(default=None, pattern=HEX64_PATTERN)
    transport_mode: TransportMode = TransportMode.CONVERSATION_RELAY
    duration_sec: int = Field(ge=0, le=600)
    turns: int = Field(ge=0)
    p50_e2e_ms: int | None = Field(default=None, ge=0)
    p95_e2e_ms: int | None = Field(default=None, ge=0)
    interrupt_flushes: int = Field(default=0, ge=0)
    guardrail_blocks: int = Field(default=0, ge=0)
    canary_tripwire: int = Field(default=0, ge=0)
    est_cost_usd: Decimal = Field(ge=Decimal("0"))
    ended_reason: EndedReason


class APIErrorBody(BaseModel):
    code: str
    message: str
    details: dict[str, object] | None = None


class APIErrorResponse(BaseModel):
    error: APIErrorBody

