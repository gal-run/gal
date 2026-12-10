"""Finish simulation "Layer lab": put Blender's stage into the 1080 x 1350 frame under a headline (the finding, then
the answer) and a header of counters, with labels on the hubs and settings paths, one line of findings and four
instrument panels, then encode H.264 with the music. Type is sized for a phone, where the frame shows at about a third.

  python finish.py AGENTS PARTICLES LEAN WORK_DIR [--frames 1,241] [--audio music.wav] [--out video.mp4]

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
ARGS = ap.parse_args()
WORK = Path(ARGS.work)
DATA = json.load(open(ARGS.agents, encoding="utf-8"))
AG = DATA["agents"]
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
PANEL_Y, PANEL_H, GAP, MARGIN = 1046, 146, 8, 16
PANEL_W = (W - 2 * MARGIN - GAP) // 2
ANSWER = (15.0, 15.5)               # the headline turns from the finding to the answer, during the closing wave
REPO = "github.com/gal-run/gal"

INK, DIM, FAINT, EDGE, PANEL, AMBER = "#dfe4ea", "#858c94", "#4a5057", "#262a2f", "#0b0c0e", "#ffa13d"
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))


@functools.cache
def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(MONO / f"JetBrainsMono-{style}.ttf"), size)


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


# ---- the data the panels show ----
PATHS = sorted({p for a in AG for p in a["settings"]})
USERS = {p: [k for k, a in enumerate(AG) if p in a["settings"]] for p in PATHS}
FORMATS = DATA["settings_formats"]
FORMAT_OF = {p: {"json": "JSON", "toml": "TOML", "yaml": "YAML", "yml": "YAML"}[p.rsplit(".", 1)[-1]] for p in PATHS}
assert {n: sum(1 for a in AG for p in a["settings"] if FORMAT_OF[p] == n) for n in FORMATS} == FORMATS, \
    "the formats by file extension must match the data's own counts"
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


# ---- drawing ----
def headline(d: ImageDraw.ImageDraw, t: float) -> None:
    """The finding from the first frame, then the answer: two lines a phone can read."""
    d.text((MARGIN, 8), f"GAL RESEARCH · QUESTION 001 · {N} CODING AGENTS, THEIR OWN DOCS", font=font("Medium", 17),
           fill=DIM)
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
        d.text((W - MARGIN - d.textlength(REPO, font=fr), 92), REPO, font=fr, fill=mix("#000000", DIM, k))
    for row, parts in enumerate(lines):
        x = MARGIN
        for text, colour in parts:
            d.text((x, 30 + row * 44), text, font=f, fill=mix("#000000", colour, k))
            x += d.textlength(text, font=f)


def header(d: ImageDraw.ImageDraw, t: float) -> None:
    headline(d, t)
    # the counters run with the scan: each counts the agents scanned so far
    seen = scanned(t)
    paths = {p for a in seen for p in a["settings"]}
    wave = t >= CONTROLS[0]
    cols = [("AGENTS", f"{len(seen):02d}/{N}", INK, SCAN),
            ("READ AGENTS.md", str(sum("AGENTS.md" in a["standards"] for a in seen)), INK,
             [s for a, s in zip(AG, SCAN) if "AGENTS.md" in a["standards"]]),
            ("+ OWN FILE", str(sum(any(f != "AGENTS.md" for f in a["instruction"]) for a in seen)), INK,
             [s for a, s in zip(AG, SCAN) if any(f != "AGENTS.md" for f in a["instruction"])]),
            ("SETTINGS PATHS", str(len(paths)), AMBER if wave else INK,
             [s for a, s in zip(AG, SCAN) if a["settings"]]),
            ("STABLE CONTROL STANDARDS", "0", AMBER, [])]
    f1, f2 = font("Medium", 19), font("SemiBold", 36)
    widths = [max(d.textlength(c[0], font=f1), d.textlength(c[1], font=f2)) for c in cols]
    gap = (W - 2 * MARGIN - sum(widths)) / (len(cols) - 1)
    x = MARGIN
    landed = t >= PAYOFF - 0.06
    for (label, value, colour, moments), w in zip(cols, widths):
        final = label.startswith("STABLE")
        d.text((x, 124), label, font=f1, fill=INK if final and landed else DIM)
        tick = flare(t, [s for s in moments if s <= t + 0.06]) if not wave else 0.0
        c = mix(colour, "#ffffff", 0.7 * tick)
        if final and landed:           # the payoff: the 0 flashes white and holds
            c = mix("#ffd9a8", "#ffffff", flare(t, [PAYOFF]))
        d.text((x, 144), value, font=f2, fill=c)
        x += w + gap
    # progress: one segment per agent, lit as it is scanned, then a last amber segment for the closing wave
    y0, y1 = 188, 194
    span = W - 2 * MARGIN
    seg = (span - 3 * N) / (N + 3)
    for k, s in enumerate(SCAN):
        xs = MARGIN + k * (seg + 3)
        lit = t >= s - 0.06
        hot = flare(t, [s]) if lit else 0.0
        d.rectangle((xs, y0, xs + seg, y1), fill=mix("#7d848c" if lit else EDGE, "#ffffff", hot))
    xs = MARGIN + N * (seg + 3)
    d.rectangle((xs, y0, W - MARGIN, y1), fill=EDGE)
    frac = min(max((t - CONTROLS[0]) / (CONTROLS[1] - CONTROLS[0]), 0.0), 1.0)
    if frac:
        d.rectangle((xs, y0, xs + (W - MARGIN - xs) * frac, y1), fill=AMBER)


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


def findings(d: ImageDraw.ImageDraw, t: float) -> None:
    f = font("SemiBold", 28)
    left = f"SHARED → {len(STANDARDS)} STANDARDS"
    head, tail = f"CONTROLS → {len(PATHS)} PATHS, ", "NO STABLE STANDARD"
    y = LINE_Y + 6
    d.text((MARGIN, y), left, font=f, fill=INK)
    x = W - MARGIN - d.textlength(head + tail, font=f)
    d.text((x, y), head, font=f, fill=INK)
    landed = t >= PAYOFF - 0.06
    d.text((x + d.textlength(head, font=f), y), tail, font=f,
           fill=mix(AMBER, "#ffffff", flare(t, [PAYOFF])) if landed else "#a86422")


def panel(d: ImageDraw.ImageDraw, i: int, title: str) -> tuple[int, int, int, int]:
    col, row = i % 2, i // 2
    x0 = MARGIN + col * (PANEL_W + GAP)
    y0 = PANEL_Y + row * (PANEL_H + GAP)
    d.rectangle((x0, y0, x0 + PANEL_W, y0 + PANEL_H), fill=PANEL, outline=EDGE)
    d.text((x0 + 10, y0 + 6), fit(d, f"{i + 1:02d}  {title}", font("Medium", 16), PANEL_W - 20), font=font("Medium", 16),
           fill=DIM)
    d.line((x0 + 10, y0 + 30, x0 + PANEL_W - 10, y0 + 30), fill=EDGE)
    return x0 + 10, y0 + 36, x0 + PANEL_W - 10, y0 + PANEL_H - 6


def p_standards(d, t, k):
    x0, y0, x1, y1 = panel(d, 0, "OPEN STANDARDS · AGENTS THAT USE THEM")
    f = font("Regular", 17)
    seen = scanned(t)
    rows = [(s, sum(s in a["standards"] for a in seen), INK) for s in STANDARDS] + [("controls (stable)", 0, AMBER)]
    bx0, bx1 = x0 + 196, x1 - 64
    for r, (name, n, colour) in enumerate(rows):
        y = y0 + r * 21
        lit = name in AG[k]["standards"] and t < CONTROLS[0]
        landed = colour == AMBER and t >= PAYOFF - 0.06   # the controls row lands with the payoff
        land = flare(t, [PAYOFF]) if landed else 0.0
        d.text((x0, y), name, font=f, fill=mix(INK if lit or landed else (AMBER if colour == AMBER else DIM), "#ffffff", land))
        d.text((x1 - d.textlength(f"{n}/{N}", font=f), y), f"{n}/{N}", font=f, fill=mix(colour, "#ffffff", land))
        d.rectangle((bx0, y + 7, bx1, y + 13), outline=EDGE)
        if n:
            d.rectangle((bx0, y + 7, bx0 + (bx1 - bx0) * n / N, y + 13), fill=INK if lit else "#9aa1a8")
        elif colour == AMBER:
            d.text((bx0 + 6, y + 1), "no stable standard", font=font("Regular", 15), fill=AMBER)


def p_dispatch(d, t, k):
    x0, y0, x1, y1 = panel(d, 1, "SCAN · AGENT BY AGENT")
    a = AG[k]
    wave = t >= CONTROLS[0] - 0.06
    tag = f"{k + 1:02d}/{N}" + (" · controls" if wave else "")
    ft = font("Regular", 17)
    d.text((x1 - d.textlength(tag, font=ft), y0 + 5), tag, font=ft, fill=AMBER if wave else DIM)
    fn = font("SemiBold", 25)
    d.text((x0, y0), fit(d, a["name"], fn, x1 - x0 - d.textlength(tag, font=ft) - 12), font=fn, fill=INK)
    f = font("Regular", 16)
    reads = (["AGENTS.md"] if "AGENTS.md" in a["standards"] else []) + [x for x in a["instruction"] if x != "AGENTS.md"]
    d.text((x0, y0 + 32), fit(d, "reads  " + (", ".join(reads) or "none named"), f, x1 - x0), font=f, fill=DIM)
    d.text((x0, y0 + 52), fit(d, "sets   " + (", ".join(a["settings"]) or "none named"), f, x1 - x0), font=f,
           fill=AMBER if wave else INK)
    marks = "  ".join(("■ " if s in a["standards"] else "□ ") + s.split()[-1] for s in STANDARDS)
    d.text((x0, y0 + 72), fit(d, marks, font("Regular", 15), x1 - x0), font=font("Regular", 15), fill=DIM)
    cell = (x1 - x0 + 3) / N
    for j in range(N):
        cx = x0 + j * cell
        fill = INK if j == k else ("#5d646c" if SCAN[j] <= t else "#1f2226")
        if wave and WAVE[j] - 0.06 <= t:
            fill = AMBER if j == k else "#8a5a26"
        d.rectangle((cx, y0 + 94, cx + cell - 3, y0 + 102), fill=fill)


def p_formats(d, t, k):
    x0, y0, x1, y1 = panel(d, 2, "SETTINGS FILES · WHAT THEY ENFORCE")
    f = font("Regular", 17)
    total = sum(FORMATS.values())
    seen = scanned(t)
    got = {name: sum(1 for a in seen for p in a["settings"] if FORMAT_OF[p] == name) for name in FORMATS}
    mine = {FORMAT_OF[p] for p in AG[k]["settings"]} if t < CONTROLS[0] else set()
    for r, name in enumerate(FORMATS):
        y, n = y0 + r * 21, got[name]
        d.text((x0, y), name, font=f, fill=INK if name in mine else DIM)
        d.rectangle((x0 + 64, y + 7, x1 - 44, y + 13), outline=EDGE)
        if n:
            d.rectangle((x0 + 64, y + 7, x0 + 64 + (x1 - 44 - x0 - 64) * n / total, y + 13),
                        fill=INK if name in mine else "#7d848c")
        d.text((x1 - d.textlength(str(n), font=f), y), str(n), font=f, fill=INK if name in mine else DIM)
    fl = font("Regular", 16)
    named = sum(1 for a in seen if a["settings"])
    d.text((x0, y0 + 66), f"{named} of {N} name a settings file · {len({p for a in seen for p in a['settings']})} paths",
           font=fl, fill=DIM)
    d.text((x0, y0 + 86), f"no open standard defines one · Lean 4 ✓ {LEAN_SHA}", font=fl, fill=INK)


def p_senses(d, t, k):
    x0, y0, x1, y1 = panel(d, 3, f"ARXIV · {len(DOTS)} USES OF THE PHRASES · M2 · κ {M2['kappa_sense']}")
    cols = 47
    step = (x1 - x0) / cols
    sweep = (t % 4.0) / 4.0 * len(DOTS)
    for i, code in enumerate(DOTS):
        cx, cy = x0 + (i % cols) * step + step / 2, y0 + 4 + (i // cols) * step
        near = max(0.0, 1 - abs(i - sweep) / 12)
        c = INK if code == "C" else {"M": "#5d646c", "S": "#3a3f45", "O": "#2a2e33"}[code]
        c = mix(c, "#ffffff", 0.85 * near)
        d.ellipse((cx - 3.4, cy - 3.4, cx + 3.4, cy + 3.4), fill=c)
    d.text((x0, y1 - 20), fit(d, f"{SENSES['C']} of {len(DOTS)} uses mean this layer",
                              font("Medium", 16), x1 - x0), font=font("Medium", 16), fill=INK)


PANELS = [p_standards, p_dispatch, p_formats, p_senses]


def frame(f: int, folder: str = "stage") -> Image.Image:
    t = (f - 1) / FPS
    img = Image.new("RGB", (W, H), "#000000")
    stage = Image.open(WORK / folder / f"{f:04d}.png").convert("RGB")
    img.paste(bloom(stage), (0, STAGE_Y))
    d = ImageDraw.Draw(img)
    header(d, t)
    stage_labels(d, f, t)
    findings(d, t)
    k = current(t)
    if t >= CONTROLS[0] - 0.06:
        k = max((j for j in range(N) if WAVE[j] - 0.06 <= t), key=lambda j: WAVE[j], default=k)
    for p in PANELS:
        p(d, t, k)
    return img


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
    writer = imageio_ffmpeg.write_frames(str(silent), (W, H), fps=FPS, codec="libx264", quality=None,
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
