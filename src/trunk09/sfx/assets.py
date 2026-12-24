"""Pure-stdlib 8 kHz mono 16-bit PCM WAV synthesis for original non-copyrighted Noir SFX."""

from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 8000
MAX_AMP = 26000


def _clamp16(sample: float) -> int:
    return max(-MAX_AMP, min(MAX_AMP, int(sample)))


def _write_wav(path: Path, samples: list[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def synthesize_cue_wav(cue_name: str, out_path: Path) -> None:
    """Generate a clean, non-clipping 8 kHz Noir foley cue."""
    rng = random.Random(hash(cue_name) & 0xFFFFFFFF)
    samples: list[int] = []

    if cue_name == "relay_click":
        n = int(SAMPLE_RATE * 0.18)
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.exp(-55.0 * t) if i < 600 else math.exp(-65.0 * (t - 0.075))
            tone = math.sin(2 * math.pi * 1150 * t) * 0.6 + rng.uniform(-0.4, 0.4)
            samples.append(_clamp16(tone * env * 20000))
    elif cue_name == "vault_chime":
        n = int(SAMPLE_RATE * 0.9)
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.exp(-3.8 * t)
            val = (
                math.sin(2 * math.pi * 523.25 * t) * 0.55
                + math.sin(2 * math.pi * 783.99 * t) * 0.35
                + math.sin(2 * math.pi * 1046.5 * t) * 0.15
            )
            samples.append(_clamp16(val * env * 19000))
    elif cue_name == "battery_warning":
        n = int(SAMPLE_RATE * 0.6)
        for i in range(n):
            t = i / SAMPLE_RATE
            gate = 1.0 if (int(t * 6) % 2 == 0) else 0.0
            samples.append(_clamp16(math.sin(2 * math.pi * 880 * t) * gate * 14000))
    elif cue_name == "tape_stinger":
        n = int(SAMPLE_RATE * 0.8)
        for i in range(n):
            t = i / SAMPLE_RATE
            freq = 320 + 260 * math.sin(2 * math.pi * 3.0 * t)
            env = min(1.0, t * 20) * math.exp(-2.2 * t)
            val = math.sin(2 * math.pi * freq * t) * 0.6 + rng.uniform(-0.2, 0.2)
            samples.append(_clamp16(val * env * 15000))
    elif cue_name == "disclosure_en_hi":
        n = int(SAMPLE_RATE * 0.35)
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.exp(-8.0 * t)
            val = math.sin(2 * math.pi * 440 * t) * 0.5 + math.sin(2 * math.pi * 660 * t) * 0.4
            samples.append(_clamp16(val * env * 16000))
    elif cue_name == "paper_rustle":
        n = int(SAMPLE_RATE * 0.45)
        prev = 0.0
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.sin(math.pi * t / 0.45) ** 2
            white = rng.uniform(-1.0, 1.0)
            hp = white - prev
            prev = white
            samples.append(_clamp16(hp * env * 8500))
    elif cue_name == "rain_intro":
        n = int(SAMPLE_RATE * 1.4)
        lp = 0.0
        for i in range(n):
            t = i / SAMPLE_RATE
            fade = min(1.0, t / 0.2) * min(1.0, (1.4 - t) / 0.35)
            lp = lp * 0.85 + rng.uniform(-1.0, 1.0) * 0.15
            samples.append(_clamp16(lp * fade * 12000))
    else:  # line_static
        n = int(SAMPLE_RATE * 0.55)
        for i in range(n):
            t = i / SAMPLE_RATE
            fade = min(1.0, t / 0.05) * min(1.0, (0.55 - t) / 0.1)
            crackle = rng.uniform(-1.0, 1.0)
            hum = math.sin(2 * math.pi * 120 * t) * 0.2
            samples.append(_clamp16((crackle * 0.45 + hum) * fade * 12000))

    _write_wav(out_path, samples)

