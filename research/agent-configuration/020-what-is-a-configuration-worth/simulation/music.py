#!/usr/bin/env python3
"""The score of "Bit lab": an original piece for piano, harp, strings, glockenspiel and drums in A minor, played by recordings of real instruments.

  python3 music.py SAMPLES OUT.wav

What is data: ten strings hold a chord of ten notes. Each fact that arrives takes one away, until the note of the wanted decision is left alone. The second time three facts are lost, so three
notes stay beside it and the chord doesn't resolve. The agent picks eight times: seven dull notes and one clear. 179 of 738 notes of the projects are dull. Everything else is illustrative.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "../../papers/simulation/line-lab"))
from orchestra import *                                                        # noqa: E402
from orchestra import LEVELS                                                   # noqa: E402

SAMPLES, OUT = sys.argv[1], sys.argv[2]
REAL = json.loads((HERE / "../../014-how-does-it-reach-everyone/data/arrives-20261223.json").read_text())["all"]["a team with both agents misses something"]
MANY, FACTS, AGAIN, SECOND, PICK, REAL_AT, LOSE, LAW, LAST = 5.0, 11.0, 23.0, 26.0, 34.0, 42.0, 45.0, 50.0, 60.0      # the clock of words.py
ARRIVES = [1, 1, 0, 1, 1, 0, 1, 1, 0, 1]
HOME = 69                                                                      # the note of the wanted decision
CROWD = [33, 88, 47, 83, 40, 53, 77, 64, 71, 45]                               # fact k takes away note k
begin(SAMPLES, LAST, 20)
rng = np.random.default_rng(1024)


def voice(midi):
    return bass if midi < 40 else cellos if midi < 54 else violas if midi < 66 else violins


def crowd(start, ends, gain, swell=(0.6, 1.0, 1.0)):
    """The ten notes and the wanted one, each held until its fact arrives, bowed again every three seconds."""
    for k, (midi, end) in enumerate(zip([*CROWD, HOME], ends)):
        t = start + 0.13 * k
        while t < end - 0.05:
            dur = min(3.0, end - t)
            held(voice(midi), t, dur, [midi], gain * (1.25 if midi == HOME else 1.0), 0.8, 0.35 if t + dur >= end - 0.01 else 0.9, swell, pan=(-0.35 + 0.07 * k), hall=0.6)
            t += dur


# ---- you know what you want ----
for t, vel in ((0.6, 0.50), (1.6, 0.44), (2.6, 0.48), (3.6, 0.42)):
    struck(piano, t, HOME, vel, 0.0, 0.6)
struck(glock, 0.62, HOME + 12, 0.08, 0.2, 0.8)
struck(piano, 2.6, 45, 0.34, -0.1, 0.5)
struck(piano, 4.1, 76, 0.36, 0.1, 0.6)
breath(3.6, 5.0, 0.05)

# ---- the agent sees 1,024 ways ----
arrivals = [FACTS + k for k in range(10)]
crowd(MANY, [*arrivals, AGAIN - 0.6], 0.25)
deep(MANY, 0.20)
drum(MANY, "bass/bdrum_p_1", 0.34)
for i in range(40):                                                            # they light up one after another
    struck(harp if i % 3 else piano, 5.0 + 3.4 * (i / 40) ** 0.8, (57, 60, 64, 69, 71, 76, 81, 83, 88, 77)[i * 7 % 10] + 12 * (i % 4 == 1), 0.16 + 0.10 * rng.random(), rng.uniform(-0.6, 0.6), 0.65, 3.0)

# ---- every fact that arrives halves them ----
BASS = [45, 45, 41, 41, 48, 48, 43, 43, 40, 45]
for k, t in enumerate(arrivals):
    force = 0.36 + 0.035 * k
    struck(piano, t, BASS[k] - 12, 0.46 + 0.03 * k, -0.1, 0.35, 4.0)
    struck(piano, t, BASS[k], 0.40 + 0.03 * k, -0.05, 0.4, 3.0)
    drum(t, "bass/bdrum_mp_1" if k < 5 else "bass/bdrum_f_1", force)
    struck(harp, t, CROWD[k] if CROWD[k] > 50 else CROWD[k] + 24, 0.40, 0.3, 0.6)    # the note that leaves
    struck(glock, t + 0.5, (81, 83, 84, 88, 84, 88, 91, 93, 95, 93)[k], 0.05 + 0.007 * k, 0.4, 0.75)
    for i in range(4 if k < 5 else 8):                                          # it moves faster as it gets clearer
        struck(short, t + i / (4 if k < 5 else 8), BASS[k] + (0, 7, 12, 7)[i % 4], 0.30 + 0.022 * k + 0.10 * (i == 0), 0.3, 0.3, 0.8)
        if k >= 5:
            struck(quick, t + i / 8, BASS[k] + 24 + (0, 3, 7, 3)[i % 4], 0.15 + 0.02 * k, -0.3, 0.35, 0.6)
breath(18.6, 20.0, 0.10)
struck(piano, 20.15, HOME, 0.66, 0.0, 0.6)                                      # one is left
struck(piano, 20.15, HOME + 12, 0.50, 0.0, 0.6)
struck(glock, 20.15, HOME + 12, 0.22, 0.1, 0.8)
struck(harp, 20.15, HOME, 0.50, -0.2, 0.7)
held(violins, 20.2, 2.4, [HOME, HOME + 12], 0.30, 0.3, 1.0, (1.0, 0.9, 0.6), pan=-0.2)

# ---- but some don't arrive ----
again = [SECOND + 0.5 * k for k in range(10)]
crowd(AGAIN + 0.4, [t if ARRIVES[k] else REAL_AT - 0.7 for k, t in enumerate(again)] + [REAL_AT - 0.7], 0.24)
for i in range(16):
    struck(harp, 23.4 + i * 0.07, (57, 60, 64, 69, 71, 76, 81, 83)[i % 8] + 12 * (i > 7), 0.24, rng.uniform(-0.5, 0.5), 0.65, 2.5)
for k, t in enumerate(again):
    if ARRIVES[k]:
        struck(piano, t, BASS[k] - 12, 0.48, -0.1, 0.35, 2.0)
        struck(harp, t, CROWD[k] if CROWD[k] > 50 else CROWD[k] + 24, 0.38, 0.3, 0.6)
        drum(t, "bass/bdrum_mp_1", 0.36)
    else:                                                                       # it falls apart on the way
        at = t - 0.42
        drum(at, "bass/bdrum_ff_1", 0.52, -0.4)
        drum(at, "other/ethnic/giant/mallet/EthnicLargeMallet_hit_f_1", 0.30, -0.5, 0.5)
        struck(piano, at, 34, 0.70, -0.4, 0.5, 3.0)
        struck(piano, at, 35, 0.60, -0.4, 0.5, 3.0)
    for i in range(2):
        struck(short, t + i * 0.25, BASS[k] + 7 * i, 0.30, 0.3, 0.3, 0.7)
drum(31.2, "bass/bdrum_p_1", 0.30)

# ---- it has to guess ----
beat = (REAL_AT - 0.6 - PICK) / 8
for n in range(8):
    t, right = PICK + n * beat, n == 4                                          # the renderer shows the fifth as the right one
    drum(t, "bass/bdrum_p_1", 0.30 + 0.02 * n)
    struck(short, t, 33, 0.40, 0.2, 0.3, 0.6)
    if right:
        struck(glock, t, HOME + 12, 0.24, 0.0, 0.8)
        struck(piano, t, HOME, 0.62, 0.0, 0.6)
        struck(harp, t, HOME + 12, 0.42, 0.2, 0.7)
    else:
        struck(piano, t, (46, 47, 53, 52)[n % 4], 0.44, -0.2, 0.35, 1.2)

# ---- real projects ----
breath(40.6, 42.0, 0.11)
deep(REAL_AT, 0.34)
drum(REAL_AT, "bass/bdrum_ff_1", 0.52)
for t, low, inner, top in ((42.0, 45, [57, 64], [72, 81]), (43.5, 41, [60, 65], [77, 81]), (45.0, 38, [57, 65], [74, 77]), (46.5, 40, [56, 64], [71, 80]), (48.0, 41, [57, 65], [72, 81]), (49.0, 43, [59, 67], [74, 83])):
    dur = 1.5 if t < 48 else 1.0
    held(bass, t, dur, [low - 12 if low > 40 else low], 0.46, 0.15, 0.5)
    held(cellos, t, dur, [low, low + 7], 0.42, 0.2, 0.5, layer=1, pan=0.25)
    held(violas, t, dur, inner, 0.34, 0.2, 0.5, layer=1, pan=0.1)
    held(violins, t, dur, top, 0.32, 0.2, 0.5, layer=1, pan=-0.25)
    struck(piano, t, low - 12, 0.56, -0.1, 0.3, 3.0)
    for i in range(int(dur * 8)):
        struck(short, t + i / 8, low + (0, 12, 7, 12)[i % 4], 0.32 + 0.12 * (i % 4 == 0), 0.3, 0.3, 0.8)
        struck(quick, t + i / 8, (inner[0], inner[1], top[0], inner[1])[i % 4] + 12 * (i % 4 != 2), 0.18 + 0.06 * (i % 4 == 0), -0.3, 0.35, 0.6)
lost = np.zeros(REAL["of"], bool)
lost[rng.permutation(REAL["of"])[: REAL["projects"]]] = True
for i, dull in enumerate(lost):                                                 # one very soft note for each project, dull for the ones that lose something
    if dull:
        put(LOSE + 0.2 + 2.4 * i / len(lost) + rng.uniform(0, 0.3), shaped(short.play(36 + i % 5, 0, 0.4), 0.10, 0.003, 0.15), 0.20, rng.uniform(-0.7, 0.7), 0.3)
    else:
        put(REAL_AT + 0.1 + 2.2 * i / len(lost), shaped(harp.play((69, 72, 76, 81, 84, 88)[i % 6], 0, 1.2), 0.25, 0.002, 0.5), 0.045, rng.uniform(-0.8, 0.8), 0.7)
for k in range(4):
    drum(LOSE + 0.75 * k, "bass/bdrum_f_1", 0.44 + 0.03 * k)
drum(48.3, "bass/bdrum_roll_long1", 0.34, 0, 0.5, 1.7, 1.5)
breath(48.4, 50.6, 0.14)

# ---- the equation: home, in the major ----
deep(51.4, 0.46)
drum(51.4, "bass/bdrum_fff_1", 0.62)
for t, dur, low, inner, top, gain in ((50.0, 1.4, 41, [57, 60], [72], 0.30), (51.4, 2.6, 45, [57, 61, 64], [69, 76, 81], 0.42), (54.0, 1.6, 38, [57, 62], [69, 78], 0.34), (55.6, 3.0, 45, [57, 61, 64], [69, 73], 0.32)):
    held(bass, t, dur, [low - 12 if low > 40 else low], gain + 0.08, 0.3, 1.2)
    held(cellos, t, dur, [low, low + 7], gain, 0.4, 1.3, pan=0.25)
    held(violas, t, dur, inner, gain * 0.8, 0.4, 1.3, pan=0.1)
    held(violins, t, dur, top, gain * 0.75, 0.4, 1.5, pan=-0.25)
    struck(piano, t, low - 12, 0.56, -0.1, 0.45)
for i, midi in enumerate((57, 61, 64, 69, 73, 76, 81, 85, 88)):
    struck(harp, 51.4 + 0.09 * i, midi, 0.46, -0.4 + 0.1 * i, 0.65)
for t, midi, vel in ((51.4, 81, 0.62), (52.6, 76, 0.50), (53.2, 73, 0.46), (54.0, 78, 0.52), (54.8, 76, 0.46), (55.6, 73, 0.48), (56.4, HOME, 0.46), (57.6, HOME, 0.34)):
    struck(piano, t, midi, vel, 0.05, 0.6)
struck(glock, 56.4, HOME + 12, 0.10, 0.2, 0.85)

finish(OUT, ([0, 5, 10, 11, 16, 20, 21, 23, 26, 31, 34, 41, 42, 48, 51.4, 55, 60], [0.70, 0.70, 0.78, 0.70, 0.86, 1.06, 0.92, 0.72, 0.82, 0.76, 0.74, 0.80, 0.98, 1.06, 1.16, 0.90, 0.70]))
for name, power in LEVELS.items():
    print(f"{name:32}", " ".join(f"{10 * np.log10(power[a:b].mean() / SR + 1e-12):6.1f}" for a, b in ((0, 5), (5, 11), (11, 20), (20, 23), (23, 31), (31, 34), (34, 42), (42, 50), (50, 59))))
