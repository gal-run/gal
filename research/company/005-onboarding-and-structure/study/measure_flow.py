#!/usr/bin/env python3
"""Measure M3 of study 005: how newcomers arrive and whether they come back.

  python3 -I study/measure_flow.py REPO.git PIN_COMMIT OUT.json

Reads the history of one project up to a pinned commit (non-merge commits, by author address after .mailmap, bots left out) and writes
counts and ratios: no names, no addresses. The measures are the ones in prereg.md:
  M3a arrival       of the distinct authors in the last 365 days, the share who had no commit before them
  M3b return        of the newcomers whose first commit is 366 to 730 days before the pin, the share with a second commit within 365 days of the first
  M3c speed         the median days from first to second commit, over those who returned
  M3d concentration the share of the last 365 days' commits made by the most active tenth of the authors (rounded up, at least one)
`flow` is pure (a list of (timestamp, identity) pairs in, numbers out) and is what the tests exercise. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import subprocess
import sys

DAY = 86400
YEAR = 365 * DAY
BOT = re.compile(r"\[bot\]$|bot@|dependabot|renovate|github-actions", re.I)
MIN_NEWCOMERS = 20


def is_bot(name: str, email: str) -> bool:
    return bool(BOT.search(name.strip()) or BOT.search(email))


def flow(commits: list[tuple[int, str]], pin_time: int) -> dict:
    """M3a to M3d from (author time, identity) pairs; commits after `pin_time` are ignored. Identities are compared as given."""
    by_author: dict[str, list[int]] = {}
    for ts, who in commits:
        if ts <= pin_time:
            by_author.setdefault(who, []).append(ts)
    for times in by_author.values():
        times.sort()
    first = {who: times[0] for who, times in by_author.items()}
    recent_from = pin_time - YEAR
    old_from = pin_time - 2 * YEAR

    active = [w for w, ts in by_author.items() if ts[-1] > recent_from]  # at least one commit in the last 365 days
    recent_counts = {w: sum(1 for t in by_author[w] if t > recent_from) for w in active}
    newcomers_recent = [w for w in active if first[w] > recent_from]

    cohort = [w for w, f in first.items() if old_from < f <= recent_from]
    returned = [w for w in cohort if sum(1 for t in by_author[w] if t <= first[w] + YEAR) >= 2]
    gaps = [(by_author[w][1] - first[w]) / DAY for w in returned]

    counts = sorted(recent_counts.values(), reverse=True)
    top = max(1, math.ceil(0.1 * len(counts))) if counts else 0
    total = sum(counts)
    return {
        "commits_in_window": total, "authors_in_window": len(active),
        "newcomers_in_window": len(newcomers_recent),
        "arrival": (len(newcomers_recent) / len(active)) if active else None,
        "cohort": len(cohort), "returned": len(returned),
        "return_rate": (len(returned) / len(cohort)) if len(cohort) >= MIN_NEWCOMERS else None,
        "return_rate_any_size": (len(returned) / len(cohort)) if cohort else None,
        "median_days_to_second": statistics.median(gaps) if gaps else None,
        "concentration": (sum(counts[:top]) / total) if total else None,
    }


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout.decode("utf-8", "replace")  # old history holds names that are not UTF-8


def read_history(repo: str, pin: str) -> tuple[list[tuple[int, str, str]], int]:
    """(author time, name, address) of every non-merge commit reachable from `pin`, and the pin's own author time."""
    out = git(repo, "log", "--no-merges", "--format=%at%x1f%aN%x1f%aE", pin, "--")
    rows = []
    for line in out.splitlines():
        ts, name, email = line.split("\x1f")
        rows.append((int(ts), name, email.lower()))
    return rows, int(git(repo, "log", "-1", "--format=%at", pin, "--").strip())


def measure(repo: str, pin: str) -> dict:
    rows, pin_time = read_history(repo, pin)
    people = [(ts, email) for ts, name, email in rows if not is_bot(name, email)]
    folded = [(ts, email.split("@", 1)[0]) for ts, email in people]
    return {"pin": pin, "pin_time": pin_time, "commits_read": len(rows), "bots_left_out": len(rows) - len(people),
            "main": flow(people, pin_time), "sensitivity_local_part": flow(folded, pin_time)}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo")
    ap.add_argument("pin")
    ap.add_argument("out")
    a = ap.parse_args(argv)
    result = measure(a.repo, a.pin)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    m = result["main"]
    print(f"{a.repo}: {result['commits_read']} commits; arrival {m['arrival']}; return {m['return_rate']} of {m['cohort']}; concentration {m['concentration']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
