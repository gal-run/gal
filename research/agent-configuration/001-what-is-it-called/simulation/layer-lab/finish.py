"""Finish simulation "Layer lab": put Blender's stage into the 1080 x 1350 frame under a headline (the finding, then
the answer) and a header of counters, with labels on the hubs and settings paths, one line of findings and two
full-width panels, then encode H.264 with the music. Type is sized for a phone, where the frame shows at about a third.

With --layout landscape it makes the 16:9 cut (1920 x 1080, for feeds that play landscape video): the same headline
across the top, the stage rendered 10% larger (scene.py --percent 110) on the left with the same labels, and on the
right a column of the counters, the findings and the scan panel. It leaves out the arXiv panel: a phone shows that
frame at about a fifth of its width, too small to read it.

  python finish.py AGENTS PARTICLES LEAN WORK_DIR [--layout landscape] [--frames 1,241] [--audio music.wav]
                    [--out video.mp4]

Every number and name drawn comes from a file: AGENTS (prepare.py of one-layer), PARTICLES (the sense coding, M2, of
four-meanings), LEAN (the formal model, whose file hash is shown beside its check mark; `lake build` checks it) and the
scene's overlay.json (timing and screen positions). Needs numpy, Pillow, imageio-ffmpeg and JetBrains Mono (SIL OFL).
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import subprocess
from multiprocessing import Pool
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser(prog="finish.py")
ap.add_argument("agents")
ap.add_argument("particles")
ap.add_argument("lean")
ap.add_argument("work")
ap.add_argument("--frames", help="comma-separated frames to write as review stills instead of the video")
ap.add_argument("--from", dest="source", choices=("review", "stage"), default="review",
                help="where the stills' stage frames are: review/ (scene.py --frames) or stage/ (a full render)")
ap.add_argument("--audio", help="WAV file to mux under the video")
ap.add_argument("--out", help="the video; default WORK/layer-lab.mp4")
ap.add_argument("--layout", choices=("portrait", "landscape"), default="portrait",
                help="portrait: 4:5, 1080 x 1350; landscape: 16:9, 1920 x 1080, from a stage rendered at --percent 110")
ARGS = ap.parse_args()
WORK = Path(ARGS.work)
AG = json.load(open(ARGS.agents, encoding="utf-8"))["agents"]
N = len(AG)
M2 = json.load(open(ARGS.particles, encoding="utf-8"))
LEAN = Path(ARGS.lean).read_bytes()
LEAN_SHA = hashlib.sha256(LEAN).hexdigest()[:7]
OV = json.load(open(WORK / "overlay.json", encoding="utf-8"))
FPS, NF = OV["fps"], OV["frames"]
SCAN, WAVE, CONTROLS = OV["scan"], OV["wave"], OV["controls"]
STANDARDS = OV["standards"]
PAYOFF = max(WAVE)                  # the last controls bundle lights: "0" lands

W, H = 1080, 1350
STAGE_Y = 200                       # the stage (1080 x 800) sits below the headline and the counters
LINE_Y = STAGE_Y + 800              # the line of findings
PANEL_Y, PANEL_HS, GAP, MARGIN = 1046, (140, 148), 8, 16   # two full-width panels: the scan, then arXiv
ANSWER = (15.0, 15.5)               # the headline turns from the finding to the answer, during the closing wave
REPO = "github.com/gal-run/gal"

# the landscape cut: the headline scaled from the portrait's across the top, the stage (scene.py --percent 110) on the
# left with its hub labels in line with the headline, and a column on the right
LW, LH, LM = 1920, 1080, 40
L_HEAD, L_STAGE = 1.5, 1.1          # the headline's and the stage's scale against the portrait
L_STAGE_XY = (round(LM - MARGIN * L_STAGE), 184)
L_COL = (1244, LW - LM)             # the column's left and right edges

INK, DIM, FAINT, EDGE, PANEL, AMBER = "#dfe4ea", "#858c94", "#4a5057", "#262a2f", "#0b0c0e", "#ffa13d"
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))


@functools.cache
def sized(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return sized(str(MONO / f"JetBrainsMono-{style}.ttf"), size)


class Scaled:
    """Draws in the portrait frame's coordinates onto another frame: every point is scaled by s and moved by (dx, dy),
    and every type size and stroke scaled by s. The landscape cut draws the headline and the stage labels with it,
    unchanged."""

    def __init__(self, d: ImageDraw.ImageDraw, s: float, dx: float, dy: float):
        self.d, self.s, self.dx, self.dy = d, s, dx, dy

    def _xy(self, xy) -> list[float]:
        it = iter(xy)
        return [v for x, y in zip(it, it) for v in (x * self.s + self.dx, y * self.s + self.dy)]

    def _font(self, f: ImageFont.FreeTypeFont) -> ImageFont.FreeTypeFont:
        return sized(f.path, round(f.size * self.s))

    def textlength(self, text: str, font: ImageFont.FreeTypeFont) -> float:
        return self.d.textlength(text, font=self._font(font)) / self.s

    def text(self, xy, text: str, font: ImageFont.FreeTypeFont, fill: str, stroke_width: int = 0,
             stroke_fill: str | None = None) -> None:
        self.d.text(tuple(self._xy(xy)), text, font=self._font(font), fill=fill,
                    stroke_width=round(stroke_width * self.s), stroke_fill=stroke_fill)

    def line(self, xy, fill: str, width: int = 1) -> None:
        self.d.line(self._xy(xy), fill=fill, width=max(1, round(width * self.s)))


def mix(c1: str, c2: str, x: float) -> str:
    a = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], float)
    b = np.array([int(c2[i:i + 2], 16) for i in (1, 3, 5)], float)
    r = (a + (b - a) * min(max(x, 0.0), 1.0)).round().astype(int)
    return "#%02x%02x%02x" % tuple(r)


def flare(t: float, moments) -> float:
    """1 just after a moment, falling to 0 over 0.9 s (as the scene's flares do)."""
    best = 0.0
    for m in moments:
        if m - 0.06 <= t <= m + 0.9:
            best = max(best, min(1.0, (t - m + 0.06) / 0.12) if t < m + 0.06 else 1 - (t - m - 0.06) / 0.84)
    return best


def keyed(f: int, moments) -> float:
    """A flare exactly as scene.py keys it: 0 at 0.06 s before each moment, 1 at 0.06 s after, 0 at 0.9 s after,
    linear between keys, a later key replacing an earlier one on the same frame."""
    keys = {1: 0.0}
    for m in sorted(moments):
        for t, v in ((max(m - 0.06, 0.0), 0.0), (m + 0.06, 1.0), (m + 0.9, 0.0)):
            keys[round(t * FPS) + 1] = v
    frames = sorted(keys)
    for a, b in zip(frames, frames[1:]):
        if a <= f <= b:
            return keys[a] + (keys[b] - keys[a]) * (f - a) / (b - a)
    return keys[frames[-1]]


def fit(d: ImageDraw.ImageDraw, s: str, f, width: float) -> str:
    if d.textlength(s, font=f) <= width:
        return s
    while s and d.textlength(s + "…", font=f) > width:
        s = s[:-1]
    return s + "…"


def fit_path(d: ImageDraw.ImageDraw, s: str, f, width: float) -> str:
    """A path cut in the middle, keeping what tells it apart: its file name and the folder holding it, else its
    first folders (~/.config/goose/config.yaml -> ~/…/goose/config.yaml, ~/.gemini/…/settings.json)."""
    parts = s.split("/")
    if d.textlength(s, font=f) <= width or len(parts) < 3:
        return fit(d, s, f, width)
    for short in ("/".join(parts[:2] + ["…"] + parts[-2:]), "/".join(parts[:1] + ["…"] + parts[-2:]),
                  "/".join(["…"] + parts[-2:]), "/".join(parts[:2] + ["…"] + parts[-1:]), "/".join(["…"] + parts[-1:])):
        if d.textlength(short, font=f) <= width:
            return short
    return fit(d, s, f, width)


def bloom(img: Image.Image) -> Image.Image:
    a = np.asarray(img, dtype=np.float32) / 255.0
    glow = np.zeros_like(a)
    for radius, gain in ((3, 0.35), (10, 0.3), (28, 0.22)):
        glow += gain * np.asarray(img.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0
    return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(glow, 0, 1)), 0, 1) * 255).astype(np.uint8))


# ---- the data the labels and panels show ----
PATHS = sorted({p for a in AG for p in a["settings"]})
USERS = {p: [k for k, a in enumerate(AG) if p in a["settings"]] for p in PATHS}
SENSES = M2["senses"]
DOTS = []                            # the sense of each of the 329 uses, layer first
for code in ("C", "M", "S", "O"):
    DOTS += [code] * SENSES[code]


def scanned(t: float) -> list[dict]:
    """The agents scanned by t, in scan order."""
    return [a for a, s in zip(AG, SCAN) if t >= s - 0.06]


def current(t: float) -> int:
    """The agent being scanned at t (the last one once the scan is over)."""
    k = 0
    for i, s in enumerate(SCAN):
        if t >= s - 0.06:
            k = i
    return k


def focus(t: float) -> int:
    """The agent the scan panel shows: the one being scanned, then in the closing wave the one whose controls light."""
    k = current(t)
    if t >= CONTROLS[0] - 0.06:
        k = max((j for j in range(N) if WAVE[j] - 0.06 <= t), key=lambda j: WAVE[j], default=k)
    return k


# ---- drawing ----
def headline(d: ImageDraw.ImageDraw, t: float, width: float = W) -> None:
    """The finding from the first frame, then the answer: two lines a phone can read. What is set right is set against
    `width` (the landscape cut's headline runs wider than the portrait's frame)."""
    fk = font("Medium", 20)
    d.text((MARGIN, 8), f"GAL RESEARCH · QUESTION 001 · {N} CODING AGENTS, THEIR OWN DOCS", font=fk, fill=DIM)
    lean = f"LEAN 4 ✓ {LEAN_SHA}"
    d.text((width - MARGIN - d.textlength(lean, font=fk), 8), lean, font=fk, fill=DIM)
    f = font("SemiBold", 36)
    mid = (ANSWER[0] + ANSWER[1]) / 2
    if t < mid:                         # the finding fades out over the first half of ANSWER
        k = 1 - min(max((t - ANSWER[0]) / (mid - ANSWER[0]), 0.0), 1.0)
        lines = [[(f"{N} coding agents share {len(STANDARDS)} open standards.", INK)],
                 [("What they enforce has ", INK), ("no stable standard.", AMBER)]]
    else:                               # the answer fades in over the second half and holds
        k = min(max((t - mid) / (ANSWER[1] - mid), 0.0), 1.0)
        lines = [[("Name the layer: ", INK), ("agent configuration", "#ffffff")],
                 [("= guidance + ", INK), ("controls", AMBER)]]
        fr = font("Medium", 20)
        d.text((width - MARGIN - d.textlength(REPO, font=fr), 92), REPO, font=fr, fill=mix("#000000", DIM, k))
    for row, parts in enumerate(lines):
        x = MARGIN
        for text, colour in parts:
            d.text((x, 30 + row * 44), text, font=f, fill=mix("#000000", colour, k))
            x += d.textlength(text, font=f)


def counters(t: float) -> list[tuple[str, str, str, str]]:
    """The counters, run with the scan (each counts the agents scanned so far): label, value and their colours. A value
    flashes as an agent it counts is scanned; the last, the 0, flashes white as the last controls bundle lights."""
    seen = scanned(t)
    paths = {p for a in seen for p in a["settings"]}
    wave = t >= CONTROLS[0]
    landed = t >= PAYOFF - 0.06
    cols = [("AGENTS", f"{len(seen):02d}/{N}", INK, SCAN),
            ("READ AGENTS.md", str(sum("AGENTS.md" in a["standards"] for a in seen)), INK,
             [s for a, s in zip(AG, SCAN) if "AGENTS.md" in a["standards"]]),
            ("+ OWN FILE", str(sum(any(f != "AGENTS.md" for f in a["instruction"]) for a in seen)), INK,
             [s for a, s in zip(AG, SCAN) if any(f != "AGENTS.md" for f in a["instruction"])]),
            ("SETTINGS PATHS", str(len(paths)), AMBER if wave else INK,
             [s for a, s in zip(AG, SCAN) if a["settings"]]),
            ("STABLE CONTROL STANDARDS", "0", AMBER, [])]
    out = []
    for label, value, colour, moments in cols:
        final = label.startswith("STABLE")
        tick = flare(t, [s for s in moments if s <= t + 0.06]) if not wave else 0.0
        c = mix(colour, "#ffffff", 0.7 * tick)
        if final and landed:           # the payoff: the 0 flashes white and holds
            c = mix("#ffd9a8", "#ffffff", flare(t, [PAYOFF]))
        out.append((label, value, INK if final and landed else DIM, c))
    return out


def progress(d: ImageDraw.ImageDraw, t: float, x0: float, y0: float, x1: float, y1: float) -> None:
    """One segment per agent, lit as it is scanned, then a last amber segment for the closing wave."""
    seg = (x1 - x0 - 3 * N) / (N + 3)
    for k, s in enumerate(SCAN):
        xs = x0 + k * (seg + 3)
        lit = t >= s - 0.06
        hot = flare(t, [s]) if lit else 0.0
        d.rectangle((xs, y0, xs + seg, y1), fill=mix("#7d848c" if lit else EDGE, "#ffffff", hot))
    xs = x0 + N * (seg + 3)
    d.rectangle((xs, y0, x1, y1), fill=EDGE)
    frac = min(max((t - CONTROLS[0]) / (CONTROLS[1] - CONTROLS[0]), 0.0), 1.0)
    if frac:
        d.rectangle((xs, y0, xs + (x1 - xs) * frac, y1), fill=AMBER)


def header(d: ImageDraw.ImageDraw, t: float) -> None:
    headline(d, t)
    cols = counters(t)
    f1, f2 = font("Medium", 22), font("SemiBold", 36)
    widths = [max(d.textlength(c[0], font=f1), d.textlength(c[1], font=f2)) for c in cols]
    gap = (W - 2 * MARGIN - sum(widths)) / (len(cols) - 1)
    x = MARGIN
    for (label, value, label_fill, value_fill), w in zip(cols, widths):
        d.text((x, 124), label, font=f1, fill=label_fill)
        d.text((x, 144), value, font=f2, fill=value_fill)
        x += w + gap
    progress(d, t, MARGIN, 188, W - MARGIN, 194)


def stage_labels(d: ImageDraw.ImageDraw, f: int, t: float) -> None:
    sc = OV["screen"][f - 1]
    f1, f2 = font("SemiBold", 28), font("Medium", 21)
    for s in STANDARDS:
        x, y = sc["hubs"][s]
        users = [k for k, a in enumerate(AG) if s in a["standards"]]
        b = keyed(f, [SCAN[k] for k in users])
        sub = f"{sum(t >= SCAN[k] - 0.06 for k in users)} of {N}"
        right = max(x - 30, MARGIN + max(d.textlength(s, font=f1), d.textlength(sub, font=f2)))
        d.text((right - d.textlength(s, font=f1), STAGE_Y + y - 32), s, font=f1, fill=mix(INK, "#ffffff", b),
               stroke_width=4, stroke_fill="#000000")
        d.text((right - d.textlength(sub, font=f2), STAGE_Y + y + 2), sub, font=f2, fill=mix(DIM, INK, b),
               stroke_width=3, stroke_fill="#000000")
    # the settings paths: one aligned column of labels right of the end points, each joined to its point by a fine
    # leader, nudged apart so no two overlap; dim until the agents that name them are scanned, lit in the wave
    ends = sorted((sc["ends"][p][1], sc["ends"][p][0], p) for p in PATHS)
    col = max(x for _, x, _ in ends) + 14
    ys = [y for y, _, _ in ends]
    step = 23.0
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + step)
    ys[-1] = min(ys[-1], 800 - 12)
    for i in range(len(ys) - 2, -1, -1):
        ys[i] = min(ys[i], ys[i + 1] - step)
    f3 = font("Regular", 19)
    wave = t >= CONTROLS[0] - 0.06
    for (y, x, p), ly in zip(ends, ys):
        b = keyed(f, [SCAN[k] for k in USERS[p]] + [WAVE[k] for k in USERS[p]])
        found = any(t >= SCAN[k] - 0.06 for k in USERS[p])
        lit = any(t >= WAVE[k] - 0.06 for k in USERS[p])
        base = "#e0a050" if lit else ("#949ba3" if found else "#5c636b")
        d.line((x + 5, STAGE_Y + y, col - 8, STAGE_Y + ly, col - 3, STAGE_Y + ly),
               fill=mix("#6a4a24" if lit else "#33373d", "#c08040" if wave else "#8a9199", b), width=1)
        count = f" · {len(USERS[p])}" if len(USERS[p]) > 1 else ""
        fl = f3
        name = fit_path(d, p, fl, W - MARGIN - col - d.textlength(count, font=fl))
        if name != p and name.count("/") < 2:      # only "…/file" fits: a size smaller keeps its folder
            fl = font("Regular", 16)
            name = fit_path(d, p, fl, W - MARGIN - col - d.textlength(count, font=fl))
        d.text((col, STAGE_Y + ly - 11), name + count, font=fl, fill=mix(base, "#ffe2b8" if wave else "#ffffff", b),
               stroke_width=2, stroke_fill="#000000")


FINDINGS = (f"SHARED → {len(STANDARDS)} STANDARDS", f"CONTROLS → {len(PATHS)} PATHS, ", "NO STABLE STANDARD")


def no_standard(t: float) -> str:
    """The colour of "NO STABLE STANDARD": dim amber until the payoff, then a white flash that settles to amber."""
    return mix(AMBER, "#ffffff", flare(t, [PAYOFF])) if t >= PAYOFF - 0.06 else "#a86422"


def findings(d: ImageDraw.ImageDraw, t: float) -> None:
    f = font("SemiBold", 28)
    left, head, tail = FINDINGS
    y = LINE_Y + 6
    d.text((MARGIN, y), left, font=f, fill=INK)
    x = W - MARGIN - d.textlength(head + tail, font=f)
    d.text((x, y), head, font=f, fill=INK)
    d.text((x + d.textlength(head, font=f), y), tail, font=f, fill=no_standard(t))


def panel(d: ImageDraw.ImageDraw, box: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """A panel's frame; returns its inner box."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=PANEL, outline=EDGE)
    return x0 + 14, y0 + 8, x1 - 14, y1 - 8


def portrait_panel(i: int) -> tuple[float, float, float, float]:
    """Panel i of the portrait frame: full width, stacked under the line of findings."""
    y0 = PANEL_Y + sum(PANEL_HS[:i]) + i * GAP
    return MARGIN, y0, W - MARGIN, y0 + PANEL_HS[i]


def p_scan(d, t, k, box):
    """The agent being scanned (in the closing wave: whose controls are lighting), what it reads and what it sets."""
    x0, y0, x1, y1 = panel(d, box)
    a = AG[k]
    wave = t >= CONTROLS[0] - 0.06
    tag = f"{'CONTROLS' if wave else 'AGENT'} {k + 1:02d}/{N}"
    ft = font("SemiBold", 28)
    d.text((x1 - d.textlength(tag, font=ft), y0 + 8), tag, font=ft, fill=AMBER if wave else DIM)
    fn = font("SemiBold", 40)
    d.text((x0, y0), fit(d, a["name"], fn, x1 - x0 - d.textlength(tag, font=ft) - 24), font=fn, fill="#ffffff")
    reads = (["AGENTS.md"] if "AGENTS.md" in a["standards"] else []) + [x for x in a["instruction"] if x != "AGENTS.md"]
    fl, fv = font("Medium", 26), font("Regular", 26)
    vx = x0 + d.textlength("reads  ", font=fl)
    for row, (label, items, colour) in enumerate((("reads", reads, INK), ("sets", a["settings"], AMBER if wave else INK))):
        y = y0 + 50 + row * 34
        d.text((x0, y), label, font=fl, fill=DIM)
        d.text((vx, y), fit(d, ", ".join(items) or "none named", fv, x1 - vx), font=fv, fill=colour if items else DIM)
    cell = (x1 - x0 + 4) / N           # one cell per agent: scanned, current, lit in the wave
    for j in range(N):
        fill = INK if j == k else ("#5d646c" if SCAN[j] <= t else "#1f2226")
        if wave and WAVE[j] - 0.06 <= t:
            fill = AMBER if j == k else "#8a5a26"
        d.rectangle((x0 + j * cell, y1 - 6, x0 + (j + 1) * cell - 4, y1), fill=fill)


def p_senses(d, t, box):
    """The 329 arXiv uses as dots, the layer's first, with a sweep running across them; the count that means the layer."""
    x0, y0, x1, y1 = panel(d, box)
    cols = 30
    step = (y1 - y0) / -(-len(DOTS) // cols)
    sweep = (t % 4.0) / 4.0 * len(DOTS)
    for i, code in enumerate(DOTS):
        cx, cy = x0 + (i % cols + 0.5) * step, y0 + (i // cols + 0.5) * step
        near = max(0.0, 1 - abs(i - sweep) / 12)
        c = mix(INK if code == "C" else {"M": "#5d646c", "S": "#3a3f45", "O": "#2a2e33"}[code], "#ffffff", 0.85 * near)
        d.ellipse((cx - 0.36 * step, cy - 0.36 * step, cx + 0.36 * step, cy + 0.36 * step), fill=c)
    tx = x0 + cols * step + 28
    fm = font("Regular", 22)
    for row, meta in enumerate((f"{len(M2['phrases'])} phrases · {M2['first'][:4]}–{M2['last'][2:4]}",
                                f"two coders · κ {M2['kappa_sense']}")):
        d.text((x1 - d.textlength(meta, font=fm), y0 + 2 + row * 27), meta, font=fm, fill=DIM)
    d.text((tx, y0 - 4), f"{SENSES['C']} of {len(DOTS)}", font=font("SemiBold", 46), fill="#ffffff")
    d.text((tx, y0 + 58), "arXiv uses mean this layer", font=font("Medium", 28), fill=INK)
    rest = f"the rest: setup {SENSES['S']} · multi-agent {SENSES['M']} · other {SENSES['O']}"
    d.text((tx, y0 + 100), fit(d, rest, fm, x1 - tx), font=fm, fill=DIM)


def column(d: ImageDraw.ImageDraw, t: float) -> None:
    """The landscape cut's right-hand column: the counters one to a line, the scan's progress, the findings and the scan
    panel."""
    x0, x1 = L_COL
    fl, fv = font("Medium", 32), font("SemiBold", 56)
    y = 262                              # baseline of the first counter
    for label, value, label_fill, value_fill in counters(t):
        d.text((x0, y), label, font=fl, fill=label_fill, anchor="ls")
        d.text((x1, y), value, font=fv, fill=value_fill, anchor="rs")
        y += 76
    progress(d, t, x0, y - 44, x1, y - 34)
    ff = font("SemiBold", 42)
    left, head, tail = FINDINGS
    for row, (text, fill) in enumerate(((left, INK), (head.rstrip(), INK), (tail, no_standard(t)))):
        d.text((x0, y + 44 + row * 56), text, font=ff, fill=fill, anchor="ls")
    p_scan(d, t, focus(t), (x0, LH - 40 - 148, x1, LH - 40))


def frame_portrait(f: int, folder: str = "stage") -> Image.Image:
    t = (f - 1) / FPS
    img = Image.new("RGB", (W, H), "#000000")
    stage = Image.open(WORK / folder / f"{f:04d}.png").convert("RGB")
    img.paste(bloom(stage), (0, STAGE_Y))
    d = ImageDraw.Draw(img)
    header(d, t)
    stage_labels(d, f, t)
    findings(d, t)
    p_scan(d, t, focus(t), portrait_panel(0))
    p_senses(d, t, portrait_panel(1))
    return img


def frame_landscape(f: int, folder: str = "stage") -> Image.Image:
    t = (f - 1) / FPS
    img = Image.new("RGB", (LW, LH), "#000000")
    path = WORK / folder / f"{f:04d}.png"
    stage = Image.open(path).convert("RGB")
    want = tuple(round(v * L_STAGE) for v in OV["stage"])
    if stage.size != want:
        raise SystemExit(f"{path} is {stage.size[0]} x {stage.size[1]}; the landscape cut needs the stage rendered "
                         f"at {want[0]} x {want[1]} (scene.py --percent {round(L_STAGE * 100)})")
    img.paste(bloom(stage), L_STAGE_XY)
    d = ImageDraw.Draw(img)
    dx = LM - MARGIN * L_HEAD
    headline(Scaled(d, L_HEAD, dx, 0), t, width=(LW - LM - dx) / L_HEAD + MARGIN)
    stage_labels(Scaled(d, L_STAGE, L_STAGE_XY[0], L_STAGE_XY[1] - STAGE_Y * L_STAGE), f, t)
    column(d, t)
    return img


frame, SIZE = (frame_landscape, (LW, LH)) if ARGS.layout == "landscape" else (frame_portrait, (W, H))


def frame_bytes(f: int) -> bytes:
    return np.asarray(frame(f)).tobytes()


if ARGS.frames:
    (WORK / "review").mkdir(exist_ok=True)
    for f in (int(x) for x in ARGS.frames.split(",")):
        frame(f, ARGS.source).save(WORK / "review" / f"final-{f:04d}.png")
        print(f"review still {f} written", flush=True)
else:
    out = Path(ARGS.out) if ARGS.out else WORK / "layer-lab.mp4"
    silent = WORK / "silent.mp4"
    writer = imageio_ffmpeg.write_frames(str(silent), SIZE, fps=FPS, codec="libx264", quality=None,
                                         macro_block_size=1, pix_fmt_out="yuv420p",
                                         output_params=["-crf", "16", "-preset", "slow", "-movflags", "+faststart"])
    writer.send(None)
    with Pool(min(8, os.cpu_count() or 1)) as pool:  # frames are drawn in parallel and encoded in order
        for data in pool.imap(frame_bytes, range(1, NF + 1), chunksize=4):
            writer.send(data)
    writer.close()
    if ARGS.audio:
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(silent), "-i",
                        ARGS.audio, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", str(out)], check=True)
    else:
        silent.replace(out)
    print(out)
