"""The music of simulation "Layer lab", made from the same data and timing as the picture (no samples, no loops).

  python music.py AGENTS OVERLAY OUT.wav

What is data and what is not:
  data          one plucked note when each agent is scanned, on the left with the guidance: its pitch is the tone of
                the chord sounding then numbered by how many open standards the agent supports (0 to 4: the chord's
                four notes, then its root an octave up), an octave up again if the agent names an instruction file of
                its own. A bell on the right for the settings path the agent names: the 25 paths take the 25
                notes of A minor pentatonic over five octaves, one each, in an order set by a hash of the name, so the
                paths scatter across the range; the two agents that give the same bare name ring the same note. The
                closing wave rings every agent's bell again, in the order of the picture.
  illustrative  the beat (120 BPM, the scan's own clock), the chords (A minor, F, C, G, a bar each), the kick, hats
                and pad building through the scan, the 1.5 s break and riser before the closing wave, the low hit and
                cymbal that open it, the timbres and the mix.

Writes 48 kHz 16-bit stereo. Needs numpy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import wave
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser(prog="music.py")
ap.add_argument("agents")
ap.add_argument("overlay")
ap.add_argument("out")
ARGS = ap.parse_args()
AG = json.load(open(ARGS.agents, encoding="utf-8"))["agents"]
OV = json.load(open(ARGS.overlay, encoding="utf-8"))
SR = 48_000
DUR = OV["duration"]
BEAT = OV["beat"]
n = int(SR * DUR)
L = np.zeros(n)
R = np.zeros(n)
rng = np.random.default_rng(1)
A = 110.0
PENTA = [0, 3, 5, 7, 10]            # A minor pentatonic, semitones above A


def hz(semitones: float) -> float:
    return A * 2 ** (semitones / 12)


def place(sig: np.ndarray, t: float, pan: float, gain: float) -> None:
    """Add a mono signal at time t; pan -1 (left) to 1 (right), equal power."""
    i = int(round(t * SR))
    if i >= n:
        return
    if i < 0:                          # a sound that starts before the video: keep the part inside it
        sig, i = sig[-i:], 0
    s = sig[: n - i] * gain
    L[i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4)
    R[i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4)


def pluck(f: float, length: float = 1.2) -> np.ndarray:
    """A Karplus-Strong string, excited with smoothed noise so it starts warm rather than with a hiss. Its loop of p
    samples plus the averaging filter's half sample sounds at SR / (p + 0.5); the result is resampled to f exactly."""
    p = max(int(SR / f), 2)
    sounding = SR / (p + 0.5)
    m = int(SR * length * f / sounding) + 2
    buf = rng.uniform(-1, 1, p)
    for _ in range(4):
        buf = np.convolve(np.concatenate((buf[-1:], buf, buf[:1])), [0.25, 0.5, 0.25], mode="valid")
    buf -= buf.mean()
    buf /= np.max(np.abs(buf))
    out = np.empty(m)
    for i in range(m):
        out[i] = buf[i % p]
        buf[i % p] = 0.4985 * (buf[i % p] + buf[(i + 1) % p])
    n_out = int(SR * length)
    tuned = np.interp(np.arange(n_out) * f / sounding, np.arange(m), out)
    return tuned * np.exp(-np.linspace(0, 3.0, n_out))


def bell(f: float, length: float = 0.9) -> np.ndarray:
    """A small FM bell."""
    t = np.arange(int(SR * length)) / SR
    env = np.exp(-t * 7.0)
    return np.sin(2 * np.pi * f * t + 1.3 * env * np.sin(2 * np.pi * f * 3.5 * t)) * env


def kick() -> np.ndarray:
    t = np.arange(int(SR * 0.35)) / SR
    f = 42 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat() -> np.ndarray:
    t = np.arange(int(SR * 0.05)) / SR
    x = rng.uniform(-1, 1, len(t))
    x = np.diff(x, prepend=0.0)          # a crude high-pass
    return x * np.exp(-t * 90)


def unit(seed: str) -> float:
    return int(hashlib.sha256(seed.encode()).hexdigest()[:8], 16) / 2**32


# ---- the bed, on the scan's own clock: a pad through the chords, kick on the beat, hats on the off-beat, building
# through the scan; a 1.5 s break with a riser before the closing wave (the data plucks go on), then a low hit, a
# cymbal and double-time hats under it ----
c0, c1 = OV["controls"]
BREAK = 1.5
t = np.arange(n) / SR
beats = OV["scan"][0] + BEAT * np.arange(-1, int(DUR / BEAT) + 2)
breaking = (t >= c0 - BREAK) & (t < c0)


def build(x):
    """The bed's level: rising from 0.45 to 1 through the scan, silent in the break (with 0.1 s fades), 1 after."""
    x = np.asarray(x, dtype=float)
    rise = 0.45 + 0.55 * np.clip(x / (c0 - BREAK), 0, 1)
    out = rise * np.clip((c0 - BREAK - x) / 0.1, 0, 1)
    return np.where(x >= c0, np.clip((x - c0) / 0.02, 0, 1), out)
CHORDS = [(0, 7, 15, 19), (-4, 3, 12, 15), (3, 10, 15, 19), (-2, 5, 10, 17)]  # Am, F, C, G (no third), from A1
open_ = 0.35 + 0.65 * np.clip(t / DUR, 0, 1) ** 1.5
open_ = np.where(breaking, 0.15, np.where(t >= c0, 1.0, open_))
pad = np.zeros(n)
bar = 4 * BEAT
for j, b0 in enumerate(OV["scan"][0] + bar * np.arange(-1, int(DUR / bar) + 2), start=-1):
    env = np.clip((t - b0) / 0.15, 0, 1) * np.clip((b0 + bar + 0.15 - t) / 0.15, 0, 1)
    if not env.any():
        continue
    for v, semis in enumerate(CHORDS[j % 4]):
        for h in range(1, 9):
            w = (1 / h) * np.exp(-(h - 1) / (1.2 + 5 * open_))
            pad += env * w * np.sin(2 * np.pi * hz(semis - 12 + 0.08 * (v - 1.5)) * h * t + unit(f"{v}/{h}") * 6.28)
pad *= 0.05 * (0.85 + 0.15 * np.sin(2 * np.pi * t / 4)) * build(t)
duck = np.ones(n)
for b in beats:
    if c0 - BREAK <= b < c0:
        continue                       # the break: no kick, no hats
    i = int(round(b * SR))
    if 0 <= i < n:
        m = min(int(0.25 * SR), n - i)
        duck[i:i + m] = 1 - 0.45 * np.exp(-np.arange(m) / SR * 14)
    place(kick(), b, 0.0, 0.42 * float(build(b)))
    place(hat(), b + BEAT / 2, 0.35, 0.12 * float(build(b)))
    if b >= c0:                        # double time under the wave
        place(hat(), b + BEAT / 4, -0.35, 0.07)
        place(hat(), b + 3 * BEAT / 4, -0.35, 0.07)
L += pad * duck
R += pad * duck
i0, i1 = int((c0 - BREAK) * SR), int(c0 * SR)
rise = np.convolve(rng.uniform(-1, 1, i1 - i0), np.ones(24) / 24, mode="same") * np.linspace(0, 1, i1 - i0) ** 2
L[i0:i1] += 0.12 * rise
R[i0:i1] += 0.12 * rise
ht = np.arange(int(1.4 * SR)) / SR
place(np.sin(2 * np.pi * 55.0 * ht) * np.exp(-ht * 2.6) * np.clip(ht / 0.004, 0, 1), c0, 0.0, 0.9)   # the low hit
ct = np.arange(int(1.8 * SR)) / SR
for pan in (-0.4, 0.4):                # a cymbal: high-passed noise, a little different on each side
    place(np.diff(rng.uniform(-1, 1, len(ct) + 1)) * np.exp(-ct * 2.4), c0, pan, 0.16)

# ---- the data: a pluck per agent (left), a bell per settings path (right) ----
paths = sorted({p for a in AG for p in a["settings"]}, key=unit)
note = {p: PENTA[i % 5] + 12 * (i // 5) for i, p in enumerate(paths)}  # A2 up to G7, one note per path
for k, a in enumerate(AG):
    ts = OV["scan"][k]
    stds = len(a["standards"])
    own = any(f != "AGENTS.md" for f in a["instruction"])
    chord = CHORDS[int(np.floor((ts - OV["scan"][0]) / bar)) % 4]
    tones = list(chord) + [chord[0] + 12]
    place(pluck(hz(tones[min(stds, 4)] + 12 * own)), ts, -0.55, 0.32)
    for p in a["settings"]:
        place(bell(hz(note[p])), ts + 0.02, 0.6, 0.16)
        place(bell(hz(note[p])), OV["wave"][k], 0.6, 0.2)

# ---- a short room, a soft limiter, and short fades at both ends so a loop does not click ----
ir_t = np.arange(int(SR * 0.9)) / SR
for ch in (L, R):
    ir = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 6.0)
    ir[0] = 0
    wet = np.fft.irfft(np.fft.rfft(ch, 2 * n) * np.fft.rfft(ir, 2 * n))[:n]
    ch += 0.004 * wet
mixd = np.stack([L, R], axis=1)
mixd = np.tanh(1.8 * mixd)
mixd /= np.max(np.abs(mixd)) / 0.89
mixd[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
mixd[:int(0.005 * SR)] *= np.linspace(0, 1, int(0.005 * SR))[:, None]   # and in at the start: no click on a loop
with wave.open(str(Path(ARGS.out)), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mixd * 32767).astype("<i2").tobytes())
print(ARGS.out)
