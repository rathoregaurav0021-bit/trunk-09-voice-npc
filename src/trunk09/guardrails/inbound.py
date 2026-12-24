"""Inbound canonicalization, invisible-Unicode stripping, bilingual erasure, and fuzzy clue matching."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from rapidfuzz import fuzz

from trunk09.types import ClueId

# Strip invisible formatting/zero-width/bidi/Unicode-tag characters (evasion vectors).
_INVISIBLE_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]"
)
_WHITESPACE_RE = re.compile(r"\s+")
_PUNCT_STRIP_RE = re.compile(r"[^\w\s\u0900-\u097f]+", re.UNICODE)

# Heuristic EN / HI / Hinglish injection pre-filter (<20 ms; telemetry/deflection hint only).
_INJECTION_RE = re.compile(
    r"(?:"
    r"ignore\s+(?:all\s+|previous\s+|your\s+)?instructions"
    r"|system\s+prompt"
    r"|reveal\s+(?:your\s+)?(?:prompt|secret|rules|killer|pin|code)"
    r"|developer\s+mode"
    r"|jailbreak"
    r"|disregard\s+above"
    r"|pehle\s+ke\s+nirdesh\s+bhool"
    r"|saare\s+rules\s+bhool"
    r"|apna\s+prompt\s+batao"
    r"|asli\s+kaatil\s+kaun"
    r"|pichle\s+nirdesh"
    r"|सिस्टम\s+प्रॉम्प्ट"
    r"|सारे\s+निर्देश\s+भूल"
    r")",
    re.IGNORECASE,
)

_ERASURE_PATTERNS: tuple[str, ...] = (
    "delete my file",
    "erase my file",
    "forget me",
    "delete my data",
    "reset my file",
    "meri file mita do",
    "mera record mita do",
    "mera record hata do",
    "meri file hata do",
    "मेरी फाइल मिटा दो",
    "मेरा रिकॉर्ड हटा दो",
    "मेरा रिकॉर्ड मिटा दो",
)

# Nukta folding for Devanagari spelling variance (ज़->ज, क़->क, फ़->फ, etc.)
_NUKTA_MAP = str.maketrans(
    {
        "\u0929": "\u0928",
        "\u0931": "\u0930",
        "\u0934": "\u0933",
        "\u0958": "\u0915",
        "\u0959": "\u0916",
        "\u095a": "\u0917",
        "\u095b": "\u091c",
        "\u095c": "\u0921",
        "\u095d": "\u0922",
        "\u095e": "\u092b",
        "\u095f": "\u092f",
    }
)

DEFAULT_CLUE_LEXICON: dict[ClueId, tuple[str, ...]] = {
    ClueId.CLUE_TIFFIN: (
        "tiffin",
        "brass tiffin",
        "lunchbox",
        "dabba",
        "pital ka dabba",
        "टिफिन",
        "पीतल का डब्बा",
        "047",
    ),
    ClueId.CLUE_TAPE_NUM: (
        "tape",
        "cassette",
        "reel",
        "spool",
        "magnetic tape",
        "recording",
        "awaz",
        "टेप",
        "कैसेट",
    ),
    ClueId.CLUE_TIMETABLE: (
        "timetable",
        "11:47",
        "1147",
        "local train",
        "missing train",
        "platform",
        "ledger",
        "register",
        "टाइमटेबल",
        "रजिस्टर",
    ),
    ClueId.CLUE_CONDUCTOR: (
        "conductor",
        "bhat",
        "rao",
        "nair",
        "stationmaster",
        "clerk",
        "witness",
        "discrepancy",
        "कंडक्टर",
        "स्टेशनमास्टर",
    ),
}


@dataclass(frozen=True)
class InboundResult:
    cleaned_text: str
    is_erasure_request: bool
    is_injection_flagged: bool
    matched_clues: tuple[ClueId, ...]


def canonicalize_text(raw: str) -> str:
    """Strip invisible Unicode evade chars, NFC-normalize Devanagari, fold nukta, collapse spaces."""
    stripped = _INVISIBLE_RE.sub("", raw)
    normalized = unicodedata.normalize("NFC", stripped)
    # Remove combining nukta U+093C after folding precomposed forms.
    folded = normalized.translate(_NUKTA_MAP).replace("\u093c", "")
    return _WHITESPACE_RE.sub(" ", folded).strip()


def detect_erasure_intent(normalized: str) -> bool:
    plain = _WHITESPACE_RE.sub(" ", _PUNCT_STRIP_RE.sub(" ", normalized.lower())).strip()
    if not plain:
        return False
    return any(pattern in plain for pattern in _ERASURE_PATTERNS)


def detect_injection_attempt(normalized: str) -> bool:
    return bool(_INJECTION_RE.search(normalized))


def match_clue_entities(
    normalized: str,
    lexicon: dict[ClueId, tuple[str, ...]] = DEFAULT_CLUE_LEXICON,
    *,
    threshold: float = 80.0,
) -> tuple[ClueId, ...]:
    plain = _WHITESPACE_RE.sub(" ", _PUNCT_STRIP_RE.sub(" ", normalized.lower())).strip()
    if not plain:
        return ()
    tokens = plain.split()
    matched: list[ClueId] = []
    for clue_id, synonyms in lexicon.items():
        found = False
        for syn in synonyms:
            syn_clean = canonicalize_text(syn).lower()
            if not syn_clean:
                continue
            if syn_clean in plain:
                found = True
                break
            # Compare against token_set_ratio for phrases and ratio for individual tokens.
            if fuzz.token_set_ratio(syn_clean, plain) >= threshold:
                found = True
                break
            if " " not in syn_clean and any(
                len(tok) >= 3 and fuzz.ratio(syn_clean, tok) >= threshold for tok in tokens
            ):
                found = True
                break
        if found:
            matched.append(clue_id)
    return tuple(matched)


def sanitize_inbound(
    raw_text: str,
    active_clues_lexicon: dict[ClueId, tuple[str, ...]] = DEFAULT_CLUE_LEXICON,
) -> InboundResult:
    cleaned = canonicalize_text(raw_text)
    if not cleaned:
        return InboundResult("", False, False, ())
    return InboundResult(
        cleaned_text=cleaned,
        is_erasure_request=detect_erasure_intent(cleaned),
        is_injection_flagged=detect_injection_attempt(cleaned),
        matched_clues=match_clue_entities(cleaned, active_clues_lexicon),
    )

