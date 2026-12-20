#!/usr/bin/env python3
"""Run the measurements of study 005 over the corpus.

  python3 -I study/run_corpus.py CORPUS_DIR OUT.json

CORPUS_DIR holds one bare clone for each project of corpus.json (`clone_corpus.sh` makes them), named `<project>.git`. Each project is read
at its pin: the last commit of its default branch dated before 2026-12-21 00:00 UTC. A project with no commit in the 24 months before its pin
is replaced by the stratum's replacement (prereg.md), which must be cloned the same way, and the record says so. The output is a list with
one record for each project: counts and ratios, the pinned commit, and no names or addresses of people. Standard library only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_artifacts as ma  # noqa: E402
import measure_flow as mf  # noqa: E402

CUTOFF = "2026-12-21 00:00 +0000"
HERE = os.path.dirname(os.path.abspath(__file__))


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout.strip()


def pin_of(repo: str) -> str:
    return git(repo, "rev-list", "-1", f"--before={CUTOFF}", "HEAD")


def one(corpus_dir: str, name: str, stratum: str, url: str, replaced: bool) -> dict | None:
    repo = os.path.join(corpus_dir, name + ".git")
    if not os.path.isdir(repo):
        return None
    pin = pin_of(repo)
    flow = mf.measure(repo, pin)
    if flow["main"]["authors_in_window"] == 0 and flow["main"]["commits_in_window"] == 0:
        return {"name": name, "stratum": stratum, "inactive": True}
    art = ma.measure(repo, pin)
    return {"name": name, "stratum": stratum, "url": url, "pin": pin, "pin_time": flow["pin_time"], "replaced": replaced,
            "commits_read": flow["commits_read"], "bots_left_out": flow["bots_left_out"],
            "artifacts": art["artifacts"], "count": art["count"], "readme": art["readme"], "license": art["license"], "layout": art["layout"],
            "flow": flow["main"], "sensitivity_local_part": flow["sensitivity_local_part"]}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    corpus_dir, out = argv
    with open(os.path.join(HERE, "..", "corpus.json"), encoding="utf-8") as fh:
        corpus = json.load(fh)
    records, problems = [], []
    for stratum, projects in corpus["strata"].items():
        for name, url in projects.items():
            rec = one(corpus_dir, name, stratum, url, False)
            if rec is None or rec.get("inactive"):
                problems.append(f"{name}: {'missing clone' if rec is None else 'no commit in the 24 months before the pin'}")
                alt_url = corpus["replacements_in_order"][stratum]
                alt = alt_url.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git")
                rec = one(corpus_dir, alt, stratum, alt_url, True)
                if rec is None or rec.get("inactive"):
                    problems.append(f"  replacement {alt}: not usable")
                    continue
            records.append(rec)
            print(f"{rec['name']:12} {rec['stratum']} count {rec['count']} of 9, return {rec['flow']['return_rate']}, arrival {rec['flow']['arrival']}", flush=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=1)
        fh.write("\n")
    for p in problems:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
