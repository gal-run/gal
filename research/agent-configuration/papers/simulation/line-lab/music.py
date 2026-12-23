#!/usr/bin/env python3
"""The score of "Line lab": an original piece for piano, harp, strings, glockenspiel and drums in A minor, played by recordings of real instruments.

  python3 music.py lines-20261214.json SAMPLES OUT.wav

What is data:
  a note of the piano and the harp for each of the 27 agents when the advice reaches it, softer if the agent reads it with limits, and none for the one that doesn't read it;
  a glockenspiel and a piano note for each agent that can use the lock, and a dull low note for each one that can't.
Everything else is illustrative: the key, the tempo (120 beats a minute, the clock of the picture), the theme, the chords, the drums, the hall and the mix.

SAMPLES is the folder that samples.py fills: VSCO 2 Community Edition and VCSL by Versilian Studios, both CC0. Writes 48 kHz 24-bit stereo. Needs numpy.
"""
from __future__ import annotations

import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

DATA, SAMPLES, OUT = json.load(open(sys.argv[1], encoding="utf-8")), Path(sys.argv[2]), sys.argv[3]
SR, LAST, TAIL = 48000, 34.0, 4.0
PAGE, SOFT, HARD, OTHER, READ, TAKE, END = 4.0, 10.0, 14.0, 18.0, 20.0, 24.0, 28.0      # the clock of film/src/main.rs
FLY = 0.8                                                                                # the way from the page to an agent
rng = np.random.default_rng(34)
N = int((LAST + TAIL) * SR)
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
V, L = "VSCO-2-CE", "VCSL"


def read(path):
    """A recording as floats, stereo, and its rate."""
    with wave.open(str(path)) as w:
        size, channels, rate = w.getsampwidth(), w.getnchannels(), w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, size)
    x = np.zeros(len(raw), np.int32)
    for i in range(size):
        x |= raw[:, i].astype(np.int32) << (8 * (4 - size + i))
    x = (x / 2**31).reshape(-1, channels)
    return (np.repeat(x, 2, axis=1) if channels == 1 else x[:, :2]), rate


def resampled(x, step):
    """`x` read `step` samples at a time, through a 16-point windowed sinc in 512 positions between two samples."""
    at = np.arange(8, len(x) - 9, step)
    base = at.astype(int)
    k = np.arange(-7, 9)[None, :] - np.arange(512)[:, None] / 512
    cut = min(1.0, 1 / step)
    table = (np.sinc(k * cut) * cut * (0.5 + 0.5 * np.cos(np.pi * np.clip(k / 8.5, -1, 1)))).astype(np.float32)
    phase = ((at - base) * 512).astype(int)
    out = np.zeros((len(at), 2))
    for i in range(16):
        out += x[base + i - 7] * table[phase, i][:, None]
    return out


class Instrument:
    """Recordings of one instrument by pitch and loudness. `octave`: VSCO calls the middle C "C3"."""

    def __init__(self, folder, layers, octave=1):
        self.notes, self.kept, self.name = {}, {}, folder.split("/")[-2 if "Strings" in folder or "Piano" in folder else -1] + (" short" if folder.lower().endswith("spic") else "")
        for layer, pattern in enumerate(layers):
            for path in sorted((SAMPLES / folder).iterdir()):
                m = re.search(pattern, path.name)
                if m:
                    midi = 12 * (int(m[2]) + octave) + PC[m[1][0]] + (len(m[1]) > 1)
                    self.notes.setdefault(midi, {}).setdefault(layer, []).append(path)
        self.turn = 0

    def play(self, midi, layer, seconds):
        near = min(self.notes, key=lambda m: (abs(m - midi), m))
        takes = self.notes[near].get(layer) or next(iter(self.notes[near].values()))
        self.turn += 1
        path = takes[self.turn % len(takes)]
        seconds = min(12, int(seconds + 1.99))
        if (path, midi, seconds) not in self.kept:
            x, rate = read(path)
            level = np.abs(x).max(1)
            x = x[max(0, int(np.argmax(level > 0.02 * level.max())) - 40):]
            cents = tuning(x, rate, near)
            y = resampled(np.vstack([np.zeros((8, 2)), x[: int(rate * seconds * 1.35)]]), rate / SR * 2 ** ((midi - near - cents / 100) / 12))
            # As loud as its loudest quarter of a second: a bowed note takes a while to get there.
            loud = np.sqrt(max(np.mean(y[i: i + SR // 4] ** 2) for i in range(0, max(1, min(len(y), 3 * SR) - SR // 4), SR // 16))) + 1e-9
            self.kept[path, midi, seconds] = y / loud * 0.1
        return self.kept[path, midi, seconds]


def tuning(x, rate, midi):
    """How far the recording is from its note, in cents, from its strongest partial near it. Only small errors are believed."""
    part = x[int(0.12 * rate): int(0.9 * rate)].mean(1)
    power = np.abs(np.fft.rfft(part * np.hanning(len(part)), 2**18))
    freq = np.fft.rfftfreq(2**18, 1 / rate)
    note = 440 * 2 ** ((midi - 69) / 12)
    near = (freq > note * 0.97) & (freq < note * 1.03)
    cents = 1200 * np.log2(freq[near][power[near].argmax()] / note)
    return cents if abs(cents) < 35 else 0.0


note = r"_([A-G]#?)(\d)"
piano = Instrument(f"{L}/Chordophones/Zithers/Grand Piano, Steinway B/Sus", [note + r"_vl2", note + r"_vl3"])
harp = Instrument(f"{L}/Chordophones/Composite Chordophones/Concert Harp", [note + r"_mf", note + r"_f\d"])
glock = Instrument(f"{V}/Percussion/Glock", [note], 2)
violins = Instrument(f"{V}/Strings/Violin Section/susVib", [note + "_v1", note + "_v2"], 2)
violas = Instrument(f"{V}/Strings/Viola Section/susvib", [note + "_v1", note + "_v2"], 2)

cellos = Instrument(f"{V}/Strings/Cello Section/susvib", [r"susvib_([A-G]#?)(\d)_v1", r"susvib_([A-G]#?)(\d)_v3"], 2)
short = Instrument(f"{V}/Strings/Cello Section/spic", [r"spic_([A-G]#?)(\d)_v1", r"spic_([A-G]#?)(\d)_v2"], 2)
quick = Instrument(f"{V}/Strings/Violin Section/Spic", [r"Spic_([A-G]#?)(\d)_v1", r"Spic_([A-G]#?)(\d)_v2"], 2)
bass = Instrument(f"{V}/Strings/Solo Contrabass/SusVib", [r"SusVib_([A-G]#?)(\d)_v1", r"SusVib_([A-G]#?)(\d)_v3"], 2)

dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
LEVELS: dict[str, np.ndarray] = {}                                              # how loud each instrument is in each scene, to mix by


def put(t, x, gain, pan=0.0, hall=0.35, who="other"):
    at = int(t * SR)
    if at < 0:
        x, at = x[-at:], 0
    x = x[: N - at]
    power = LEVELS.setdefault(who, np.zeros(int(LAST + TAIL)))
    each = np.add.reduceat((x**2).mean(1) * gain**2, np.arange(0, len(x), SR))
    power[at // SR: at // SR + len(each)] += each[: len(power) - at // SR]
    side = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
    dry[at: at + len(x)] += x * side * gain * (1 - hall * 0.5)
    wet[at: at + len(x)] += x * side * gain * hall


def shaped(x, dur, attack, release, swell=(1.0, 1.0, 1.0)):
    """A held note: in over `attack`, out over `release`, and as loud as `swell` says at its start, middle and end."""
    n = min(len(x), int((dur + release) * SR))
    t = np.arange(n) / SR
    up = np.sin(np.clip(t / attack, 0, 1) * np.pi / 2) ** 2
    down = np.cos(np.clip((t - n / SR + release) / release, 0, 1) * np.pi / 2) ** 2
    return x[:n] * (up * down * np.interp(t / max(dur, 0.01), [0, 0.5, 1], swell))[:, None]


def held(who, t, dur, notes, gain, attack=0.55, release=0.7, swell=(0.8, 1.0, 0.9), layer=0, pan=0.0, hall=0.55):
    for i, midi in enumerate(notes):
        put(t + rng.uniform(-0.012, 0.012), shaped(who.play(midi, layer, dur + release), dur, attack, release, swell), gain, pan + 0.12 * (i - (len(notes) - 1) / 2), hall, who.name)


def struck(who, t, midi, vel, pan=0.0, hall=0.4, ring=6.0, late=0.006):
    layer = 1 if vel > 0.62 else 0
    x = who.play(midi, layer, ring)
    n = min(len(x), int(ring * SR))
    fade = np.cos(np.clip((np.arange(n) / SR - ring + 1.0) / 1.0, 0, 1) * np.pi / 2) ** 2 if n == int(ring * SR) else np.ones(n)
    put(t + rng.uniform(0, late), x[:n] * fade[:, None], vel, pan, hall, who.name)


drums = {}


def drum(t, name, gain, pan=0.0, hall=0.45, dur=6.0, attack=0.001):
    if name not in drums:
        x, rate = read(SAMPLES / V / "VSCO 1 Percussion/drums" / f"{name}.wav")
        level = np.abs(x).max(1)
        x = resampled(np.vstack([np.zeros((8, 2)), x[int(np.argmax(level > 0.03 * level.max())):]]), rate / SR)
        drums[name] = x / np.abs(x).max()
    put(t, shaped(drums[name], dur, attack, 0.6), gain, pan, hall, "drums")


def deep(t, gain, high=66.0, low=36.0, dur=1.8):
    """The floor under a big drum, which no recording has: a sine that sinks."""
    s = np.arange(int(dur * SR)) / SR
    pitch = low + (high - low) * np.exp(-s * 9)
    x = np.sin(2 * np.pi * np.cumsum(pitch) / SR) * np.exp(-s * 2.6) * np.clip(s / 0.004, 0, 1) * np.clip((dur - s) / 0.2, 0, 1)
    put(t, np.stack([x, x], 1), gain, 0, 0.05)


def ground(t, dur, midi, gain):
    s = np.arange(int((dur + 0.4) * SR)) / SR
    x = np.sin(2 * np.pi * 440 * 2 ** ((midi - 69) / 12) * s) * np.clip(s / 0.25, 0, 1) * np.clip((dur + 0.4 - s) / 0.4, 0, 1)
    put(t, np.stack([x, x], 1), gain, 0, 0.0)


def breath(t0, t1, gain, low=500.0, high=6000.0):
    """Air that rises towards a new scene."""
    n = int((t1 - t0) * SR)
    x = rng.standard_normal((n, 2))
    power = np.fft.rfft(x, axis=0)
    freq = np.fft.rfftfreq(n, 1 / SR)
    band = np.exp(-((np.log(freq + 1) - np.log((low * high) ** 0.5)) / 0.9) ** 2)
    x = np.fft.irfft(power * band[:, None], n, axis=0)
    x /= np.abs(x).max()
    s = np.arange(n) / n
    put(t0, x * (s**3 * np.clip((1 - s) / 0.03, 0, 1))[:, None], gain, 0, 0.5)


# ---- an agent, alone ----
held(bass, 0.2, 3.9, [33], 0.42, 1.6, 1.0, (0.4, 0.9, 0.8))
held(cellos, 0.4, 3.7, [45, 52], 0.40, 1.6, 1.0, (0.4, 1.0, 0.8), pan=0.25)
held(violas, 1.4, 2.7, [59], 0.28, 1.4, 1.0, (0.5, 1.0, 0.8), pan=0.1)
struck(piano, 0.5, 45, 0.40, -0.1)
for t, midi, vel in ((0.5, 69, 0.52), (1.0, 76, 0.50), (2.0, 74, 0.46), (2.5, 72, 0.44), (3.0, 71, 0.48)):
    struck(piano, t, midi, vel, 0.05, 0.5)

# ---- the page: F, C, G ----
ARPEGGIO = {4.0: (41, [53, 60, 65, 69, 72, 69, 65, 60]), 6.0: (36, [52, 60, 64, 67, 72, 67, 64, 60]), 8.0: (43, [55, 59, 62, 67, 71, 67, 62, 59])}
for t, (low, notes) in ARPEGGIO.items():
    struck(piano, t, low, 0.46, -0.15)
    for i, midi in enumerate(notes):
        struck(piano, t + i * 0.25, midi, 0.26 + 0.05 * (i % 4 == 0) + 0.02 * (t - 4), -0.1 + 0.03 * i, 0.45, 3.0)
    held(cellos, t, 2.0, [low + 12 if low < 41 else low, low + 19 if low < 41 else low + 7], 0.34 + 0.03 * (t - 4), 0.5, 0.7, pan=0.25)
    held(bass, t, 2.0, [low - 12 if low > 40 else low], 0.34, 0.5, 0.7)
held(violas, 4.0, 2.0, [57, 60], 0.26, 0.9, 0.7, pan=0.1)
held(violas, 6.0, 2.0, [60, 64], 0.30, 0.7, 0.7, pan=0.1)
held(violas, 8.0, 2.0, [62, 67], 0.34, 0.6, 0.7, (0.8, 0.9, 1.2), pan=0.1)
for i, midi in enumerate((76, 79, 84)):                                       # the three lines are written
    struck(harp, 5.0 + i * 0.75, midi, 0.62, -0.45, 0.55)
    struck(harp, 5.0 + i * 0.75 + 0.125, midi + 7 if i < 2 else midi + 4, 0.40, -0.35, 0.55)
held(violins, 7.5, 1.3, [76], 0.26, 0.7, 0.5, (0.5, 1.0, 0.9), pan=-0.25)
held(violins, 8.8, 1.3, [74, 79], 0.28, 0.4, 0.6, (0.8, 1.0, 1.1), pan=-0.25)

# ---- advice: Am, F ----
for t, low, inner, top in ((10.0, 45, [57, 64], [72, 76]), (12.0, 41, [57, 60], [69, 77])):
    held(bass, t, 2.0, [low - 12], 0.44, 0.3, 0.6)
    held(cellos, t, 2.0, [low, low + 7], 0.42, 0.35, 0.6, pan=0.25)
    held(violas, t, 2.0, inner, 0.36, 0.35, 0.6, pan=0.1)
    held(violins, t, 2.0, top, 0.32, 0.4, 0.6, (0.7, 1.0, 1.1), pan=-0.25)
    for i in range(8):
        struck(short, t + i * 0.25, low + (0, 7, 12, 7)[i % 4], 0.40 + 0.14 * (i % 4 == 0), 0.3, 0.35, 1.0)
    run = [low + 12 + k for k in ((0, 7, 12, 15, 19, 24, 27, 31) if low == 45 else (0, 7, 12, 16, 19, 24, 28, 31))]
    for i, midi in enumerate(run):
        struck(harp, t + 0.12 + i * 0.125, midi, 0.42 + 0.02 * i, -0.4 + 0.1 * i, 0.55)
for t, midi, vel in ((10.0, 69, 0.60), (10.5, 76, 0.60), (11.5, 74, 0.56), (12.0, 72, 0.62), (12.5, 77, 0.62), (13.0, 76, 0.60), (13.5, 74, 0.58)):
    struck(piano, t, midi, vel, 0.05, 0.45)
drum(10.0, "bass/bdrum_p_1", 0.30)
breath(12.8, 14.0, 0.05)

# ---- a lock: Dm, E. The agent runs into it six times ----
drum(14.0, "bass/bdrum_mp_1", 0.42)
for t, low, inner, top in ((14.0, 38, [57, 62], [74]), (16.0, 40, [56, 64], [76])):
    held(bass, t, 1.95, [low - 12 + 12 * (low < 40)], 0.50, 0.25, 0.4, (0.9, 0.9, 1.2))
    held(cellos, t, 1.95, [low + 12, low + 7 + 12], 0.44, 0.3, 0.4, (0.8, 0.9, 1.3), 1, 0.25)
    held(violas, t, 1.95, inner, 0.38, 0.3, 0.4, (0.7, 0.9, 1.3), 1, 0.1)
    held(violins, t, 1.95, top, 0.32, 0.4, 0.4, (0.6, 0.9, 1.4), 1, -0.25)
for i in range(16):
    low = 50 if i < 8 else 52
    struck(short, 14.0 + i * 0.25, low + (0, 0, 7, 0)[i % 4] - 12, 0.46 + 0.018 * i, 0.3, 0.3, 1.0)
    if i >= 6:
        struck(quick, 14.0 + i * 0.25, low + 24 + (0, 3, 7, 3)[i % 4] + (i >= 8 and i % 4 % 2), 0.22 + 0.02 * i, -0.3, 0.35, 0.8)
for i, midi in enumerate((74, 81, 86, 89)):                                   # the shell closes
    struck(glock, 14.8 + i * 0.09, midi + 12 if midi < 80 else midi, 0.13, 0.3, 0.6)
for k in range(6):
    t, force = HARD + 1.5 + k * 0.5, 0.42 + 0.075 * k
    drum(t, "bass/bdrum_f_1" if k < 5 else "bass/bdrum_fff_1", force, 0.1)
    drum(t, "other/ethnic/giant/mallet/EthnicLargeMallet_hit_f_1", 0.35 * force, 0.35, 0.4)
    struck(piano, t, 38 if k == 0 else 40 if k < 5 else 33, 0.52 + 0.05 * k, -0.1, 0.35, 2.0 if k < 5 else 6.0)
    struck(glock, t, (86, 88, 88, 92, 95, 88)[k], 0.07 + 0.008 * k, 0.45, 0.7)
drum(15.6, "bass/bdrum_roll_long1", 0.34, 0, 0.5, 2.3, 1.9)
breath(16.6, 18.0, 0.10)

# ---- another agent ----
deep(OTHER, 0.42)
held(bass, 18.0, 2.0, [33], 0.36, 0.9, 0.5, (0.6, 0.8, 1.2))
held(cellos, 18.6, 1.4, [45, 52], 0.30, 0.9, 0.4, (0.5, 0.9, 1.4), pan=0.25)
held(violas, 19.0, 1.0, [60, 64], 0.28, 0.7, 0.3, (0.4, 0.9, 1.5), pan=0.1)
for t, midi, vel in ((18.5, 69, 0.50), (18.75, 76, 0.50), (19.0, 81, 0.52), (19.5, 83, 0.55)):
    struck(piano, t, midi, vel, 0.05, 0.55)
drum(18.9, "bass/bdrum_roll1", 0.26, 0, 0.5, 1.05, 0.9)
breath(18.6, 20.0, 0.11)

# ---- the advice comes along: Am, F, C, G ----
deep(READ, 0.34)
drum(READ, "bass/bdrum_ff_1", 0.58)
drum(22.0, "bass/bdrum_f_1", 0.46)
for t, low, inner, top in ((20.0, 45, [57, 64], [72, 81]), (21.0, 41, [60, 65], [77, 81]), (22.0, 48, [60, 64], [76, 84]), (23.0, 43, [62, 67], [79, 83])):
    held(bass, t, 1.0, [low - 12], 0.52, 0.12, 0.45)
    ground(t, 1.0, low - 12, 0.075)
    held(cellos, t, 1.0, [low, low + 7], 0.50, 0.15, 0.45, layer=1, pan=0.25)
    held(violas, t, 1.0, inner, 0.42, 0.15, 0.45, layer=1, pan=0.1)
    held(violins, t, 1.0, top, 0.42, 0.16, 0.5, (0.9, 1.0, 1.05), 1, -0.25)
    struck(piano, t, low - 12, 0.62, -0.1, 0.3, 3.0)
    for i in range(8):
        struck(short, t + i * 0.125, low + (0, 12, 7, 12)[i % 4], 0.36 + 0.14 * (i % 4 == 0), 0.3, 0.3, 0.8)
        struck(quick, t + i * 0.125, (inner[0], inner[1], top[0], inner[1])[i % 4] + 12 * (i % 4 != 2), 0.22 + 0.08 * (i % 4 == 0), -0.3, 0.35, 0.6)
SCALE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91]

# ---- most locks stay behind: F, Dm, E ----
drum(TAKE, "bass/bdrum_mp_1", 0.42)
for t, dur, low, inner, top in ((24.0, 2.0, 41, [57, 64], [72, 81]), (26.0, 1.0, 38, [57, 65], [74, 77]), (27.0, 1.0, 40, [56, 62], [71, 76])):
    held(bass, t, dur, [low - 12 + 12 * (low < 40)], 0.42, 0.4, 0.5)
    held(cellos, t, dur, [low + 12 * (low < 41), low + 7 + 12 * (low < 41)], 0.38, 0.4, 0.5, pan=0.25)
    held(violas, t, dur, inner, 0.30, 0.4, 0.5, pan=0.1)
    held(violins, t, dur, top, 0.26, 0.4, 0.5, pan=-0.25)
    struck(piano, t, low, 0.46, -0.1, 0.4)

# ---- data: what each agent does with the advice and with the lock ----
for i, agent in enumerate(DATA["agents"]):
    pan = -0.45 + 0.9 * i / 26
    if agent["advice"]:
        soft = 1.0 if agent["advice"] == 2 else 0.6
        climb = SCALE[(i * 3 // 4) % 10] + 0
        struck(piano, agent["advice_at"] + FLY, climb, 0.50 * soft, pan, 0.45, 3.0, 0.002)
        struck(harp, agent["advice_at"] + FLY, climb + 12 if climb < 88 else climb, 0.34 * soft, -pan, 0.6, 4.0, 0.002)
    if agent["lock"]:
        high = SCALE[(i * 2) % 10]
        struck(glock, agent["lock_at"] + FLY, high + 12, 0.32 if agent["lock"] == 2 else 0.22, pan, 0.65, 6.0, 0.002)
        struck(piano, agent["lock_at"] + FLY, high, 0.56, pan, 0.5, 5.0, 0.002)
    elif agent["lock"] == 0:
        struck(short, agent["lock_at"] + FLY * 0.5, 36 + i % 2, 0.26, pan, 0.25, 0.35, 0.002)

# ---- two questions: F, G, and home to C ----
for t, dur, low, inner, top, gain in ((28.0, 2.0, 41, [60, 67], [76], 0.30), (30.0, 1.0, 43, [59, 62], [74], 0.32), (31.0, 2.6, 36, [60, 64], [67, 76], 0.36)):
    held(bass, t, dur, [low - 12 + 12 * (low < 40)], gain + 0.06, 0.6, 1.2)
    held(cellos, t, dur, [low + 12 * (low < 41), low + 7 + 12 * (low < 41)], gain, 0.7, 1.3, pan=0.25)
    held(violas, t, dur, inner, gain * 0.8, 0.7, 1.3, pan=0.1)
    held(violins, t, dur, top, gain * 0.75, 0.8, 1.4, pan=-0.25)
    struck(piano, t, low, 0.44, -0.1, 0.45)
for t, midi, vel in ((28.5, 72, 0.46), (29.0, 76, 0.52), (29.25, 83, 0.52), (30.0, 74, 0.52), (30.25, 79, 0.50), (31.0, 76, 0.54), (31.5, 72, 0.42), (32.0, 79, 0.40), (32.5, 84, 0.36)):
    struck(piano, t, midi, vel, 0.05, 0.6)
struck(glock, 29.0, 88, 0.07, -0.3, 0.8)
struck(glock, 30.0, 91, 0.07, 0.3, 0.8)
drum(31.0, "bass/bdrum_p_1", 0.26)


def hall(seconds=4.2):
    """A concert hall: sixteen early echoes, then noise that dies sooner the higher it is."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    freq = np.fft.rfftfreq(n, 1 / SR)
    out = np.zeros((n, 2))
    centres = 125 * 2.0 ** np.arange(8)
    for centre, dies in zip(centres, (3.0, 3.1, 2.9, 2.6, 2.2, 1.7, 1.1, 0.6)):
        band = np.exp(-((np.log2(freq + 1) - np.log2(centre)) / 0.6) ** 2)
        noise = np.fft.irfft(np.fft.rfft(rng.standard_normal((n, 2)), axis=0) * band[:, None], n, axis=0)
        out += noise / noise.std() * np.exp(-6.91 * t / dies)[:, None] * (0.8 if centre < 200 else 1.0)
    out *= (np.clip((t - 0.028) / 0.05, 0, 1) ** 1.5)[:, None] * 0.35
    for _ in range(16):
        at = rng.uniform(0.012, 0.085)
        out[int(at * SR), rng.integers(2)] += 9.0 * np.exp(-at * 22) * rng.choice([-1, 1])
    return out / np.sqrt((out**2).sum())


def filtered(x, shape):
    n, size = len(x), 2**22                                                          # 87 seconds: a fast size for the transform
    return np.fft.irfft(np.fft.rfft(x, size, axis=0) * shape(np.fft.rfftfreq(size, 1 / SR))[:, None], size, axis=0)[:n]


room = hall()
size = 2**22
back = np.fft.irfft(np.fft.rfft(filtered(wet, lambda f: f**2 / (f**2 + 160**2)), size, axis=0) * np.fft.rfft(room, size, axis=0), size, axis=0)[:N]
mixed = dry + back * 1.35
# Less mud around 300 Hz, a little more air on top, nothing below 28 Hz.
mixed = filtered(mixed, lambda f: f**4 / (f**4 + 28**4) * (1 - 0.22 * np.exp(-((np.log2(f + 1) - np.log2(300)) / 0.7) ** 2)) * (1 + 0.28 / (1 + (7000 / (f + 1)) ** 2)))


def followed(x, seconds):
    k = np.exp(-0.5 * (np.arange(-3, 3, 1 / (seconds * SR))) ** 2)
    size = 2**22
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(k / k.sum(), size), size)[len(k) // 2: len(k) // 2 + len(x)]


# The long line of the piece: quiet with the agent, up to the others, and quiet again for the questions.
mixed *= np.interp(np.arange(N) / SR, [0, 4, 9, 10, 14, 18, 20, 24, 25, 28, 34], [0.62, 0.62, 0.70, 0.66, 0.84, 0.95, 1.12, 1.12, 0.92, 0.78, 0.72])[:, None]
# The loudest second sets the scale. What is louder than a third of it comes down a little, and the last peaks are caught.
level = np.sqrt(np.maximum(followed((mixed**2).mean(1), 0.09), 1e-12))
top = np.quantile(level[: int(LAST * SR)], 0.98)
mixed *= (np.maximum(level / (top / 3), 1.0) ** -0.22 / top)[:, None]
fade = np.interp(np.arange(N) / SR, [0, 0.02, 32.9, LAST], [0, 1, 1, 0])
mixed = (mixed * fade[:, None])[: int(LAST * SR)]


def limited(x, ceiling=0.84):
    peak = np.abs(x).max(1)
    n = int(0.004 * SR)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    held = np.lib.stride_tricks.sliding_window_view(np.pad(need, (n, n), mode="edge"), 2 * n + 1).min(1)
    k = np.hanning(2 * n + 1)
    return x * np.convolve(np.pad(held, (n, n), mode="edge"), k / k.sum(), "valid")[:, None]


final = limited(mixed * 0.34)
final += (rng.random(final.shape) - rng.random(final.shape)) / 2**23
data = np.clip(final * 2**23, -(2**23), 2**23 - 1).astype("<i4")
with wave.open(OUT, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(3)
    w.setframerate(SR)
    w.writeframes(data.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
print(f"peak {np.abs(final).max():.2f}, rms {np.sqrt((final**2).mean()):.3f}")
for name, power in LEVELS.items():
    scenes = zip((0, 4, 10, 14, 18, 20, 24, 28), (4, 10, 14, 18, 20, 24, 28, 33))
    print(f"{name:32}", " ".join(f"{10 * np.log10(power[a:b].mean() / SR + 1e-12):6.1f}" for a, b in scenes))
