#!/usr/bin/env python3
"""Finish simulation 001: add the glow (bloom) and the captions to Blender's frames, and encode the video.

Every number in a caption is read from the particle file (prepare.py) or from the scene's overlay.json (scene.py), not
typed; the words follow the answer to question 001 (../../README.md, section 3.3). Needs numpy, Pillow, imageio-ffmpeg and
the Inter typeface (SIL OFL), which render.sh sets up.

Usage (from research/agent-configuration):
  python finish.py PARTICLES WORK_DIR OUT.mp4                         # WORK_DIR/frames -> the video
  python finish.py PARTICLES WORK_DIR PREVIEW_DIR --frames 120,450    # WORK_DIR/review -> captioned stills
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(os.environ.get("INTER_DIR", "/usr/share/fonts/opentype/inter"))
W, H = 1080, 1350
GREEN, MINT, SLATE, VIOLET, GREY, WHITE = "#28ff5a", "#cdffcd", "#8fb0f0", "#a78bfa", "#6b7280", "#f2fff4"
MUTED, DIM = "#94a3b8", "#64748b"
SENSE_STYLE = {"C": ("the configuration layer", GREEN), "S": ("an experimental setup", SLATE),
               "M": ("a multi-agent structure", VIOLET), "O": ("something else", GREY)}
T_END = 21.8  # the last caption ends and the end card begins (seconds)
MARGIN = 56

Y = np.arange(H, dtype=np.float32)[:, None]
TOP_SCRIM = 0.85 * np.clip(1 - Y / 300, 0, 1) ** 1.5           # darkens the lights behind the top captions
BOTTOM_SCRIM = 0.88 * np.clip((Y - (H - 360)) / 360, 0, 1) ** 1.5  # and behind the bottom ones


def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"Inter-{style}.otf"), size)


F = {"title_s": font("Medium", 44), "title_l": font("SemiBold", 84), "cap": font("Medium", 40),
     "cap_s": font("Regular", 31), "big": font("SemiBold", 64), "lab_n": font("SemiBold", 48),
     "lab": font("Medium", 29), "end_s": font("Medium", 44), "end_l": font("SemiBold", 88),
     "end_m": font("SemiBold", 60), "def": font("Regular", 33), "small": font("Regular", 24)}


def fade(t: float, a: float, b: float, ramp: float = 0.45) -> float:
    """Opacity of an item shown from a to b, with a fade in and a fade out."""
    if t < a or t > b:
        return 0.0
    return min(1.0, (t - a) / ramp, (b - t) / ramp)


def bloom(img: Image.Image) -> Image.Image:
    a = np.asarray(img, dtype=np.float32) / 255.0
    lum = a.max(axis=2, keepdims=True)
    bright = Image.fromarray((np.clip((lum - 0.35) / 0.65, 0, 1) * a * 255).astype(np.uint8))
    small = bright.resize((W // 4, H // 4), Image.BILINEAR)
    glow = np.zeros_like(a)
    for radius, gain, src in ((3, 0.9, bright), (4, 0.8, small), (12, 0.9, small), (30, 0.8, small)):
        g = src.filter(ImageFilter.GaussianBlur(radius))
        if g.size != (W, H):
            g = g.resize((W, H), Image.BILINEAR)
        glow += gain * np.asarray(g, dtype=np.float32) / 255.0
    return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(glow, 0, 1)), 0, 1) * 255).astype(np.uint8))


def text(d: ImageDraw.ImageDraw, y: float, s: str, f, fill: str, alpha: float, x: float = W / 2) -> None:
    """Draw s centred on x (kept inside the margins) with its top at y."""
    if alpha <= 0:
        return
    w = d.textlength(s, font=f)
    x = min(max(x - w / 2, MARGIN), W - MARGIN - w)
    d.text((x, y), s, font=f, fill=fill + f"{round(255 * alpha):02x}")


def overlay(t: float, labels: dict, data: dict, ov: dict):
    """The caption layer at time t, and how much to darken the top and bottom of the frame behind it."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    n, s, k = data["uses"], data["senses"], data["kappa_sense"]
    first, last = (dt.date.fromisoformat(data[x]) for x in ("first", "last"))
    (s0, s1), (f0, _), (d0, d1) = ov["sweep"], ov["focus"], map(dt.date.fromisoformat, ov["dates"])
    # title, on black; shown from the first frame, which players use as the thumbnail
    a = fade(t, -1.0, 2.7)
    text(d, 470, "What do researchers mean by", F["title_s"], MUTED, a)
    text(d, 535, "“agent configuration”?", F["title_l"], WHITE, a)
    text(d, 680, f"{n} uses in {data['abstracts']} arXiv abstracts, {first:%b %Y} to {last:%b %Y}", F["cap_s"],
         DIM, a)
    # act 1: the uses appear in date order
    a1 = fade(t, 2.7, 10.2)
    text(d, 64, "Each light is one arXiv abstract’s use of", F["cap"], MINT, a1)
    text(d, 116, "“agent configuration” or a phrase like it", F["cap"], MINT, a1)
    if a1 > 0:
        day = d0 + dt.timedelta(days=round(min(max((t - s0) / (s1 - s0), 0), 1) * (d1 - d0).days))
        d.text((MARGIN, H - 150), day.strftime("%b %Y"), font=F["big"], fill=WHITE + f"{round(255 * a1):02x}")
        label = f"{bisect.bisect_right(ov['births'], t)} of {n} uses"
        d.text((W - MARGIN - d.textlength(label, font=F["cap"]), H - 132), label, font=F["cap"],
               fill=MUTED + f"{round(255 * a1):02x}")
    # act 2: what each use means
    a2 = fade(t, 10.4, 16.8)
    text(d, 64, "Two AI coders labelled what each use means", F["cap"], MINT, a2)
    text(d, 116, f"(agreement κ = {k:.2f}; every disagreement resolved)", F["cap_s"], MUTED, a2)
    focus = min(max((t - f0) / 1.2, 0), 1)
    for code, (name, colour) in SENSE_STYLE.items():
        a = fade(t, 13.4, T_END + 0.3, 0.8) * (1 if code == "C" else 1 - focus)
        if a > 0:
            x, y = labels[code]
            text(d, y * H - 100, str(s[code]), F["lab_n"], colour, a, x * W)
            text(d, y * H - 44, name, F["lab"], colour, a, x * W)
    # act 3: the uses that mean the layer
    a3 = fade(t, f0, T_END)
    text(d, 64, f"Only {s['C']} of {n} mean the layer itself:", F["cap"], WHITE, a3)
    text(d, 116, "the files and settings that shape an agent", F["cap"], MINT, a3)
    a4 = fade(t, f0 + 1.6, T_END)
    text(d, H - 170, f"{data['configuration_layer_coding_agent']} of the {s['C']} are about coding agents", F["cap"],
         MINT, a4)
    text(d, H - 118, "(the larger, pulsing lights)", F["cap_s"], MUTED, a4)
    # end card: the answer to question 001
    a = fade(t, T_END + 0.2, 99, 0.7)
    if a > 0:
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, round(185 * a)))
        text(d, 330, "Our answer: name that layer", F["end_s"], WHITE, a)
        text(d, 400, "agent configuration", F["end_l"], GREEN, a)
        text(d, 545, "and always say what it covers:", F["end_s"], WHITE, a)
        text(d, 620, "guidance + controls", F["end_m"], MINT, a)
        text(d, 735, "guidance: what the model reads", F["def"], MUTED, a)
        text(d, 782, "controls: what the harness enforces", F["def"], MUTED, a)
        text(d, H - 210, "Question 001 · github.com/gal-run/gal", F["cap_s"], MUTED, a)
        text(d, H - 124, "Each light is one coded use in an arXiv abstract: dates, meanings and counts are data;",
             F["small"], DIM, a)
        text(d, H - 92, "where the lights sit and how they move is illustrative.", F["small"], DIM, a)
    return layer, min(1.0, 2 * max(a1, a2, a3)), min(1.0, 2 * max(a1, a4))  # the shade outlasts a fading caption


def compose(frame: Path, t: float, labels: dict, data: dict, ov: dict) -> Image.Image:
    img = np.asarray(bloom(Image.open(frame).convert("RGB")), dtype=np.float32)
    layer, top, bottom = overlay(t, labels, data, ov)
    img *= 1 - np.maximum(top * TOP_SCRIM, bottom * BOTTOM_SCRIM)[:, :, None]
    base = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    return Image.alpha_composite(base, layer).convert("RGB")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("particles")
    ap.add_argument("work")
    ap.add_argument("out")
    ap.add_argument("--frames", help="comma-separated frame numbers: captioned review stills instead of the video")
    args = ap.parse_args()
    data = json.load(open(args.particles, encoding="utf-8"))
    work = Path(args.work)
    ov = json.load(open(work / "overlay.json", encoding="utf-8"))
    fps = ov["fps"]
    if args.frames:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for fr in (int(x) for x in args.frames.split(",")):
            compose(work / "review" / f"{fr:04d}.png", (fr - 1) / fps, ov["labels"][fr - 1], data, ov).save(
                out / f"{fr:04d}.png")
        return 0
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(args.out, (W, H), fps=fps, codec="libx264", pix_fmt_out="yuv420p",
                                         quality=None, macro_block_size=1,
                                         output_params=["-crf", "18", "-preset", "slow", "-movflags", "+faststart"])
    writer.send(None)
    for fr in range(1, ov["frames"] + 1):
        writer.send(compose(work / "frames" / f"{fr:04d}.png", (fr - 1) / fps, ov["labels"][fr - 1], data,
                            ov).tobytes())
    writer.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
