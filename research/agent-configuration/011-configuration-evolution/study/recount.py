"""Recompute the headline M47 quantities by traversing explicit paths in the compact data."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from statistics import median
import sys

DATA = Path(__file__).resolve().parents[1]/"data"
MORE = DATA/"chains-20261215.json"


def pairs(seq, endpoints):
    if endpoints:
        if len(seq) > 1 and all("digest" in x for x in seq):
            yield seq[0], seq[-1]
        return
    yield from ((seq[i-1], seq[i]) for i in range(1, len(seq))
                if "digest" in seq[i-1] and "digest" in seq[i])


def check_counts(rows, out):
    for field in ("endpoint", "adjacent"):
        v = out[field]
        both = [(a, b) for x in rows for a, b in pairs(x["states"], field == "endpoint")]
        key = "prior" if field == "adjacent" else "initial"
        ret = [Fraction(b[key], a["lines"]) for a, b in both if a["lines"]]
        delta = [b["bytes"] - a["bytes"] for a, b in both]
        assert len(both) == v["n"]
        assert v["defined"] == len(ret)
        assert v["growth"] == sum(u > 0 for u in delta)
        assert v["shrink"] == sum(u < 0 for u in delta)
        assert median(delta) == v["median_delta"] and sum(delta) == v["sum_delta"]
        assert v["median_retained"] == round(float(median(ret)), 6)
        cross = Counter((a["bytes"] > 32768, b["bytes"] > 32768) for a, b in both)
        assert (v["entries"], v["exits"], v["over_both"]) == (cross[0, 1], cross[1, 0], cross[1, 1])
        assert v["initial_lines"] == sum(a["lines"] for a, b in both)
        assert v["retained_lines"] == sum(b[key] for a, b in both)
    growth = Counter()
    returns = 0
    for row in rows:
        changes = {a["bytes"] < b["bytes"] for a, b in pairs(row["states"], False) if a["bytes"] != b["bytes"]}
        growth[len(changes)] += 1
        history = []
        for state in row["states"]:
            if "digest" in state:
                d = state["digest"]
                returns += d in history and history[-1] != d
                history.append(d)
            else:
                history = []
    assert growth[2] == out["reversals"] and returns == out["returns"]


def chain_sizes(rows, report):
    chains, combined = [], []
    for tree in rows:
        items = tree["dirs"]
        if items is None:
            assert tree["tree"] != "complete"
            continue
        local = []
        for i, d in enumerate(items):
            if d[1] is None:
                continue
            sizes = []
            j = i
            while j is not None:
                if items[j][1] is not None:
                    sizes.append(items[j][1])
                j = items[j][0]
            local.append((len(sizes), sum(sizes), i))
            chains.append((tree["index"], sizes))
            if sum(sizes) > 32768 and max(sizes) <= 32768:
                combined.append([tree["index"], i, sizes[::-1]])
        best = sorted(local, key=lambda x: (-x[0], -x[1], x[2]))
        expected = report["paths"][tree["index"]]["tree"]
        assert (expected["depth"], expected["bytes"], expected["position"]) == (
            best[0] if best else (0, 0, None))
    total = report["all"]["trees"]
    assert sum(len(sizes) > 1 for _, sizes in chains) == total["nested"]
    assert len(chains) == total["ordinary"][0]
    assert sum(sum(sizes) > 32768 for _, sizes in chains) == total["all_chains_over"]
    return dict(chains=len(chains), individual=sum(a[0] > 32768 for _, a in chains),
                groups=len({i for i, _ in chains}), cumulative_only=combined,
                projects=len({r[0] for r in combined}))


def check():
    assert __debug__
    rows = [json.loads(s) for s in (DATA/"history-20261215.jsonl").read_text().splitlines()]
    report = json.loads((DATA/"summary-20261215.json").read_text())
    check_counts(rows, report["all"])
    for name, part in report["by_family"].items():
        check_counts([x for x in rows if x["family"] == name], part)
    info = chain_sizes(rows, report)
    if sys.argv[1:] == ["write"]:
        with MORE.open("x") as f:
            print(json.dumps(info, indent=2, sort_keys=True), file=f)
    assert json.loads(MORE.read_text()) == info
    print("Window and line counts, crossings, returns and rooted paths independently recomputed.")


if __name__ == "__main__":
    check()
