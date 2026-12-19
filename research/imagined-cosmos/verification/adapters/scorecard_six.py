#!/usr/bin/env python3
"""Data verdict: the six-test scorecards of the three notes are preserved (same six criteria, same table text as pinned)."""
from __future__ import annotations

import hashlib
import os
import re

from _common import guarded

NOTES = {
    "dr2_exact_fit": ("whitepaper/dr2-exact-fit-20261117.md", r"^## Scorecard"),
    "dr2_update": ("whitepaper/dr2-update-20261117.md", r"^#+ .*[Ss]corecard"),
    "euclid_prereg": ("whitepaper/prereg-euclid-dr1-v0-20261117.md", r"^## 8\. Scorecard"),
}
KEYS = ["new", "testable", "pre-registered", "explains a known puzzle", "confirmed by data", "independently reproduced"]


def table(path: str, header: str):
    L = open(path, encoding="utf8").read().split("\n")
    for i, l in enumerate(L):
        if re.search(header, l):
            j = i + 1
            while j < len(L) and not L[j].startswith("|"):
                j += 1
            k = j
            while k < len(L) and L[k].startswith("|"):
                k += 1
            return L[j:k]
    return None


def main(ctx) -> None:
    pinned = ctx.tol["scorecard"]["table_sha256"]
    ev, problems = {"notes": {}}, []
    for name, (rel, hdr) in NOTES.items():
        t = table(os.path.join(ctx.repo, rel), hdr)
        if t is None:
            problems.append(f"{name}: scorecard not found")
            continue
        rows = [[c.strip() for c in r.strip("|").split("|")] for r in t[2:]]
        crit = [re.sub(r"[*]", "", r[0]).lower() for r in rows]
        ok_names = len(rows) == 6 and all(any(k in c for c in [crit[i]]) for i, k in enumerate(KEYS))
        digest = hashlib.sha256("\n".join(t).encode()).hexdigest()
        ev["notes"][name] = {"criteria": len(rows), "statuses": [re.sub(r"[*]", "", r[1]) for r in rows], "table_sha256": digest[:16]}
        if not ok_names:
            problems.append(f"{name}: the six criteria are not all present in order")
        if digest != pinned[name]:
            problems.append(f"{name}: scorecard table text differs from the pinned one")
    ev["summary"] = "three notes x six criteria, text identical to the pinned tables" if not problems else "; ".join(problems)
    if problems:
        ev["problems"] = problems
    ctx.finish({"data": "unreproduced" if problems else "reproduced", "evidence": ev})


if __name__ == "__main__":
    guarded(main)
