"""Deterministic MysteryStateMachine managing the 3-call arc, DTMF vault code, and language shift."""

from __future__ import annotations

import hashlib
import hmac
import re
from dataclasses import dataclass
from typing import Literal

from trunk09.fsm.nodes import (
    COUNTER_CLUE_BANK,
    NODES,
    PLOT_GRAVITY_BEATS,
    SUSPECT_DOSSIERS,
    SceneNode,
)
from trunk09.fsm.prompts import PromptPayload, build_prompt_payload
from trunk09.guardrails.inbound import InboundResult
from trunk09.types import (
    CallerState,
    ClueId,
    EndedReason,
    EndingId,
    LanguageMode,
    NodeId,
    SfxCueId,
)

# Vault code stored strictly as SHA-256 digest so raw PIN never appears in source or LLM context.
_VAULT_DIGEST = "1eab3dfd35a341f4b06d518d53f3f4701e69fedff5c65230df8fe475ac85b50c"
_MAX_VAULT_ATTEMPTS = 5
_MAX_SUSPECT_HEAT = 20
_MAX_TURNS_IN_NODE = 50
_MAX_SUMMARY_LEN = 400
_WARM_TRUST_THRESHOLD = 40
_FINALE_WARM_TRUST_THRESHOLD = 55
_FINALE_GUARDED_TRUST_THRESHOLD = 35
_SUMMARY_SEP = "; "
_DEFAULT_OPENING_LINE = "Hello? Trunk 09... kaun bol raha hai? Wait — ye number kisne diya?"
_SUSPECTS: tuple[str, ...] = ("rao", "bhat", "nair")

# Gate Nair's dossier (which mentions the brass tiffin lid) out of pre-tiffin nodes and keep closing beats clean.
_DOSSIER_ELIGIBLE_NODES: frozenset[NodeId] = frozenset(
    {
        NodeId.C1_TIFFIN_CLUE,
        NodeId.C1_TAPE_FRAGMENT,
        NodeId.C2_RETURN_GREETING,
        NodeId.C2_TRUST_CHECK,
        NodeId.C2_TAPE_CLUE,
        NodeId.C2_SUSPECT_CONFRONT,
        NodeId.C2_LOCKER_HINT,
        NodeId.C3_FINAL_CHOICE,
    }
)
_CALL2_NODES: frozenset[NodeId] = frozenset(
    {
        NodeId.C2_RETURN_GREETING,
        NodeId.C2_TRUST_CHECK,
        NodeId.C2_TAPE_CLUE,
        NodeId.C2_SUSPECT_CONFRONT,
        NodeId.C2_LOCKER_HINT,
    }
)
_ENDING_NODES: frozenset[NodeId] = frozenset(
    {
        NodeId.C3_ENDING_TRUTH,
        NodeId.C3_ENDING_COVERUP,
        NodeId.C3_ENDING_BETRAYAL,
    }
)

# Devanagari letter/mark boundaries exclude danda (U+0964 / U+0965) so "राव।" matches cleanly.
_DEV_LEFT = r"(?<![\u0900-\u0963\u0966-\u097f])"
_DEV_RIGHT = r"(?![\u0900-\u0963\u0966-\u097f])"

_SUSPECT_PATTERNS: dict[str, re.Pattern[str]] = {
    "rao": re.compile(
        rf"\b(?:rao|stationmaster|station\s+master)\b|{_DEV_LEFT}(?:राव|स्टेशनमास्टर){_DEV_RIGHT}",
        re.IGNORECASE,
    ),
    "bhat": re.compile(
        rf"\b(?:bhat|conductor)\b|{_DEV_LEFT}(?:भट|कंडक्टर){_DEV_RIGHT}",
        re.IGNORECASE,
    ),
    "nair": re.compile(
        rf"\b(?:nair|clerk)\b|{_DEV_LEFT}(?:नायर|क्लर्क){_DEV_RIGHT}",
        re.IGNORECASE,
    ),
}

# Negated positive-trait phrases are checked FIRST so "don't trust Rao" / "Rao isn't honest"
# classify as accuse instead of defend. Defend cues are then checked before bare accuse cues
# so "not guilty" / "didn't do it" / "never did it" classify as defend.
_NEGATED_DEFEND_RE = re.compile(
    rf"\b(?:(?:don'?t|do\s+not|never|can'?t|cannot|won'?t|wouldn'?t)\s+trust"
    rf"|(?:have|has|had)\s+no\s+trust(?:\s+in)?"
    rf"|(?:not|isn'?t|is\s+not|wasn'?t|was\s+not|never|hardly)\s+(?:honest|innocent|clean|trustworthy)"
    rf"|not\s+at\s+all\s+(?:honest|innocent|clean|trustworthy)"
    rf"|don'?t\s+think\b.{{0,20}}\bis\s+(?:actually\s+)?(?:innocent|honest|clean|trustworthy)"
    rf"|(?:no|without(?:\s+an?)?|lacks?(?:\s+an?)?|doesn'?t\s+have(?:\s+an?)?"
    rf"|did(?:n'?t|\s+not)\s+have(?:\s+an?)?)\s+alibi"
    rf"|(?:bharosa|bekasoor|be-kasoor|saccha|sachha|nirdosh|begunah)\s+nahi(?:n)?"
    rf"|nahi(?:n)?\s+(?:bharosa|bekasoor|be-kasoor|saccha|sachha|nirdosh|begunah))\b"
    rf"|{_DEV_LEFT}(?:(?:भरोसा|निर्दोष|सच्चा|बेगुनाह|बेकसूर)\s+नहीं"
    rf"|नहीं\s+(?:भरोसा|निर्दोष|सच्चा|बेगुनाह|बेकसूर)){_DEV_RIGHT}",
    re.IGNORECASE,
)
_DEFEND_RE = re.compile(
    rf"\b(?:not\s+guilty|isn'?t\s+guilty|did(?:\s+not|n'?t)\s+do|never\s+did"
    rf"|did(?:\s+not|n'?t)\s+steal|did(?:\s+not|n'?t)\s+kill|never\s+stole"
    rf"|is(?:n'?t|\s+not)\s+(?:the\s+)?(?:culprit|killer|liar)"
    rf"|couldn'?t\s+have\s+done|wouldn'?t\s+do"
    rf"|didn'?t\s+lie|did\s+not\s+lie|not\s+lying"
    rf"|innocent|clean|alibi|trust|trustworthy|honest|bharosa|bekasoor|be-kasoor|saccha|sachha|nirdosh"
    rf"|jhoot(?:h)?\s+nahi(?:n)?)\b"
    rf"|{_DEV_LEFT}(?:निर्दोष|भरोसा|सच्चा|बेगुनाह|बेकसूर|नहीं\s+किया){_DEV_RIGHT}",
    re.IGNORECASE,
)
_CLAUSE_SPLIT_RE = re.compile(
    r"(?:\?"
    r"|(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bProf)(?<!\bSr)(?<!\bJr)(?<!\bSt)(?<!\bCapt)(?<!\bInsp)\.(?!\d)"
    r"|;\s*|\bwait,?\s*|\bno,?\s+actually,?\s*|(?:,|—|–|-)\s*actually,?\s*)",
    re.IGNORECASE,
)
_ACCUSE_RE = re.compile(
    rf"\b(?:did\s+it|guilty|culprit|killer|liar|lying|blame|accuse|stole|hid"
    rf"|jhoot|jhooth|jhootha|doshi|kaatil|katil)\b"
    rf"|{_DEV_LEFT}(?:दोषी|झूठ|झूठा|कातिल){_DEV_RIGHT}",
    re.IGNORECASE,
)

_CLUE_SUMMARY_NOTES: dict[ClueId, str] = {
    ClueId.CLUE_TIMETABLE: "Logged 11:47 timetable clue.",
    ClueId.CLUE_TIFFIN: "Found unclaimed brass tiffin Tag #047.",
    ClueId.CLUE_TAPE_NUM: "Found damp magnetic tape spool.",
    ClueId.CLUE_CONDUCTOR: "Matched midnight bell witness clue.",
}

_TAPE_BELL_CUE_RE = re.compile(
    rf"\b(?:bell|chime|twelve|midnight|12|clock|watch|hum|drawer|witness|alibi|story"
    rf"|ghanti|ghadi|baje|raat|gawah)\b"
    rf"|{_DEV_LEFT}(?:घंटी|बजे|आधी\s+रात){_DEV_RIGHT}",
    re.IGNORECASE,
)
_ALIBI_WORD_RE = re.compile(
    rf"\b(?:alibi|contradict(?:ion|s|ed)?|lie|lying|claim(?:s|ed)?|excuse|story"
    rf"|stamp|lamp|carbon|jhoot|jhooth|bahana)\b"
    rf"|{_DEV_LEFT}(?:झूठ|बहाना|बयान){_DEV_RIGHT}",
    re.IGNORECASE,
)
_ALIBI_EVIDENCE_PATTERNS: dict[str, re.Pattern[str]] = {
    "rao": re.compile(
        rf"\b(?:11:48|11:52|landline|hq|phone|dry\s+stamp|dry\s+ink|dry\s+coat"
        rf"|key\s+tag|spare\s+key|porter(?:s)?)\b"
        rf"|{_DEV_LEFT}(?:सूखा|स्टैम्प|चाबी|फोन){_DEV_RIGHT}",
        re.IGNORECASE,
    ),
    "bhat": re.compile(
        rf"\b(?:11:50|outage|lamp|lantern|wick|coal|dust|cuff|tea\s+stall"
        rf"|corridor\s+lamp|locked\s+carriage)\b"
        rf"|{_DEV_LEFT}(?:लालटेन|कोयला|बत्ती|चाय){_DEV_RIGHT}",
        re.IGNORECASE,
    ),
    "nair": re.compile(
        rf"\b(?:carbon|torn|tear|erased|margin|newsprint|lint|cufflink(?:s)?"
        rf"|roof\s+leak|nib|blot|drying)\b"
        rf"|{_DEV_LEFT}(?:कार्बन|स्याही|अखबार|छत){_DEV_RIGHT}",
        re.IGNORECASE,
    ),
}
_VAULT_SEEK_RE = re.compile(
    rf"\b(?:vault|locker|keypad|extension|code|pin|digit(?:s)?|tijori)\b"
    rf"|{_DEV_LEFT}(?:तिजोरी|लॉकर){_DEV_RIGHT}",
    re.IGNORECASE,
)
_ALIBI_SUMMARY_NOTES: dict[str, str] = {
    "rao": "Probed Rao's 11:48 call vs dry stamp.",
    "bhat": "Probed Bhat's lamp outage vs fresh wick and coal dust.",
    "nair": "Probed Nair's carbon tear vs newsprint lint.",
}


def _matches_vault_code(digits: str) -> bool:
    digest = hashlib.sha256(digits.encode("utf-8")).hexdigest()
    return hmac.compare_digest(digest, _VAULT_DIGEST)


def _clamp(value: int, low: int = 0, high: int = 100) -> int:
    return max(low, min(high, value))


def _flag_int(flags: dict[str, bool | str | int], key: str, low: int, high: int) -> int:
    raw = flags.get(key, 0)
    return _clamp(raw, low, high) if isinstance(raw, int) and not isinstance(raw, bool) else 0


def _detect_mentioned_suspects(text: str) -> tuple[str, ...]:
    matches: list[tuple[int, str]] = []
    for suspect, pattern in _SUSPECT_PATTERNS.items():
        hit = pattern.search(text)
        if hit is not None:
            matches.append((hit.start(), suspect))
    matches.sort(key=lambda item: item[0])
    return tuple(suspect for _, suspect in matches)


def _classify_clause(clause: str) -> str | None:
    if _NEGATED_DEFEND_RE.search(clause):
        return "accuse"
    if _DEFEND_RE.search(clause):
        return "defend"
    if _ACCUSE_RE.search(clause):
        return "accuse"
    return None


def _classify_stance(text: str) -> str | None:
    clauses = [part.strip() for part in _CLAUSE_SPLIT_RE.split(text) if part.strip()]
    for clause in reversed(clauses):
        stance = _classify_clause(clause)
        if stance is not None:
            return stance
    return _classify_clause(text)


def _select_suspect_dossier(
    node: SceneNode,
    flags: dict[str, bool | str | int],
    *,
    mentioned_this_turn: tuple[str, ...] = (),
) -> tuple[str, ...]:
    if node.node_id not in _DOSSIER_ELIGIBLE_NODES or len(mentioned_this_turn) > 1:
        return ()
    target: str | None = None
    if len(mentioned_this_turn) == 1 and mentioned_this_turn[0] in _SUSPECTS:
        target = mentioned_this_turn[0]
    else:
        heats = {s: _flag_int(flags, f"heat_{s}", 0, _MAX_SUSPECT_HEAT) for s in _SUSPECTS}
        max_heat = max(heats.values())
        if max_heat > 0:
            tied = [s for s in _SUSPECTS if heats[s] == max_heat]
            last_mentioned = flags.get("last_mentioned")
            if len(tied) == 1:
                target = tied[0]
            elif isinstance(last_mentioned, str) and last_mentioned in tied:
                target = last_mentioned
    return SUSPECT_DOSSIERS[target] if target is not None else ()


def _detect_alibi_probes(text: str, mentioned: tuple[str, ...]) -> tuple[str, ...]:
    probed: list[str] = []
    has_alibi_word = _ALIBI_WORD_RE.search(text) is not None
    for suspect in _SUSPECTS:
        if _ALIBI_EVIDENCE_PATTERNS[suspect].search(text) is not None or (
            suspect in mentioned and has_alibi_word
        ):
            probed.append(suspect)
    return tuple(probed)


def _primary_suspect_theory(flags: dict[str, bool | str | int]) -> str | None:
    last_accused = flags.get("last_accused")
    if isinstance(last_accused, str) and last_accused in _SUSPECTS:
        return last_accused
    heats = {s: _flag_int(flags, f"heat_{s}", 0, _MAX_SUSPECT_HEAT) for s in _SUSPECTS}
    max_heat = max(heats.values())
    if max_heat > 0:
        tied = [s for s in _SUSPECTS if heats[s] == max_heat]
        if len(tied) == 1:
            return tied[0]
    return None


def _ending_reflection(node_id: NodeId, state: CallerState) -> str | None:
    if node_id not in _ENDING_NODES:
        return None
    if state.trust_level >= _FINALE_WARM_TRUST_THRESHOLD:
        tone = "warm"
    elif state.trust_level < _FINALE_GUARDED_TRUST_THRESHOLD:
        tone = "guarded"
    else:
        tone = "conflicted"

    if node_id is NodeId.C3_ENDING_TRUTH:
        base = {
            "warm": "Tone: warm and relieved, grateful they stayed honest through the storm.",
            "guarded": "Tone: steady but guarded, relieved the truth is out despite lingering distance.",
            "conflicted": "Tone: quiet and conflicted, relieved yet tired from the cost of publishing.",
        }[tone]
    elif node_id is NodeId.C3_ENDING_COVERUP:
        base = {
            "warm": "Tone: hushed and protective, trusting the caller to keep the sealed ledger quiet.",
            "guarded": "Tone: tight and uneasy, sealing the ledger without believing the silence will hold.",
            "conflicted": "Tone: quiet and conflicted, shielding the night crew while carrying the weight.",
        }[tone]
    else:
        base = {
            "warm": "Tone: stunned and distant, hurt that a caller you almost trusted handed the file to HQ.",
            "guarded": "Tone: cold and clipped, treating the HQ transfer as confirmation you stayed right to keep distance.",
            "conflicted": "Tone: cool and resigned, logging the HQ handoff as static fills the line.",
        }[tone]

    theory = _primary_suspect_theory(state.choices_flags)
    if theory is not None:
        return f"{base} Caller leaned toward {theory.capitalize()}, though Case File #047 leaves the question unresolved."
    return base


def _select_counter_clue_hint(
    node: SceneNode,
    flags: dict[str, bool | str | int],
    *,
    accused_this_turn: str | None = None,
) -> str | None:
    if node.next_clue_trigger_hint is None:
        return None
    heats = {s: _flag_int(flags, f"heat_{s}", 0, _MAX_SUSPECT_HEAT) for s in _SUSPECTS}
    total_heat = sum(heats.values())
    turns_in_node = _flag_int(flags, "turns_in_node", 0, _MAX_TURNS_IN_NODE)

    target: str | None = None
    if accused_this_turn in _SUSPECTS:
        target = accused_this_turn
    else:
        max_heat = max(heats.values())
        if max_heat > 0:
            tied = [s for s in _SUSPECTS if heats[s] == max_heat]
            last_mentioned = flags.get("last_mentioned")
            if len(tied) == 1:
                target = tied[0]
            elif isinstance(last_mentioned, str) and last_mentioned in tied:
                target = last_mentioned
            else:
                target = tied[(total_heat + turns_in_node) % len(tied)]

    if target is None:
        return None
    entries = COUNTER_CLUE_BANK[target]
    return entries[(total_heat + turns_in_node) % len(entries)]


def _compute_plot_gravity_hint(node: SceneNode, turns_in_node: int) -> str | None:
    if node.next_clue_trigger_hint is None or turns_in_node < 2:
        return None
    if turns_in_node == 2:
        return PLOT_GRAVITY_BEATS[0]
    if turns_in_node == 3:
        return PLOT_GRAVITY_BEATS[1]
    return PLOT_GRAVITY_BEATS[2]


def _append_summary_segments(existing: str, new_segments: list[str]) -> str:
    segments = [seg.strip() for seg in existing.split(";") if seg.strip()]
    seen = {seg.lower() for seg in segments}
    for note in new_segments:
        cleaned = note.strip()
        if cleaned and cleaned.lower() not in seen:
            segments.append(cleaned)
            seen.add(cleaned.lower())

    while segments and len(_SUMMARY_SEP.join(segments)) > _MAX_SUMMARY_LEN:
        segments.pop(0)
    joined = _SUMMARY_SEP.join(segments)
    if len(joined) <= _MAX_SUMMARY_LEN:
        return joined
    # Fallback only if a single pre-existing legacy segment exceeded 400 chars.
    cut = joined.rfind(" ", 0, _MAX_SUMMARY_LEN)
    return joined[:cut].rstrip() if cut > 0 else joined[:_MAX_SUMMARY_LEN]


def _compute_language_mode(
    trust_level: int,
    tension_level: int,
    detected_lang: str | None,
) -> LanguageMode:
    if detected_lang == "hi":
        return LanguageMode.HI_IN if trust_level >= 55 else LanguageMode.HINGLISH
    if trust_level >= _WARM_TRUST_THRESHOLD or tension_level >= 60:
        return LanguageMode.HINGLISH
    return LanguageMode.EN_IN


def _opening_line(node: NodeId, state: CallerState) -> str:
    """Meera's first spoken line, chosen from the node the call starts on."""
    if node is NodeId.C2_RETURN_GREETING:
        if state.trust_level >= _WARM_TRUST_THRESHOLD:
            return "You came back. I told myself I wouldn't answer, and here I am."
        return "You again. I told myself I wouldn't pick up."
    if node is NodeId.C3_VAULT_ENTRY:
        if ClueId.CLUE_TAPE_NUM in state.unlocked_clues:
            return (
                "Trunk 09. I'm right by Vault 09's brass keypad. "
                "You have the tape lead — punch the four digits and hash now."
            )
        return (
            "Trunk 09. I'm beside Vault 09's locked brass keypad. "
            "Enter the four-digit extension and hash when you're ready."
        )
    if node is NodeId.C3_FINAL_CHOICE:
        return (
            "Trunk 09. Vault 09 is still open and the manifest is right here. "
            "Do we publish the truth, seal the ledger, or hand it to HQ?"
        )
    if node is NodeId.C3_ENDING_TRUTH:
        theory = _primary_suspect_theory(state.choices_flags)
        if state.trust_level >= _FINALE_WARM_TRUST_THRESHOLD:
            line = "Trunk 09. Morning light is up and the truth is already out — thank you for staying with me."
        else:
            line = "Trunk 09. The truth about Case File #047 is already out."
        if theory is not None:
            line = f"{line} You still wonder about {theory.capitalize()}, but the file stays open to the daylight."
        return f"{line} Press star zero anytime if you want to start over."
    if node is NodeId.C3_ENDING_COVERUP:
        theory = _primary_suspect_theory(state.choices_flags)
        if state.trust_level >= _FINALE_WARM_TRUST_THRESHOLD:
            line = "Trunk 09. The ledger is sealed and the night crew is quiet — our secret holds for now."
        else:
            line = "Trunk 09. The ledger is sealed and the ribbon stays knotted in uneasy silence."
        if theory is not None:
            line = f"{line} Even {theory.capitalize()}'s page stays folded shut."
        return f"{line} Press star zero anytime if you want to start over."
    if node is NodeId.C3_ENDING_BETRAYAL:
        theory = _primary_suspect_theory(state.choices_flags)
        if state.trust_level < _FINALE_GUARDED_TRUST_THRESHOLD:
            line = "Trunk 09. HQ already has the manifest and I knew better than to keep waiting."
        else:
            line = "Trunk 09. The manifest is already with HQ and the line is cold."
        if theory is not None:
            line = f"{line} Let HQ sort out {theory.capitalize()} on their own."
        return f"{line} Press star zero anytime if you want to start over."
    return _DEFAULT_OPENING_LINE


def _add_clue(clues: tuple[ClueId, ...], clue: ClueId | None) -> tuple[tuple[ClueId, ...], bool]:
    if clue is None or clue in clues:
        return clues, False
    return (*clues, clue), True


_HIGH_SENSITIVITY_NODES: frozenset[NodeId] = frozenset(
    {NodeId.C1_CLIFFHANGER, NodeId.C2_SUSPECT_CONFRONT, NodeId.C3_FINAL_CHOICE}
)
_LOW_SENSITIVITY_NODES: frozenset[NodeId] = _ENDING_NODES


def _interrupt_sensitivity_for(
    node_id: NodeId,
    tension_level: int,
) -> Literal["high", "medium", "low"]:
    if node_id in _LOW_SENSITIVITY_NODES:
        return "low"
    if tension_level >= 60 or node_id in _HIGH_SENSITIVITY_NODES:
        return "high"
    if tension_level < 30:
        return "low"
    return "medium"


@dataclass(frozen=True)
class FSMTransition:
    next_state: CallerState
    prompt_payload: PromptPayload
    sfx_cue: SfxCueId | None = None
    dtmf_cue: str | None = None
    stt_hints: tuple[str, ...] = ()
    interrupt_sensitivity: Literal["high", "medium", "low"] | None = None
    direct_utterance: str | None = None
    should_persist: bool = False
    should_end: bool = False
    ended_reason: EndedReason | None = None
    erase_caller: bool = False


class MysteryStateMachine:
    """Pure deterministic state machine owning story progression, clues, and endings."""

    def get_node(self, node_id: NodeId) -> SceneNode:
        return NODES[node_id]

    def build_prompt_payload(
        self,
        state: CallerState,
        last_heard_prefix: str | None = None,
        time_remaining_sec: int = 240,
        *,
        accused_this_turn: str | None = None,
        contradiction_hint: str | None = None,
        mentioned_this_turn: tuple[str, ...] = (),
        suppress_dossier: bool = False,
    ) -> PromptPayload:
        node = self.get_node(state.current_node)
        turns_in_node = _flag_int(state.choices_flags, "turns_in_node", 0, _MAX_TURNS_IN_NODE)
        return build_prompt_payload(
            node,
            state,
            state.preferred_lang,
            last_heard_prefix=last_heard_prefix,
            time_remaining_sec=time_remaining_sec,
            counter_clue_hint=_select_counter_clue_hint(
                node,
                state.choices_flags,
                accused_this_turn=accused_this_turn,
            ),
            plot_gravity_hint=_compute_plot_gravity_hint(node, turns_in_node),
            contradiction_hint=contradiction_hint,
            suspect_dossier_focus=(
                ()
                if suppress_dossier
                else _select_suspect_dossier(
                    node,
                    state.choices_flags,
                    mentioned_this_turn=mentioned_this_turn,
                )
            ),
            scene_goal_suffix=_ending_reflection(node.node_id, state),
        )

    def on_call_start(self, state: CallerState, time_remaining_sec: int = 240) -> FSMTransition:
        next_call_count = state.call_count + 1
        next_node = state.current_node

        # Advance episodic call boundary cleanly when a caller dials back.
        if next_call_count == 1:
            next_node = NodeId.C1_HOOK
        elif next_call_count == 2 and state.current_node in {
            NodeId.C1_HOOK,
            NodeId.C1_MISTAKEN_ID,
            NodeId.C1_TIFFIN_CLUE,
            NodeId.C1_TAPE_FRAGMENT,
            NodeId.C1_CLIFFHANGER,
        }:
            next_node = NodeId.C2_RETURN_GREETING
        elif next_call_count >= 3 and state.current_node not in {
            NodeId.C3_FINAL_CHOICE,
            NodeId.C3_ENDING_TRUTH,
            NodeId.C3_ENDING_COVERUP,
            NodeId.C3_ENDING_BETRAYAL,
        }:
            next_node = NodeId.C3_VAULT_ENTRY

        node = self.get_node(next_node)
        clues, clue_added = _add_clue(state.unlocked_clues, node.clue_on_enter)
        summary = state.rolling_summary
        if clue_added and node.clue_on_enter is not None:
            summary = _append_summary_segments(summary, [_CLUE_SUMMARY_NOTES[node.clue_on_enter]])
        flags = {**state.choices_flags, "turns_in_node": 0}
        updated = state.model_copy(
            update={
                "call_count": next_call_count,
                "current_node": next_node,
                "unlocked_clues": clues,
                "choices_flags": flags,
                "rolling_summary": summary,
            }
        )
        return FSMTransition(
            next_state=updated,
            prompt_payload=self.build_prompt_payload(updated, None, time_remaining_sec),
            sfx_cue=node.sfx_cue,
            stt_hints=node.stt_hints,
            interrupt_sensitivity=_interrupt_sensitivity_for(next_node, updated.tension_level),
            direct_utterance=_opening_line(next_node, updated),
            should_persist=True,
        )

    def _reset_transition(self, state: CallerState, time_remaining_sec: int) -> FSMTransition:
        fresh = CallerState(caller_hash=state.caller_hash)
        node = self.get_node(fresh.current_node)
        return FSMTransition(
            next_state=fresh,
            prompt_payload=build_prompt_payload(
                node, fresh, fresh.preferred_lang, time_remaining_sec=time_remaining_sec
            ),
            sfx_cue=SfxCueId.RELAY_CLICK,
            stt_hints=node.stt_hints,
            direct_utterance="File erased. Starting clean from Case File #047.",
            should_persist=False,
            should_end=True,
            ended_reason=EndedReason.RESET,
            erase_caller=True,
        )

    def on_dtmf(
        self,
        state: CallerState,
        dtmf_buffer: str,
        time_remaining_sec: int = 240,
    ) -> FSMTransition:
        cleaned = dtmf_buffer.strip()
        if cleaned.endswith("*0"):
            return self._reset_transition(state, time_remaining_sec)

        if cleaned.endswith("#"):
            # Closed or already-unlocked states must never rewind or inflate trust/tension.
            if state.ending_reached is not None or state.current_node in _LOW_SENSITIVITY_NODES:
                return FSMTransition(
                    next_state=state,
                    prompt_payload=self.build_prompt_payload(state, None, time_remaining_sec),
                    sfx_cue=SfxCueId.LINE_STATIC,
                    direct_utterance="Case File #047 is already closed. Press star zero anytime to start over.",
                    should_persist=False,
                )
            if (
                state.current_node == NodeId.C3_FINAL_CHOICE
                or state.choices_flags.get("vault_unlocked") is True
            ):
                return FSMTransition(
                    next_state=state,
                    prompt_payload=self.build_prompt_payload(state, None, time_remaining_sec),
                    sfx_cue=SfxCueId.RELAY_CLICK,
                    direct_utterance="Vault 09 is already open. Tell me what we do with the manifest.",
                    should_persist=False,
                )
            # Gate Vault 09 unlock to Call #3 / C3_VAULT_ENTRY and cap wrong guesses per call (L-4).
            if state.call_count < 3 and state.current_node != NodeId.C3_VAULT_ENTRY:
                return FSMTransition(
                    next_state=state,
                    prompt_payload=self.build_prompt_payload(state, None, time_remaining_sec),
                    sfx_cue=SfxCueId.LINE_STATIC,
                    direct_utterance="That extension isn't active yet. Keep listening first.",
                    should_persist=False,
                )
            attempts = int(state.choices_flags.get("vault_attempts", 0))
            if attempts >= _MAX_VAULT_ATTEMPTS:
                return FSMTransition(
                    next_state=state,
                    prompt_payload=self.build_prompt_payload(state, None, time_remaining_sec),
                    sfx_cue=SfxCueId.LINE_STATIC,
                    direct_utterance="The brass keypad jammed after too many tries.",
                    should_persist=False,
                )
            code = cleaned[:-1][-4:]
            if len(code) == 4 and _matches_vault_code(code):
                next_node = NodeId.C3_FINAL_CHOICE
                node = self.get_node(next_node)
                updated = state.model_copy(
                    update={
                        "current_node": next_node,
                        "trust_level": _clamp(state.trust_level + 20),
                        "tension_level": _clamp(state.tension_level + 15),
                        "choices_flags": {
                            **state.choices_flags,
                            "vault_unlocked": True,
                            "turns_in_node": 0,
                        },
                        "rolling_summary": _append_summary_segments(
                            state.rolling_summary,
                            ["Unlocked Vault 09 via keypad."],
                        ),
                    }
                )
                return FSMTransition(
                    next_state=updated,
                    prompt_payload=self.build_prompt_payload(updated, None, time_remaining_sec),
                    sfx_cue=SfxCueId.VAULT_CHIME,
                    stt_hints=node.stt_hints,
                    interrupt_sensitivity=_interrupt_sensitivity_for(
                        next_node, updated.tension_level
                    ),
                    direct_utterance=(
                        "[gasp] Wait—the brass latch clicked open! "
                        "The signed manifest strip is right here. Do we publish the truth, "
                        "seal the ledger, or hand it to HQ?"
                    ),
                    should_persist=True,
                )
            # Wrong 4-digit code: uniform in-character rattle without leaking hints.
            updated = state.model_copy(
                update={
                    "tension_level": _clamp(state.tension_level + 5),
                    "choices_flags": {**state.choices_flags, "vault_attempts": attempts + 1},
                }
            )
            return FSMTransition(
                next_state=updated,
                prompt_payload=self.build_prompt_payload(updated, None, time_remaining_sec),
                sfx_cue=SfxCueId.LINE_STATIC,
                interrupt_sensitivity=_interrupt_sensitivity_for(
                    updated.current_node, updated.tension_level
                ),
                direct_utterance="That relay didn't catch — wrong extension. Try again carefully.",
                should_persist=False,
            )

        node = self.get_node(state.current_node)
        return FSMTransition(
            next_state=state,
            prompt_payload=self.build_prompt_payload(state, None, time_remaining_sec),
            stt_hints=node.stt_hints,
            should_persist=False,
        )

    def on_utterance(
        self,
        state: CallerState,
        inbound: InboundResult,
        detected_lang: str | None = None,
        last_heard_prefix: str | None = None,
        time_remaining_sec: int = 240,
    ) -> FSMTransition:
        if inbound.is_erasure_request:
            return self._reset_transition(state, time_remaining_sec)

        text_low = inbound.cleaned_text.lower()
        trust = state.trust_level
        tension = state.tension_level
        clues = state.unlocked_clues
        flags = dict(state.choices_flags)
        ending = state.ending_reached
        next_node = state.current_node
        should_end = False
        ended_reason: EndedReason | None = None
        clue_changed = False
        new_summary_notes: list[str] = []
        accused_this_turn: str | None = None
        contradiction_hint: str | None = None
        mentioned: tuple[str, ...] = ()
        prev_turns = _flag_int(flags, "turns_in_node", 0, _MAX_TURNS_IN_NODE)

        if inbound.is_injection_flagged:
            trust = _clamp(trust - 10)
            tension = _clamp(tension + 15)
        else:
            if any(w in text_low for w in ("help", "promise", "trust", "please", "bharosa", "madad")):
                trust = _clamp(trust + 10)
            if any(w in text_low for w in ("police", "lie", "threat", "hurry", "jaldi", "jhoot")):
                tension = _clamp(tension + 12)

            mentioned = _detect_mentioned_suspects(inbound.cleaned_text)
            for suspect in mentioned:
                heat_key = f"heat_{suspect}"
                flags[heat_key] = _clamp(
                    _flag_int(flags, heat_key, 0, _MAX_SUSPECT_HEAT) + 1,
                    0,
                    _MAX_SUSPECT_HEAT,
                )
            if mentioned:
                flags["last_mentioned"] = mentioned[-1]

            if state.current_node in _CALL2_NODES:
                for probed_suspect in _detect_alibi_probes(inbound.cleaned_text, mentioned):
                    alibi_key = f"alibi_{probed_suspect}"
                    if flags.get(alibi_key) is not True:
                        flags[alibi_key] = True
                        new_summary_notes.append(_ALIBI_SUMMARY_NOTES[probed_suspect])

            # Apply stance updates only when exactly one suspect is named to avoid multi-suspect false accusations.
            if len(mentioned) == 1:
                suspect = mentioned[0]
                label = suspect.capitalize()
                stance = _classify_stance(inbound.cleaned_text)
                prev_accused = flags.get("last_accused")
                prev_defended = flags.get("last_defended")

                if stance == "defend":
                    if prev_accused == suspect:
                        contradiction_hint = (
                            f"Earlier the caller suspected {label}, yet now they are defending {label}. "
                            "Notice the shift with quiet skepticism."
                        )
                        new_summary_notes.append(f"Caller shifted on {label}: accused to defended.")
                        flags.pop("last_accused", None)
                    flags["last_defended"] = suspect
                elif stance == "accuse":
                    accused_this_turn = suspect
                    if prev_defended == suspect:
                        contradiction_hint = (
                            f"Earlier the caller defended {label}, yet now they are blaming {label}. "
                            "Notice the reversal calmly."
                        )
                        new_summary_notes.append(f"Caller shifted on {label}: defended to accused.")
                        flags.pop("last_defended", None)
                    elif isinstance(prev_accused, str) and prev_accused in _SUSPECTS and prev_accused != suspect:
                        prev_label = prev_accused.capitalize()
                        contradiction_hint = (
                            f"Earlier the caller suspected {prev_label}, yet now they blame {label}. "
                            "Note that both stories remain unresolved."
                        )
                        new_summary_notes.append(f"Caller shifted suspicion from {prev_label} to {label}.")
                    flags["last_accused"] = suspect

        for matched in inbound.matched_clues:
            clues, added = _add_clue(clues, matched)
            if added:
                clue_changed = True
                new_summary_notes.append(_CLUE_SUMMARY_NOTES[matched])

        # Deterministic progression across the 15-node graph
        if next_node == NodeId.C1_HOOK:
            next_node = NodeId.C1_MISTAKEN_ID
        elif next_node == NodeId.C1_MISTAKEN_ID:
            if ClueId.CLUE_TIFFIN in inbound.matched_clues or any(
                w in text_low for w in ("found", "object", "left", "bag", "tiffin", "dabba")
            ):
                next_node = NodeId.C1_TIFFIN_CLUE
        elif next_node == NodeId.C1_TIFFIN_CLUE:
            if ClueId.CLUE_TAPE_NUM in inbound.matched_clues or any(
                w in text_low for w in ("inside", "open", "kholo", "andar", "tape", "reel")
            ):
                next_node = NodeId.C1_TAPE_FRAGMENT
        elif next_node == NodeId.C1_TAPE_FRAGMENT:
            next_node = NodeId.C1_CLIFFHANGER
        elif next_node == NodeId.C2_RETURN_GREETING:
            next_node = NodeId.C2_TRUST_CHECK
        elif next_node == NodeId.C2_TRUST_CHECK:
            if ClueId.CLUE_TAPE_NUM in inbound.matched_clues or ClueId.CLUE_CONDUCTOR in inbound.matched_clues or trust >= 30:
                next_node = NodeId.C2_TAPE_CLUE
        elif next_node == NodeId.C2_TAPE_CLUE:
            if (
                not inbound.is_injection_flagged
                and (_TAPE_BELL_CUE_RE.search(inbound.cleaned_text) is not None or bool(mentioned))
            ) or prev_turns >= 2:
                next_node = NodeId.C2_SUSPECT_CONFRONT
        elif next_node == NodeId.C2_SUSPECT_CONFRONT:
            probed_count = sum(1 for s in _SUSPECTS if flags.get(f"alibi_{s}") is True)
            if (
                not inbound.is_injection_flagged
                and (probed_count >= 2 or _VAULT_SEEK_RE.search(inbound.cleaned_text) is not None)
            ) or prev_turns >= 3:
                next_node = NodeId.C2_LOCKER_HINT
        elif next_node == NodeId.C3_FINAL_CHOICE:
            if any(w in text_low for w in ("truth", "publish", "paper", "sach", "newspaper")):
                ending = EndingId.TRUTH
                next_node = NodeId.C3_ENDING_TRUTH
                flags["final_choice"] = "truth"
                should_end = True
                ended_reason = EndedReason.NORMAL
            elif any(w in text_low for w in ("seal", "cover", "hide", "protect", "chhupa", "bacha")):
                ending = EndingId.COVERUP
                next_node = NodeId.C3_ENDING_COVERUP
                flags["final_choice"] = "coverup"
                should_end = True
                ended_reason = EndedReason.NORMAL
            elif any(w in text_low for w in ("sell", "hq", "hand", "betray", "bech", "police")):
                ending = EndingId.BETRAYAL
                next_node = NodeId.C3_ENDING_BETRAYAL
                flags["final_choice"] = "betrayal"
                should_end = True
                ended_reason = EndedReason.NORMAL

        target_node = self.get_node(next_node)
        clues, enter_added = _add_clue(clues, target_node.clue_on_enter)
        if enter_added and target_node.clue_on_enter is not None:
            clue_changed = True
            new_summary_notes.append(_CLUE_SUMMARY_NOTES[target_node.clue_on_enter])

        lang_mode = _compute_language_mode(trust, tension, detected_lang)
        node_changed = next_node != state.current_node
        if node_changed:
            flags["turns_in_node"] = 0
        else:
            flags["turns_in_node"] = _clamp(
                _flag_int(flags, "turns_in_node", 0, _MAX_TURNS_IN_NODE) + 1,
                0,
                _MAX_TURNS_IN_NODE,
            )

        rolling_summary = (
            _append_summary_segments(state.rolling_summary, new_summary_notes)
            if new_summary_notes
            else state.rolling_summary
        )
        flags_changed = flags != state.choices_flags
        summary_changed = rolling_summary != state.rolling_summary

        updated = state.model_copy(
            update={
                "current_node": next_node,
                "trust_level": trust,
                "tension_level": tension,
                "unlocked_clues": clues,
                "choices_flags": flags,
                "rolling_summary": rolling_summary,
                "ending_reached": ending,
                "preferred_lang": lang_mode,
            }
        )
        return FSMTransition(
            next_state=updated,
            prompt_payload=build_prompt_payload(
                target_node,
                updated,
                lang_mode,
                last_heard_prefix=last_heard_prefix,
                time_remaining_sec=time_remaining_sec,
                counter_clue_hint=_select_counter_clue_hint(
                    target_node,
                    flags,
                    accused_this_turn=accused_this_turn,
                ),
                plot_gravity_hint=_compute_plot_gravity_hint(
                    target_node,
                    _flag_int(flags, "turns_in_node", 0, _MAX_TURNS_IN_NODE),
                ),
                contradiction_hint=contradiction_hint,
                suspect_dossier_focus=(
                    ()
                    if inbound.is_injection_flagged
                    else _select_suspect_dossier(
                        target_node,
                        flags,
                        mentioned_this_turn=mentioned,
                    )
                ),
                scene_goal_suffix=_ending_reflection(target_node.node_id, updated),
            ),
            sfx_cue=target_node.sfx_cue if node_changed else None,
            dtmf_cue=target_node.dtmf_cue if node_changed else None,
            stt_hints=target_node.stt_hints,
            interrupt_sensitivity=_interrupt_sensitivity_for(next_node, tension),
            should_persist=(
                node_changed
                or clue_changed
                or ending is not None
                or flags_changed
                or summary_changed
            ),
            should_end=should_end,
            ended_reason=ended_reason,
        )
