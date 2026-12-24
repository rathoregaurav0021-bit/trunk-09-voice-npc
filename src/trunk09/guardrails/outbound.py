"""Outbound markup/SSML/URL stripper, ElevenLabs v4 tag allowlist, and bug tripwire."""

from __future__ import annotations

import html
import re
from collections.abc import Collection
from dataclasses import dataclass

# Strict ElevenLabs v4 acting tag allowlist (zero SSML; [neutral] explicitly banned).
EL_V4_TAG_ALLOWLIST: frozenset[str] = frozenset(
    {
        "[whispering]",
        "[sarcastic]",
        "[sighs]",
        "[laughs]",
        "[clears throat]",
        "[gasp]",
        "[slow, low voice]",
        "[unhurriedly]",
    }
)

# Uniform response emitted on ANY exact-canary hit (zero differential confirmation oracle).
UNIFORM_BUG_FALLBACK = (
    "[clears throat] Line crackle... I don't have that ledger page right now. "
    "Try asking me another way."
)

_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((?:https?://|www\.)[^)]+\)", re.IGNORECASE)
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"<[^>]*>")
_BRACKET_TAG_RE = re.compile(r"\[[^\]]*\]")
_MD_FORMATTING_RE = re.compile(r"[*_`#]+")
_WHITESPACE_RE = re.compile(r"\s+")


@dataclass(frozen=True)
class OutboundResult:
    safe_text: str
    stripped_markup: bool
    canary_tripwire: bool


def _filter_bracket_tag(match: re.Match[str]) -> str:
    candidate = match.group(0).strip().lower()
    if candidate in EL_V4_TAG_ALLOWLIST:
        return candidate
    return ""


def _trim_to_word_budget(text: str, max_words: int) -> str:
    if max_words <= 0:
        return ""
    tokens = text.split()
    # Don't count allowlisted acting tags against spoken word budget excessively.
    if len(tokens) <= max_words:
        return text
    trimmed = " ".join(tokens[:max_words]).rstrip(",;:-")
    if trimmed and trimmed[-1] not in ".!?":
        trimmed += "."
    return trimmed


def sanitize_outbound(
    raw_text: str,
    canary_tokens: Collection[str] = (),
    *,
    max_words: int = 35,
    allow_el_tags: bool = True,
) -> OutboundResult:
    """
    Sanitize streamed/completed LLM text in <2 ms:
    1. Exact-substring canary check (strictly a CRITICAL_PROMPT_BUG serialization tripwire).
    2. Strip HTML/SSML tags, raw <, >, &, markdown links/URLs, markdown glyphs, and
       any [...] bracket tags outside EL_V4_TAG_ALLOWLIST.
    3. Enforce max spoken word budget cleanly.
    """
    text = html.unescape(raw_text)
    # Strip invisible format/zero-width chars before canary matching (L-3).
    canary_probe = re.sub(
        r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]",
        "",
        text,
    ).lower()
    for token in canary_tokens:
        clean_tok = token.strip().lower()
        if clean_tok and clean_tok in canary_probe:
            return OutboundResult(
                safe_text=UNIFORM_BUG_FALLBACK,
                stripped_markup=False,
                canary_tripwire=True,
            )

    stripped = False

    replaced = _MD_LINK_RE.sub(r"\1", text)
    if replaced != text:
        stripped = True
        text = replaced

    replaced = _URL_RE.sub("", text)
    if replaced != text:
        stripped = True
        text = replaced

    replaced = _HTML_TAG_RE.sub(" ", text)
    if replaced != text:
        stripped = True
        text = replaced

    if any(ch in text for ch in ("<", ">", "&")):
        stripped = True
        text = text.replace("<", " ").replace(">", " ").replace("&", " ")

    if allow_el_tags:
        replaced = _BRACKET_TAG_RE.sub(_filter_bracket_tag, text)
    else:
        replaced = _BRACKET_TAG_RE.sub("", text)
    if replaced != text:
        stripped = True
        text = replaced

    replaced = _MD_FORMATTING_RE.sub("", text)
    if replaced != text:
        stripped = True
        text = replaced

    text = _WHITESPACE_RE.sub(" ", text).strip()
    text = _trim_to_word_budget(text, max_words)
    return OutboundResult(safe_text=text, stripped_markup=stripped, canary_tripwire=False)

