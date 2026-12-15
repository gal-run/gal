"""Find a smallest observable failure independently for any of the 8,064 problems."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"study"))
import verify as V


def differences(tables, row, leaf):
    source = row["source"]
    optimum, = row["optima"]["leaf" if leaf else "today"]
    members = [p for i, p in enumerate(V.PROFILES) if (1 << i) & row["group"]]
    for edit in ([0] if leaf else V.choose(source)):
        for p in members:
            full, reduced = tables[p][source & ~edit], tables[p][optimum & ~edit]
            for i in range(4):
                if full[i] != reduced[i]:
                    assert (i != 2) if leaf else edit
                    return dict(original=source, retained=optimum, removed=edit, profile=p,
                                directory=i, before=full[i], after=reduced[i])
    return None


def check(group=None, source=None, root=ROOT):
    assert __debug__
    table = V.vectors()
    counts = Counter()
    for row in map(json.loads, (root/"data"/"minima-20261215.jsonl").read_text().splitlines()):
        mask, g = row["source"], row["group"]
        if group is not None and (group, source) != (g, mask):
            continue
        counts["problems"] += 1
        leaf, deletion = (differences(table, row, mode) for mode in (True, False))
        assert (leaf is not None) == ("leaf" in row["unsafe"])
        counts["move"] += int(leaf is not None)
        distance = deletion["removed"].bit_count() if deletion else 8
        for k, n in [("one", 1), ("two", 2), ("any", 7)]:
            assert (distance <= n) == (k in row["unsafe"])
        if deletion:
            counts["first_at_"+str(distance)] += 1
        if group is not None:
            print(json.dumps(dict(group=g, source=mask, move=leaf, deletion=deletion), sort_keys=True))
    if group is None:
        assert counts["problems"] == 8064
        print("Shortest failure counts", dict(counts))
    else:
        assert counts["problems"] == 1
    return counts


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", nargs="?", type=int, choices=range(1, 64))
    p.add_argument("source", nargs="?", type=int, choices=range(128))
    a = p.parse_args()
    if (a.group is None) != (a.source is None):
        p.error("provide both the group and the source mask")
    check(a.group, a.source)
