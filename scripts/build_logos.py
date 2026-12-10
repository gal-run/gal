#!/usr/bin/env python3
"""Build every logo in this repository (see docs/readme/README.md): the GAL mark at the root, and each project's logo
from its hand-drawn glyph.

The GAL mark is the brand mark of GAL Runtime, published at https://gal.run/brand/gal-mark-v29.svg: a cyan cube (the
harness) holding a purple cube (the model), under a green layer (the configuration that governs both). It is drawn here
from its geometry, measured on a 1200-pixel rendering of the published mark so the two can be compared, and written to
`logo/logo.svg` (on its dark tile, for light pages) and `logo/logo-dark.svg` (without the tile, for dark pages).

A glyph is a small hand-drawn SVG in `docs/readme/logo-src/<area>/<name>.svg`: the picture that carries the project's
idea, drawn in a 100 x 100 box centred on the origin (`viewBox="-50 -50 100 100"`). This script wraps it in the shared
frame (the event-horizon disc and the accretion ring), paints it with the area's Gravity palette, and writes two static
SVG files to the folder named by the glyph's `data-out` attribute: `logo.svg` (for light pages) and `logo-dark.svg`
(for dark pages: the same mark with a photon-ring outline so the disc does not vanish on a dark page).

Colour classes available to a glyph (they are replaced by plain attributes, so the output has no <style> and no
scripting):

    f0 f1 f2 f3 f4   fill   hot, ramp-1, ramp-2, ramp-3, deep
    s0 s1 s2 s3 s4   stroke (fill none, round caps and joins)
    fk               fill the disc colour (cut-outs)

Usage:
    python3 scripts/build_logos.py            write every logo
    python3 scripts/build_logos.py --check    fail when a committed logo differs from its source
    python3 scripts/build_logos.py --list     print source -> output mapping
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "readme" / "logo-src"

DISC = "#080808"

#: Gravity palette ramps by area, hot -> cool; `photon` is the outline colour of the dark variant.
PALETTES = {
    "research": {"hot": "#fffaeb", "r1": "#cdffcd", "r2": "#28ff5a", "r3": "#0aaf46", "deep": "#052d1e",
                 "photon": "#f2fff4"},
}

#: The GAL mark. Cyan, purple and green are the published mark's; sizes are in the coordinates of a 1200-pixel
#: rendering.
MARK_ALT = "The GAL mark: a cyan cube holding a purple cube, with a green layer floating above them"
MARK = {"cyan": "#00c8ff", "purple": "#a855f7", "green": "#00ff2a", "tile": "#0e0e11",
        "face_left": "#0e1317", "face_right": "#0e1519", "top": "#241832", "left": "#301e44", "right": "#41265d"}
OUTER = (599.5, 377.0, 181.0, 229.5)  # the harness: top-face centre x and y, half-width, height of the vertical edges
INNER = (599.5, 430.0, 114.0, 128.5)  # the model, the same way
LAYER = (599.5, 281.5, 119.0)  # the configuration layer: centre x and y, half-width
GAP = 10.5  # how far short of the model or the layer a cyan edge stops, where it passes behind them
STROKE = {"cyan": 7.0, "purple": 4.5, "green": 4.5}  # cyan and green heavier than the published mark's, for small sizes

ALLOWED_TAGS = {"g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon"}
ALLOWED_ATTRS = {
    "d", "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "y1", "x2", "y2", "width", "height", "points",
    "transform", "class", "opacity", "fill-opacity", "stroke-opacity", "stroke-width",
    "stroke-dasharray", "stroke-linecap", "stroke-linejoin", "fill-rule", "clip-rule",
}
SVG_NS = "http://www.w3.org/2000/svg"

FRAME = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="t">
  <title id="t">{alt}</title>
  <defs>
    <linearGradient id="g" x1="20" y1="0" x2="236" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{hot}"/>
      <stop offset="0.3" stop-color="{r1}"/>
      <stop offset="0.65" stop-color="{r2}"/>
      <stop offset="1" stop-color="{r3}"/>
    </linearGradient>
  </defs>
  <circle cx="128" cy="128" r="124" fill="{disc}"/>{outline}
  <path d="M20 128A108 30 0 0 1 236 128" transform="rotate(-20 128 128)" fill="none" stroke="url(#g)" stroke-width="3.5" stroke-opacity="0.45"/>
  <g transform="translate(128 126) scale(1.7)" stroke-linecap="round" stroke-linejoin="round" stroke-width="3.2">
{glyph}
  </g>
  <path d="M20 128A108 30 0 0 0 236 128" transform="rotate(-20 128 128)" fill="none" stroke="url(#g)" stroke-width="5" stroke-linecap="round"/>
</svg>
"""

OUTLINE_DARK = '\n  <circle cx="128" cy="128" r="121" fill="none" stroke="{photon}" stroke-width="3" stroke-opacity="0.9"/>'


def corners(cx: float, cy: float, a: float) -> list[tuple[float, float]]:
    """Left, back, right and front corners of a 2:1 isometric square of half-width a centred on (cx, cy)."""
    return [(cx - a, cy), (cx, cy - a / 2), (cx + a, cy), (cx, cy + a / 2)]


def down(p: tuple[float, float], h: float) -> tuple[float, float]:
    return p[0], p[1] + h


def stop_before(p, q, edge) -> list[tuple[float, float]]:
    """The segment from p towards q, ending GAP before it crosses the line through the two points of `edge`."""
    (x1, y1), (x2, y2), ((x3, y3), (x4, y4)) = p, q, edge
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / ((x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4))
    t -= GAP / math.hypot(x2 - x1, y2 - y1)
    return [p, (x1 + t * (x2 - x1), y1 + t * (y2 - y1))]


def path(points, close: bool = False) -> str:
    return "M" + " ".join(f"{x:g} {y:g}" for x, y in points) + ("Z" if close else "")


def mark_svg(tile: bool) -> str:
    """The GAL mark as a 256 x 256 SVG, on its dark tile or on a transparent background."""
    ox, oy, oa, oh = OUTER
    left, back, right, front = corners(ox, oy, oa)
    ix, iy, ia, ih = INNER
    i_left, i_back, i_right, i_front = corners(ix, iy, ia)
    g_left, _, g_right, g_front = corners(*LAYER)
    # the harness: edges in full view, then the edges that pass behind the layer and behind the model
    cyan = [stop_before(left, back, (g_left, g_front))[::-1] + [down(left, oh), down(front, oh), down(right, oh)]
            + stop_before(right, back, (g_right, g_front)),
            stop_before(left, front, (i_left, i_back)),
            stop_before(right, front, (i_right, i_back)),
            stop_before(down(front, oh), front, (down(i_left, ih), down(i_front, ih)))]
    faces = [(MARK["face_left"], [left, front, down(front, oh), down(left, oh)]),
             (MARK["face_right"], [front, right, down(right, oh), down(front, oh)]),
             (MARK["top"], [i_left, i_back, i_right, i_front]),
             (MARK["left"], [i_left, i_front, down(i_front, ih), down(i_left, ih)]),
             (MARK["right"], [i_front, i_right, down(i_right, ih), down(i_front, ih)])]
    model = [path([i_left, i_back, i_right, down(i_right, ih), down(i_front, ih), down(i_left, ih)], close=True),
             path([i_left, i_front, i_right]), path([i_front, down(i_front, ih)])]
    body = [f'<path d="{path(pts, close=True)}" fill="{fill}"/>' for fill, pts in faces]
    body += [f'<path d="{d}" fill="none" stroke="{MARK["cyan"]}" stroke-width="{STROKE["cyan"]:g}"/>'
             for d in map(path, cyan)]
    body += [f'<path d="{" ".join(model)}" fill="none" stroke="{MARK["purple"]}" stroke-width="{STROKE["purple"]:g}"/>',
             f'<path d="{path(corners(*LAYER), close=True)}" fill="none" stroke="{MARK["green"]}" '
             f'stroke-width="{STROKE["green"]:g}"/>']
    back_tile = f'\n  <rect width="256" height="256" rx="48" fill="{MARK["tile"]}"/>' if tile else ""
    inner = "\n    ".join(body)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" '
            f'aria-labelledby="t">\n  <title id="t">{MARK_ALT}</title>{back_tile}\n'
            f'  <g transform="translate(128 128) scale(0.4) translate(-599.5 -459)" stroke-linejoin="miter">\n'
            f"    {inner}\n  </g>\n</svg>\n")


class GlyphError(Exception):
    pass


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def paint(cls_value: str, pal: dict[str, str]) -> dict[str, str]:
    fills = {"f0": pal["hot"], "f1": pal["r1"], "f2": pal["r2"], "f3": pal["r3"], "f4": pal["deep"],
             "fk": DISC}
    strokes = {"s0": pal["hot"], "s1": pal["r1"], "s2": pal["r2"], "s3": pal["r3"], "s4": pal["deep"]}
    attrs: dict[str, str] = {}
    for c in cls_value.split():
        if c in fills:
            attrs["fill"] = fills[c]
        elif c in strokes:
            attrs["stroke"] = strokes[c]
            attrs["fill"] = "none"
        else:
            raise GlyphError(f"unknown colour class '{c}'")
    return attrs


def render_element(el: ET.Element, pal: dict[str, str], depth: int = 0) -> str:
    tag = local(el.tag)
    if tag not in ALLOWED_TAGS:
        raise GlyphError(f"element <{tag}> is not allowed in a glyph")
    attrs: dict[str, str] = {}
    for k, v in el.attrib.items():
        k = local(k)
        if k == "class":
            attrs.update(paint(v, pal))
        elif k in ALLOWED_ATTRS:
            attrs[k] = v
        else:
            raise GlyphError(f"attribute '{k}' on <{tag}> is not allowed in a glyph")
    # an element without paint gets the area's ramp-1 fill so a forgotten class is visible, not black
    if tag != "g" and "fill" not in attrs and "stroke" not in attrs:
        raise GlyphError(f"<{tag}> has no colour class (f0..f4 / s0..s4 / fk)")
    pad = "    " + "  " * depth
    attr_s = "".join(f' {k}="{v}"' for k, v in attrs.items())
    kids = list(el)
    if not kids:
        return f"{pad}<{tag}{attr_s}/>"
    inner = "\n".join(render_element(k, pal, depth + 1) for k in kids)
    return f"{pad}<{tag}{attr_s}>\n{inner}\n{pad}</{tag}>"


def load_glyph(path: Path) -> tuple[ET.Element, dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    # Glyphs are repository files, but the stdlib parser expands entities, so refuse them up front.
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        raise GlyphError(f"{path}: DOCTYPE and ENTITY declarations are not allowed")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:  # pragma: no cover - message path
        raise GlyphError(f"{path}: not valid XML: {e}")
    if local(root.tag) != "svg":
        raise GlyphError(f"{path}: root is not <svg>")
    if root.attrib.get("viewBox") != "-50 -50 100 100":
        raise GlyphError(f'{path}: glyph viewBox must be "-50 -50 100 100"')
    meta = {k: v for k, v in root.attrib.items() if k.startswith("data-")}
    for need in ("data-out", "data-alt"):
        if need not in meta:
            raise GlyphError(f"{path}: missing {need}")
    alt = meta["data-alt"]
    if not 5 <= len(alt.split()) <= 20:
        raise GlyphError(f"{path}: data-alt must be 5 to 20 words, has {len(alt.split())}")
    return root, meta


def build(glyph_path: Path) -> dict[Path, str]:
    root, meta = load_glyph(glyph_path)
    area = glyph_path.parent.name
    if area not in PALETTES:
        raise GlyphError(f"{glyph_path}: area folder '{area}' has no palette")
    pal = PALETTES[area]
    body = "\n".join(render_element(el, pal) for el in root)
    out_dir = ROOT / meta["data-out"]
    alt = meta["data-alt"].replace("&", "&amp;").replace("<", "&lt;")
    files: dict[Path, str] = {}
    for name, outline in (("logo.svg", ""), ("logo-dark.svg", OUTLINE_DARK.format(**pal))):
        files[out_dir / name] = FRAME.format(alt=alt, glyph=body, disc=DISC, outline=outline, **pal)
    return files


def sources() -> list[Path]:
    return sorted(SRC.glob("*/*.svg"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)
    bad = 0
    seen_out: dict[Path, str] = {}
    wrote = 0
    jobs = [("the GAL mark in scripts/build_logos.py",
             lambda: {ROOT / "logo" / "logo.svg": mark_svg(tile=True),
                      ROOT / "logo" / "logo-dark.svg": mark_svg(tile=False)})]
    jobs += [(str(g.relative_to(ROOT)), lambda g=g: build(g)) for g in sources()]
    for source, make in jobs:
        try:
            files = make()
        except GlyphError as e:
            print(f"error: {e}", file=sys.stderr)
            bad += 1
            continue
        for out, text in files.items():
            if out in seen_out:
                print(f"error: {source} and {seen_out[out]} write the same file {out}", file=sys.stderr)
                bad += 1
                continue
            seen_out[out] = source
            if args.list:
                print(f"{source} -> {out.relative_to(ROOT)}")
            elif args.check:
                if not out.is_file() or out.read_text(encoding="utf-8") != text:
                    print(f"error: {out.relative_to(ROOT)} differs from {source}; run scripts/build_logos.py",
                          file=sys.stderr)
                    bad += 1
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text, encoding="utf-8")
                wrote += 1
    if not (args.check or args.list):
        print(f"wrote {wrote} logo files: the GAL mark and {len(sources())} glyph(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
