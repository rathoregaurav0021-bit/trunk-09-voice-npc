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
_INVISIBLE_CHARS_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]"
)
_HTML_ENTITY_OR_REF_RE = re.compile(
    r"&(?:#[0-9]+;?|#[xX][0-9a-fA-F]+;?|[a-zA-Z][a-zA-Z0-9]*;?)"
)
_URL_OR_PREFIX_RE = re.compile(
    r"^(?:(?:https?://|www\.)\S*|https?:/|https?:)$",
    re.IGNORECASE,
)
_ABBREVIATIONS: frozenset[str] = frozenset(
    {
        "mr.",
        "mrs.",
        "ms.",
        "dr.",
        "st.",
        "no.",
        "prof.",
        "jr.",
        "sr.",
        "vs.",
        "etc.",
        "e.g.",
        "i.e.",
    }
)
_STRONG_FLUSH_PUNCT: frozenset[str] = frozenset({"!", "?", "—", "–", ";", "।", "॥"})
_SENTENCE_END_CHARS: frozenset[str] = frozenset({".", "!", "?", "।", "॥"})
_COMMA_MIN_WORDS = 5
_RUN_ON_MIN_WORDS = 12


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


def _strip_markup(raw_text: str, *, allow_el_tags: bool) -> tuple[str, bool]:
    """Unescape HTML entities, strip invisible chars, markdown links, HTML/SSML, URLs, and disallowed tags."""
    text = html.unescape(raw_text)
    stripped = False

    replaced = _INVISIBLE_CHARS_RE.sub("", text)
    if replaced != text:
        stripped = True
        text = replaced

    replaced = _MD_LINK_RE.sub(r"\1", text)
    if replaced != text:
        stripped = True
        text = replaced

    replaced = _HTML_TAG_RE.sub(" ", text)
    if replaced != text:
        stripped = True
        text = replaced

    replaced = _URL_RE.sub("", text)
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
    return text, stripped


def _build_probe_with_origins(raw: str) -> tuple[str, list[int]]:
    """Build HTML-unescaped, invisible-stripped, lowercased canary probe with raw start indices."""
    probe_chars: list[str] = []
    origins: list[int] = []
    pos = 0
    for match in _HTML_ENTITY_OR_REF_RE.finditer(raw):
        for idx in range(pos, match.start()):
            ch = raw[idx]
            if _INVISIBLE_CHARS_RE.fullmatch(ch):
                continue
            for lowered in ch.lower():
                probe_chars.append(lowered)
                origins.append(idx)
        decoded = _INVISIBLE_CHARS_RE.sub("", html.unescape(match.group(0))).lower()
        raw_start = match.start()
        for lowered in decoded:
            probe_chars.append(lowered)
            origins.append(raw_start)
        pos = match.end()
    for idx in range(pos, len(raw)):
        ch = raw[idx]
        if _INVISIBLE_CHARS_RE.fullmatch(ch):
            continue
        for lowered in ch.lower():
            probe_chars.append(lowered)
            origins.append(idx)
    return "".join(probe_chars), origins


def _find_dangling_amp(raw: str) -> int | None:
    """Return index of trailing '&' with no subsequent ';' or whitespace, else None."""
    amp_idx = raw.rfind("&")
    if amp_idx == -1:
        return None
    tail = raw[amp_idx:]
    if ";" in tail or any(ch.isspace() for ch in tail):
        return None
    return amp_idx


def _canary_prefix_holdback(
    probe: str,
    origins: list[int],
    prefixes: frozenset[str],
    max_prefix_len: int,
    default_end: int,
) -> int:
    """Return raw start index of longest suffix of probe matching a strict canary prefix."""
    if not prefixes or not probe:
        return default_end
    start_pos = max(0, len(probe) - max_prefix_len)
    for idx in range(start_pos, len(probe)):
        if probe[idx:] in prefixes:
            return origins[idx]
    return default_end


def _count_word_token(raw_token: str) -> int:
    cleaned = _MD_FORMATTING_RE.sub("", raw_token)
    cleaned = cleaned.replace("<", "").replace(">", "").replace("&", "")
    return 1 if any(ch.isalnum() for ch in cleaned) else 0


def _split_el_tags_and_words(text: str, *, allow_el_tags: bool) -> list[tuple[str, bool]]:
    """Split sanitized text into (segment, is_el_tag) preserving multi-word EL v4 tags."""
    if not allow_el_tags:
        return [(tok, False) for tok in text.split()]
    units: list[tuple[str, bool]] = []
    pos = 0
    for match in _BRACKET_TAG_RE.finditer(text):
        if match.start() > pos:
            for tok in text[pos : match.start()].split():
                units.append((tok, False))
        candidate = match.group(0).strip().lower()
        if candidate in EL_V4_TAG_ALLOWLIST:
            units.append((candidate, True))
        else:
            for tok in match.group(0).split():
                units.append((tok, False))
        pos = match.end()
    if pos < len(text):
        for tok in text[pos:].split():
            units.append((tok, False))
    return units


def _build_unescaped_with_origins(
    raw: str,
    *,
    decode_end: int | None = None,
) -> tuple[str, list[int], list[int]]:
    """Build case-preserving HTML-unescaped, invisible-stripped text with [start, end) raw origins."""
    limit = len(raw) if decode_end is None else min(len(raw), decode_end)
    if "&" not in raw[:limit] and _INVISIBLE_CHARS_RE.search(raw, 0, limit) is None:
        return raw[:limit], list(range(limit)), list(range(1, limit + 1))
    out_chars: list[str] = []
    starts: list[int] = []
    ends: list[int] = []
    pos = 0
    for match in _HTML_ENTITY_OR_REF_RE.finditer(raw, 0, limit):
        for idx in range(pos, match.start()):
            ch = raw[idx]
            if _INVISIBLE_CHARS_RE.fullmatch(ch):
                continue
            out_chars.append(ch)
            starts.append(idx)
            ends.append(idx + 1)
        decoded = _INVISIBLE_CHARS_RE.sub("", html.unescape(match.group(0)))
        m_start = match.start()
        m_end = match.end()
        for ch in decoded:
            out_chars.append(ch)
            starts.append(m_start)
            ends.append(m_end)
        pos = m_end
    for idx in range(pos, limit):
        ch = raw[idx]
        if _INVISIBLE_CHARS_RE.fullmatch(ch):
            continue
        out_chars.append(ch)
        starts.append(idx)
        ends.append(idx + 1)
    return "".join(out_chars), starts, ends


def _find_flush_boundary(
    buf: str,
    scan_limit: int,
    *,
    decode_end: int | None = None,
) -> int | None:
    """Return the first safe phrase flush split index <= scan_limit, or None."""
    text, starts, ends = _build_unescaped_with_origins(buf, decode_end=decode_end)
    n = len(text)
    i = 0
    words = 0
    in_word = False
    word_has_alnum = False

    def _finish_word() -> None:
        nonlocal words, in_word, word_has_alnum
        if in_word:
            if word_has_alnum:
                words += 1
            in_word = False
            word_has_alnum = False

    while i < n and ends[i] <= scan_limit:
        ch = text[i]

        if ch.isspace():
            _finish_word()
            if words >= _RUN_ON_MIN_WORDS:
                return starts[i]
            i += 1
            continue

        if ch == "[":
            close_bracket = text.find("]", i + 1)
            if close_bracket == -1:
                return None
            if close_bracket + 1 < n and text[close_bracket + 1] == "(":
                close_paren = text.find(")", close_bracket + 2)
                if close_paren == -1:
                    return None
                link_match = _MD_LINK_RE.fullmatch(text[i : close_paren + 1])
                if link_match is not None:
                    _finish_word()
                    words += sum(_count_word_token(tok) for tok in link_match.group(1).split())
                    i = close_paren + 1
                    continue
            _finish_word()
            i = close_bracket + 1
            continue

        if ch == "<":
            close_gt = text.find(">", i + 1)
            if close_gt == -1:
                return None
            _finish_word()
            i = close_gt + 1
            continue

        if ch == "&":
            if not any(c.isspace() for c in text[i:]):
                return None
            i += 1
            continue

        if ch in "hHwW":
            tok_end = i
            while tok_end < n and not text[tok_end].isspace():
                tok_end += 1
            if _URL_OR_PREFIX_RE.match(text[i:tok_end]):
                if tok_end == n:
                    return None
                _finish_word()
                i = tok_end
                continue

        if ch in _STRONG_FLUSH_PUNCT:
            _finish_word()
            end = ends[i]
            return end if end <= scan_limit else None

        if ch == ".":
            if i + 1 == n:
                return None
            if text[i + 1].isspace():
                tok_start = i
                while (
                    tok_start > 0
                    and not text[tok_start - 1].isspace()
                    and text[tok_start - 1] not in ">]"
                ):
                    tok_start -= 1
                candidate = text[tok_start : i + 1].lower().lstrip("([{\"'*_`#")
                if candidate not in _ABBREVIATIONS:
                    _finish_word()
                    end = ends[i]
                    return end if end <= scan_limit else None
            i += 1
            continue

        if ch == ",":
            if i > 0 and text[i - 1].isdigit():
                if i + 1 == n:
                    return None
                if text[i + 1].isdigit():
                    i += 1
                    continue
            _finish_word()
            if words >= _COMMA_MIN_WORDS:
                end = ends[i]
                return end if end <= scan_limit else None
            i += 1
            continue

        if not in_word:
            in_word = True
            word_has_alnum = False
        if ch.isalnum() and ch not in "*_`#":
            word_has_alnum = True
        i += 1

    return None


class StreamingOutboundSanitizer:
    """
    Stateful streaming sanitizer that flushes safe phrase chunks incrementally while
    protecting split tags, URLs, HTML entities, and exact-substring canary tripwires.
    """

    def __init__(
        self,
        canary_tokens: Collection[str] = (),
        *,
        max_words: int = 35,
        allow_el_tags: bool = True,
    ) -> None:
        self._canary_tokens: tuple[str, ...] = tuple(
            dict.fromkeys(clean for tok in canary_tokens if (clean := tok.strip().lower()))
        )
        prefixes: set[str] = set()
        for tok in self._canary_tokens:
            for length in range(1, len(tok)):
                prefixes.add(tok[:length])
        self._canary_prefixes: frozenset[str] = frozenset(prefixes)
        self._max_canary_prefix_len = max((len(p) for p in prefixes), default=0)
        self._max_words = max_words
        self._allow_el_tags = allow_el_tags
        self._buf = ""
        self._emitted_any = False
        self._stripped_markup = False
        self._canary_tripwire = False
        self._aborted = False
        self._budget_exhausted = False
        self._spoken_words_emitted = 0

    @property
    def stripped_markup(self) -> bool:
        return self._stripped_markup

    @property
    def canary_tripwire(self) -> bool:
        return self._canary_tripwire

    @property
    def spoken_words_emitted(self) -> int:
        return self._spoken_words_emitted

    def _has_canary_hit(self, probe: str) -> bool:
        return any(tok in probe for tok in self._canary_tokens)

    def _latch_canary(self) -> OutboundResult:
        self._aborted = True
        self._canary_tripwire = True
        self._buf = ""
        return OutboundResult(
            safe_text=UNIFORM_BUG_FALLBACK,
            stripped_markup=False,
            canary_tripwire=True,
        )

    def _finalize_slice(self, raw_slice: str) -> OutboundResult | None:
        text, stripped = _strip_markup(raw_slice, allow_el_tags=self._allow_el_tags)
        if stripped:
            self._stripped_markup = True
        if not text:
            return None

        units = _split_el_tags_and_words(text, allow_el_tags=self._allow_el_tags)
        has_el_tag = any(is_tag for _, is_tag in units)
        if stripped and not has_el_tag and not any(ch.isalnum() for ch in text):
            return None

        remaining = self._max_words - self._spoken_words_emitted
        if remaining <= 0:
            self._budget_exhausted = True
            self._buf = ""
            return None

        slice_words = sum(1 for _, is_tag in units if not is_tag)
        if slice_words > remaining:
            kept: list[str] = []
            kept_words = 0
            for segment, is_tag in units:
                if kept_words >= remaining:
                    break
                kept.append(segment)
                if not is_tag:
                    kept_words += 1
            final_text = " ".join(kept).rstrip(",;:-—–")
            if final_text and final_text[-1] not in _SENTENCE_END_CHARS:
                final_text += "."
            self._spoken_words_emitted += kept_words
            self._budget_exhausted = True
            self._buf = ""
        else:
            final_text = text
            self._spoken_words_emitted += slice_words
            if self._spoken_words_emitted >= self._max_words:
                self._budget_exhausted = True
                self._buf = ""

        if not final_text:
            return None
        prefix = " " if self._emitted_any else ""
        self._emitted_any = True
        return OutboundResult(
            safe_text=prefix + final_text,
            stripped_markup=stripped,
            canary_tripwire=False,
        )

    def feed(self, delta: str) -> list[OutboundResult]:
        """Consume a streamed text delta and return any safe phrases ready to speak."""
        if self._aborted or self._budget_exhausted or not delta:
            return []
        self._buf += delta
        results: list[OutboundResult] = []
        while not self._aborted and not self._budget_exhausted and self._buf:
            probe, origins = _build_probe_with_origins(self._buf)
            if self._canary_tokens and self._has_canary_hit(probe):
                results.append(self._latch_canary())
                break

            scan_limit = _canary_prefix_holdback(
                probe,
                origins,
                self._canary_prefixes,
                self._max_canary_prefix_len,
                len(self._buf),
            )
            amp_idx = _find_dangling_amp(self._buf)
            if amp_idx is not None:
                scan_limit = min(scan_limit, amp_idx)
                amp_probe_end = len(origins)
                while amp_probe_end > 0 and origins[amp_probe_end - 1] >= amp_idx:
                    amp_probe_end -= 1
                scan_limit = min(
                    scan_limit,
                    _canary_prefix_holdback(
                        probe[:amp_probe_end],
                        origins[:amp_probe_end],
                        self._canary_prefixes,
                        self._max_canary_prefix_len,
                        amp_idx,
                    ),
                )

            split_idx = _find_flush_boundary(self._buf, scan_limit, decode_end=amp_idx)
            if split_idx is None:
                break
            raw_slice = self._buf[:split_idx]
            self._buf = self._buf[split_idx:]
            out = self._finalize_slice(raw_slice)
            if out is not None:
                results.append(out)
        return results

    def finish(self) -> OutboundResult | None:
        """Flush and sanitize any remaining buffered text at end-of-stream."""
        if self._aborted or self._budget_exhausted or not self._buf:
            return None
        raw_slice = self._buf
        self._buf = ""
        probe, _ = _build_probe_with_origins(raw_slice)
        if self._canary_tokens and self._has_canary_hit(probe):
            return self._latch_canary()
        return self._finalize_slice(raw_slice)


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
    canary_probe = _INVISIBLE_CHARS_RE.sub("", text).lower()
    for token in canary_tokens:
        clean_tok = token.strip().lower()
        if clean_tok and clean_tok in canary_probe:
            return OutboundResult(
                safe_text=UNIFORM_BUG_FALLBACK,
                stripped_markup=False,
                canary_tripwire=True,
            )

    text, stripped = _strip_markup(raw_text, allow_el_tags=allow_el_tags)
    text = _trim_to_word_budget(text, max_words)
    return OutboundResult(safe_text=text, stripped_markup=stripped, canary_tripwire=False)

