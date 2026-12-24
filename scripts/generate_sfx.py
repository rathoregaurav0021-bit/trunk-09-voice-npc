"""Generate all 8 pre-rendered Noir SFX stingers as compact 8 kHz mono MP3 files."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from trunk09.sfx.assets import synthesize_cue_wav
from trunk09.sfx.cues import SFX_CUES


def generate_all(output_dir: Path = Path("static/sfx")) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to encode MP3 SFX assets")
    created: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for cue_id, filename in SFX_CUES.items():
            wav_path = tmp_dir / f"{cue_id.value}.wav"
            mp3_path = output_dir / filename
            synthesize_cue_wav(cue_id.value, wav_path)
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(wav_path),
                    "-ar",
                    "8000",
                    "-ac",
                    "1",
                    "-b:a",
                    "24k",
                    str(mp3_path),
                ],
                check=True,
            )
            created.append(mp3_path)
    return created


if __name__ == "__main__":
    paths = generate_all()
    print(f"Generated {len(paths)} MP3 Noir SFX assets in static/sfx/")

