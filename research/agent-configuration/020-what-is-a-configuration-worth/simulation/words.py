#!/usr/bin/env python3
"""The words of "Bit lab" for the renderer: the text as masks, the equation as points of light, the clock and the two numbers from study 014.

  python3 words.py WIDTH HEIGHT OUT.bin

Set in JetBrains Mono (SIL OFL). Needs Pillow.
"""
import json
import os
import random
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
REAL = json.loads((HERE / "../../014-how-does-it-reach-everyone/data/arrives-20261223.json").read_text())["all"]["a team with both agents misses something"]
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))
WIDE = W > H
K = (H / 1080) if WIDE else (W / 1080)
TEXT, DIM, GOLD, FACT, LOST = "f2f2f2", "7d8088", "ffc861", "b59cff", "ff7a55"
# The clock, in seconds: many decisions, the first fact arrives, one fact each second, everything again, the first fact of the second time, the picks, the projects, the losses, the equation, the end.
CLOCK = dict(many=5.0, facts=11.0, each=1.0, again=23.0, second=26.0, pick=34.0, real=42.0, lose=45.0, law=50.0, last=60.0)
ARRIVES = [1, 1, 0, 1, 1, 0, 1, 1, 0, 1]                                             # the second time, three facts are lost
C = CLOCK
SIZE, LINE, LEFT, TOP = (56, 76, 1226, 392) if WIDE else (52, 66, 72, 922)
BIG = 118 if WIDE else 104
BITS = 10
done = C["facts"] + BITS - 1

# (from, to, [(words, colour, when the line comes)])
SAID = [
    (0.6, C["many"], [("You know", TEXT, 0), ("what you want.", GOLD, 0.6)]),
    (C["many"] + 0.3, C["facts"] - 1.3, [("The agent sees", TEXT, 0), (f"{2**BITS:,} ways", TEXT, 0), ("to do it.", TEXT, 0)]),
    (C["facts"] - 1.0, done + 0.3, [("Every fact", FACT, 0), ("that arrives", FACT, 0), ("halves them.", TEXT, 0)]),
    (done + 0.5, C["again"], [("Ten facts.", FACT, 0), ("Now it knows.", GOLD, 0.7)]),
    (C["again"] + 0.4, C["second"] + 4.9, [("But some", TEXT, 0), ("don\u2019t arrive.", LOST, 0)]),
    (C["second"] + 5.2, C["pick"] - 0.3, [("Three are lost.", LOST, 0), ("Eight ways", TEXT, 0.8), ("are left.", TEXT, 0.8)]),
    (C["pick"], C["real"] - 0.4, [("It has to guess.", TEXT, 0), ("Right 1 time", GOLD, 1.2), ("in 8.", GOLD, 1.2), ("", TEXT, 0), ("However clever", TEXT, 3.6), ("it is.", TEXT, 3.6)]),
    (C["real"] + 0.2, C["law"] - 0.2, [(f"{REAL['of']} real", TEXT, 0), ("projects.", TEXT, 0), ("", TEXT, 0), (f"In {REAL['projects']}, some", LOST, C["lose"] - C["real"] - 0.2), ("of it is lost.", LOST, C["lose"] - C["real"] - 0.2)]),
]
SMALL = [(C["lose"] + 0.6, C["law"] - 0.2, "Public projects with AGENTS.md or CLAUDE.md, for a team with Claude Code and Codex, December 2026" if WIDE else "Public projects with AGENTS.md or CLAUDE.md, December 2026", DIM, 19 if WIDE else 21, (72, 1008) if WIDE else (72, 1270))]
CENTRE = [(C["law"] + 2.6, C["last"] + 1, "Every missing bit halves the chance.", TEXT, 50 if WIDE else 42, 0.70 if WIDE else 0.66),
          (C["law"] + 5.0, C["last"] + 1, "gal.run/research/configurations", DIM, 24, 0.86 if WIDE else 0.80)]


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


def law():
    """P = 2 to the power of -m, as points, in heights of a line, around its middle."""
    base, small = font(300, "Medium"), font(170, "Medium")
    first, power = "P = 2", "\u2212m"
    wide = base.getlength(first) + small.getlength(power) + 10
    image = Image.new("L", (int(wide) + 20, 420))
    pen = ImageDraw.Draw(image)
    pen.text((10, 340), first, font=base, fill=255, anchor="ls")
    pen.text((20 + base.getlength(first), 190), power, font=small, fill=255, anchor="ls")
    dice, points, data, step = random.Random(4), [], image.tobytes(), 2.9
    for row in range(int(image.height / step)):
        for col in range(int(image.width / step)):
            x, y = (col + dice.random()) * step, (row + dice.random()) * step
            if x < image.width and y < image.height and data[int(y) * image.width + int(x)] > 127:
                points.append(((x - image.width / 2) / 300, (225 - y) / 300))
    dice.shuffle(points)
    return points


texts = [(start + late, end, words, colour, SIZE, "Medium", (LEFT, TOP + row * LINE)) for start, end, rows in SAID for row, (words, colour, late) in enumerate(rows) if words]
texts += [(start, end, words, colour, size, "Regular", at) for start, end, words, colour, size, at in SMALL]
# How many are left, large: 512, 256, ... 1. The second time only the facts that arrive count.
number = (LEFT, TOP + round(3.6 * LINE))
arrivals = [C["facts"] + k * C["each"] for k in range(BITS)]
again = [C["second"] + k * C["each"] * 0.5 for k in range(BITS) if ARRIVES[k]]
for times, before, end in ((arrivals, C["facts"] - 1.0, done + 0.45), (again, C["again"] + 1.2, C["second"] + 4.9)):
    marks = [before, *times, end]
    for k in range(len(times) + 1):
        texts.append((marks[k] + 0.02, marks[k + 1] + (0.0 if k < len(times) else 0.0), f"{2 ** (BITS - k):,}", TEXT if k < BITS else GOLD, BIG, "Medium", number))
with OUT.open("wb") as out:
    out.write(struct.pack("<I", len(texts) + len(CENTRE)))
    for start, end, words, colour, size, weight, (x, y) in texts:
        image, dx, dy = mask(words, font(round(size * K), weight))
        out.write(struct.pack("<ffIIII3f", start, end, round(x * K) + dx, round(y * K) + dy, *image.size, *linear(colour)) + image.tobytes())
    for start, end, words, colour, size, y in CENTRE:
        image, dx, dy = mask(words, font(round(size * K), "Medium"))
        out.write(struct.pack("<ffIIII3f", start, end, (W - image.width) // 2, round(y * H), *image.size, *linear(colour)) + image.tobytes())
    points = law()
    out.write(struct.pack("<I", len(points)) + b"".join(struct.pack("<2f", *p) for p in points))
    out.write(struct.pack("<10f", *CLOCK.values()) + struct.pack("<10I", *ARRIVES) + struct.pack("<2I", REAL["of"], REAL["projects"]))
print(len(texts), "texts,", len(points), "points in the equation", file=sys.stderr)
