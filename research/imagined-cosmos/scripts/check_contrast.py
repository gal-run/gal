#!/usr/bin/env python3
"""Assert the palette meets WCAG 2.1 AA where it actually carries text — private record enterprise#72.

#72 asks for a "brand colour direction". The direction was already written
(`docs/visual-generation-workflow.md`) and implemented (`src/app/globals.css`), but the accent
token could not legally carry body text on any surface in the system:

    accent #7c3aed on background   3.63   (AA body text needs 4.5)
    accent #7c3aed on surface      3.35
    accent #7c3aed on surface-light 3.05

…while `text-accent` was used on **67** elements, including table cells and `hover:underline`
links, all at `text-sm`/`text-xs` — i.e. small text, which gets no large-text exemption.

🔑 The rule this checker encodes: **a token must meet AA only for the pairings it is actually
used in.** `--accent-dim` scores 2.31 as a foreground, which looks alarming and is irrelevant —
it is never used as a text colour, only as `bg-accent-dim`, where the foreground text sitting on
it scores 7.29 and passes. Checking every possible pair instead of every real pair produces
false alarms and trains people to ignore the checker.

Tokens are parsed from `globals.css` rather than hardcoded, so the check tracks the real
palette and cannot silently drift from it.

Usage:  check_contrast.py [--css PATH] [--self-test]
Exit:   0 all used pairings pass · 1 a pairing fails · 2 could not read the palette (UNKNOWN)
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

AA_BODY = 4.5          # WCAG 2.1 1.4.3, text < 18.66px regular / 24px bold
AA_LARGE = 3.0         # large text only

DEFAULT_CSS = pathlib.Path(__file__).resolve().parent.parent / "src/app/globals.css"

# The pairings the site actually renders. Declared explicitly, because a checker that
# enumerates only what it finds cannot see a pairing someone FORGOT to add (#712).
#   (foreground token, background token, requirement)
USED_PAIRINGS = [
    ("foreground", "background", AA_BODY),
    ("foreground", "surface", AA_BODY),
    ("foreground", "surface-light", AA_BODY),
    ("foreground", "accent-dim", AA_BODY),      # the numbered badge: bg-accent-dim + text
    ("muted", "background", AA_BODY),
    ("muted", "surface", AA_BODY),
    ("muted", "surface-light", AA_BODY),
    ("accent", "background", AA_BODY),          # text-accent, 67 uses, all small text
    ("accent", "surface", AA_BODY),
    ("accent", "surface-light", AA_BODY),
]


def _channel(c: float) -> float:
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour: str) -> float:
    """WCAG 2.1 relative luminance."""
    h = hex_colour.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse_tokens(css: str) -> dict[str, str]:
    """Read `--name: #rrggbb;` declarations from the :root block."""
    return {m.group(1): m.group(2).lower()
            for m in re.finditer(r"--([a-z-]+)\s*:\s*(#[0-9a-fA-F]{3,8})\s*;", css)}


SELF_TEST = [
    # controls with published WCAG values — a formula nobody checks is worthless
    ("black on white is 21:1", lambda: round(contrast("#000000", "#ffffff"), 2), 21.0),
    ("a colour against itself is 1:1", lambda: round(contrast("#7c3aed", "#7c3aed"), 2), 1.0),
    ("#777 on white is ~4.48", lambda: round(contrast("#777777", "#ffffff"), 2), 4.48),
    ("shorthand hex parses", lambda: round(contrast("#fff", "#000"), 2), 21.0),
    ("order does not matter", lambda: contrast("#123456", "#abcdef") == contrast("#abcdef", "#123456"), True),
    # the #72 defect itself, and the fix
    ("NEGATIVE: the OLD accent fails AA on the darkest surface",
     lambda: contrast("#7c3aed", "#1a1145") < AA_BODY, True),
    ("NEGATIVE: the OLD accent even fails on the page background",
     lambda: contrast("#7c3aed", "#030014") < AA_BODY, True),
    ("the NEW accent clears AA on the worst surface",
     lambda: contrast("#a172f2", "#1a1145") >= AA_BODY, True),
    ("accent-dim as a BACKGROUND is fine (the pairing actually used)",
     lambda: contrast("#e2e8f0", "#5b21b6") >= AA_BODY, True),
    ("NEGATIVE: accent-dim as a FOREGROUND would fail — which is why it is not used that way",
     lambda: contrast("#5b21b6", "#030014") < AA_LARGE, True),
    ("parser reads a token", lambda: parse_tokens(":root{--accent:#a172f2;}")["accent"], "#a172f2"),
    ("NEGATIVE: parser returns nothing for css with no tokens",
     lambda: parse_tokens("body{color:red}"), {}),
]


def self_test() -> int:
    bad = 0
    for label, fn, want in SELF_TEST:
        try:
            got = fn()
        except Exception as exc:                       # noqa: BLE001 - reported, not raised
            got = f"RAISED {type(exc).__name__}: {exc}"
        ok = got == want
        bad += not ok
        print(f"  {'ok ' if ok else '!! '}{label:<62} got={got!r} want={want!r}")
    print(f"\n{'ALL CONTROLS PASSED' if not bad else f'{bad} CONTROL(S) FAILED'}")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--css", default=str(DEFAULT_CSS))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    path = pathlib.Path(args.css)
    try:
        tokens = parse_tokens(path.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"UNKNOWN: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    if not tokens:
        print(f"UNKNOWN: parsed 0 colour tokens from {path} — refusing to report this as a pass",
              file=sys.stderr)
        return 2

    missing = {t for pair in USED_PAIRINGS for t in pair[:2]} - set(tokens)
    if missing:
        print(f"UNKNOWN: palette is missing declared token(s): {', '.join(sorted(missing))}",
              file=sys.stderr)
        return 2

    failures = []
    print(f"  palette: {path}  ({len(tokens)} tokens)\n")
    for fg, bg, need in USED_PAIRINGS:
        r = contrast(tokens[fg], tokens[bg])
        ok = r >= need
        failures += [] if ok else [(fg, bg, r, need)]
        print(f"  {'ok ' if ok else '!! '}{fg:<12} on {bg:<14} {r:6.2f}  (needs {need})")

    print(f"\n=== {len(USED_PAIRINGS) - len(failures)}/{len(USED_PAIRINGS)} rendered pairings meet WCAG AA")
    for fg, bg, r, need in failures:
        print(f"  FAIL: {fg} on {bg} is {r:.2f}, needs {need}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
