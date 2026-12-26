"""Tests for Noir SFX cue allowlist, traversal blocking, DSP quality, and generated MP3 files."""

import json
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import pytest

from trunk09.sfx import SFX_CUES, get_cue_url
from trunk09.sfx.assets import (
    MAX_AMP,
    SAMPLE_RATE,
    apply_telephone_bandpass,
    synthesize_cue_samples,
    synthesize_cue_wav,
)
from trunk09.types import SfxCueId


def _rms(samples: list[int] | list[float]) -> float:
    assert samples
    return math.sqrt(sum(float(s) * float(s) for s in samples) / len(samples))


def _window_rms(samples: list[int], start_s: float, end_s: float) -> float:
    i0 = max(0, int(start_s * SAMPLE_RATE))
    i1 = min(len(samples), int(end_s * SAMPLE_RATE))
    return _rms(samples[i0:i1])


def test_cue_allowlist_and_path_traversal_rejection() -> None:
    url = get_cue_url(SfxCueId.RELAY_CLICK, "https://trunk09.example.test/")
    assert url == "https://trunk09.example.test/sfx/relay_click.mp3"
    assert SfxCueId.CORRIDOR_FOOTSTEPS in SFX_CUES
    assert SfxCueId.TRUNK_RING in SFX_CUES
    assert set(SFX_CUES.keys()) == set(SfxCueId)
    assert len(SFX_CUES) == 10
    with pytest.raises(ValueError):
        get_cue_url("../secret", "https://trunk09.example.test")


def test_unknown_cue_raises_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unknown SFX cue: does_not_exist"):
        synthesize_cue_samples("does_not_exist")
    with pytest.raises(ValueError, match="Unknown SFX cue: unknown_cue"):
        synthesize_cue_wav("unknown_cue", tmp_path / "bad.wav")


def test_repeated_calls_are_bit_identical() -> None:
    for cue_id in SFX_CUES:
        first = synthesize_cue_samples(cue_id.value)
        second = synthesize_cue_samples(cue_id.value)
        assert first == second, f"Non-deterministic output for {cue_id.value}"


def test_cross_process_determinism_ignores_pythonhashseed() -> None:
    script = (
        "import hashlib, json, struct\n"
        "from trunk09.sfx import SFX_CUES\n"
        "from trunk09.sfx.assets import synthesize_cue_samples\n"
        "out = {}\n"
        "for cue_id in SFX_CUES:\n"
        "    s = synthesize_cue_samples(cue_id.value)\n"
        "    out[cue_id.value] = hashlib.sha256(struct.pack(f'<{len(s)}h', *s)).hexdigest()\n"
        "print(json.dumps(out, sort_keys=True))\n"
    )
    import os

    digests = []
    for seed in ("1", "999"):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": "src:."}
        proc = subprocess.run(
            [sys.executable, "-c", script],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        digests.append(json.loads(proc.stdout))
    assert digests[0] == digests[1]


@pytest.mark.parametrize("cue_id", list(SfxCueId))
def test_cue_pcm_quality_invariants(cue_id: SfxCueId) -> None:
    samples = synthesize_cue_samples(cue_id.value)
    duration_s = len(samples) / SAMPLE_RATE
    assert 0.15 <= duration_s <= 2.0, f"{cue_id.value} duration {duration_s:.3f}s out of bounds"

    peak = max(abs(s) for s in samples)
    assert peak <= MAX_AMP, f"{cue_id.value} peak {peak} exceeds MAX_AMP={MAX_AMP}"
    assert all(-32767 < s < 32767 for s in samples), f"{cue_id.value} hit full-scale rail"

    norm_rms = _rms(samples) / 32768.0
    assert 0.03 <= norm_rms <= 0.45, f"{cue_id.value} norm RMS {norm_rms:.4f} out of range"

    dc_offset = sum(samples) / len(samples)
    assert abs(dc_offset) < 120, f"{cue_id.value} DC offset {dc_offset:.2f} too high"

    assert abs(samples[0]) < 500, f"{cue_id.value} leading edge click: {samples[0]}"
    assert abs(samples[-1]) < 500, f"{cue_id.value} trailing edge click: {samples[-1]}"


def test_synthesize_cue_wav_writes_valid_8khz_mono_pcm(tmp_path: Path) -> None:
    wav_path = tmp_path / "relay_click.wav"
    synthesize_cue_wav(SfxCueId.RELAY_CLICK.value, wav_path)
    with wave.open(str(wav_path), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == SAMPLE_RATE
        assert wf.getnframes() == len(synthesize_cue_samples(SfxCueId.RELAY_CLICK.value))


def test_telephone_bandpass_attenuates_out_of_band_frequencies() -> None:
    n = SAMPLE_RATE  # 1 second

    def sine_rms_after_bp(freq_hz: float) -> float:
        raw = [math.sin(2.0 * math.pi * freq_hz * i / SAMPLE_RATE) for i in range(n)]
        filtered = apply_telephone_bandpass(raw)
        # Skip initial filter settling transient.
        return _rms(filtered[SAMPLE_RATE // 4 :])

    rms_1000 = sine_rms_after_bp(1000.0)
    rms_60 = sine_rms_after_bp(60.0)
    rms_3900 = sine_rms_after_bp(3900.0)

    atten_60_db = 20.0 * math.log10(rms_1000 / max(rms_60, 1e-12))
    atten_3900_db = 20.0 * math.log10(rms_1000 / max(rms_3900, 1e-12))
    assert atten_60_db >= 18.0, f"60 Hz attenuation only {atten_60_db:.2f} dB"
    assert atten_3900_db >= 18.0, f"3900 Hz attenuation only {atten_3900_db:.2f} dB"


def test_relay_click_is_crisp_and_short() -> None:
    samples = synthesize_cue_samples(SfxCueId.RELAY_CLICK.value)
    assert len(samples) / SAMPLE_RATE <= 0.35


def test_trunk_ring_dual_beat_cadence_and_rotary_pulse_tail() -> None:
    samples = synthesize_cue_samples(SfxCueId.TRUNK_RING.value)
    burst1 = _window_rms(samples, 0.05, 0.35)
    gap = _window_rms(samples, 0.44, 0.56)
    burst2 = _window_rms(samples, 0.65, 0.95)
    assert burst1 > gap * 5.0, f"First ring burst {burst1:.1f} not distinct from gap {gap:.1f}"
    assert burst2 > gap * 5.0, f"Second ring burst {burst2:.1f} not distinct from gap {gap:.1f}"

    tail = samples[int(1.02 * SAMPLE_RATE) :]
    win = 40  # 5 ms windows
    tail_peaks = [
        _rms(tail[i : i + win]) for i in range(0, len(tail) - win, win)
    ]
    assert max(tail_peaks) > gap * 2.5, "Expected rotary pulse clicks in trunk_ring tail"


def test_corridor_footsteps_has_four_distinct_impacts() -> None:
    samples = synthesize_cue_samples(SfxCueId.CORRIDOR_FOOTSTEPS.value)
    win = 160  # 20 ms
    hop = 80  # 10 ms
    env = [_rms(samples[i : i + win]) for i in range(0, len(samples) - win, hop)]
    thresh = max(env) * 0.42
    peaks: list[int] = []
    min_sep = int(0.22 / 0.01)  # >= 220 ms between footsteps
    for idx in range(1, len(env) - 1):
        if (
            env[idx] >= thresh
            and env[idx] >= env[idx - 1]
            and env[idx] >= env[idx + 1]
            and (not peaks or (idx - peaks[-1]) >= min_sep)
        ):
            peaks.append(idx)
    assert len(peaks) >= 4, f"Expected >= 4 footstep peaks, got {len(peaks)} at {peaks}"


def test_vault_chime_has_tumbler_clicks_before_chime_onset() -> None:
    samples = synthesize_cue_samples(SfxCueId.VAULT_CHIME.value)
    win = 80  # 10 ms
    # Early section (0..0.42s) should contain distinct tumbler click transients separated by quieter gaps.
    early = [_rms(samples[i : i + win]) for i in range(0, int(0.42 * SAMPLE_RATE) - win, win)]
    assert max(early) > min(early) * 4.0, "Expected sharp tumbler transients before chime"
    # Sustained chime body (0.55..1.10s) should carry steady energy.
    chime_rms = _window_rms(samples, 0.55, 1.10)
    assert chime_rms > 800, f"Expected resonant vault chime tail, got RMS {chime_rms:.1f}"


def test_tape_stinger_has_modulated_bell_strikes() -> None:
    samples = synthesize_cue_samples(SfxCueId.TAPE_STINGER.value)
    duration_s = len(samples) / SAMPLE_RATE
    assert 1.6 <= duration_s <= 2.0
    # 4 distant bell strikes spaced across the stinger should produce elevated local energy peaks.
    win = 240  # 30 ms
    hop = 120  # 15 ms
    env = [_rms(samples[i : i + win]) for i in range(0, len(samples) - win, hop)]
    median_env = sorted(env)[len(env) // 2]
    peaks: list[int] = []
    min_sep = int(0.25 / 0.015)
    for idx in range(1, len(env) - 1):
        if (
            env[idx] > median_env * 1.15
            and env[idx] >= env[idx - 1]
            and env[idx] >= env[idx + 1]
            and (not peaks or (idx - peaks[-1]) >= min_sep)
        ):
            peaks.append(idx)
    assert len(peaks) >= 3, f"Expected multiple bell-strike peaks in tape_stinger, got {peaks}"


def test_all_10_mp3_assets_exist_and_decode_valid() -> None:
    sfx_dir = Path("static/sfx")
    assert len(SFX_CUES) == 10
    ffprobe = shutil.which("ffprobe")
    for filename in SFX_CUES.values():
        asset = sfx_dir / filename
        assert asset.exists(), f"Missing generated SFX asset: {asset}"
        assert asset.stat().st_size > 200
        if ffprobe:
            proc = subprocess.run(
                [
                    ffprobe,
                    "-v",
                    "error",
                    "-select_streams",
                    "a:0",
                    "-show_entries",
                    "stream=sample_rate,channels,duration",
                    "-of",
                    "json",
                    str(asset),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            info = json.loads(proc.stdout)["streams"][0]
            assert int(info["sample_rate"]) == SAMPLE_RATE, f"{filename} wrong sample rate"
            assert int(info["channels"]) == 1, f"{filename} not mono"
            assert float(info["duration"]) <= 2.05, f"{filename} duration {info['duration']} > 2.05s"


