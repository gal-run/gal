#!/usr/bin/env python3
"""Finish simulation "27 agents, one layer": add the glow, the labels and the captions to Blender's frames, encode the
main sequence, and draw the title and end cards that edit.sh joins to it.

Every agent name, file name and count on screen is read from the agents file (prepare.py), and every label's position
from the scene's overlay.json (scene.py); nothing is typed. The words follow the answer to question 001
(../../README.md, sections 1 and 3.3). Needs numpy, Pillow, imageio-ffmpeg and the Inter typeface (SIL OFL), which
render.sh sets up.

Usage (from research/agent-configuration):
  python finish.py AGENTS WORK_DIR                         # WORK_DIR/frames -> WORK_DIR/main.mp4, title.png, end.png
  python finish.py AGENTS WORK_DIR --frames 61,400         # WORK_DIR/review -> WORK_DIR/preview, captioned stills
"""
from __future__ import annotations

import argparse
import functools
import json
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(os.environ.get("INTER_DIR", "/usr/share/fonts/opentype/inter"))
W, H = 1920, 1080
WHITE, MUTED, DIM = "#f2fff4", "#94a3b8", "#64748b"
SKY, AMBER, GREEN, VIOLET, GREY = "#7dd3fc", "#fbbf24", "#28ff5a", "#a78bfa", "#6b7280"
MARGIN = 72

Y = np.arange(H, dtype=np.float32)[:, None]
TOP_SCRIM = 0.85 * np.clip(1 - Y / 260, 0, 1) ** 1.5
BOTTOM_SCRIM = 0.85 * np.clip((Y - (H - 250)) / 250, 0, 1) ** 1.5


@functools.cache
def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"Inter-{style}.otf"), size)


FILE_SIZES = (24, 22, 20, 18)  # a file name's type sizes, tried in this order
F = {"cap": font("Medium", 44), "cap_s": font("Regular", 34), "name": font("SemiBold", 27),
     "legend": font("SemiBold", 38), "half": font("SemiBold", 36), "title_s": font("Medium", 46),
     "title_l": font("SemiBold", 104), "end_l": font("SemiBold", 112), "end_m": font("SemiBold", 62),
     "def": font("Regular", 38), "small": font("Regular", 26)}


def fade(t: float, a: float, b: float, ramp: float = 0.45) -> float:
    """Opacity of an item shown from a to b, with a fade in and a fade out."""
    if t < a or t > b:
        return 0.0
    return min(1.0, (t - a) / ramp, (b - t) / ramp)


def rgba(colour: str, alpha: float) -> str:
    return colour + f"{round(255 * max(0.0, min(1.0, alpha))):02x}"


def bloom(img: Image.Image) -> Image.Image:
    a = np.asarray(img, dtype=np.float32) / 255.0
    lum = a.max(axis=2, keepdims=True)
    bright = Image.fromarray((np.clip((lum - 0.3) / 0.7, 0, 1) * a * 255).astype(np.uint8))
    small = bright.resize((W // 4, H // 4), Image.BILINEAR)
    glow = np.zeros_like(a)
    for radius, gain, src in ((2, 0.7, bright), (4, 0.7, small), (12, 0.8, small), (28, 0.6, small)):
        g = src.filter(ImageFilter.GaussianBlur(radius))
        if g.size != (W, H):
            g = g.resize((W, H), Image.BILINEAR)
        glow += gain * np.asarray(g, dtype=np.float32) / 255.0
    return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(glow, 0, 1)), 0, 1) * 255).astype(np.uint8))


def text(d: ImageDraw.ImageDraw, y: float, s: str, f, fill: str, alpha: float, x: float = W / 2,
         keep_inside: bool = True) -> None:
    """Draw s centred on x (inside the margins unless keep_inside is False) with its top at y."""
    if alpha <= 0:
        return
    w = d.textlength(s, font=f)
    x = x - w / 2
    if keep_inside:
        x = min(max(x, MARGIN), W - MARGIN - w)
    d.text((x, y), s, font=f, fill=rgba(fill, alpha))


def runs(d: ImageDraw.ImageDraw, y: float, parts: list[tuple[str, str, float]], f) -> None:
    """Draw a line made of coloured runs (text, colour, opacity), centred as a whole."""
    x = W / 2 - sum(d.textlength(s, font=f) for s, _, _ in parts) / 2
    for s, colour, a in parts:
        if a > 0:
            d.text((x, y), s, font=f, fill=rgba(colour, a))
        x += d.textlength(s, font=f)


def wrap_path(d: ImageDraw.ImageDraw, name: str, f, width: float, inside: bool) -> list[str]:
    """Break a file path after its slashes and, if inside, a part still wider than width after a hyphen or underscore
    (never inside its extension), so that each line fits in width where those breaks can make it fit."""
    parts = []
    for p in [p + "/" for p in name.split("/")[:-1]] + [name.split("/")[-1]]:
        if inside and d.textlength(p, font=f) > width:
            parts += [q for q in re.split(r"(?<=[-_])", p) if q]
        elif p:
            parts.append(p)
    lines = [""]
    for p in parts:
        if lines[-1] and d.textlength(lines[-1] + p, font=f) > width:
            lines.append("")
        lines[-1] += p
    return lines


def card_labels(d: ImageDraw.ImageDraw, agents: list, row: list, a: float) -> None:
    """Each agent's name above its card, its instruction files in the upper panel, its settings file in the lower."""
    for agent, (name_at, g_at, c_at, edge_at) in zip(agents, row):
        cx = name_at[0] * W
        if cx < -200 or cx > W + 200:
            continue
        width = 0.9 * abs(edge_at[0] - name_at[0]) * W * 2  # inside the card, clear of its edge
        text(d, name_at[1] * H - 36, agent["name"], F["name"], WHITE, a, cx, keep_inside=False)
        for half_at, files, colour in ((g_at, agent["instruction"], SKY), (c_at, agent["settings"], AMBER)):
            # breaks at slashes at the largest size that fits, else breaks inside a name too; the last try if none fits
            for inside, size in [(inside, size) for inside in (False, True) for size in FILE_SIZES]:
                f = font("Medium", size)
                lines = [ln for name in files for ln in wrap_path(d, name, f, width, inside)] or ["none named"]
                if all(d.textlength(ln, font=f) <= width for ln in lines):
                    break
            step = round(size * 1.3)
            y = half_at[1] * H - step / 2 * len(lines) - 3
            for ln in lines:
                c = GREY if ln == "none named" else GREEN if ln == "AGENTS.md" else colour
                text(d, y, ln, f, c, a, cx, keep_inside=False)
                y += step


def overlay(t: float, lab: dict, data: dict, ov: dict):
    """The caption layer at time t, and how much to darken the top and bottom of the frame behind it."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    n, sup, fmt = data["agents_total"], data["supporting"], data["settings_formats"]
    pan, pull, fuse, gap = ov["pan"], ov["pull"], ov["fuse"], ov["gap"]
    # act 1: every agent's own files
    a1 = fade(t, 0.8, pull[0] + 0.8)
    text(d, 52, f"{n} coding agents. Each reads files people write for it.", F["cap"], WHITE, a1)
    runs(d, 116, [("upper panel: ", MUTED, a1), ("its instruction file", SKY, a1), ("     lower panel: ", MUTED, a1),
                  ("its settings file", AMBER, a1)], F["cap_s"])
    card_labels(d, data["agents"], lab["cards"], fade(t, 0.4, pull[0] + 0.6, 0.6))
    a1b = fade(t, 5.0, pull[0] + 0.8)
    text(d, H - 150, f"{data['own_instruction_file']} name an instruction file of their own; "
                     f"{data['agents_md_only']} read only AGENTS.md", F["cap_s"], WHITE, a1b)
    formats = ", ".join(f"{v} {k}" for k, v in sorted(fmt.items(), key=lambda kv: -kv[1]))
    text(d, H - 96, f"{data['settings_named']} name a settings file of their own ({formats})", F["cap_s"],
         MUTED, a1b)
    # act 2: two halves
    s0 = ov["split"][0]
    a2 = fade(t, s0 - 0.6, ov["bands"][0] - 0.2)
    text(d, 52, "Every agent’s files fall into two halves", F["cap"], WHITE, a2)
    runs(d, 116, [("guidance", SKY, a2), (": text the model reads, and may or may not follow", MUTED, a2)], F["cap_s"])
    runs(d, H - 110, [("controls", AMBER, a2), (": rules the harness enforces, whatever the model says", MUTED, a2)],
         F["cap_s"])
    # act 3: what the open standards cover
    b0, step = ov["bands"]
    a3 = fade(t, b0 - 0.3, fuse[0] - 0.1)
    text(d, 52, "What the open standards cover", F["cap"], WHITE, a3)
    parts = []
    for k, std in enumerate(ov["standards"]):
        ak = a3 * min(1.0, max(0.0, (t - b0 - k * step) / 0.4))
        parts += [(f"{std} {sup[std]}", VIOLET if std == "Agent Plugins" else GREEN, ak), ("      ", WHITE, 0)]
    runs(d, 118, parts[:-1], F["legend"])
    a3b = fade(t, b0 + 4 * step + 0.4, fuse[0] - 0.1)
    runs(d, H - 140, [("controls", AMBER, a3b), (": no open standard. Each agent keeps its own format.", WHITE, a3b)],
         F["cap"])
    text(d, H - 80, f"(lines: agents that support each standard, of {n}; a gap is an agent that does not)", F["cap_s"],
         MUTED, a3b)
    # act 4: one layer
    a4 = fade(t, fuse[0] + 0.2, 99)
    text(d, 52, f"Together, the {n} make one layer", F["cap"], WHITE, fade(t, fuse[0] + 0.2, fuse[1] + 1.2))
    a5 = fade(t, fuse[1] - 0.2, 99, 0.8)
    text(d, lab["top"][1] * H - 250, "agent configuration", F["title_l"], GREEN, a5)
    text(d, lab["top"][1] * H - 62, "guidance: what the model reads", F["half"], SKY, a4 * a5)
    text(d, lab["bottom"][1] * H + 18, "controls: what the harness enforces", F["half"], AMBER, a4 * a5)
    a6 = fade(t, gap[0], 99, 0.8)
    runs(d, H - 150, [("The controls half: ", AMBER, a6), ("no open standard yet, and the only half", WHITE, a6)],
         F["cap"])
    text(d, H - 90, "that can be given guaranteed semantics", F["cap"], WHITE, a6)
    top = max(a1, a2, a3, fade(t, fuse[0] + 0.2, fuse[1] + 1.2))
    return layer, min(1.0, 2 * top), min(1.0, 2 * max(a1b, a2, a3b, a6))  # the shade outlasts a fading caption


def compose(frame: Path, t: float, lab: dict, data: dict, ov: dict) -> Image.Image:
    img = np.asarray(bloom(Image.open(frame).convert("RGB").resize((W, H))), dtype=np.float32)
    layer, top, bottom = overlay(t, lab, data, ov)
    img *= 1 - np.maximum(top * TOP_SCRIM, bottom * BOTTOM_SCRIM)[:, :, None]
    base = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    return Image.alpha_composite(base, layer).convert("RGB")


def cards(data: dict) -> tuple[Image.Image, Image.Image]:
    """The title card and the end card, on black."""
    n = data["agents_total"]
    title = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(title)
    text(d, 330, "What do people write for a coding agent, and what is it called?", F["title_s"], MUTED, 1)
    text(d, 410, f"{n} agents, one layer", F["title_l"], WHITE, 1)
    text(d, 580, f"{n} coding agents, each read from its own documentation on 10 December 2026",
         F["cap_s"], DIM, 1)
    end = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(end)
    text(d, 230, "Our answer: name the layer", F["title_s"], WHITE, 1)
    text(d, 300, "agent configuration", F["end_l"], GREEN, 1)
    runs(d, 470, [("guidance", SKY, 1), (" + ", WHITE, 1), ("controls", AMBER, 1)], F["end_m"])
    text(d, 580, "guidance: what the model reads, and may or may not follow", F["def"], MUTED, 1)
    text(d, 632, "controls: what the harness enforces, which no open standard covers yet", F["def"], MUTED, 1)
    text(d, 760, "Question 001 · github.com/gal-run/gal", F["cap_s"], WHITE, 1)
    text(d, H - 150, "Agents, file names and which standards each supports are data (each agent’s documentation, "
                     "10 Dec 2026);", F["small"], DIM, 1)
    text(d, H - 112, "sizes, colours, layout and motion are illustrative.", F["small"], DIM, 1)
    return title, end


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("agents")
    ap.add_argument("work")
    ap.add_argument("--frames", help="comma-separated frame numbers: captioned review stills instead of the video")
    args = ap.parse_args()
    data = json.load(open(args.agents, encoding="utf-8"))
    work = Path(args.work)
    ov = json.load(open(work / "overlay.json", encoding="utf-8"))
    fps = ov["fps"]
    out = work / "preview" if args.frames else work
    out.mkdir(parents=True, exist_ok=True)
    title, end = cards(data)
    title.save(out / "title.png")
    end.save(out / "end.png")
    if args.frames:
        for f in (int(x) for x in args.frames.split(",")):
            compose(work / "review" / f"{f:04d}.png", (f - 1) / fps, ov["labels"][f - 1], data, ov).save(
                out / f"{f:04d}.png")
        return 0
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(str(work / "main.mp4"), (W, H), fps=fps, codec="libx264",
                                         pix_fmt_out="yuv420p", quality=None, macro_block_size=1,
                                         output_params=["-crf", "12", "-preset", "slow"])
    writer.send(None)
    for f in range(1, ov["frames"] + 1):
        writer.send(compose(work / "frames" / f"{f:04d}.png", (f - 1) / fps, ov["labels"][f - 1], data, ov).tobytes())
    writer.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
