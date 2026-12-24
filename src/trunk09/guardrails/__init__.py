"""Inbound/outbound guardrails, Unicode canonicalization, fuzzy clue matching, and bug tripwire."""

from trunk09.guardrails.inbound import (
    DEFAULT_CLUE_LEXICON,
    InboundResult,
    canonicalize_text,
    detect_erasure_intent,
    detect_injection_attempt,
    match_clue_entities,
    sanitize_inbound,
)
from trunk09.guardrails.outbound import (
    EL_V4_TAG_ALLOWLIST,
    UNIFORM_BUG_FALLBACK,
    OutboundResult,
    StreamingOutboundSanitizer,
    sanitize_outbound,
)

__all__ = [
    "DEFAULT_CLUE_LEXICON",
    "EL_V4_TAG_ALLOWLIST",
    "UNIFORM_BUG_FALLBACK",
    "InboundResult",
    "OutboundResult",
    "StreamingOutboundSanitizer",
    "canonicalize_text",
    "detect_erasure_intent",
    "detect_injection_attempt",
    "match_clue_entities",
    "sanitize_inbound",
    "sanitize_outbound",
]

