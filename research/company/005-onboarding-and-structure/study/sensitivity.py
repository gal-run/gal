#!/usr/bin/env python3
"""Amendment 1, S1: find, in each project at its pinned commit, the six artifacts that sit deeper than the registered patterns look.

  python3 -I study/sensitivity.py CORPUS_DIR DATA.json OUT.json

DATA.json is the list `run_corpus.py` wrote; the pinned commit of each project is read from it. The output holds, for each project, the first
path found for each artifact (or null). Standard library only.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_artifacts as ma  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    corpus_dir, data, out = argv
    with open(data, encoding="utf-8") as fh:
        records = json.load(fh)
    result = []
    for rec in records:
        repo = os.path.join(corpus_dir, rec["name"] + ".git")
        paths = [n for n in ma.git(repo, "ls-tree", "-r", "-z", "--name-only", rec["pin"]).split("\0") if n]
        result.append({"name": rec["name"], "pin": rec["pin"], "elsewhere": ma.elsewhere(paths)})
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print(len(result), "projects")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
