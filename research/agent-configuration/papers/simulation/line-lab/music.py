#!/usr/bin/env python3
"""The score of "Line lab": an original piece for pipe organ, piano, strings and drums in A minor, made from the same data and clock as the picture.

  python3 music.py lines-20261214.json OUT.wav

What is data:
  a piano note for each of the 27 agents when the advice reaches it, softer if the agent reads it with limits, and none for the one that doesn't read it;
  a bell for each agent that can use the lock, and a short low note for each one that can't.
Everything else is illustrative: the key, the tempo (120 beats a minute), the chords, the figures, the drums, the hall and the mix.

The instruments are in ../../../scripts/score.py. Writes 48 kHz 16-bit stereo. Needs numpy.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from score import bed, bell, boom, kick, piano, put, riser, save, strings, taiko  # noqa: E402

DATA = json.load(open(sys.argv[1], encoding="utf-8"))
PAGE, SOFT, HARD, DROP, END = 4.0, 10.0, 14.0, 18.0, 28.0      # the clock of scene.js
FLY = 0.8                                                      # the way from the page to an agent

CHORDS = {                                                     # pedal, chord tones as MIDI
    "Am9": (33, [45, 57, 60, 64, 67, 71]), "Am": (33, [45, 57, 60, 64, 69, 72]), "F": (29, [41, 57, 60, 65, 69, 72]), "C": (36, [48, 55, 60, 64, 67, 72]),
    "G": (31, [43, 55, 59, 62, 67, 71]), "Dm": (38, [38, 53, 57, 62, 65, 69]), "E": (28, [40, 56, 59, 64, 68, 71]),
}
PROG = ["Am9", "Am9", "F", "C", "G", "Am", "F", "Dm", "E", "Am", "F", "C", "Dm", "F", "C", "G", "Am9"]
SCALE = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88]


def level(t: float) -> float:
    """Hushed for the agent, building over the page, full when the agent changes, thinning over the two questions."""
    return 0.4 if t < PAGE else 0.4 + 0.35 * (t - PAGE) / (DROP - PAGE) if t < DROP else 1.0 if t < END else 1 - 0.5 * (t - END) / 6


for midi, t0, pan, gain in ((60, 0.5, -0.2, 0.55), (67, 0.8, 0.2, 0.5), (72, 1.3, 0.0, 0.35)):
    put("pad", t0, strings(midi, 4.6 - t0, 2.4, 3.5), pan, gain)
bed(PROG, CHORDS, level, PAGE, DROP)

for i, t in enumerate((4.5, 5.2, 5.9)):                        # the three lines are written
    put("piano", t, piano(SCALE[5 + 2 * i], 0.7, 2.0), -0.4, 0.7)
put("bell", SOFT + 0.1, bell(76, 0.8), -0.2)
put("bell", HARD + 0.1, bell(81, 0.8), 0.2)
put("perc", HARD + 0.55, taiko(1.0), 0.2, 0.75)                # the lock closes, and the agent runs into it six times
for k in range(6):
    put("perc", HARD + 1.5 + k * 0.5, taiko(0.4), 0.25, 0.5)

# data: what each agent does with the advice and with the lock
for i, agent in enumerate(DATA["agents"]):
    note, pan = SCALE[i % len(SCALE)], -0.5 + i / 26
    if agent["advice"]:
        put("piano", agent["advice_at"] + FLY, piano(note + 12, 0.8 if agent["advice"] == 2 else 0.5, 1.8), pan, 0.7)
    if agent["lock"]:
        put("bell", agent["lock_at"] + FLY, bell(note, 0.9), pan, 0.9)
    elif agent["lock"] == 0:
        put("piano", agent["lock_at"] + FLY * 0.5, piano(33 + i % 3, 0.6, 0.5), pan, 0.3)

put("fx", DROP - 3, riser(3.0), 0.0, 0.55)
for k in range(8):
    put("perc", DROP - 2 + k * 0.25, taiko(0.4 + 0.07 * k), 0, 0.5)
for sound, gain in ((boom(), 0.95), (kick(1.0), 0.9), (taiko(1.0), 0.8)):
    put("perc", DROP, sound, 0, gain)
for beat in range(int(DROP / 0.5), int(31 / 0.5)):
    t, b = beat * 0.5, beat % 4
    if t < END and b in (0, 2):
        put("perc", t, kick(0.8), 0, 0.85)
    if t < END and b == 3:
        put("perc", t + 0.25, taiko(0.55), 0, 0.5)
    if t >= END and b == 0:
        put("perc", t, taiko(0.5), 0, 0.45)
put("bell", END + 1.0, bell(81, 1.0), -0.2)                    # the two questions
put("bell", END + 2.0, bell(88, 0.9), 0.2)

save(sys.argv[2])
