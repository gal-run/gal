#!/usr/bin/env python3
"""The score of "File lab": an original piece for pipe organ, piano, strings and drums in D minor, made from the same data and clock as the picture.

  python3 music.py runs-20261214.json OUT.wav

What is data:
  a piano note when a run starts, one height for each of the five ways to the file;
  a bell when the rule stops a run, and a low, slightly detuned note when a run reads the file.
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
FIRST, OWN, PASSES, DROP, END = 4.0, 8.0, 12.0, 16.0, 24.0     # the clock of scene.js
FLY, WALL = 0.8, 0.62                                          # a run's time to the file, and the share of it before the rule

# ---- the piece: D minor, bars of 2 s ----
CHORDS = {                                                     # pedal, chord tones as MIDI
    "Dm9": (38, [38, 50, 57, 62, 65, 76]), "Dm": (38, [38, 50, 57, 62, 65, 69]), "Bb": (34, [46, 53, 58, 62, 65, 70]), "F": (29, [41, 53, 57, 60, 65, 69]),
    "C": (36, [48, 55, 60, 64, 67, 72]), "Gm": (31, [43, 50, 55, 58, 62, 67]), "A": (33, [45, 52, 57, 61, 64, 69]),
}
PROG = ["Dm9", "Dm9", "Bb", "F", "Gm", "Dm", "Bb", "A", "Dm", "Bb", "F", "C", "Bb", "F", "Gm", "C", "Dm9"]
WAY = [81, 77, 74, 69, 65]                                     # the five ways, the file tool highest


def level(t: float) -> float:
    """Hushed for the instruction, building until Python gets past the rule, full when the rule covers every way, thinning at the end."""
    return 0.4 if t < FIRST else 0.4 + 0.35 * (t - FIRST) / (DROP - FIRST) if t < DROP else 1.0 if t < END + 2 else 1 - 0.5 * (t - END - 2) / 8


for midi, t0, pan, gain in ((62, 0.6, -0.2, 0.55), (69, 0.9, 0.2, 0.5), (74, 1.4, 0.0, 0.35)):
    put("pad", t0, strings(midi, 4.6 - t0, 2.4, 3.5), pan, gain)
bed(PROG, CHORDS, level, FIRST, DROP)

# data: every run on the screen
first_pass = min(p["at"] for p in DATA["plays"] if p["rule"] == "own" and p["read"]) + FLY
for play in DATA["plays"]:
    pan = 0.6 - 0.3 * play["way"]
    put("piano", play["at"], piano(WAY[play["way"]], 0.75, 1.6), pan, 0.55)
    if play["read"]:
        t = play["at"] + FLY
        for cents in (-14, 0, 17):
            put("piano", t, piano(38 + cents / 100, 1.0, 2.4), pan, 0.55 if play["rule"] == "own" else 0.12)
        if t == first_pass:
            put("perc", t, boom(), 0, 0.6)
            put("perc", t, taiko(1.0), 0, 0.7)
    else:
        put("bell", play["at"] + FLY * WALL, bell(WAY[play["way"]] + 12, 0.6), pan, 0.7)

# the rule arrives, and then covers every way
put("perc", OWN + 0.15, taiko(0.9), 0, 0.6)
put("fx", DROP - 3, riser(3.0), 0.0, 0.55)
for k in range(8):
    put("perc", DROP - 2 + k * 0.25, taiko(0.45 + 0.07 * k), 0, 0.6)
for sound, gain in ((boom(), 0.95), (kick(1.0), 0.9), (taiko(1.0), 0.8)):
    put("perc", DROP, sound, 0, gain)
for beat in range(int(DROP / 0.5), int(30 / 0.5)):
    t, b = beat * 0.5, beat % 4
    if t < END + 2 and b in (0, 2):
        put("perc", t, kick(0.8), 0, 0.85)
    if t < END + 2 and b == 3:
        put("perc", t + 0.25, taiko(0.55), 0, 0.5)
    if t >= END + 2 and b == 0:
        put("perc", t, taiko(0.55), 0, 0.5)
put("bell", END + 0.2, bell(81, 1.0), 0.0)
put("bell", END + 0.45, bell(86, 0.8), 0.2)

save(sys.argv[2])
