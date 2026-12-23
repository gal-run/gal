"""The instruments, the hall and the master of the studies' scores. No samples and no recordings: every sound is synthesized here from sine waves and
noise. A score puts its notes on the buses and then calls `save`. Needs numpy.
"""
from __future__ import annotations

import hashlib
import wave

import numpy as np

SR = 48_000
LEN = int(34.0 * SR)                                           # every score is 34 seconds
rng = np.random.default_rng(20261214)


def unit(seed: str) -> float:
    return int(hashlib.sha256(seed.encode()).hexdigest()[:8], 16) / 2**32


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---- buses: stereo float arrays; each has its own send to the hall ----
BUS = {name: np.zeros((2, LEN)) for name in ("organ", "pad", "piano", "bell", "perc", "fx")}
SEND = {"organ": 0.34, "pad": 0.45, "piano": 0.26, "bell": 0.5, "perc": 0.12, "fx": 0.3}


def put(bus: str, t0: float, sig: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
    """Mix a mono signal into a bus at t0 seconds, equal-power panned (-1 left to 1 right)."""
    i = int(round(t0 * SR))
    if i >= LEN or i + len(sig) <= 0:
        return
    j = min(len(sig), LEN - i)
    k = max(0, -i)
    ang = (pan + 1) * np.pi / 4
    BUS[bus][0, i + k:i + j] += sig[k:j] * gain * np.cos(ang)
    BUS[bus][1, i + k:i + j] += sig[k:j] * gain * np.sin(ang)


def tt(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def smoothstep(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---- instruments ----
def organ(midi: float, dur: float, bright: float = 1.0) -> np.ndarray:
    """Additive pipes: a principal, octaves, a fifth and a thin mixture, a slow tremulant, a breath of chiff."""
    f = hz(midi)
    rel = 0.55
    t = tt(dur + rel)
    draw = [(0.5, 0.35), (1, 1.0), (2, 0.62), (3, 0.34 * bright), (4, 0.36 * bright), (6, 0.18 * bright),
            (8, 0.12 * bright), (10, 0.05 * bright)]
    sig = np.zeros_like(t)
    drift = 1 + 0.0006 * np.sin(2 * np.pi * 0.17 * t + unit(f"d{midi}") * 6.28)
    for ratio, amp in draw:
        if f * ratio < SR / 2 - 500:
            sig += amp * np.sin(2 * np.pi * f * ratio * t * drift)
    sig *= 1 + 0.045 * np.sin(2 * np.pi * 5.1 * t)                       # tremulant
    env = smoothstep(t / 0.09) * np.where(t < dur, 1.0, np.exp(-(t - dur) / (rel / 4)))
    chiff = rng.standard_normal(len(t)) * np.exp(-t / 0.012) * 0.12
    return (sig * env + chiff) * 0.16


def strings(midi: float, dur: float, attack: float, open_by: float) -> np.ndarray:
    """Seven slightly detuned sawtooth voices; the filter opens from dark to bright over `open_by` seconds."""
    f = hz(midi)
    rel = 1.2
    t = tt(dur + rel)
    out = np.zeros_like(t)
    for cents in (-13, -8, -3, 0, 3, 8, 13):
        ff = f * 2 ** (cents / 1200)
        dark, light = np.zeros_like(t), np.zeros_like(t)
        for h in range(1, 18):
            if ff * h > SR / 2 - 500:
                break
            ph = 2 * np.pi * ff * h * t + unit(f"{midi}{cents}{h}") * 6.28
            dark += np.sin(ph) / h ** 2.0
            light += np.sin(ph) / h ** 1.05
        out += dark * (1 - smoothstep(t / open_by)) + light * smoothstep(t / open_by) * 0.55
    env = smoothstep(t / attack) * np.where(t < dur, 1.0, np.exp(-(t - dur) / (rel / 4)))
    return out * env * 0.045 * (1 + 0.12 * np.sin(2 * np.pi * 5.8 * t))


def piano(midi: float, vel: float, dur: float = 2.6) -> np.ndarray:
    """A struck string: partials that stretch a little and die at their own rates; harder blows are brighter."""
    f = hz(midi)
    t = tt(dur)
    out = np.zeros_like(t)
    tau0 = 2.2 * (1.5 - 0.7 * (midi - 36) / 60)
    for h in range(1, 12):
        fh = f * h * np.sqrt(1 + 0.0004 * h * h)
        if fh > SR / 2 - 500:
            break
        a = (1.0 / h ** (1.25 - 0.5 * vel)) * (1 if h < 7 else 0.7)
        out += a * np.sin(2 * np.pi * fh * t) * np.exp(-t / (tau0 / (1 + 0.55 * (h - 1))))
    thump = rng.standard_normal(len(t)) * np.exp(-t / 0.006) * 0.05 * vel
    return (out * smoothstep(t / 0.003) + thump) * 0.19 * vel


def bell(midi: float, vel: float = 1.0) -> np.ndarray:
    f = hz(midi)
    t = tt(3.2)
    out = np.zeros_like(t)
    for ratio, amp, tau in ((1, 1.0, 1.7), (2.76, 0.45, 0.8), (5.4, 0.22, 0.4), (8.93, 0.1, 0.2)):
        if f * ratio < SR / 2 - 500:
            out += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / tau)
    return out * smoothstep(t / 0.002) * 0.15 * vel


def kick(vel: float = 1.0) -> np.ndarray:
    t = tt(0.6)
    ph = 2 * np.pi * np.cumsum(46 + 90 * np.exp(-t / 0.035)) / SR
    return (np.sin(ph) * np.exp(-t / 0.22) + 0.25 * rng.standard_normal(len(t)) * np.exp(-t / 0.004)) * 0.9 * vel


def taiko(vel: float = 1.0) -> np.ndarray:
    t = tt(2.2)
    ph = 2 * np.pi * np.cumsum(58 + 26 * np.exp(-t / 0.09)) / SR
    body = np.sin(ph) * np.exp(-t / 0.55)
    skin = np.sin(2 * np.pi * 112 * t) * np.exp(-t / 0.16) * 0.35
    snap = rng.standard_normal(len(t)) * np.exp(-t / 0.012) * 0.3
    return (body + skin + snap) * 0.8 * vel


def boom() -> np.ndarray:
    t = tt(5.0)
    ph = 2 * np.pi * np.cumsum(34 + 70 * np.exp(-t / 0.5)) / SR
    return np.sin(ph) * np.exp(-t / 1.6) * 1.1


def lowpass_blocks(x: np.ndarray, cutoffs: np.ndarray, block: int = 512) -> np.ndarray:
    """One-pole low-pass with a cutoff that changes block by block (for risers and swells)."""
    y = np.empty_like(x)
    state = 0.0
    for b in range(0, len(x), block):
        c = cutoffs[min(b // block, len(cutoffs) - 1)]
        a = 1 - np.exp(-2 * np.pi * c / SR)
        seg = x[b:b + block]
        out = np.empty_like(seg)
        for i, v in enumerate(seg):
            state += a * (v - state)
            out[i] = state
        y[b:b + block] = out
    return y


def riser(dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    blocks = np.geomspace(250, 9000, n // 512 + 2)
    sig = lowpass_blocks(noise, blocks)
    hp = sig - lowpass_blocks(sig, np.full(n // 512 + 2, 1200.0))
    return (hp * (t / dur) ** 2.2) * 0.9


def bed(prog: list, chords: dict, level, first: float, drop: float) -> None:
    """The chords under a score, one for each bar of two seconds: the organ throughout, strings from the third bar, and the piano's figure from `first`."""
    bar_s, beat_s = 2.0, 0.5
    for bar, name in enumerate(prog):
        t0, (pedal, tones) = bar * bar_s, chords[name]
        after, loud = t0 >= drop, level(t0)
        put("organ", t0, organ(pedal, bar_s + 0.1, 0.5) * (2.0 if after else 1.5) * (0.65 + 0.35 * loud))
        put("organ", t0, organ(pedal + 12, bar_s + 0.1, 0.6) * 0.8 * loud)
        for midi in tones[1:] if after else tones[1:4] if t0 >= first else tones[2:4]:
            put("organ", t0, organ(midi, bar_s + 0.1, 1.0 if after else 0.8) * loud * (1.0 if after else 0.7), -0.15 if midi % 2 else 0.15)
        if after:
            for midi in tones[2:5]:
                put("organ", t0, organ(midi + 12, bar_s + 0.1, 1.3) * 0.7 * loud, 0.3 if midi % 2 else -0.3)
        if t0 >= 6:
            gain = level(t0) if after else 0.2 + 0.6 * (t0 - 6) / (drop - 6)
            for midi in tones[2:4] if t0 >= 30 else tones[2:5]:
                for up, g in ((0, 1.0), (12, 0.55)):
                    put("pad", t0, strings(midi + up, bar_s + 0.15, 0.35 if after else 1.6, 0.8 if after else 2.4), 0.0, gain * g)
        if first <= t0 < 32:                                       # the arpeggio: eighths, then sixteenths an octave up
            climb = [tones[2], tones[3], tones[4], tones[2] + 12, tones[3] + 12, tones[4] + 12]
            figure, step = [0, 1, 2, 1, 2, 3, 2, 4] * (2 if after else 1), beat_s / (4 if after else 2)
            vel = (0.9 if after else 0.24 + 0.42 * (t0 - first) / (drop - first)) * (1 if t0 < 28 else max(0.0, 1 - (t0 - 28) / 6))
            for n, i in enumerate(figure):
                put("piano", t0 + n * step, piano(climb[i] + (12 if after else 0), min(1.0, vel * (1.0 if n % 3 == 0 else 0.78) * (0.9 + 0.2 * unit(f"{bar}{n}")))), (n % 6 - 2.5) * 0.12)


# ---- the hall: one long, dark, wide impulse response, convolved by FFT ----
def hall(seconds: float = 6.8) -> np.ndarray:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((2, n))
    for c in range(2):
        noise = rng.standard_normal(n)
        spec = np.fft.rfft(noise)
        f = np.fft.rfftfreq(n, 1 / SR)
        bands = []
        for lo, hi, rt in ((20, 400, 7.5), (400, 3000, 5.2), (3000, 12000, 2.6)):
            m = ((f >= lo) & (f < hi)).astype(float)
            m = np.convolve(m, np.hanning(41) / np.hanning(41).sum(), mode="same")
            band = np.fft.irfft(spec * m, n) * np.exp(-6.9 * t / rt)
            bands.append(band)
        ir[c] = sum(bands)
    pre = int(0.035 * SR)
    ir = np.roll(ir, pre, axis=1)
    ir[:, :pre] = 0
    ir *= smoothstep(t / 0.02)
    for d, g in ((0.011, 0.5), (0.019, 0.35), (0.027, 0.3), (0.041, 0.22)):  # early reflections
        i = int(d * SR) + pre
        ir[0, i] += g
        ir[1, i + 37] += g * 0.9
    return ir / np.sqrt((ir ** 2).sum(axis=1).max())


def save(path: str) -> None:
    """Send the buses through the hall, set the level and write 48 kHz 16-bit stereo."""
    ir = hall()
    n_fft = 1 << int(np.ceil(np.log2(LEN + ir.shape[1])))
    spectra = [np.fft.rfft(ir[c], n_fft) for c in range(2)]
    wet = np.zeros((2, LEN))
    dry = np.zeros((2, LEN))
    for name, bus in BUS.items():
        dry += bus
        mono = bus.mean(axis=0) * SEND[name]
        spec = np.fft.rfft(mono, n_fft)
        for c in range(2):
            wet[c] += np.fft.irfft(spec * spectra[c], n_fft)[:LEN] * 0.55
    mix = dry * 0.9 + wet * 1.0

    # master: a gentle saturation, a short fade in and a long fade out, and a level that leaves headroom
    mix = np.tanh(mix * 0.95) / np.tanh(0.95)
    fade = np.ones(LEN)
    fade[:int(0.25 * SR)] = np.linspace(0, 1, int(0.25 * SR))
    fade[-int(1.6 * SR):] = np.linspace(1, 0, int(1.6 * SR)) ** 1.5
    mix *= fade
    mix *= 0.89 / np.abs(mix).max()
    pcm = (mix.T * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"wrote {path}: {LEN / SR:.0f} s, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, rms {20 * np.log10(np.sqrt((mix ** 2).mean())):.1f} dBFS")
