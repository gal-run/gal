#!/usr/bin/env python3
"""Measure hypotheses H14 to H17 of study 004 (amendment 4): where the kernel's work comes from and who decides it stands.

  python3 -I study/measure_origin.py GIT_DIR OUT.json [--cycles 8]

From a bare clone of torvalds/linux over the last N completed release cycles (release tags vX.Y), for the non-merge commits:
  H14  the share with an author address at a company domain (not a free-mail provider and not kernel.org)
  H15  the share of the largest author domain, and of the ten largest together
  H16  the share with a Reported-by trailer
  H17  the share committed under an address different from the author's
and, reported: D5 distinct author and committer addresses, D6 the share of commits by the 20 busiest committers, D7 the ten largest
author domains, D8 the Suggested-by and Requested-by shares. Standard library only; needs git.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import re
import subprocess
import sys

THRESHOLDS = {"H14": 0.75, "H15_largest_max": 0.20, "H15_top10_min": 0.40, "H16": 0.10, "H17": 0.80}
PERSONAL = re.compile(r"^(gmail\.com|googlemail\.com|outlook\.com|hotmail\.com|live\.com|msn\.com|yahoo\..+|proton\.me|protonmail\.com|"
                      r"pm\.me|icloud\.com|me\.com|qq\.com|163\.com|126\.com|sina\.com|gmx\..+|web\.de|mail\.ru|yandex\..+|fastmail\.com|"
                      r"hey\.com|tutanota\.com|zoho\.com|kernel\.org)$", re.I)
RELEASE = re.compile(r"^v(\d+)\.(\d+)$")
RS, US = "\x1e", "\x1f"


def git(git_dir: str, *args: str) -> str:
    return subprocess.run(["git", "--git-dir", git_dir, *args], capture_output=True, text=True, check=True).stdout


def releases(git_dir: str) -> list[str]:
    tags = [t for t in git(git_dir, "tag", "-l", "v*").split() if RELEASE.match(t)]
    return sorted(tags, key=lambda t: tuple(int(x) for x in RELEASE.match(t).groups()))


def domain(addr: str) -> str:
    return addr.rsplit("@", 1)[-1].strip().lower() if "@" in addr else "(none)"


def scan(git_dir: str, rev_range: str) -> list[tuple[str, str, bool, bool, bool]]:
    fmt = f"%ae{US}%ce{US}%(trailers:key=Reported-by,valueonly){US}%(trailers:key=Suggested-by,valueonly){US}%(trailers:key=Requested-by,valueonly){RS}"
    out = []
    for rec in git(git_dir, "log", "--no-merges", f"--format={fmt}", rev_range).split(RS):
        rec = rec.strip("\n")
        if not rec:
            continue
        ae, ce, rep, sug, req = rec.split(US)
        out.append((ae.strip().lower(), ce.strip().lower(), bool(rep.strip()), bool(sug.strip()), bool(req.strip())))
    return out


def measure(rows: list[tuple[str, str, bool, bool, bool]]) -> dict:
    n = len(rows)
    share = lambda a: (a / n) if n else None  # noqa: E731
    doms = collections.Counter(domain(a) for a, *_ in rows)
    company = sum(c for d, c in doms.items() if not PERSONAL.match(d))
    top = doms.most_common(10)
    committers = collections.Counter(c for _, c, *_ in rows)
    busiest = sum(c for _, c in committers.most_common(20))
    return {
        "non_merge_commits": n, "H14": share(company),
        "H15_largest": share(top[0][1]) if top else None, "H15_largest_domain": top[0][0] if top else None,
        "H15_top10": share(sum(c for _, c in top)),
        "H16": share(sum(r[2] for r in rows)), "H17": share(sum(a != c for a, c, *_ in rows)),
        "D5_authors": len({a for a, *_ in rows}), "D5_committers": len(committers), "D6_top20_committers": share(busiest),
        "D7_top_domains": [(d, c, round(c / n, 4)) for d, c in top],
        "D8_suggested_by": share(sum(r[3] for r in rows)), "D8_requested_by": share(sum(r[4] for r in rows)),
    }


def verdict(m: dict) -> dict:
    return {"H14": m["H14"] >= THRESHOLDS["H14"],
            "H15": m["H15_largest"] <= THRESHOLDS["H15_largest_max"] and m["H15_top10"] >= THRESHOLDS["H15_top10_min"],
            "H16": m["H16"] >= THRESHOLDS["H16"], "H17": m["H17"] >= THRESHOLDS["H17"]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("git_dir")
    ap.add_argument("out")
    ap.add_argument("--cycles", type=int, default=8)
    args = ap.parse_args()
    rel = releases(args.git_dir)[-(args.cycles + 1):]
    rows = scan(args.git_dir, f"{rel[0]}..{rel[-1]}")
    m = measure(rows)
    result = {"study": "004", "amendment": 4, "thresholds": THRESHOLDS, "from": rel[0], "to": rel[-1],
              "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **m, "supported": verdict(m)}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    pct = lambda v: "n/a" if v is None else f"{100 * v:.1f}%"  # noqa: E731
    print(f"{rel[0]}..{rel[-1]}: {m['non_merge_commits']} commits; H14 {pct(m['H14'])} company addresses; H15 largest {m['H15_largest_domain']} "
          f"{pct(m['H15_largest'])}, top ten {pct(m['H15_top10'])}; H16 {pct(m['H16'])} Reported-by; H17 {pct(m['H17'])} applied by another; "
          f"supported {result['supported']}")
    print(f"D5 {m['D5_authors']} authors, {m['D5_committers']} committers; D6 top 20 committers {pct(m['D6_top20_committers'])}; "
          f"D8 Suggested-by {pct(m['D8_suggested_by'])}, Requested-by {pct(m['D8_requested_by'])}; D7 {m['D7_top_domains'][:5]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
