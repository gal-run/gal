"""Finish simulation "Layer lab": put Blender's stage into the frame under one line of large type, the paper's
question, then its finding, then the proposed name, with labels on the hubs and the settings paths and nothing else to
read: the picture and the music carry the rest. On the drop the frame flashes and a ring runs out from the controls;
each kick after it pulses the glow. Then encode H.264 with the music. Type is sized for a phone.

Two layouts: portrait, 4:5 (1080 x 1350), the headline above the stage; and with --layout landscape the 16:9 cut
(1920 x 1080, for feeds that play landscape video), the stage rendered 10% larger (scene.py --percent 110) on the left
and the headline in large type on the right.

  python finish.py AGENTS WORK_DIR [--layout landscape] [--frames 1,241] [--audio music.wav] [--out video.mp4]

Every number and name drawn comes from a file: AGENTS (prepare.py) and the scene's overlay.json (timing
and screen positions). Needs numpy, Pillow, imageio-ffmpeg and JetBrains Mono (SIL OFL).
"""
from __future__ import annotations

import argparse
import functools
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
OV = json.load(open(WORK / "overlay.json", encoding="utf-8"))
FPS, NF = OV["fps"], OV["frames"]
SCAN, WAVE, CONTROLS = OV["scan"], OV["wave"], OV["controls"]
STANDARDS = OV["standards"]
DROP = CONTROLS[0]                  # the music drops, the camera cuts in and the closing wave starts
BEATS = [SCAN[0] + OV["beat"] * k for k in range(int(OV["duration"] / OV["beat"]) + 2)]
KICKS = [b for b in BEATS if b >= DROP - 0.01]
QUESTION = min((b, b + OV["beat"]) for b in BEATS if b >= 2.75)   # on the beat near 3 s, the question turns to the finding
ANSWER = (DROP + 1.5, DROP + 2.0)   # on the beat, the finding turns to the proposal
REPO = "github.com/gal-run/gal"

W, H, MARGIN = 1080, 1350, 16
STAGE_Y = 400                       # the stage (1080 x 800) sits below the headline

# the landscape cut: the stage (scene.py --percent 110) on the left, centred top to bottom, the headline on the right
LW, LH, LM = 1920, 1080, 40
L_STAGE = 1.1                       # the stage's scale against the portrait
L_STAGE_XY = (round(LM - MARGIN * L_STAGE), 100)
L_COL = (1262, LW - LM)             # the headline's left and right edges

INK, DIM = "#dfe4ea", "#858c94"
# The GAL mark's colours as light tints, by what each part of the mark stands for: the model's purple for guidance
# (text the model reads), the harness's cyan for controls (values the harness enforces), the layer's green for its name.
GUIDE, CTRL, LAYER = "#b9a4f5", "#8fdcff", "#86efac"
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))


@functools.cache
def sized(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return sized(str(MONO / f"JetBrainsMono-{style}.ttf"), size)


class Scaled:
    """Draws in the portrait frame's coordinates onto another frame: every point is scaled by s and moved by (dx, dy),
    and every type size and stroke scaled by s. The landscape cut draws the stage labels with it, unchanged."""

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
                  "/".join(["…"] + parts[-2:]), "/".join(parts[:2] + ["…"] + parts[-1:]),
                  "/".join(["…"] + parts[-1:])):
        if d.textlength(short, font=f) <= width:
            return short
    return fit(d, s, f, width)


def pulse(t: float) -> float:
    """1 on a kick of the drop, falling away over about a tenth of a second."""
    return max((float(np.exp(-(t - b) / 0.11)) for b in KICKS if 0 <= t - b < 0.5), default=0.0)


def bloom(img: Image.Image, boost: float = 1.0) -> Image.Image:
    a = np.asarray(img, dtype=np.float32) / 255.0
    glow = np.zeros_like(a)
    for radius, gain in ((2, 0.22), (8, 0.16), (24, 0.1)):   # a soft glow: the strands stay fine
        glow += boost * gain * np.asarray(img.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0
    return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(glow, 0, 1)), 0, 1) * 255).astype(np.uint8))


def stage_image(f: int, folder: str, scale: float) -> Image.Image:
    """The stage frame with the drop's ring running out from the settings paths (drawn before the glow, so it glows),
    and the glow pulsing on each kick."""
    t = (f - 1) / FPS
    stage = Image.open(WORK / folder / f"{f:04d}.png").convert("RGB")
    x = (t - DROP) / 0.8
    if 0 <= x < 1:
        ends = OV["screen"][f - 1]["ends"].values()
        cx = sum(e[0] for e in ends) / len(ends) * scale
        cy = sum(e[1] for e in ends) / len(ends) * scale
        r = (30 + 1300 * (1 - (1 - x) ** 2)) * scale
        ring = Image.new("RGB", stage.size)
        ImageDraw.Draw(ring).ellipse((cx - r, cy - r * 0.55, cx + r, cy + r * 0.55),
                                     outline=mix("#000000", CTRL, 1 - x), width=max(2, round(5 * scale * (1 - x))))
        lit = np.asarray(stage, np.int16) + np.asarray(ring, np.int16)
        stage = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8))
    return bloom(stage, 1 + 0.6 * pulse(t))


def flash(img: Image.Image, t: float) -> Image.Image:
    """The cut on the drop opens on a white flash that fades in a few frames."""
    k = 0.45 * float(np.exp(-(t - DROP) / 0.07)) if t >= DROP else 0.0
    if k < 0.01:
        return img
    a = np.asarray(img, np.float32)
    return Image.fromarray((a + (255 - a) * k).astype(np.uint8))


# ---- the data the labels and the headline show ----
PATHS = sorted({p for a in AG for p in a["settings"]})
CORE = {"AGENTS.md", "MCP", "Agent Skills"}       # the three configuration standards the Agentic AI Foundation hosts
N_CORE = sum(CORE <= set(a["standards"]) for a in AG)
N_NAMES = len({p.rsplit("/", 1)[-1] for p in PATHS})   # different settings file names
USERS = {p: [k for k, a in enumerate(AG) if p in a["settings"]] for p in PATHS}


# ---- drawing ----
def headline_lines(t: float, landscape: bool) -> tuple[list[list[tuple[str, str]]], float]:
    """The question, from QUESTION the finding, from ANSWER the proposal, set line by line for the layout; and how far
    the card showing has faded in (each fades out over the first half of its turn and the next fades in over the second)."""
    def ramp(a: float, b: float) -> float:
        return min(max((t - a) / (b - a), 0.0), 1.0)
    q_mid, a_mid = sum(QUESTION) / 2, sum(ANSWER) / 2
    if t < q_mid:
        k = 1 - ramp(QUESTION[0], q_mid)
        if landscape:
            return [[("What shapes", INK)], [("a coding agent,", INK)], [("and what is", INK)], [("it called?", INK)]], k
        return [[("What shapes a coding agent,", INK)], [("and what is it called?", INK)]], k
    if t < a_mid:
        k = ramp(q_mid, QUESTION[1]) * (1 - ramp(ANSWER[0], a_mid))
        if landscape:
            return [[(f"{N_CORE} of {N} support", INK)], [("the same ", INK), (f"{len(CORE)} open", GUIDE)],
                    [("standards.", GUIDE)], [], [("No standard", INK)], [("covers ", INK), ("what", CTRL)],
                    [("they enforce:", CTRL)], [(f"{N_NAMES} different", INK)], [("settings file", INK)],
                    [("names.", INK)]], k
        return [[(f"{N_CORE} of {N} support the same", INK)], [(f"{len(CORE)} open standards.", GUIDE)],
                [("No standard covers", INK)], [("what they enforce:", CTRL)],
                [(f"{N_NAMES} different settings file names.", INK)]], k
    k = ramp(a_mid, ANSWER[1])                           # the proposal fades in and holds
    if landscape:
        return [[("We propose:", INK)], [("agent", LAYER)], [("configuration", LAYER)], [],
                [("= ", INK), ("guidance", GUIDE), (" +", INK)], [("controls", CTRL)]], k
    return [[("We propose:", INK)], [("agent configuration", LAYER)],
            [("= ", INK), ("guidance", GUIDE), (" + ", INK), ("controls", CTRL)]], k


def headline(d: ImageDraw.ImageDraw, t: float, box: tuple[float, float, float, float], size: int,
             landscape: bool) -> None:
    """The headline in large type from (x0, y0), inside x1 and y1 (a size smaller if a card would not fit)."""
    x0, y0, x1, y1 = box
    lines, k = headline_lines(t, landscape)
    longest = max(sum(d.textlength(text, font=font("Medium", size)) for text, _ in parts) for parts in lines if parts)
    f = font("Medium", int(size * min(1.0, (x1 - x0) / longest, (y1 - y0) / (len(lines) * size * 1.18))))
    for row, parts in enumerate(lines):
        x = x0
        for text, colour in parts:
            d.text((x, y0 + row * f.size * 1.18), text, font=f, fill=mix("#000000", colour, k))
            x += d.textlength(text, font=f)


def credit(d: ImageDraw.ImageDraw, t: float, x0: float, x1: float, y: float, size: int) -> None:
    """Small, at the foot: whose research and which question; the repository joins it with the answer, at the right
    of the same line, or on the line above where both do not fit."""
    f, who = font("Medium", size), "GAL RESEARCH · QUESTION 001"
    d.text((x0, y), who, font=f, fill=DIM)
    k = min(max((t - ANSWER[0]) / (ANSWER[1] - ANSWER[0]), 0.0), 1.0)
    if d.textlength(who + "    " + REPO, font=f) <= x1 - x0:
        d.text((x1 - d.textlength(REPO, font=f), y), REPO, font=f, fill=mix("#000000", INK, k))
    else:
        d.text((x0, y - round(size * 1.6)), REPO, font=f, fill=mix("#000000", INK, k))


def hub_lines() -> dict[str, list[str]]:
    """A standard's name on one line, or over two where, anywhere in the video, one line would cover its hub (a hub
    near the stage's left edge); decided once, so a label never changes shape as the camera moves."""
    f1, out = font("SemiBold", 28), {}
    for s in STANDARDS:
        xs = [sc["hubs"][s][0] for sc in OV["screen"] if 60 <= sc["hubs"][s][0] <= OV["stage"][0]]
        out[s] = s.split(" ") if xs and f1.getlength(s) > min(xs) - 62 - MARGIN else [s]
    return out


HUB_LINES = hub_lines()


def stage_labels(d: ImageDraw.ImageDraw, f: int, t: float) -> None:
    """Labels on what is in the stage; in the close shot after the cut they wait, and come back as it pulls out."""
    sc = OV["screen"][f - 1]
    stage_w, stage_h = OV["stage"]
    back = 1.0 if t < DROP else min(max((t - DROP - 0.9) / 0.6, 0.0), 1.0)
    if back == 0:
        return
    f1, f2 = font("SemiBold", 28), font("Medium", 21)
    blocks = []                         # (top, s, x, y): each label a block of name lines and the count
    for s in STANDARDS:
        x, y = sc["hubs"][s]
        if 60 <= x <= stage_w and 0 <= y <= stage_h:
            blocks.append([y - 34 - 31 * (len(HUB_LINES[s]) - 1), s, x, y])
    blocks.sort()
    for i in range(1, len(blocks)):     # nudged down so no label touches the one above
        blocks[i][0] = max(blocks[i][0], blocks[i - 1][0] + 31 * len(HUB_LINES[blocks[i - 1][1]]) + 30)
    for top, s, x, y in blocks:
        users = [k for k, a in enumerate(AG) if s in a["standards"]]
        b = keyed(f, [SCAN[k] for k in users])
        sub = f"{sum(t >= SCAN[k] - 0.06 for k in users)} of {N}"
        lines = HUB_LINES[s]
        right = max(x - 62, MARGIN + max(d.textlength(w, font=f1) for w in lines + [sub]))
        for i, w in enumerate(lines):
            d.text((right - d.textlength(w, font=f1), STAGE_Y + top + 31 * i), w, font=f1,
                   fill=mix("#000000", mix(INK, "#ffffff", b), back), stroke_width=6, stroke_fill="#000000")
        d.text((right - d.textlength(sub, font=f2), STAGE_Y + top + 31 * len(lines) + 5), sub, font=f2,
               fill=mix("#000000", mix(DIM, INK, b), back), stroke_width=5, stroke_fill="#000000")
    # the settings paths: one aligned column of labels right of the end points, each joined to its point by a fine
    # leader, nudged apart so no two overlap; shown once an agent that names it is scanned, lit in the wave
    ends = sorted((sc["ends"][p][1], sc["ends"][p][0], p) for p in PATHS
                  if 0 <= sc["ends"][p][0] <= stage_w - 120 and 0 <= sc["ends"][p][1] <= stage_h)
    if not ends:
        return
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
        if not any(t >= SCAN[k] + OV["grow"] for k in USERS[p]):   # shown when the first strand reaches it
            continue
        lit = any(t >= WAVE[k] - 0.06 for k in USERS[p])
        base = "#8fcfea" if lit else "#949ba3"
        d.line((x + 5, STAGE_Y + y, col - 8, STAGE_Y + ly, col - 3, STAGE_Y + ly),
               fill=mix("#000000", mix("#2e4752" if lit else "#33373d", "#7cc4e2" if wave else "#8a9199", b), back),
               width=1)
        count = f" · {len(USERS[p])}" if len(USERS[p]) > 1 else ""
        fl = f3
        name = fit_path(d, p, fl, W - MARGIN - col - d.textlength(count, font=fl))
        if name != p and name.count("/") < 2:      # only "…/file" fits: a size smaller keeps its folder
            fl = font("Regular", 16)
            name = fit_path(d, p, fl, W - MARGIN - col - d.textlength(count, font=fl))
        d.text((col, STAGE_Y + ly - 11), name + count, font=fl,
               fill=mix("#000000", mix(base, "#d9f3ff" if wave else "#ffffff", b), back), stroke_width=2,
               stroke_fill="#000000")


def frame_portrait(f: int, folder: str = "stage") -> Image.Image:
    t = (f - 1) / FPS
    img = Image.new("RGB", (W, H), "#000000")
    img.paste(stage_image(f, folder, 1.0), (0, STAGE_Y))
    d = ImageDraw.Draw(img)
    headline(d, t, (MARGIN + 24, 64, W - MARGIN - 24, STAGE_Y - 16), 62, landscape=False)
    stage_labels(d, f, t)
    credit(d, t, MARGIN + 24, W - MARGIN - 24, H - 64, 24)
    return flash(img, t)


def frame_landscape(f: int, folder: str = "stage") -> Image.Image:
    t = (f - 1) / FPS
    img = Image.new("RGB", (LW, LH), "#000000")
    path = WORK / folder / f"{f:04d}.png"
    want = tuple(round(v * L_STAGE) for v in OV["stage"])
    if Image.open(path).size != want:
        raise SystemExit(f"{path} is not {want[0]} x {want[1]}; the landscape cut needs the stage rendered "
                         f"at {want[0]} x {want[1]} (scene.py --percent {round(L_STAGE * 100)})")
    img.paste(stage_image(f, folder, L_STAGE), L_STAGE_XY)
    d = ImageDraw.Draw(img)
    headline(d, t, (L_COL[0], 250, L_COL[1], LH - 150), 66, landscape=True)
    stage_labels(Scaled(d, L_STAGE, L_STAGE_XY[0], L_STAGE_XY[1] - STAGE_Y * L_STAGE), f, t)
    credit(d, t, L_COL[0], L_COL[1], LH - 40 - 26, 22)
    return flash(img, t)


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
