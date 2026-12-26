"""Pure-stdlib 8 kHz mono 16-bit PCM DSP synthesis for 1994 Indian P&T Noir foley cues."""

from __future__ import annotations

import math
import random
import struct
import wave
import zlib
from pathlib import Path

SAMPLE_RATE = 8000
MAX_AMP = 26000
_BUTTERWORTH_Q = 1.0 / math.sqrt(2.0)


def _clamp16(sample: float) -> int:
    return max(-MAX_AMP, min(MAX_AMP, int(round(sample))))


def _seed_for_cue(cue_name: str) -> int:
    return zlib.crc32(cue_name.encode("utf-8")) & 0xFFFFFFFF


def _biquad_coeffs(
    kind: str, cutoff_hz: float, q: float = _BUTTERWORTH_Q
) -> tuple[float, float, float, float, float]:
    nyquist = SAMPLE_RATE * 0.5
    fc = max(10.0, min(cutoff_hz, nyquist - 50.0))
    w0 = 2.0 * math.pi * fc / SAMPLE_RATE
    cos_w0 = math.cos(w0)
    sin_w0 = math.sin(w0)
    alpha = sin_w0 / (2.0 * max(q, 0.05))
    a0 = 1.0 + alpha
    a1 = (-2.0 * cos_w0) / a0
    a2 = (1.0 - alpha) / a0

    if kind == "hpf":
        b0 = ((1.0 + cos_w0) * 0.5) / a0
        b1 = -(1.0 + cos_w0) / a0
        b2 = b0
    elif kind == "lpf":
        b0 = ((1.0 - cos_w0) * 0.5) / a0
        b1 = (1.0 - cos_w0) / a0
        b2 = b0
    elif kind == "bpf":
        b0 = alpha / a0
        b1 = 0.0
        b2 = -alpha / a0
    else:
        raise ValueError(f"Unsupported biquad filter kind: {kind}")
    return b0, b1, b2, a1, a2


def _apply_biquad(
    samples: list[float],
    b0: float,
    b1: float,
    b2: float,
    a1: float,
    a2: float,
) -> list[float]:
    out = [0.0] * len(samples)
    z1 = 0.0
    z2 = 0.0
    for i, x in enumerate(samples):
        y = b0 * x + z1
        z1 = b1 * x - a1 * y + z2
        z2 = b2 * x - a2 * y
        out[i] = y
    return out


def apply_telephone_bandpass(samples: list[float]) -> list[float]:
    """Cascade 2nd-order RBJ Butterworth HPF (300 Hz) + LPF (3400 Hz) at 8 kHz."""
    hpf = _biquad_coeffs("hpf", 300.0, _BUTTERWORTH_Q)
    lpf = _biquad_coeffs("lpf", 3400.0, _BUTTERWORTH_Q)
    return _apply_biquad(_apply_biquad(samples, *hpf), *lpf)


def apply_soft_clip(samples: list[float], drive: float = 1.5) -> list[float]:
    """Apply smooth odd-symmetric tanh analog saturation."""
    scale = max(drive, 0.1)
    norm = math.tanh(scale)
    return [math.tanh(s * scale) / norm for s in samples]


def apply_delay_echo(
    samples: list[float],
    delay_ms: float,
    feedback: float = 0.28,
    mix: float = 0.30,
) -> list[float]:
    """Apply a single-tap slapback (feedback=0) or feedback echo line."""
    delay_samples = max(1, int(SAMPLE_RATE * delay_ms / 1000.0))
    fb = max(0.0, min(feedback, 0.85))
    wet = max(0.0, min(mix, 1.0))
    dry = 1.0 - wet * 0.5
    buf = [0.0] * delay_samples
    idx = 0
    out = [0.0] * len(samples)
    for i, x in enumerate(samples):
        delayed = buf[idx]
        buf[idx] = x + delayed * fb
        idx = (idx + 1) % delay_samples
        out[i] = x * dry + delayed * wet
    return out


def remove_dc_and_normalize(
    samples: list[float],
    target_peak: int = 22000,
    fade_ms: float = 8.0,
) -> list[int]:
    """Remove DC offset, normalize peak below MAX_AMP, apply raised-cosine edge fades."""
    if not samples:
        return []
    mean = sum(samples) / len(samples)
    centered = [s - mean for s in samples]

    peak = max(abs(s) for s in centered)
    safe_target = min(max(1, target_peak), MAX_AMP)
    gain = (safe_target / peak) if peak > 1e-9 else 0.0

    n = len(centered)
    fade_n = min(n // 2, max(2, int(SAMPLE_RATE * fade_ms / 1000.0)))
    out: list[int] = []
    for i, s in enumerate(centered):
        env = 1.0
        if i < fade_n:
            env = 0.5 * (1.0 - math.cos(math.pi * i / fade_n))
        elif i >= n - fade_n:
            tail = n - 1 - i
            env = 0.5 * (1.0 - math.cos(math.pi * tail / fade_n))
        out.append(_clamp16(s * gain * env))
    return out


def _add_metallic_ping(
    buf: list[float],
    start_s: float,
    freqs: tuple[tuple[float, float, float], ...],
    amp: float,
    rng: random.Random,
    noise_amp: float = 0.25,
    noise_decay: float = 160.0,
    duration_s: float = 0.14,
) -> None:
    i0 = max(0, int(start_s * SAMPLE_RATE))
    i1 = min(len(buf), i0 + int(duration_s * SAMPLE_RATE))
    for i in range(i0, i1):
        dt = (i - i0) / SAMPLE_RATE
        attack = min(1.0, dt / 0.0012)
        val = 0.0
        for freq, weight, decay in freqs:
            val += math.sin(2.0 * math.pi * freq * dt) * weight * math.exp(-decay * dt)
        if noise_amp > 0.0:
            val += rng.uniform(-1.0, 1.0) * noise_amp * math.exp(-noise_decay * dt)
        buf[i] += val * attack * amp


def _synth_relay_click(rng: random.Random) -> list[int]:
    """~0.30 s Strowger relay double-clack + 2-pulse 10 PPS rotary detent ticks."""
    n = int(SAMPLE_RATE * 0.30)
    buf = [rng.uniform(-0.015, 0.015) for _ in range(n)]

    # Electromechanical relay double-clack (pull-in + latch release).
    _add_metallic_ping(
        buf,
        0.010,
        ((1150.0, 0.70, 52.0), (2450.0, 0.45, 78.0), (1780.0, 0.25, 64.0)),
        amp=1.0,
        rng=rng,
        noise_amp=0.55,
        noise_decay=135.0,
        duration_s=0.09,
    )
    _add_metallic_ping(
        buf,
        0.058,
        ((1080.0, 0.65, 58.0), (2380.0, 0.40, 82.0), (1650.0, 0.22, 68.0)),
        amp=0.82,
        rng=rng,
        noise_amp=0.45,
        noise_decay=145.0,
        duration_s=0.08,
    )

    # 2-pulse 10 PPS rotary detent tick (66.7 ms break / 33.3 ms make spacing).
    for pulse in range(2):
        break_t = 0.105 + pulse * 0.100
        make_t = break_t + 0.0667
        _add_metallic_ping(
            buf,
            break_t,
            ((1220.0, 0.55, 68.0), (2520.0, 0.38, 95.0)),
            amp=0.72,
            rng=rng,
            noise_amp=0.50,
            noise_decay=190.0,
            duration_s=0.065,
        )
        _add_metallic_ping(
            buf,
            make_t,
            ((1120.0, 0.45, 72.0), (2350.0, 0.30, 105.0)),
            amp=0.52,
            rng=rng,
            noise_amp=0.35,
            noise_decay=210.0,
            duration_s=0.05,
        )

    processed = apply_telephone_bandpass(apply_soft_clip(buf, drive=1.65))
    return remove_dc_and_normalize(processed, target_peak=24500, fade_ms=4.0)


def _synth_tape_stinger(rng: random.Random) -> list[int]:
    """~1.80 s magnetic hiss + wow (0.8 Hz) / flutter (6.5 Hz) FM + 4 distant 12th-bell strikes."""
    dur = 1.80
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n

    # Cassette hiss bed + mournful capstan-drifting carrier with wow (0.8 Hz) & flutter (6.5 Hz).
    hiss_lp = 0.0
    phase = 0.0
    phase2 = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        white = rng.uniform(-1.0, 1.0)
        hiss_lp = 0.72 * hiss_lp + 0.28 * white
        hiss = (white - hiss_lp * 0.45) * 0.14

        drift = -0.032 * (t / dur)
        wow = 0.038 * math.sin(2.0 * math.pi * 0.8 * t)
        flutter = 0.015 * math.sin(2.0 * math.pi * 6.5 * t)
        freq = 310.0 * (1.0 + drift + wow + flutter)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        phase2 += 2.0 * math.pi * (freq * 1.498) / SAMPLE_RATE

        bed_env = min(1.0, t / 0.08) * (0.62 + 0.38 * math.exp(-0.75 * t))
        drone = (0.30 * math.sin(phase) + 0.13 * math.sin(phase2)) * bed_env
        buf[i] = hiss + drone

    # 4 distant 12th-bell harmonic strikes (fundamental + 2.0x, 2.76x, 4.07x inharmonic partials).
    bell_times = (0.08, 0.50, 0.92, 1.34)
    bell_amps = (0.78, 0.70, 0.64, 0.56)
    bell_base = 415.3
    for start_s, amp in zip(bell_times, bell_amps, strict=True):
        i0 = int(start_s * SAMPLE_RATE)
        strike_len = int(0.55 * SAMPLE_RATE)
        i1 = min(n, i0 + strike_len)
        for i in range(i0, i1):
            dt = (i - i0) / SAMPLE_RATE
            t_abs = i / SAMPLE_RATE
            mod = 1.0 + 0.008 * math.sin(2.0 * math.pi * 0.8 * t_abs) + 0.004 * math.sin(2.0 * math.pi * 6.5 * t_abs)
            f0 = bell_base * mod
            attack = min(1.0, dt / 0.005)
            strike = (
                0.55 * math.sin(2.0 * math.pi * f0 * dt) * math.exp(-4.8 * dt)
                + 0.28 * math.sin(2.0 * math.pi * (2.0 * f0) * dt) * math.exp(-7.2 * dt)
                + 0.20 * math.sin(2.0 * math.pi * (2.76 * f0) * dt) * math.exp(-9.8 * dt)
                + 0.12 * math.sin(2.0 * math.pi * (4.07 * f0) * dt) * math.exp(-13.5 * dt)
            )
            buf[i] += strike * attack * amp

    echoed = apply_delay_echo(buf, delay_ms=112.0, feedback=0.25, mix=0.24)
    processed = apply_telephone_bandpass(apply_soft_clip(echoed, drive=1.75))
    return remove_dc_and_normalize(processed, target_peak=22500, fade_ms=18.0)


def _synth_vault_chime(rng: random.Random) -> list[int]:
    """~1.25 s 3 brass tumbler pin clicks + deadbolt clunk + damped brass chime triad."""
    dur = 1.25
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n

    # 3 staggered brass tumbler pin clicks (rising resonances ~1650/1920/2280 Hz).
    tumblers = ((0.030, 1650.0, 0.58), (0.145, 1920.0, 0.64), (0.265, 2280.0, 0.72))
    for start_s, freq, amp in tumblers:
        _add_metallic_ping(
            buf,
            start_s,
            ((freq, 0.72, 75.0), (freq * 1.48, 0.32, 115.0)),
            amp=amp,
            rng=rng,
            noise_amp=0.45,
            noise_decay=190.0,
            duration_s=0.075,
        )

    # Heavy spring-bolt deadbolt clunk at 0.39 s.
    i0 = int(0.39 * SAMPLE_RATE)
    i1 = min(n, i0 + int(0.14 * SAMPLE_RATE))
    phase = 0.0
    for i in range(i0, i1):
        dt = (i - i0) / SAMPLE_RATE
        freq = 165.0 + 185.0 * math.exp(-32.0 * dt)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        thud = math.sin(phase) * math.exp(-26.0 * dt) * 0.75
        knock = math.sin(2.0 * math.pi * 540.0 * dt) * math.exp(-42.0 * dt) * 0.45
        rattle = rng.uniform(-1.0, 1.0) * math.exp(-75.0 * dt) * 0.35
        buf[i] += thud + knock + rattle

    # Damped brass chime triad (C5 / G5 / C6) with soft 2x/3x shimmer overtones.
    triad = ((0.49, 523.25, 0.56), (0.51, 783.99, 0.42), (0.53, 1046.5, 0.28))
    for start_s, freq, amp in triad:
        i0 = int(start_s * SAMPLE_RATE)
        for i in range(i0, n):
            dt = (i - i0) / SAMPLE_RATE
            attack = min(1.0, dt / 0.008)
            val = (
                math.sin(2.0 * math.pi * freq * dt) * math.exp(-2.8 * dt)
                + 0.22 * math.sin(2.0 * math.pi * (2.0 * freq) * dt) * math.exp(-5.4 * dt)
                + 0.09 * math.sin(2.0 * math.pi * (3.0 * freq) * dt) * math.exp(-8.5 * dt)
            )
            buf[i] += val * attack * amp

    echoed = apply_delay_echo(buf, delay_ms=68.0, feedback=0.18, mix=0.16)
    processed = apply_telephone_bandpass(apply_soft_clip(echoed, drive=1.25))
    return remove_dc_and_normalize(processed, target_peak=22500, fade_ms=10.0)


def _synth_corridor_footsteps(rng: random.Random) -> list[int]:
    """~1.70 s 4 wet-boot footsteps on tiled corridor w/ ~95 ms slapback echo."""
    dur = 1.70
    n = int(SAMPLE_RATE * dur)
    buf = [rng.uniform(-0.012, 0.012) for _ in range(n)]
    scuff_raw = [0.0] * n

    base_times = (0.09, 0.47, 0.85, 1.23)
    tension_arc = (0.68, 0.85, 1.00, 0.84)

    for base_t, level in zip(base_times, tension_arc, strict=True):
        heel_t = base_t + rng.uniform(-0.012, 0.012)
        toe_t = heel_t + 0.088 + rng.uniform(-0.008, 0.008)

        # Heel thud on wet ceramic tile.
        _add_metallic_ping(
            buf,
            heel_t,
            ((310.0, 0.65, 28.0), (470.0, 0.52, 34.0), (880.0, 0.25, 58.0)),
            amp=0.95 * level,
            rng=rng,
            noise_amp=0.45,
            noise_decay=72.0,
            duration_s=0.13,
        )
        # Toe tap shortly after heel strike.
        _add_metallic_ping(
            buf,
            toe_t,
            ((430.0, 0.48, 42.0), (740.0, 0.36, 55.0)),
            amp=0.62 * level,
            rng=rng,
            noise_amp=0.38,
            noise_decay=95.0,
            duration_s=0.09,
        )
        # Wet sole scuff noise burst.
        i0 = max(0, int(heel_t * SAMPLE_RATE))
        i1 = min(n, i0 + int(0.14 * SAMPLE_RATE))
        for i in range(i0, i1):
            dt = (i - i0) / SAMPLE_RATE
            env = math.sin(math.pi * dt / 0.14) ** 1.4
            scuff_raw[i] += rng.uniform(-1.0, 1.0) * env * 0.65 * level

    scuff_bpf = _apply_biquad(scuff_raw, *_biquad_coeffs("bpf", 1850.0, 1.3))
    combined = [buf[i] + scuff_bpf[i] for i in range(n)]

    # Single-tap corridor slapback echo (~95 ms, feedback=0.0).
    echoed = apply_delay_echo(combined, delay_ms=95.0, feedback=0.0, mix=0.30)
    processed = apply_telephone_bandpass(apply_soft_clip(echoed, drive=1.45))
    return remove_dc_and_normalize(processed, target_peak=23500, fade_ms=14.0)


def _synth_trunk_ring(rng: random.Random) -> list[int]:
    """~1.40 s 1994 Indian P&T dual-beat ringback (400/25 Hz AM) + 3-pulse 10 PPS rotary tail."""
    dur = 1.40
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n

    for i in range(n):
        t = i / SAMPLE_RATE
        # Very faint line hiss so silent gap is realistic yet >5x quieter than ring bursts.
        noise_floor = rng.uniform(-0.015, 0.015)

        gate = 0.0
        if 0.0 <= t < 0.40:
            edge = min(1.0, t / 0.008) * min(1.0, (0.40 - t) / 0.008)
            gate = edge
        elif 0.60 <= t < 1.00:
            edge = min(1.0, (t - 0.60) / 0.008) * min(1.0, (1.00 - t) / 0.008)
            gate = edge

        if gate > 0.0:
            carrier = math.sin(2.0 * math.pi * 400.0 * t) + 0.09 * math.sin(2.0 * math.pi * 800.0 * t)
            am = 0.5 + 0.5 * math.sin(2.0 * math.pi * 25.0 * t)
            buf[i] = carrier * am * gate * 0.85 + noise_floor
        else:
            buf[i] = noise_floor

    # 3-pulse 10 PPS rotary pulse click train (66.7% break / 33.3% make).
    for pulse in range(3):
        break_t = 1.04 + pulse * 0.100
        make_t = break_t + 0.0667
        _add_metallic_ping(
            buf,
            break_t,
            ((1280.0, 0.55, 78.0), (2420.0, 0.36, 108.0)),
            amp=0.58,
            rng=rng,
            noise_amp=0.45,
            noise_decay=205.0,
            duration_s=0.055,
        )
        _add_metallic_ping(
            buf,
            make_t,
            ((1140.0, 0.42, 85.0), (2250.0, 0.25, 118.0)),
            amp=0.38,
            rng=rng,
            noise_amp=0.30,
            noise_decay=220.0,
            duration_s=0.045,
        )

    processed = apply_telephone_bandpass(apply_soft_clip(buf, drive=1.3))
    return remove_dc_and_normalize(processed, target_peak=22500, fade_ms=8.0)


def _synth_disclosure_en_hi(rng: random.Random) -> list[int]:
    """~0.42 s soft 1994 switchboard chime (440 Hz -> 660 Hz gentle overlap) + faint line floor."""
    dur = 0.42
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        floor = rng.uniform(-0.012, 0.012)
        env1 = min(1.0, t / 0.010) * math.exp(-7.5 * t)
        note1 = (
            math.sin(2.0 * math.pi * 440.0 * t) * 0.72
            + math.sin(2.0 * math.pi * 880.0 * t) * 0.14
        ) * env1
        note2 = 0.0
        if t >= 0.11:
            dt = t - 0.11
            env2 = min(1.0, dt / 0.010) * math.exp(-6.2 * dt)
            note2 = (
                math.sin(2.0 * math.pi * 660.0 * dt) * 0.70
                + math.sin(2.0 * math.pi * 1320.0 * dt) * 0.12
            ) * env2
        buf[i] = note1 + note2 + floor

    processed = apply_telephone_bandpass(buf)
    return remove_dc_and_normalize(processed, target_peak=19500, fade_ms=10.0)


def _synth_rain_intro(rng: random.Random) -> list[int]:
    """~1.50 s layered monsoon rain (2-pole LP wash + wind swell + glass-pane droplet pings)."""
    dur = 1.50
    n = int(SAMPLE_RATE * dur)
    raw_wash = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    # 2-pole LP pink-ish wash.
    wash_lpf = _biquad_coeffs("lpf", 1450.0, _BUTTERWORTH_Q)
    wash = _apply_biquad(raw_wash, *wash_lpf)

    buf = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        swell = 0.72 + 0.22 * math.sin(2.0 * math.pi * 0.55 * t) + 0.10 * math.sin(2.0 * math.pi * 1.35 * t)
        trunk_bed = rng.uniform(-0.025, 0.025)
        buf[i] = wash[i] * swell * 0.78 + trunk_bed

    # Sparse glass-pane droplet pings.
    for _ in range(14):
        drop_t = rng.uniform(0.05, dur - 0.08)
        drop_f = rng.uniform(1450.0, 2850.0)
        _add_metallic_ping(
            buf,
            drop_t,
            ((drop_f, 0.85, 95.0), (drop_f * 1.32, 0.25, 130.0)),
            amp=rng.uniform(0.18, 0.34),
            rng=rng,
            noise_amp=0.10,
            noise_decay=220.0,
            duration_s=0.06,
        )

    processed = apply_telephone_bandpass(apply_soft_clip(buf, drive=1.2))
    return remove_dc_and_normalize(processed, target_peak=17500, fade_ms=40.0)


def _synth_paper_rustle(rng: random.Random) -> list[int]:
    """~0.50 s two staggered carbon-ledger page-turn sweeps w/ swept cutoff + crinkles."""
    dur = 0.50
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n

    sweeps = ((0.02, 0.27, 900.0, 2550.0, 0.90), (0.21, 0.48, 2350.0, 1050.0, 1.00))
    for t0, t1, f_start, f_end, level in sweeps:
        i0 = int(t0 * SAMPLE_RATE)
        i1 = min(n, int(t1 * SAMPLE_RATE))
        span = max(1, i1 - i0)
        # Chunked biquad bandpass sweep for crisp page-turn character.
        chunk = 160
        for c0 in range(i0, i1, chunk):
            c1 = min(i1, c0 + chunk)
            frac = ((c0 + c1) * 0.5 - i0) / span
            fc = f_start + (f_end - f_start) * frac
            seg = [rng.uniform(-1.0, 1.0) for _ in range(c1 - c0)]
            filt = _apply_biquad(seg, *_biquad_coeffs("bpf", fc, 1.4))
            for k, val in enumerate(filt):
                pos = (c0 + k - i0) / span
                env = math.sin(math.pi * pos) ** 1.6
                buf[c0 + k] += val * env * level

    # Crisp carbon-sheet crinkle impulses.
    for _ in range(18):
        idx = rng.randint(int(0.03 * SAMPLE_RATE), n - 20)
        crinkle_amp = rng.uniform(0.35, 0.78)
        for k in range(12):
            buf[idx + k] += rng.uniform(-1.0, 1.0) * crinkle_amp * math.exp(-0.35 * k)

    processed = apply_telephone_bandpass(buf)
    return remove_dc_and_normalize(processed, target_peak=18000, fade_ms=12.0)


def _synth_line_static(rng: random.Random) -> list[int]:
    """~0.60 s analog trunk static + sparse impulsive crackles + 50/150/250/350 Hz mains hint."""
    dur = 0.60
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        bed = rng.uniform(-0.38, 0.38)
        mains = (
            0.10 * math.sin(2.0 * math.pi * 50.0 * t)
            + 0.08 * math.sin(2.0 * math.pi * 150.0 * t)
            + 0.07 * math.sin(2.0 * math.pi * 250.0 * t)
            + 0.06 * math.sin(2.0 * math.pi * 350.0 * t)
        )
        crackle = 0.0
        if rng.random() < 0.012:
            crackle = rng.choice((-1.0, 1.0)) * rng.uniform(0.55, 1.0)
        buf[i] = bed + mains + crackle

    processed = apply_telephone_bandpass(apply_soft_clip(buf, drive=1.5))
    return remove_dc_and_normalize(processed, target_peak=18500, fade_ms=15.0)


def _synth_battery_warning(rng: random.Random) -> list[int]:
    """~0.65 s dual-pulse dying-cell alert with downward pitch sag (880 -> 825 Hz) + crackle."""
    dur = 0.65
    n = int(SAMPLE_RATE * dur)
    buf = [0.0] * n
    pulses = ((0.03, 0.28), (0.36, 0.61))

    for t0, t1 in pulses:
        i0 = int(t0 * SAMPLE_RATE)
        i1 = min(n, int(t1 * SAMPLE_RATE))
        span_s = max(1e-4, t1 - t0)
        phase = 0.0
        for i in range(i0, i1):
            dt = (i - i0) / SAMPLE_RATE
            frac = dt / span_s
            freq = 880.0 - 55.0 * frac
            phase += 2.0 * math.pi * freq / SAMPLE_RATE
            edge = min(1.0, dt / 0.010) * min(1.0, (span_s - dt) / 0.012)
            tone = math.sin(phase) * 0.78 + math.sin(2.0 * phase) * 0.14
            crackle = rng.uniform(-0.35, 0.35) if rng.random() < 0.06 else 0.0
            buf[i] += (tone + crackle) * edge

    # Very subtle dead-cell noise floor between pulses.
    for i in range(n):
        buf[i] += rng.uniform(-0.018, 0.018)

    processed = apply_telephone_bandpass(apply_soft_clip(buf, drive=1.45))
    return remove_dc_and_normalize(processed, target_peak=20500, fade_ms=10.0)


_SYNTHESIZERS = {
    "relay_click": _synth_relay_click,
    "tape_stinger": _synth_tape_stinger,
    "vault_chime": _synth_vault_chime,
    "corridor_footsteps": _synth_corridor_footsteps,
    "trunk_ring": _synth_trunk_ring,
    "disclosure_en_hi": _synth_disclosure_en_hi,
    "rain_intro": _synth_rain_intro,
    "paper_rustle": _synth_paper_rustle,
    "line_static": _synth_line_static,
    "battery_warning": _synth_battery_warning,
}


def synthesize_cue_samples(cue_name: str) -> list[int]:
    """Synthesize deterministic 8 kHz mono 16-bit PCM samples for an allowlisted cue name."""
    synth = _SYNTHESIZERS.get(cue_name)
    if synth is None:
        raise ValueError(f"Unknown SFX cue: {cue_name}")
    rng = random.Random(_seed_for_cue(cue_name))
    return synth(rng)


def _write_wav(path: Path, samples: list[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def synthesize_cue_wav(cue_name: str, out_path: Path) -> None:
    """Generate a clean, non-clipping 8 kHz Noir foley cue WAV file."""
    samples = synthesize_cue_samples(cue_name)
    _write_wav(out_path, samples)
