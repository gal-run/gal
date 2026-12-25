#!/usr/bin/env python3
"""The film's words and numbers for the renderer: text as masks, labels inside the picture as points of light, and the measurements.

  words.py WORK WIDTH HEIGHT OUT.bin

Set in JetBrains Mono (SIL OFL). Needs numpy and Pillow. Every number in the text comes from WORK/numbers.json, which facts.py writes.
"""
import json
import os
import random
import struct
import textwrap
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WORK, W, H, OUT = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
N = json.load(open(WORK / "numbers.json"))
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))
WIDE = W > H
K = (H / 1080) if WIDE else (W / 1080)
TEXT, DIM, VIOLET, BLUE, GREEN, ORANGE = "f2f2f2", "9a9da6", "b59cff", "8fdcff", "8df0a8", "ffa070"
SIZE, LINE, LEFT, TOP = (52, 70, 96, 380) if WIDE else (50, 60, 72, 905)
GROUPS = json.load(open(Path(__file__).parent / "ideas.json"))
COUNT = {g: sum(i["group"] == g for i in GROUPS) for g in ("sorted", "by hand", "fails", "typical")}
stars, points, number = N["star_counts"], N["points"], N["number"]
near = next(abs(percent) for z, percent in N["growth"] if z == 0.35)      # where the surveys behind today's error look
apart = abs(N["clumping_today"] - 1) * 100
assert 0.35 < near < 0.65 and 0.5 < apart < 1.5, (near, apart)
assert sum(COUNT.values()) == 48 and round(number["planck_ratio_log10"]) == 123 and 3.4 < number["hydrogen_per_m3"] < 3.6
assert 0.95e11 < points["suns"] < 1.15e11 and points["number"] == 16777216, points

T, V, B, G, O = (lambda c: lambda words, late=0.0: (words, c, late))(TEXT), *(((lambda c: lambda words, late=0.0: (words, c, late))(c)) for c in (VIOLET, BLUE, GREEN, ORANGE))
_ = T("")
# (from, to, lines)
SAID = [
    (0.8, 5.0, [T("Two stones float"), T("in empty space.")]),
    (5.2, 9.8, [T("They drift apart."), T("Their gravity should", 1.3), O("slow them down.", 1.3)]),
    (10.0, 15.6, [T("In our universe they"), B("speed up."), _, T("What sets", 2.2), T("how fast?", 2.2)]),
    (16.5, 21.0, [T("Exploding stars"), T("showed it first.")]),
    (21.2, 27.4, [G(f"{stars['stars']:,} of them,"), T("each where it"), T("was really seen.")]),
    (27.8, 33.4, [T("How faint they look."), _, T("The flat line is", 1.8), T("a universe with", 1.8), O("matter alone.", 1.8)]),
    (33.6, 39.6, [T("The far ones are"), T("too faint."), _, T("They are farther", 1.8), T("than matter allows.", 1.8)]),
    (40.4, 46.4, [T("Sound in the young"), T("universe left a"), G("ruler", 0.4), T("among the galaxies.", 0.4)]),
    (46.6, 53.6, [G("13 distances"), T("measured with it."), _, B("Two theories.", 2.4), T("Both fit.", 2.9)]),
    (54.4, 60.0, [T("The oldest light"), T("there is.")]),
    (60.2, 68.0, [T("Its warm and cold"), T("spots differ by"), T("a few parts in"), T("100,000.")]),
    (71.0, 77.0, [T("We gave"), G(f"{points['number']:,}"), T("points such a start,"), T("and gravity.", 0.6)]),
    (77.4, 83.6, [T("Each is as heavy as"), G("100 billion suns.")]),
    (84.4, 92.6, [T("Nobody drew this web."), T("Gravity made it.", 1.6)]),
    (97.0, 102.6, [T("Two universes."), T("Same start.", 1.0), V("Different dark energy.", 2.0)]),
    (102.8, 111.4, [T("Can you tell them"), T("apart?"), _, T("Their clumping differs", 3.0), T(f"by {apart:.0f} percent.", 3.0)]),
    (112.6, 117.4, [T("How much does"), T("empty space weigh?")]),
    (117.6, 124.2, [T("Start with a natural"), T("guess from quantum"), T("physics. Every ring", 1.2), O("divides it by ten.", 1.2)]),
    (124.6, 129.6, [T("123 rings later:"), G("3\u00bd atoms of hydrogen"), T("in a cubic metre.")]),
    (130.5, 134.8, [G("48 ideas"), T("try to explain"), T("that number.")]),
    (135.0, 139.4, [T(f"{COUNT['sorted']} we only sorted."), T("We didn\u2019t test them.", 0.8)]),
    (139.6, 145.4, [T(f"In {COUNT['by hand']}, the number"), V("goes in by hand.")]),
    (145.6, 151.8, [T(f"{COUNT['fails']} fail another way:"), O("some have the wrong"), O("sign, some the sky"), O("rules out.")]),
    (152.0, 157.6, [T("One calls the number"), T("typical. A weak test."), _, T("None explains it.", 2.0)]),
    (158.5, 163.2, [T("Our own idea:"), T("space is made of"), V("quantum pieces.")]),
    (163.4, 168.6, [T("When six act together,"), T("space speeds up.")]),
    (168.8, 175.6, [T("Same start, but twice"), T("the strength."), _, T("It can hold the number.", 2.4), T("It can\u2019t choose it.", 3.4)]),
    (176.5, 181.8, [T("What could decide?"), B("How fast structure"), B("grows.")]),
    (182.0, 187.2, [T("Near us they differ by"), V("half a percent."), T(f"Today\u2019s error: {N['growth_error_today']:.0f}.", 0.9), _, T("Nobody can tell them", 2.4), T("apart yet.", 2.4)]),
    (187.4, 193.6, [T("So we locked in"), T("a prediction for the"), T("Euclid telescope:"), G("60% for a constant.", 1.4)]),
    (194.6, 201.0, [G("108 studies."), T("Anyone can check"), T("every one.")]),
    (201.4, 211.4, [T("What sets the number?"), _, T("Nobody knows yet.", 2.4)]),
]
NOTES = [
    (1.5, 15.6, "Computed: how distances grow in our universe, and without dark energy. The stones are a drawing."),
    (17.0, 39.6, "Measured: Pantheon+ supernovae, in their true directions. The curve is computed."),
    (41.0, 53.6, "Measured: DESI DR2, distances against the best constant. Lines are computed; the rings are a drawing."),
    (55.0, 69.0, "Measured: the sky in microwaves, nine years of NASA\u2019s WMAP."),
    (71.0, 96.0, "Computed from gravity alone. Dark matter gives no light; the colours show how dense it is. The stretching of space is left out."),
    (97.0, 111.4, "Computed. Left: a constant. Right: a dark energy that was a tenth stronger in the past."),
    (113.0, 129.6, "Computed from measured constants of nature. The rings are a drawing."),
    (131.0, 157.6, "Results of this paper. The lights are a drawing."),
    (159.0, 175.6, "Growth: the paper\u2019s own example, computed. The net is a drawing."),
    (177.0, 187.2, "Computed: growth of structure against redshift 0.1. Half a percent: at redshift 0.35. 16 percent: two public surveys, if independent."),
    (187.4, 193.6, "Registered on 17 November 2026, before Euclid\u2019s cosmology data."),
    (195.0, 201.0, "One light for each study of the paper."),
]
SMALL = [(a, b, row, DIM, 20 if WIDE else 19, (LEFT, 1012) if WIDE else (72, 1282 + 26 * i)) for a, b, words in NOTES for i, row in enumerate([words] if WIDE else textwrap.wrap(words, 82))]
SMALL.append((205.4, 211.4, "gal.run/research/dark-energy", TEXT, 26, (LEFT, 1003) if WIDE else (72, 1255)))
INSIDE = ["here", "matter alone", "with dark energy", "farther \u2192", "fainter", "constant", "stronger in the past", "best constant", "strength 1", "strength 2",
          "dark energy that was stronger", "unused", "unused", "early \u2192", "without dark energy", "the number", "prediction", "1 metre", "a constant"]


def font(size, weight="Medium"):
    return ImageFont.truetype(str(MONO / f"JetBrainsMono-{weight}.ttf"), size)


def linear(hex6):
    part = [int(hex6[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in part]


def mask(words, face):
    left, top, right, bottom = face.getbbox(words)
    pad = 4
    image = Image.new("L", (right - left + 2 * pad, bottom - top + 2 * pad))
    ImageDraw.Draw(image).text((pad - left, pad - top), words, font=face, fill=255)
    return image, left - pad, top - pad


def age_at(t):
    """The simulation's clock: which redshift the film shows at second `t`. main.rs has the same line."""
    ease = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(max(x, 0), 1))
    x = 1 - (1 - min(max((t - 71.0) / 23.0, 0), 1)) ** 1.5 if t < 96.5 else 0.45 + 0.55 * ease((t - 98.0) / 7.0)
    return 21 ** (1 - x) - 1


clock = np.array(N["clock"]["constant"])[::-1]
said = [(start + late, end, words, colour, SIZE, "Medium", (LEFT, TOP + row * LINE), 0) for start, end, rows in SAID for row, (words, colour, late) in enumerate(rows) if words]
said += [(a, b, words, colour, size, "Regular", at, 0) for a, b, words, colour, size, at in SMALL]
READ = (LEFT, 948) if WIDE else (72, 838)
step = 0.2
for i in range(int((95.8 - 71.4) / step)):
    t = 71.4 + i * step
    z = age_at(t)
    said.append((t, t + step, f"{np.interp(z, clock[:, 0], clock[:, 1]):4.1f} billion years after the beginning", TEXT, 26, "Regular", READ, 1))
for i in range(int((124.4 - 117.8) / 0.1)):
    t = 117.8 + i * 0.1
    x = min(max((t - 117.8) / 6.2, 0), 1)
    said.append((t, t + 0.1, f"ring {round(123 * x):3d} of 123", TEXT, 26, "Regular", READ, 1))
with OUT.open("wb") as out:
    out.write(struct.pack("<I", len(said)))
    for start, end, words, colour, size, weight, (x, y), still in said:
        image, dx, dy = mask(words, font(round(size * K), weight))
        x, y = round(x * K) + dx, round(y * K) + dy
        assert x >= 0 and x + image.size[0] <= W and y + image.size[1] <= H, (words, x + image.size[0], W, y + image.size[1], H)
        out.write(struct.pack("<ffIIIIIf3f", start, end, x, y, *image.size, still, round(size * K), *linear(colour)))
        out.write(image.tobytes())
    out.write(struct.pack("<I", len(INSIDE)))
    dice, face = random.Random(4), font(240)
    for words in INSIDE:                               # each point: across and up, in heights of a line, from the middle of its left edge
        image, dx, dy = mask(words, face)
        w, h = image.size
        data, dots, gap = image.tobytes(), [], 5.0
        for row in range(int(h / gap)):
            for column in range(int(w / gap)):
                x, y = (column + dice.random()) * gap, (row + dice.random()) * gap
                if x < w and y < h and data[int(y) * w + int(x)] > 127:
                    dots += [(x + dx) / 240, (160 - y - dy) / 240]
        out.write(struct.pack("<If", len(dots) // 2, face.getlength(words) / 240))
        out.write(struct.pack(f"<{len(dots)}f", *dots))
    code = {"sorted": 0, "by hand": 1, "fails": 2, "typical": 3}
    tables = [N["stars"], N["with_dark"], [b[:3] for b in N["star_bins"]], N["ruler"], *N["ruler_rising"], N["stones"], N["stones_without"], N["clock"]["constant"], N["clock"]["octic"],
              N["growth"], N["worlds"], [[code[i["group"]], i["number"], i["group"] == "by hand" and i["number"] == 38] for i in GROUPS], np.load(WORK / "sky.npy")]
    out.write(struct.pack("<I", len(tables)))
    for table in tables:                               # rows, columns, numbers
        table = np.asarray(table, dtype="<f4")
        out.write(struct.pack("<II", *table.shape))
        out.write(table.tobytes())
print(len(said), "texts,", len(tables), "tables,", OUT.stat().st_size >> 20, "MB")
