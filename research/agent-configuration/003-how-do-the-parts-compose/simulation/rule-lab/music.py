#!/usr/bin/env python3
"""The score of "Rule lab": an original piece for pipe organ, piano, strings and drums in A minor, made from the same data and clock as the picture. No
samples and no recordings: every sound is synthesized here from sine waves and noise. The instruments are those of question 002's "Parts lab".

  python3 music.py runs-20261214.json OUT.wav

What is data:
  a tick and a piano note for each of the ten added rules, the note's height the place where the rule lands;
  a bell each time the agents decide while every deny holds; from the rule that undoes the deny under an order, a low, slightly detuned note instead;
  after the drop, two voices for the 10,000 runs: one stays on its note while the strictest rule holds them all, the other falls with the share that still
  holds when the order decides.
Everything else is illustrative: the key, the tempo (120 beats a minute), the chords, the figures, the drums, the hall and the mix.

Writes 48 kHz 16-bit stereo. Needs numpy.
"""
from __future__ import annotations

import hashlib
import json
import sys
import wave

import numpy as np

DATA = json.load(open(sys.argv[1], encoding="utf-8"))
SR = 48_000
DURATION, BEAT, BAR = 34.0, 0.5, 2.0
FIRST, DECIDES, DROP, COUNT = 4.0, 0.8, 16.0, 17.0             # the clock of scene.js
LEN = int(DURATION * SR)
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


# ---- the piece: A minor, bars of 2 s ----
CHORDS = {                                                     # pedal, chord tones as MIDI
    "Am9": (33, [45, 52, 57, 60, 64, 71]), "Am": (33, [45, 52, 57, 60, 64, 69]), "Fmaj7": (29, [41, 48, 53, 57, 60, 64]),
    "C": (36, [36, 48, 55, 60, 64, 67]), "G": (31, [43, 50, 55, 59, 62, 67]), "Dm/F": (29, [41, 50, 53, 57, 62, 65]), "E": (28, [40, 47, 52, 56, 59, 64]),
}
PROG = ["Am9", "Am9", "Am", "Dm/F", "Fmaj7", "Dm/F", "Am", "E", "Am9", "Fmaj7", "C", "G", "Fmaj7", "C", "G", "Fmaj7", "Am9"]
PENT = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91]                      # A minor pentatonic
assert len(PROG) * BAR == DURATION


def level(t: float) -> float:
    """Hushed for the question, building while rules are added, full at the drop, thinning at the end."""
    return 0.4 if t < FIRST else 0.4 + 0.35 * (t - FIRST) / (DROP - FIRST) if t < DROP else 1.0 if t < 26 else 1 - 0.5 * (t - 26) / 8


for midi, t0, pan, gain in ((57, 0.6, -0.2, 0.55), (64, 0.9, 0.2, 0.5), (69, 1.4, 0.0, 0.35)):
    put("pad", t0, strings(midi, 4.6 - t0, 2.4, 3.5), pan, gain)

for bar, name in enumerate(PROG):
    t0, (pedal, tones) = bar * BAR, CHORDS[name]
    after, L = t0 >= DROP, level(t0)
    put("organ", t0, organ(pedal, BAR + 0.1, 0.5) * (2.0 if after else 1.5) * (0.65 + 0.35 * L))
    put("organ", t0, organ(pedal + 12, BAR + 0.1, 0.6) * 0.8 * L)
    for midi in tones[1:] if after else tones[1:4] if t0 >= FIRST else tones[2:4]:
        put("organ", t0, organ(midi, BAR + 0.1, 1.0 if after else 0.8) * L * (1.0 if after else 0.7), -0.15 if midi % 2 else 0.15)
    if after:
        for midi in tones[2:5]:
            put("organ", t0, organ(midi + 12, BAR + 0.1, 1.3) * 0.7 * L, 0.3 if midi % 2 else -0.3)
    if t0 >= 6:
        gain = level(t0) if after else 0.2 + 0.6 * (t0 - 6) / (DROP - 6)
        for midi in tones[2:4] if t0 >= 30 else tones[2:5]:
            for up, g in ((0, 1.0), (12, 0.55)):
                put("pad", t0, strings(midi + up, BAR + 0.15, 0.35 if after else 1.6, 0.8 if after else 2.4), 0.0, gain * g)
    if FIRST <= t0 < 32:                                       # the arpeggio: eighths, then sixteenths an octave up
        climb = [tones[2], tones[3], tones[4], tones[2] + 12, tones[3] + 12, tones[4] + 12]
        figure, step = [0, 1, 2, 1, 2, 3, 2, 4] * (2 if after else 1), BEAT / (4 if after else 2)
        vel = (0.9 if after else 0.24 + 0.42 * (t0 - FIRST) / (DROP - FIRST)) * (1 if t0 < 28 else max(0.0, 1 - (t0 - 28) / 6))
        for n, i in enumerate(figure):
            put("piano", t0 + n * step, piano(climb[i] + (12 if after else 0), min(1.0, vel * (1.0 if n % 3 == 0 else 0.78) * (0.9 + 0.2 * unit(f"{bar}{n}")))), (n % 6 - 2.5) * 0.12)

# data: the added rules, and what the agents that go by an order decide after each
under_order = next(a["holds"] for a in DATA["agents"] if a["law"] == "order")
for k in range(DATA["added"]):
    t, place = FIRST + k, DATA["places"][k + 1]
    put("fx", t, np.sin(2 * np.pi * 1500 * tt(0.04)) * np.exp(-tt(0.04) / 0.007) * 0.1, -0.4 if k % 2 else 0.4)
    put("piano", t + 0.4, piano(PENT[int(place * 14.99)], 0.9, 2.0), place * 1.2 - 0.6)
    if under_order[k + 1]:
        put("bell", t + DECIDES, bell(81, 0.9), 0.0)
    else:
        first = under_order[k]
        for cents in (-14, 0, 17):
            put("piano", t + DECIDES, piano(33 + cents / 100, 1.0, 3.0), 0.0, 0.8 if first else 0.42)
        if first:
            put("perc", t + DECIDES, boom(), 0, 0.6)
            put("perc", t + DECIDES, taiko(1.0), 0, 0.7)

put("fx", DROP - 3, riser(3.0), 0.0, 0.55)
for k in range(8):
    put("perc", DROP - 2 + k * 0.25, taiko(0.45 + 0.07 * k), 0, 0.6)
for sound, gain in ((boom(), 0.95), (kick(1.0), 0.9), (taiko(1.0), 0.8)):
    put("perc", DROP, sound, 0, gain)
for beat in range(int(DROP / BEAT), int(30 / BEAT)):
    t, b = beat * BEAT, beat % 4
    if t < 26 and b in (0, 2):
        put("perc", t, kick(0.8), 0, 0.85)
    if t < 26 and b == 3:
        put("perc", t + 0.25, taiko(0.55), 0, 0.5)
    if t >= 26 and b == 0:
        put("perc", t, taiko(0.55), 0, 0.5)

# data: the 10,000 runs, one step a beat; the left voice stays, the right one falls with the share that still holds
hold = DATA["many"]["order"]["hold"]
for n in range(DATA["added"] + 1):
    t = COUNT + (n - 1) * BEAT if n else COUNT - BEAT
    put("bell", t, bell(88, 0.8), -0.5)
    put("piano", t, piano(PENT[round(hold[n] / DATA["runs"] * 14)], 1.0, 1.8), 0.5)
    put("bell", t, bell(PENT[round(hold[n] / DATA["runs"] * 14)] + 12, 0.6), 0.5)
put("bell", 24.2, bell(81, 1.0), 0.0)
put("bell", 24.45, bell(88, 0.8), 0.2)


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


IR = hall()
n_fft = 1 << int(np.ceil(np.log2(LEN + IR.shape[1])))
IRF = [np.fft.rfft(IR[c], n_fft) for c in range(2)]
wet = np.zeros((2, LEN))
dry = np.zeros((2, LEN))
for name, bus in BUS.items():
    dry += bus
    mono = bus.mean(axis=0) * SEND[name]
    spec = np.fft.rfft(mono, n_fft)
    for c in range(2):
        wet[c] += np.fft.irfft(spec * IRF[c], n_fft)[:LEN] * 0.55
mix = dry * 0.9 + wet * 1.0

# master: a gentle saturation, a short fade in and a long fade out, and a level that leaves headroom
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = np.ones(LEN)
fade[:int(0.25 * SR)] = np.linspace(0, 1, int(0.25 * SR))
fade[-int(1.6 * SR):] = np.linspace(1, 0, int(1.6 * SR)) ** 1.5
mix *= fade
mix *= 0.89 / np.abs(mix).max()
pcm = (mix.T * 32767).astype("<i2")
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"wrote {sys.argv[2]}: {DURATION:.0f} s, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, rms {20 * np.log10(np.sqrt((mix ** 2).mean())):.1f} dBFS")
