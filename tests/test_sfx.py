"""Tests for Noir SFX cue allowlist, traversal blocking, and generated MP3 files."""

from pathlib import Path

import pytest

from trunk09.sfx import SFX_CUES, get_cue_url
from trunk09.types import SfxCueId


def test_cue_allowlist_and_path_traversal_rejection() -> None:
    url = get_cue_url(SfxCueId.RELAY_CLICK, "https://trunk09.example.test/")
    assert url == "https://trunk09.example.test/sfx/relay_click.mp3"
    with pytest.raises(ValueError):
        get_cue_url("../secret", "https://trunk09.example.test")


def test_all_8_mp3_assets_exist_and_nonempty() -> None:
    sfx_dir = Path("static/sfx")
    assert len(SFX_CUES) == 8
    for filename in SFX_CUES.values():
        asset = sfx_dir / filename
        assert asset.exists(), f"Missing generated SFX asset: {asset}"
        assert asset.stat().st_size > 200

