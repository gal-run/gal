#!/usr/bin/env python3
"""How the umbrella count of question 001 (section 2.1, measurement M3) depends on its rule.

For each word family it prints how many vendors the family would be the umbrella of if a label had to name at least
one, two, three, four or five kinds of mechanism. The kinds of each label the coder counted (clear or weak) are those
that umbrella_candidates.py finds, or, where the coded row ends with "kinds as read:", the coder's own reading, recorded
where the patterns misread a label. At three kinds, the rule of the coding, the result must give exactly the coded
clear uses; the script stops with an error if it does not, which checks the kinds against the coder's decisions.

Usage (from research/agent-configuration): python3 -I scripts/umbrella_thresholds.py
"""
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "001-what-is-it-called" / "data"
CODED = DATA / "umbrella-coded-20261210.tsv"
CANDIDATES = DATA / "umbrella-candidates-20261210.tsv"


def rows(path: Path) -> list[list[str]]:
    """The tab-separated rows of a file, without its comment lines and its header."""
    lines = [ln.rstrip("\n") for ln in open(path, encoding="utf-8")]
    table = [ln.split("\t") for ln in lines if ln.strip() and not ln.startswith("#")]
    return table[1:]


def main() -> int:
    cand = rows(CANDIDATES)
    best: dict[tuple[str, str], int] = {}
    for vendor, fam, strength, label, where in rows(CODED):
        if strength not in ("clear", "weak"):
            continue
        ks = [len([k for k in c[4].split(", ") if k]) for c in cand
              if c[0] == vendor and c[2].lower() == label.lower() and fam in c[3].split(", ")]
        if not ks:
            sys.exit(f"{vendor}: no candidate {label!r} in family {fam}")
        m = re.search(r"kinds as read: (.+)$", where)
        n = len(m.group(1).split(", ")) if m else max(ks)
        if (n >= 3) != (strength == "clear"):
            sys.exit(f"{vendor}: {label!r} names {n} kinds but is coded {strength}")
        best[(vendor, fam)] = max(best.get((vendor, fam), 0), n)
    print("family                at least 1   2   3   4   5 kinds")
    for fam in sorted({f for _, f in best}, key=lambda f: -sum(g == f for _, g in best)):
        counts = [sum(1 for (_, g), n in best.items() if g == fam and n >= k) for k in range(1, 6)]
        print(f"{fam:21} " + " ".join(f"{c:11}" if i == 0 else f"{c:3}" for i, c in enumerate(counts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
