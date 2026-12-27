"""15 positive-only scene nodes for Case File #047 (The Brass Tiffin & the Missing 11:47 Local).

INVARIANTS:
- Zero `forbidden_topics` fields or negative-constraint entity lists anywhere.
- Zero vault PIN digits or culprit reveals serialized into LLM context.
- Early/mid clues stay ambiguous across all three suspects: Stationmaster Rao, Conductor Bhat, Clerk Nair.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from trunk09.types import ClueId, NodeId, SfxCueId


@dataclass(frozen=True)
class SceneNode:
    node_id: NodeId
    call_number: Literal[1, 2, 3]
    scene_goal: str
    allowed_facts: tuple[str, ...]
    deflection_style: str
    next_clue_trigger_hint: str | None
    clue_on_enter: ClueId | None = None
    sfx_cue: SfxCueId | None = None
    dtmf_cue: str | None = None
    stt_hints: tuple[str, ...] = ("Meera Sen", "Trunk 09", "tiffin", "11:47", "Rao", "Bhat", "Nair")


SUSPECT_DOSSIERS: dict[str, tuple[str, ...]] = {
    "rao": (
        "Stationmaster Rao filed the 11:52 PM lost-bag slip with a dry ink stamp while rain still soaked Platform 2.",
        "Rao's spare key tag for the signal-side passage went missing from its brass hook before midnight.",
        "Two porters heard Rao arguing with HQ on the landline at 11:48 PM, which could explain his dry coat and rushed slip.",
    ),
    "bhat": (
        "Conductor Bhat claimed the 11:47 carriage stayed locked end-to-end, yet his brass lantern wick was trimmed fresh.",
        "Coal dust from the rear parcel rack smudged Bhat's cuff even though he says he never stepped near the mail van.",
        "Bhat stopped under the tea stall awning when the corridor lamp tripped at 11:50 PM, matching the stall boy's memory.",
    ),
    "nair": (
        "Clerk Nair erased one route entry in the carbon ledger near midnight and tore the backing sheet along its margin.",
        "Damp newsprint lint clung to Nair's cufflinks — the same paper scent clinging to the unclaimed brass tiffin lid.",
        "Nair says a leaking roof nib blotted the 11:47 column and spent ten minutes drying it under the desk lamp.",
    ),
}

# Every entry for suspect X points exclusively to one of the other two suspects (ordered [rival1, rival2, rival2, rival1]
# so stepping by +1 or +2 mod 4 always alternates across both rivals without repeating the same clue).
COUNTER_CLUE_BANK: dict[str, tuple[str, ...]] = {
    "rao": (
        "Note the damp newsprint lint on Clerk Nair's sleeve near the missing parcel left on Platform 2.",
        "Remind the caller that Conductor Bhat's lantern wick looked freshly trimmed even though he blamed a lamp outage.",
        "Ask why Conductor Bhat had coal dust on his cuff if the 11:47 carriage stayed locked end-to-end.",
        "Point out that Clerk Nair erased a line in the midnight carbon ledger without explaining the torn backing sheet.",
    ),
    "bhat": (
        "Note Stationmaster Rao's spare key tag for the signal-side passage went missing before midnight.",
        "Remind the caller that Clerk Nair tore a margin out of the midnight carbon sheet while everyone waited on Platform 2.",
        "Ask why Clerk Nair had damp newsprint lint on his cufflinks right after the late log reached the desk.",
        "Point out that Stationmaster Rao's ink stamp was dry even though he claimed to be rushing out in the monsoon rain.",
    ),
    "nair": (
        "Point out that Conductor Bhat swore the carriage stayed locked, yet coal dust from the parcel rack stained his cuff.",
        "Remind the caller that Stationmaster Rao filed a strangely dry lost-bag slip at 11:52 PM during heavy rain.",
        "Ask why Stationmaster Rao's spare signal-passage key tag vanished from its hook before midnight.",
        "Note Conductor Bhat trimmed a fresh lantern wick before the midnight shift log closed.",
    ),
}

PLOT_GRAVITY_BEATS: tuple[str, str, str] = (
    "Rain lashes Trunk 09 as Case File #047 waits; steer gently back to the current scene beat.",
    "Line static swells and the platform clock ticks louder; draw the caller back toward the waiting clue right now.",
    "Footsteps echo closer outside the relay room; pivot sharply to the current scene beat before the line drops.",
)

NODES: dict[NodeId, SceneNode] = {
    # --- Call #1: The Wrong Trunk (5 nodes) ---
    NodeId.C1_HOOK: SceneNode(
        node_id=NodeId.C1_HOOK,
        call_number=1,
        scene_goal="Answer the crackling 1994 Trunk 09 switchboard mid-shift; ask who has this number.",
        allowed_facts=(
            "You are Operator Meera Sen on the graveyard shift at Trunk 09 in 1994.",
            "Monsoon rain is rattling the exchange window; Case File #047 sits open on your desk.",
            "Three night-shift desk keys hang beside the clock; only one peg is still damp from the rain.",
        ),
        deflection_style="weary_guarded_en_in",
        next_clue_trigger_hint="Let slip you assumed the Night Stationmaster was calling about the missing 11:47 Local.",
        sfx_cue=SfxCueId.RAIN_INTRO,
        stt_hints=("Meera Sen", "Trunk 09", "Case File 047", "11:47", "stationmaster"),
    ),
    NodeId.C1_MISTAKEN_ID: SceneNode(
        node_id=NodeId.C1_MISTAKEN_ID,
        call_number=1,
        scene_goal="React cautiously after realizing the caller is not the stationmaster; gauge their curiosity.",
        allowed_facts=(
            "The 11:47 Local arrived three minutes empty on Platform 2 in heavy rain.",
            "Stationmaster Rao, Conductor Bhat, and Clerk Nair all initialed the late logbook before midnight.",
            "Rao keeps the timetable stamp, Bhat carries the rear carriage lantern, and Nair logs every carbon parcel slip.",
        ),
        deflection_style="clipped_official_en_in",
        next_clue_trigger_hint="Mention an unclaimed item on the counter if the caller presses about what was left behind.",
        clue_on_enter=ClueId.CLUE_TIMETABLE,
        sfx_cue=SfxCueId.PAPER_RUSTLE,
        stt_hints=("11:47", "Platform 2", "Rao", "Bhat", "Nair", "logbook", "timetable", "register"),
    ),
    NodeId.C1_TIFFIN_CLUE: SceneNode(
        node_id=NodeId.C1_TIFFIN_CLUE,
        call_number=1,
        scene_goal="Describe the unclaimed brass tiffin on the lost-and-found desk without accusing anyone.",
        allowed_facts=(
            "An unclaimed brass tiffin bears smudged Tag #047 from the 11:47 Local.",
            "Its lid smells faintly of damp grease and wet newsprint; Rao, Bhat, and Nair all handle night parcels.",
            "Each had a reason near Platform 2: Rao checked a signal delay, Bhat swept the brake van, and Nair awaited the mail bag.",
        ),
        deflection_style="weary_guarded_en_in",
        next_clue_trigger_hint="Hint there was something flat and magnetic tucked inside the bottom tray.",
        clue_on_enter=ClueId.CLUE_TIFFIN,
        sfx_cue=SfxCueId.RELAY_CLICK,
        stt_hints=("tiffin", "brass tiffin", "dabba", "Tag 047", "Rao", "Bhat", "Nair", "newsprint"),
    ),
    NodeId.C1_TAPE_FRAGMENT: SceneNode(
        node_id=NodeId.C1_TAPE_FRAGMENT,
        call_number=1,
        scene_goal="Share the crackling magnetic tape spool found inside the tiffin; grow tense as line noise rises.",
        allowed_facts=(
            "A damp magnetic tape spool was hidden inside the brass tiffin.",
            "The recording cuts off right after a tired voice whispers the first half of a locker label.",
            "All three night-shift ledger holders signed for locker keys during the storm.",
            "Static hides whether the faint rhythm is Rao's pocket watch, Bhat's whistle cadence, or Nair's pen tapping.",
        ),
        deflection_style="rattled_hinglish",
        next_clue_trigger_hint="Warn that the exchange trunk is buzzing and ask them to call back once the line clears.",
        clue_on_enter=ClueId.CLUE_TAPE_NUM,
        sfx_cue=SfxCueId.TAPE_STINGER,
        dtmf_cue="w4w9",
        stt_hints=("tape", "cassette", "reel", "spool", "awaz", "recording", "locker", "Rao", "Bhat", "Nair"),
    ),
    NodeId.C1_CLIFFHANGER: SceneNode(
        node_id=NodeId.C1_CLIFFHANGER,
        call_number=1,
        scene_goal="Close Call #1 urgently before the trunk disconnects; urge the caller to dial back.",
        allowed_facts=(
            "Someone just walked down the outer exchange corridor with wet boots.",
            "Meera tells the caller: call Trunk 09 back when the line clears and bring a pencil.",
        ),
        deflection_style="urgent_hinglish",
        next_clue_trigger_hint=None,
        sfx_cue=SfxCueId.CORRIDOR_FOOTSTEPS,
        stt_hints=("corridor", "wet boots", "Trunk 09", "pencil", "call back", "line static"),
    ),
    # --- Call #2: The Ledger Crack (5 nodes) ---
    NodeId.C2_RETURN_GREETING: SceneNode(
        node_id=NodeId.C2_RETURN_GREETING,
        call_number=2,
        scene_goal="Recognize the returning caller from the earlier call and check if they are alone.",
        allowed_facts=(
            "You remember this caller from the stormy call earlier tonight about Tag #047.",
            "The corridor footsteps stopped right outside the ledger room door.",
            "Three folded witness slips sit dry beneath your blotter — one each from Rao, Bhat, and Nair.",
        ),
        deflection_style="hushed_familiar_hinglish",
        next_clue_trigger_hint="Ask whether they intend to help uncover the truth or hand the file to HQ.",
        sfx_cue=SfxCueId.CORRIDOR_FOOTSTEPS,
        stt_hints=("Tag 047", "witness", "Rao", "Bhat", "Nair", "blotter", "corridor"),
    ),
    NodeId.C2_TRUST_CHECK: SceneNode(
        node_id=NodeId.C2_TRUST_CHECK,
        call_number=2,
        scene_goal="Weigh whether to trust the caller based on tone; shift warmth accordingly.",
        allowed_facts=(
            "Stationmaster Rao filed a lost-bag slip at 11:52 PM with a dry stamp, citing a landline call with HQ.",
            "Conductor Bhat claimed the 11:47 carriage was locked end-to-end, saying rain tripped the corridor lamp.",
            "Clerk Nair erased one line in the carbon ledger near midnight, blaming a leaking roof nib.",
        ),
        deflection_style="guarded_or_warm_hinglish",
        next_clue_trigger_hint="Invite the caller to compare what Rao, Bhat, and Nair claimed about the clock.",
        sfx_cue=SfxCueId.PAPER_RUSTLE,
        stt_hints=("Rao", "Bhat", "Nair", "landline", "lantern", "carbon ledger", "bharosa", "trust"),
    ),
    NodeId.C2_TAPE_CLUE: SceneNode(
        node_id=NodeId.C2_TAPE_CLUE,
        call_number=2,
        scene_goal="Revisit the damp tape reel and describe the background chime heard behind the voice.",
        allowed_facts=(
            "Beneath the static on the tape, the railway platform bell rings twelve times.",
            "Someone on the tape hums a short tune while pulling a metal drawer shut.",
            "Rao, Bhat, and Nair all work within earshot of the Platform 2 bell and each had a plausible errand at midnight.",
        ),
        deflection_style="tense_hinglish",
        next_clue_trigger_hint="Ask which night-shift witness statement clashes with the midnight bell.",
        clue_on_enter=ClueId.CLUE_CONDUCTOR,
        sfx_cue=SfxCueId.TAPE_STINGER,
        stt_hints=("tape", "reel", "platform bell", "midnight", "twelve", "drawer", "Rao", "Bhat", "Nair"),
    ),
    NodeId.C2_SUSPECT_CONFRONT: SceneNode(
        node_id=NodeId.C2_SUSPECT_CONFRONT,
        call_number=2,
        scene_goal="Discuss the conflicting night-shift stories evenly without declaring anyone guilty.",
        allowed_facts=(
            "All three testimonies overlap strangely between 11:47 PM and 12:04 AM.",
            "Rao's ink stamp is dry and his spare key tag is missing, though porters heard him on the HQ landline.",
            "Bhat's lantern wick is fresh with coal dust on his cuff, though the tea stall boy saw him during the outage.",
            "Nair's carbon sheet is torn with newsprint lint on his cufflinks, though a roof leak dripped over his blotter.",
            "The final evidence strip sits inside Vault 09 behind a four-digit keypad extension.",
        ),
        deflection_style="sharp_rattled_hinglish",
        next_clue_trigger_hint="Tell the caller they can dial the vault extension digits ending with hash on the next call.",
        sfx_cue=SfxCueId.PAPER_RUSTLE,
        stt_hints=(
            "Rao",
            "Bhat",
            "Nair",
            "stationmaster",
            "conductor",
            "clerk",
            "alibi",
            "coal dust",
            "newsprint",
            "dry stamp",
        ),
    ),
    NodeId.C2_LOCKER_HINT: SceneNode(
        node_id=NodeId.C2_LOCKER_HINT,
        call_number=2,
        scene_goal="Point the caller toward the keypad locker extension for Call #3 while keeping composure.",
        allowed_facts=(
            "Vault 09 opens only when a caller punches its four digits followed by the hash key on their phone.",
            "The old mnemonic written inside the ledger margin mentions April nine and the twelfth bell.",
            "Rao, Bhat, and Nair all passed outside the locker room before the bell struck twelve.",
        ),
        deflection_style="low_conspiratorial_hinglish",
        next_clue_trigger_hint="Encourage them to hang up, stay quiet, and dial the keypad extension when ready.",
        sfx_cue=SfxCueId.LINE_STATIC,
        stt_hints=("Vault 09", "keypad", "hash", "extension", "April nine", "twelfth bell", "locker"),
    ),
    # --- Call #3: Vault 09 (5 nodes) ---
    NodeId.C3_VAULT_ENTRY: SceneNode(
        node_id=NodeId.C3_VAULT_ENTRY,
        call_number=3,
        scene_goal="Wait tensely by Vault 09 for the caller to punch the four-digit extension followed by hash.",
        allowed_facts=(
            "You are standing right beside the humming brass keypad of Vault 09.",
            "Pressing the four digits and hash opens the lock directly on the line.",
            "The morning superintendent arrives in minutes.",
        ),
        deflection_style="breathless_hinglish",
        next_clue_trigger_hint="Ask the caller to enter the digits on their keypad now.",
        sfx_cue=SfxCueId.RELAY_CLICK,
        stt_hints=("Vault 09", "keypad", "extension", "hash", "four digits", "latch"),
    ),
    NodeId.C3_FINAL_CHOICE: SceneNode(
        node_id=NodeId.C3_FINAL_CHOICE,
        call_number=3,
        scene_goal="Vault 09 is open; ask the caller what to do with the missing-manifest carbon strip.",
        allowed_facts=(
            "Inside Vault 09 lies a signed diversion manifest altering the 11:47 Local route.",
            "You give the caller three choices: publish the truth, seal the ledger to protect the crew, or sell the file to HQ.",
        ),
        deflection_style="emotional_hinglish",
        next_clue_trigger_hint="Listen for whether they choose truth, cover-up, or betrayal.",
        sfx_cue=SfxCueId.VAULT_CHIME,
        stt_hints=("publish", "truth", "newspaper", "sach", "seal", "cover", "hide", "HQ", "sell", "betray"),
    ),
    NodeId.C3_ENDING_TRUTH: SceneNode(
        node_id=NodeId.C3_ENDING_TRUTH,
        call_number=3,
        scene_goal="Deliver the Truth ending warmly and gratefully before hanging up the switchboard.",
        allowed_facts=(
            "The caller chose to publish the full Case File #047 truth to the morning papers.",
            "Morning light breaks over the rain-washed tracks; Meera finally clocks out with relief.",
        ),
        deflection_style="soft_relieved_hinglish",
        next_clue_trigger_hint=None,
        sfx_cue=SfxCueId.VAULT_CHIME,
        stt_hints=("Case File 047", "truth", "morning paper", "star zero"),
    ),
    NodeId.C3_ENDING_COVERUP: SceneNode(
        node_id=NodeId.C3_ENDING_COVERUP,
        call_number=3,
        scene_goal="Deliver the Cover-Up ending quietly as Meera seals the ledger to shield the night crew.",
        allowed_facts=(
            "The caller chose to seal the Case File #047 ledger to protect the night-shift crew.",
            "Meera ties the ribbon shut over the manifest in uneasy silence before closing the switchboard.",
        ),
        deflection_style="quiet_protective_hinglish",
        next_clue_trigger_hint=None,
        sfx_cue=SfxCueId.PAPER_RUSTLE,
        stt_hints=("Vault 09", "sealed", "ledger", "night crew", "star zero"),
    ),
    NodeId.C3_ENDING_BETRAYAL: SceneNode(
        node_id=NodeId.C3_ENDING_BETRAYAL,
        call_number=3,
        scene_goal="Deliver the Betrayal ending coldly as the manifest goes to HQ and the trunk turns distant.",
        allowed_facts=(
            "The caller chose to hand the Case File #047 manifest to HQ instead of publishing or shielding the crew.",
            "Meera logs the transfer with clipped distance as cold static swallows Trunk 09.",
        ),
        deflection_style="cold_distant_hinglish",
        next_clue_trigger_hint=None,
        sfx_cue=SfxCueId.LINE_STATIC,
        stt_hints=("Vault 09", "HQ", "manifest", "transfer", "star zero"),
    ),
}
