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
import sys

import numpy as np
from orchestra import *
from orchestra import LEVELS, SR, TAIL

DATA = json.load(open(sys.argv[1], encoding="utf-8"))
LAST = 34.0
PAGE, SOFT, HARD, OTHER, READ, TAKE, END = 4.0, 10.0, 14.0, 18.0, 20.0, 24.0, 28.0      # the clock of film/src/main.rs
FLY = 0.8                                                                                # the way from the page to an agent
begin(sys.argv[2], LAST, 34)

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

# The long line of the piece: quiet with the agent, up to the others, and quiet again for the questions.
finish(sys.argv[3], ([0, 4, 9, 10, 14, 18, 20, 24, 25, 28, 34], [0.62, 0.62, 0.70, 0.66, 0.84, 0.95, 1.12, 1.12, 0.92, 0.78, 0.72]))
for name, power in LEVELS.items():
    scenes = zip((0, 4, 10, 14, 18, 20, 24, 28), (4, 10, 14, 18, 20, 24, 28, 33))
    print(f"{name:32}", " ".join(f"{10 * np.log10(power[a:b].mean() / SR + 1e-12):6.1f}" for a, b in scenes))
