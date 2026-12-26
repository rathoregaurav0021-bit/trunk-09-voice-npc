"""Allowlisted Noir SFX cues for Twilio ConversationRelay sequential `play` commands."""

from __future__ import annotations

from trunk09.types import SfxCueId

SILENCE_CUE_THRESHOLD_MS = 800

SFX_CUES: dict[SfxCueId, str] = {
    SfxCueId.DISCLOSURE_EN_HI: "disclosure_en_hi.mp3",
    SfxCueId.RAIN_INTRO: "rain_intro.mp3",
    SfxCueId.RELAY_CLICK: "relay_click.mp3",
    SfxCueId.PAPER_RUSTLE: "paper_rustle.mp3",
    SfxCueId.LINE_STATIC: "line_static.mp3",
    SfxCueId.VAULT_CHIME: "vault_chime.mp3",
    SfxCueId.TAPE_STINGER: "tape_stinger.mp3",
    SfxCueId.BATTERY_WARNING: "battery_warning.mp3",
    SfxCueId.CORRIDOR_FOOTSTEPS: "corridor_footsteps.mp3",
    SfxCueId.TRUNK_RING: "trunk_ring.mp3",
}


def get_cue_filename(cue_id: SfxCueId | str) -> str:
    """Resolve an allowlisted cue_id to its static MP3 filename (blocks path traversal)."""
    key = cue_id if isinstance(cue_id, SfxCueId) else SfxCueId(cue_id)
    return SFX_CUES[key]


def get_cue_url(cue_id: SfxCueId | str, public_base_url: str) -> str:
    filename = get_cue_filename(cue_id)
    return f"{public_base_url.rstrip('/')}/sfx/{filename}"

