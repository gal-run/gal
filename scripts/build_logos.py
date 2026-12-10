#!/usr/bin/env python3
"""Build every project logo in this repository from its hand-drawn glyph (see docs/readme/README.md).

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
    # starlight neutrals with one peach accent
    "company": {"hot": "#ffffff", "r1": "#e2eaff", "r2": "#f4a07a", "r3": "#94a3b8", "deep": "#64748b",
                "photon": "#f8fafc"},
}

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
    seen_out: dict[Path, Path] = {}
    wrote = 0
    for g in sources():
        try:
            files = build(g)
        except GlyphError as e:
            print(f"error: {e}", file=sys.stderr)
            bad += 1
            continue
        for out, text in files.items():
            if out in seen_out:
                print(f"error: {g.name} and {seen_out[out].name} write the same file {out}", file=sys.stderr)
                bad += 1
                continue
            seen_out[out] = g
            if args.list:
                print(f"{g.relative_to(ROOT)} -> {out.relative_to(ROOT)}")
            elif args.check:
                if not out.is_file() or out.read_text(encoding="utf-8") != text:
                    print(f"error: {out.relative_to(ROOT)} differs from {g.relative_to(ROOT)}; "
                          "run scripts/build_logos.py", file=sys.stderr)
                    bad += 1
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text, encoding="utf-8")
                wrote += 1
    if not (args.check or args.list):
        print(f"wrote {wrote} logo files from {len(sources())} glyphs")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
