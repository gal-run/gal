#!/usr/bin/env python3
"""The score of "Rule lab": an original piece for pipe organ, piano, strings and drums in A minor, made from the same data and clock as the picture. No
samples and no recordings: every sound is synthesized from sine waves and noise. The instruments are those of question 002's "Parts lab".

  python3 music.py runs-20261214.json OUT.wav

What is data:
  a tick and a piano note for each of the ten added rules, the note's height the place where the rule lands;
  a bell each time the agents decide while every deny holds; from the rule that undoes the deny under an order, a low, slightly detuned note instead;
  after the drop, two voices for the 10,000 runs: one stays on its note while the strictest rule holds them all, the other falls with the share that still
  holds when the order decides.
Everything else is illustrative: the key, the tempo (120 beats a minute), the chords, the figures, the drums, the hall and the mix.

The instruments are in ../../../scripts/score.py. Writes 48 kHz 16-bit stereo. Needs numpy.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from score import bed, bell, boom, kick, piano, put, riser, save, strings, taiko, tt  # noqa: E402

DATA = json.load(open(sys.argv[1], encoding="utf-8"))
DURATION, BEAT, BAR = 34.0, 0.5, 2.0
FIRST, DECIDES, DROP, COUNT = 4.0, 0.8, 16.0, 17.0             # the clock of scene.js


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

bed(PROG, CHORDS, level, FIRST, DROP)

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

save(sys.argv[2])
