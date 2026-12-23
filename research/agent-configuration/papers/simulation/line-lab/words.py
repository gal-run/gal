#!/usr/bin/env python3
"""The words of "Line lab" for the renderer: the text beside the picture as masks, and the words inside it as points of light. The agents of the data file go with them.

  python3 words.py lines-20261214.json WIDTH HEIGHT OUT.bin

Set in JetBrains Mono (SIL OFL). Needs Pillow. The numbers in the text come from the data file.
"""
import json
import os
import random
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FILE = json.load(open(sys.argv[1], encoding="utf-8"))
DATA, W, H, OUT = FILE["count"], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))
WIDE = W > H
K = (H / 1080) if WIDE else (W / 1080)
TEXT, DIM, ADVICE, LOCK, IDEA = "f2f2f2", "7d8088", "b59cff", "8fdcff", "8df0a8"
PAGE, SOFT, HARD, OTHER, READ, TAKE, END, LAST = 4, 10, 14, 18, 20, 24, 28, 34
SIZE, LINE, LEFT, TOP = (56, 76, 1226, 392) if WIDE else (52, 66, 72, 922)

# (from, to, [(words, colour, when the line comes)])
SAID = [
    (0.5, PAGE, [("An AI agent", TEXT, 0), ("writes code", TEXT, 0), ("for you.", TEXT, 0)]),
    (PAGE + 0.2, SOFT, [("You write down", TEXT, 0), ("how it should", TEXT, 0), ("work.", TEXT, 0), ("", TEXT, 0), ("That page is its", IDEA, 3.2), ("configuration.", IDEA, 3.2)]),
    (SOFT + 0.1, HARD, [("Some lines are", TEXT, 0), ("advice.", ADVICE, 0), ("", TEXT, 0), ("The agent can", TEXT, 1.7), ("ignore them.", TEXT, 1.7)]),
    (HARD + 0.1, OTHER, [("Some lines are", TEXT, 0), ("locks.", LOCK, 0), ("", TEXT, 0), ("It can\u2019t get past", TEXT, 1.4), ("a good one.", TEXT, 1.4)]),
    (OTHER + 0.1, READ, [("Now change", TEXT, 0), ("the agent.", TEXT, 0)]),
    (READ + 0.1, TAKE, [("The advice", ADVICE, 0), ("comes along.", ADVICE, 0), ("", TEXT, 0), (f"{DATA['advice']} of {DATA['agents']} agents", TEXT, 1.5), ("can read it.", TEXT, 1.5)]),
    (TAKE + 0.1, END, [("Most locks", LOCK, 0), ("stay behind.", LOCK, 0), ("", TEXT, 0), (f"{DATA['lock']} of {DATA['others']} others", TEXT, 1.5), ("can use them.", TEXT, 1.5)]),
    (END + 0.1, LAST + 1, [("So ask of", TEXT, 0), ("every line:", TEXT, 0), ("", TEXT, 0), ("Does it arrive?", ADVICE, 0.9), ("Does it hold?", LOCK, 1.9)]),
]
NOTE = ("What the makers\u2019 own pages say, December 2026. Advice: AGENTS.md. Locks: hooks written for Claude Code." if WIDE
        else "The makers\u2019 own pages, December 2026. AGENTS.md; Claude Code hooks.")
SMALL = [(READ + 1.6, END, NOTE, DIM, 19 if WIDE else 21, (72, 1008) if WIDE else (72, 1270)),
         (END + 2.6, LAST + 1, "gal.run/research/configurations", TEXT, 24, (LEFT, 1003) if WIDE else (72, 1262))]
INSIDE = ["Keep answers short.", "Write tests first.", "Never open passwords.", "\u2022" * 8, "AI agent", "passwords"]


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


with OUT.open("wb") as out:
    texts = [(start + late, end, words, colour, SIZE, "Medium", (LEFT, TOP + row * LINE)) for start, end, rows in SAID for row, (words, colour, late) in enumerate(rows) if words]
    texts += [(start, end, words, colour, size, "Regular", at) for start, end, words, colour, size, at in SMALL]
    out.write(struct.pack("<I", len(texts)))
    for start, end, words, colour, size, weight, (x, y) in texts:
        image, dx, dy = mask(words, font(round(size * K), weight))
        out.write(struct.pack("<ffIIII3f", start, end, round(x * K) + dx, round(y * K) + dy, *image.size, *linear(colour)))
        out.write(image.tobytes())
    out.write(struct.pack("<I", len(INSIDE)))
    dice, face = random.Random(4), font(240)
    for words in INSIDE:                               # each point: across and up, in heights of a line, from the middle of its left edge
        image, dx, dy = mask(words, face)
        w, h = image.size
        data, points = image.tobytes(), []
        step = 3.2
        for row in range(int(h / step)):
            for col in range(int(w / step)):
                x, y = (col + dice.random()) * step, (row + dice.random()) * step
                if x < w and y < h and data[int(y) * w + int(x)] > 127:
                    points += [(x + dx) / 240, (160 - y - dy) / 240]
        out.write(struct.pack("<If", len(points) // 2, face.getlength(words) / 240))
        out.write(struct.pack(f"<{len(points)}f", *points))
        print(f"{words}: {len(points) // 2} points", file=sys.stderr)
    out.write(struct.pack("<I", len(FILE["agents"])))
    for agent in FILE["agents"]:                       # -1: the lock was written for this one
        out.write(struct.pack("<4f", agent["advice"], -1 if agent["lock"] is None else agent["lock"], agent["advice_at"], agent["lock_at"]))
