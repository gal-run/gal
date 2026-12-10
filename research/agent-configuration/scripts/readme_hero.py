#!/usr/bin/env python3
"""Draw the README hero of agent-configuration research from the adjudicated sense labels (question 001, M2).

Writes docs/hero.svg: a 900 x 300 panel with one bar per year for the phrase "agent configuration", each bar split
to scale into the four senses the phrase is used in. No number is typed by hand: every count comes from
001-what-is-it-called/data/ through code_senses.sense_counts.

Usage (from research/agent-configuration):
  python3 scripts/readme_hero.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from code_senses import load, sense_counts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "001-what-is-it-called" / "data"
OUT = ROOT / "docs" / "hero.svg"
PHRASE = "agent configuration"

# Gravity research ramp plus the neutral surfaces: code, legend label, fill, label ink, edge (the near-black O needs
# one).
EDGE = ' stroke="#64748b" stroke-width="1"'
SENSES = [("C", "the configuration layer", "#28ff5a", "#052d1e", ""),
          ("S", "an experimental setup", "#64748b", "#f2fff4", ""),
          ("M", "a multi-agent structure", "#94a3b8", "#080808", ""),
          ("O", "something else", "#1a1a1a", "#94a3b8", EDGE)]
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def main() -> int:
    entries = json.load(open(DATA / "arxiv-entries-20261210.json", encoding="utf-8"))
    labels = load(str(DATA / "senses-adjudicated-20261210.tsv"))
    years = {year: (n, s) for term, year, _, n, s, _ in sense_counts(entries, labels) if term == PHRASE}
    x0, width, bar_h = 150, 700, 46
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300" width="900" height="300" role="img" '
             f'aria-labelledby="t" font-family="{FONT}">',
             f'  <title id="t">What arXiv papers mean by agent configuration: '
             + "; ".join(f"{y}: {s['C']} of {n} uses mean the configuration layer"
                         for y, (n, s) in sorted(years.items()))
             + '</title>',
             '  <rect width="900" height="300" rx="16" fill="#080808"/>',
             '  <text x="40" y="52" fill="#f2fff4" font-size="22" font-weight="600">What papers mean when they write '
             '“agent configuration”</text>',
             '  <text x="40" y="80" fill="#94a3b8" font-size="14">Every arXiv abstract that uses the phrase literally, '
             'coded by two models and adjudicated (question 001, M2)</text>']
    y = 112
    for year, (n, s) in sorted(years.items()):
        parts.append(f'  <text x="40" y="{y + 29}" fill="#f2fff4" font-size="16" font-weight="600">{year}</text>')
        parts.append(f'  <text x="86" y="{y + 29}" fill="#94a3b8" font-size="13">{n} uses</text>')
        x = x0
        for code, _, fill, ink, edge in SENSES:
            w = width * s[code] / n
            if w <= 0:
                continue
            parts.append(f'  <rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{fill}"{edge}/>')
            if w > 44:
                parts.append(f'  <text x="{x + w / 2:.1f}" y="{y + 29}" fill="{ink}" font-size="15" font-weight="600" '
                             f'text-anchor="middle">{round(100 * s[code] / n)}%</text>')
            x += w
        y += bar_h + 18
    lx = 40
    for _, label, fill, _, edge in SENSES:
        parts.append(f'  <rect x="{lx}" y="254" width="14" height="14" rx="3" fill="{fill}"{edge}/>')
        parts.append(f'  <text x="{lx + 22}" y="266" fill="#cdffcd" font-size="14">{label}</text>')
        lx += 22 + 8 * len(label) + 34
    parts.append("</svg>\n")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(parts), encoding="utf-8")
    for year, (n, s) in sorted(years.items()):
        print(year, n, dict(s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
