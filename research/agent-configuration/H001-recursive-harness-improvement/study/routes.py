"""Describe realized choices. Do not fit or change any policy."""

from collections import Counter
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
spec = importlib.util.spec_from_file_location("search", ROOT / "study/search.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
E = S.E


def load(name):
    return json.loads((DATA / (name + "-20261214.json")).read_text())


def main():
    test = E.groups("test")
    locked = load("frozen")
    policies = {name: [p for p in locked["policies"] if p["strategy"] == name] for name in S.SEARCHES}
    policies.update(load("controls")["selections"])
    for start in ("witness", "retained"):
        for record in ("true", "empty", "shifted"):
            policies[start + "_" + record] = [
                p for p in load("edits")["policies"] if p["start"] == start and p["history"] == record
            ]
    scores = {}
    for name, rows in policies.items():
        counts = Counter()
        occupied = sorted({t["cell"] for t in test if not t["proposals"]["initial"]["gate"]})
        distinct = set()
        for row in rows:
            distinct.add(tuple(row["table"][c] for c in occupied))
            for g in test:
                if not g["proposals"]["initial"]["gate"]:
                    counts[S.ACTIONS[row["table"][g["cell"]]]] += 1
        scores[name] = dict(
            counts=counts,
            cases=sum(counts.values()),
            unique_routes=len(distinct),
            occupied=occupied,
            seeds=len(rows),
        )
    print(json.dumps(scores, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
