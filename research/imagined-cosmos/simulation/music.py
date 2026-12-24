#!/usr/bin/env python3
"""The score of the dark energy film: piano, harp, strings, glockenspiel and drums in D minor, played by recordings of real instruments.

  music.py WORK SAMPLES OUT.wav

What is data:
  0:01  a harp note for every two billion years of the stones' way, higher the faster they part;
  0:17  a note for every twelfth exploding star when it lights up, higher the farther away it is;
  0:46  a note for each of the thirteen distances, higher if it is longer than the best constant says;
  1:11  how loud the strings are: how far structure has grown;
  1:57  a falling note for each of the 123 rings, and three and a half for the atoms;
  2:10  a note for each of the 48 ideas, and another when its answer comes: dull if it was only sorted, plucked if the number goes in by hand, low and hard if it fails;
  2:49  two voices that climb as the two worlds grow;
  3:14  a note for each of the 108 studies.
Everything else is illustrative: the key, the chords, the drums, the hall and the mix. The last chord stays open, because the question does.

SAMPLES is the folder that samples.py of Line lab fills (VSCO 2 Community Edition and VCSL by Versilian Studios, both CC0). Needs numpy.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent-configuration/papers/simulation/line-lab"))
from orchestra import *

WORK = Path(sys.argv[1])
N_ = json.load(open(WORK / "numbers.json"))
IDEAS = json.load(open(Path(__file__).parent / "ideas.json"))
LAST = 212.0
begin(sys.argv[2], LAST, 261)
SCALE = [38 + 12 * o + k for o in range(6) for k in (0, 3, 5, 7, 10)]            # D F G A C: no note of it quarrels with another
pick = lambda x, low=0, high=len(SCALE) - 1: SCALE[int(round(low + (high - low) * min(max(x, 0.0), 1.0)))]
ease = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(np.clip(x, 0, 1))


def chord(t, dur, low, inner, top, gain, attack=1.6, release=1.8, swell=(0.7, 1.0, 0.8), layer=0):
    held(bass, t, dur, [low], gain * 1.15, attack, release, swell)
    held(cellos, t, dur, [low + 12, low + 19], gain, attack, release, swell, layer, 0.25)
    held(violas, t, dur, inner, gain * 0.8, attack, release, swell, layer, 0.1)
    if top:
        held(violins, t, dur, top, gain * 0.7, attack * 1.2, release, swell, layer, -0.25)


# ---- two stones ----
chord(0.3, 5.0, 38, [57, 62], [], 0.34)
chord(5.4, 4.6, 34, [58, 62], [], 0.34)
chord(10.0, 5.6, 31, [58, 62], [67, 74], 0.42, swell=(0.6, 0.9, 1.1))
for t, midi in ((1.0, 74), (2.0, 77), (3.0, 76), (4.0, 69), (5.5, 74), (6.5, 72), (7.5, 70), (8.5, 65), (10.0, 74), (11.0, 79), (12.0, 81), (13.5, 77)):
    struck(piano, t, midi, 0.42, 0.05, 0.6)
way = np.array(N_["stones"])
years = lambda t: 24.0 * ease((t - 1.0) / 26.0) / ease(14.5 / 26.0)              # the clock of main.rs
moments = np.linspace(1, 15.5, 1451)
for i in range(1, 13):
    t = float(np.interp(2.0 * i, years(moments), moments))
    speed = np.interp(2.0 * i, way[:, 0], np.gradient(way[:, 1], way[:, 0]))
    struck(harp, t, pick((speed - 0.07) / 0.35, 12, 24), 0.40, -0.4 + 0.07 * i, 0.6)

# ---- exploding stars ----
chord(16.0, 5.6, 38, [57, 65], [69], 0.36, 2.0)
chord(21.8, 5.6, 34, [58, 65], [70, 74], 0.42, 1.2)
chord(27.6, 5.8, 41, [57, 60], [72], 0.34, 1.0)
chord(33.6, 6.0, 36, [55, 64], [72, 79], 0.46, 1.4, 1.4, (0.5, 0.9, 1.2))
stars = sorted(N_["stars"], key=lambda r: r[4])[::12]
for i, r in enumerate(stars):
    t = 17.2 + 8.0 * (r[4] / 1.3) ** 0.5
    struck(glock if i % 3 else harp, t, pick((r[4] / 1.3) ** 0.5, 17, 29) if i % 3 else pick((r[4] / 1.3) ** 0.5, 10, 25), 0.10 if i % 3 else 0.30, float(np.clip(r[0], -0.8, 0.8)), 0.75, 4.0)
for i, b in enumerate(N_["star_bins"]):
    struck(piano, 31.2 + 0.12 * i, pick(0.35 + b[1], 8, 26), 0.46, -0.3 + 0.06 * i, 0.5)
drum(33.6, "bass/bdrum_p_1", 0.30)

# ---- the ruler ----
chord(40.2, 6.2, 38, [57, 62], [69], 0.36, 1.4)
chord(46.6, 6.6, 34, [58, 62], [65, 74], 0.40, 1.0)
for i in range(11):
    struck(harp, 40.3 + 0.25 * i, pick(i / 10, 8, 20), 0.36, -0.5 + 0.1 * i, 0.6)
for i, r in enumerate(N_["ruler"]):
    struck(piano, 46.9 + 0.14 * i, pick((r[1] - 0.95) / 0.10, 10, 24), 0.50, -0.3 + 0.05 * i, 0.5, 5.0)
    struck(glock, 46.9 + 0.14 * i, pick((r[1] - 0.95) / 0.10, 20, 29), 0.09, 0.3 - 0.05 * i, 0.7)

# ---- the oldest light: a slow choir of strings ----
deep(54.2, 0.30)
for t, dur, low, inner, top in ((54.2, 5.4, 38, [57, 62, 65], [69, 77]), (59.4, 5.2, 36, [55, 60, 64], [67, 76]), (64.4, 6.4, 34, [58, 62, 65], [70, 74])):
    chord(t, dur, low, inner, top, 0.44, 2.2, 2.2)
for t, midi in ((56.0, 81), (58.0, 79), (60.5, 76), (62.5, 72), (65.0, 74), (67.0, 70)):
    struck(piano, t, midi, 0.36, 0.1, 0.7)
breath(67.5, 71.0, 0.07)

# ---- the universe grows: the strings are as loud as structure is large ----
clock = np.array(N_["clock"]["constant"])[::-1]
red = lambda t: 21 ** (1 - (1 - (1 - np.clip((t - 71.0) / 23.0, 0, 1)) ** 1.5)) - 1
grown = lambda t: float(np.interp(red(t), clock[:, 0], clock[:, 2]) / clock[0, 2])
CHORDS = [(38, [57, 62], [65, 74]), (34, [58, 62], [65, 74]), (41, [57, 60], [69, 77]), (36, [55, 64], [67, 76]), (38, [57, 65], [69, 81]), (31, [58, 62], [70, 79]), (34, [58, 65], [74, 82]), (33, [57, 64], [73, 81])]
for i, (low, inner, top) in enumerate(CHORDS):
    t = 71.0 + 3.0 * i
    g = [grown(t + s) for s in (0.0, 1.5, 3.0)]
    loud = 0.24 + 0.50 * g[1]
    chord(t, 3.0, low, inner, top, loud, 0.8, 0.9, tuple(0.6 + 0.5 * x / g[1] for x in g), 1 if g[1] > 0.55 else 0)
    for j in range(12):
        x = grown(t + j * 0.25)
        struck(short, t + j * 0.25, low + 12 + (0, 7, 12, 7)[j % 4], 0.14 + 0.36 * x, 0.3, 0.35, 1.0)
        if x > 0.35:
            struck(quick, t + j * 0.25 + 0.125, top[0] + (0, 5, 7)[j % 3], 0.05 + 0.24 * x, -0.3, 0.4, 0.8)
    if g[1] > 0.3:
        drum(t, "bass/bdrum_mp_1" if g[1] < 0.7 else "bass/bdrum_f_1", 0.20 + 0.36 * g[1])
        ground(t, 2.8, low - 12 if low > 36 else low, 0.05 * g[1])

# ---- two universes: one theme, left and right ----
for i, (low, inner, top) in enumerate(((38, [57, 62], []), (34, [58, 62], []), (31, [58, 62], []), (33, [57, 64], []))):
    chord(96.8 + 3.6 * i, 3.6, low, inner, top, 0.32, 0.9, 1.0)
other = 0.5 * N_["clumping_today"]                                              # the second universe is as much softer as it is less clumped
for i, midi in enumerate((69, 74, 77, 76, 74, 72, 70, 69, 67, 70, 69, 65, 64, 69)):
    struck(piano, 98.0 + 0.9 * i, midi, 0.5, -0.75, 0.5)
    struck(harp, 98.45 + 0.9 * i, midi, other, 0.75, 0.6)

# ---- 123 divisions by ten ----
deep(112.4, 0.45)
chord(112.4, 5.2, 38, [57, 62, 65], [69, 77, 81], 0.62, 0.5, 0.8, (1.0, 1.0, 1.1), 1)
drum(112.4, "bass/bdrum_ff_1", 0.45)
drum(115.6, "bass/bdrum_roll_long1", 0.30, 0, 0.5, 2.3, 1.9)
for i in range(1, 124):
    t = 117.8 + 6.2 * i / 123
    struck(harp if i % 2 else piano, t, pick(1 - i / 123, 0, 29), 0.46 - 0.24 * i / 123, 0.6 * np.sin(i * 0.4), 0.5, 2.5, 0.0)
held(cellos, 118.0, 6.0, [50], 0.30, 1.0, 1.0, (1.0, 0.6, 0.2), pan=0.25)
for i, vel in enumerate((0.26, 0.26, 0.26, 0.13)):
    struck(glock, 125.0 + 0.8 * i, (86, 89, 93, 98)[i], vel, -0.3 + 0.2 * i, 0.8)
held(violas, 124.6, 4.6, [62, 69], 0.22, 1.6, 1.4, pan=0.1)

# ---- 48 ideas ----
for t, dur, low, inner, top, gain in ((130.4, 4.8, 38, [57, 62], [69], 0.36), (135.0, 4.6, 34, [58, 62], [65], 0.34), (139.6, 5.8, 41, [57, 60], [72], 0.42), (145.6, 6.2, 33, [57, 61], [64, 69], 0.48), (152.0, 5.4, 38, [57, 62], [65], 0.34)):
    chord(t, dur, low, inner, top, gain, 1.0, 1.2)
when, slow, seen = dict(zip(("sorted", "by hand", "fails", "typical"), (135.2, 139.8, 145.8, 152.2))), dict(zip(("sorted", "by hand", "fails", "typical"), (0.06, 0.09, 0.22, 0.2))), {}
for i, idea in enumerate(IDEAS):
    group, pan = idea["group"], 0.7 * float(np.cos(i * 2.399963))
    k = seen[group] = seen.get(group, -1) + 1
    struck(piano, 130.5 + 0.05 * i, pick(i / 47, 10, 25), 0.24, pan, 0.55, 3.0)
    t = when[group] + slow[group] * k
    if group == "sorted":
        struck(short, t, 45 + k % 3, 0.24, pan, 0.3, 0.4)
    elif group == "by hand":
        struck(harp, t, pick(k / 23, 12, 27), 0.44, pan, 0.6)
    elif group == "fails":
        struck(piano, t, (38, 39, 37)[k % 3], 0.50, pan, 0.4, 2.5)
        drum(t, "bass/bdrum_p_1", 0.26, pan * 0.5)
    else:
        struck(glock, t, 93, 0.24, pan, 0.8)
struck(piano, 155.0, 50, 0.50, -0.1, 0.5)

# ---- our own idea: two worlds ----
chord(158.3, 5.2, 34, [58, 62], [70], 0.34, 1.4)
chord(163.4, 5.2, 31, [58, 62], [67, 74], 0.42, 0.8)
for i in range(3):                                                              # six act together
    for k in range(6):
        struck(harp, 163.8 + 1.5 * i + 0.02 * k, (62, 65, 69, 74, 77, 81)[k], 0.40, -0.5 + 0.2 * k, 0.6)
chord(168.6, 6.8, 38, [57, 62], [], 0.40, 1.0, 1.4)
worlds = np.array(N_["worlds"])
for i in range(12):
    t = 169.8 + 0.42 * i
    size = [np.interp(1.9 * ease((t - 169.6) / 5.4), worlds[:, 0], worlds[:, c]) for c in (1, 2)]
    held(violas, t, 0.5, [pick(np.log(size[0]) / np.log(5), 12, 24)], 0.34, 0.15, 0.5, pan=-0.6)
    held(violins, t, 0.5, [pick(np.log(size[1]) / np.log(5), 12, 24)], 0.34, 0.15, 0.5, pan=0.6)

# ---- what could decide, and the prediction ----
chord(176.3, 5.6, 36, [55, 60], [67], 0.34, 1.2)
chord(182.0, 5.2, 41, [57, 60], [69], 0.36, 1.0)
chord(187.2, 6.4, 33, [57, 64], [69, 76], 0.46, 0.8, 1.2, (0.7, 1.1, 0.9))
for i, r in enumerate(N_["growth"][::8]):
    struck(piano, 177.2 + 0.22 * i, pick(0.5 + r[1] / 5, 8, 26), 0.42, -0.4 + 0.07 * i, 0.55)
drum(189.5, "bass/bdrum_f_1", 0.52)                                             # it closes
deep(189.5, 0.30)
for k, midi in enumerate((81, 88, 93)):
    struck(glock, 189.5 + 0.05 * k, midi, 0.16, 0.2, 0.8)

# ---- 108 studies, and an open question ----
chord(194.2, 6.8, 34, [58, 62], [65, 74], 0.44, 1.2, 1.4)
chord(201.0, 4.2, 31, [58, 62], [70], 0.36, 1.2, 1.4)
held(bass, 205.2, 6.0, [38], 0.40, 1.4, 2.4)
held(cellos, 205.2, 6.0, [50, 57], 0.36, 1.4, 2.4, pan=0.25)
held(violas, 205.2, 6.0, [64, 69], 0.28, 1.8, 2.4, pan=0.1)                     # D, A and E: neither major nor minor
for i in range(108):
    struck((harp, piano, glock)[i % 3], 194.4 + 0.05 * i, pick(i / 107, 8, 28) + (12 if i % 3 == 2 and i < 60 else 0), (0.30, 0.24, 0.07)[i % 3], 0.7 * float(np.cos(i * 2.399963)), 0.65, 4.0)
for t, midi in ((201.4, 74), (202.4, 77), (203.6, 76), (205.2, 69), (207.0, 74), (209.0, 76)):
    struck(piano, t, midi, 0.42, 0.05, 0.7)

finish(sys.argv[3], ([0, 15, 16, 40, 54, 70, 80, 93, 96, 112, 118, 124, 130, 145, 158, 176, 189, 194, 201, 212], [0.62, 0.72, 0.62, 0.72, 0.72, 0.70, 0.90, 1.20, 0.72, 0.70, 1.05, 0.55, 0.62, 0.78, 0.66, 0.66, 0.84, 0.80, 0.66, 0.60]))
