#!/usr/bin/env python3
"""Measure H6 of study 005: what GAL Runtime writes down for a newcomer, by the same patterns as the corpus.

  python3 -I study/measure_gal.py --public REPO MAIN [--with REV]... --closed REPO REV --results RESULTS.json OUT.json

REPO/MAIN is the public repository and the commit of its `main`; each --with REV is a commit of an open contribution pull request whose
files are added to the main's (the union of the paths; a file is read from the first commit that holds it). --closed is the closed
monorepo: only whether each artifact is present, never a path. RESULTS.json is the registered verdicts (for the corpus median).
H6(a) the public main has at most 4 of the nine; H6(b) with the pull requests it has at least the corpus median. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_artifacts as ma  # noqa: E402

MAX_PUBLIC_MAIN = 4


def paths_of(repo: str, rev: str) -> list[str]:
    return [n for n in ma.git(repo, "ls-tree", "-r", "-z", "--name-only", rev).split("\0") if n]


def reader(repo: str, revs: list[str]):
    def read(path: str) -> str:
        for rev in revs:
            try:
                return ma.git(repo, "show", f"{rev}:{path}")
            except subprocess.CalledProcessError:
                continue
        return ""
    return read


def public_view(repo: str, main: str, extra: list[str]) -> tuple[dict, dict]:
    main_paths = paths_of(repo, main)
    on_main = ma.classify(main_paths, reader(repo, [main]))
    union = sorted(set(main_paths).union(*(paths_of(repo, r) for r in extra)))
    with_prs = ma.classify(union, reader(repo, extra + [main]))
    return on_main, with_prs


def closed_view(repo: str, rev: str) -> dict:
    c = ma.classify(paths_of(repo, rev), reader(repo, [rev]))
    return {"artifacts": {k: bool(v) for k, v in c["artifacts"].items()}, "count": c["count"], "readme": c["readme"], "license": c["license"]}


def verdict(on_main: dict, with_prs: dict, corpus_median: float) -> dict:
    return {"public_main_count": on_main["count"], "H6a_public_main_at_most_4": on_main["count"] <= MAX_PUBLIC_MAIN,
            "with_prs_count": with_prs["count"], "corpus_median": corpus_median, "H6b_with_prs_at_least_median": with_prs["count"] >= corpus_median}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--public", nargs=2, required=True, metavar=("REPO", "MAIN"))
    ap.add_argument("--with", dest="extra", action="append", default=[])
    ap.add_argument("--closed", nargs=2, required=True, metavar=("REPO", "REV"))
    ap.add_argument("--results", required=True)
    ap.add_argument("out")
    a = ap.parse_args(argv)
    with open(a.results, encoding="utf-8") as fh:
        median = json.load(fh)["count_median"]
    on_main, with_prs = public_view(a.public[0], a.public[1], a.extra)
    result = {"public_main": {"rev": a.public[1], **on_main}, "public_with_open_prs": {"revs": a.extra, **with_prs},
              "closed_monorepo": {"rev": a.closed[1], **closed_view(*a.closed)}, "H6": verdict(on_main, with_prs, median)}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print(json.dumps(result["H6"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
