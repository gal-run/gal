"""Post hoc path-weighting and missing-window sensitivity for M47."""
from fractions import Fraction
from itertools import pairwise
import json
from pathlib import Path
from statistics import median
import sys

DATA = Path(__file__).resolve().parents[1]/"data"


def fraction(x):
    return round(float(x), 6)


def summarize(rows):
    assert rows and all(len(path) >= 2 for path in rows)
    assert all("bytes" in path[i] for path in rows for i in (0, -1))
    delta = [s[-1]["bytes"]-s[0]["bytes"] for s in rows]
    pooled_lines = sum(s[0]["lines"] for s in rows)
    pooled_kept = sum(s[-1]["initial"] for s in rows)
    ratios = [Fraction(s[-1]["initial"], s[0]["lines"]) for s in rows if s[0]["lines"]]
    return dict(n=len(rows), growth=sum(v > 0 for v in delta), shrink=sum(v < 0 for v in delta),
                median_delta=median(delta), defined=len(ratios), median_retained=fraction(median(ratios)),
                pooled=fraction(Fraction(pooled_kept, pooled_lines)))


def within(paths):
    endpoints, adjacent = [], []
    for s in paths:
        if all("bytes" in a and a["lines"] for a in s):
            endpoints.append(Fraction(s[-1]["initial"], s[0]["lines"]))
            adjacent.append(median([Fraction(b["prior"], a["lines"]) for a, b in pairwise(s)]))
    assert len(endpoints) == len(paths)
    diff = [a-b for a, b in zip(endpoints, adjacent, strict=True)]
    return dict(n=len(diff), endpoint=fraction(median(endpoints)), adjacent=fraction(median(adjacent)),
                median_difference=fraction(median(diff)), less=sum(d < 0 for d in diff),
                same=diff.count(0), greater=sum(d > 0 for d in diff))


def analysis(data=DATA):
    rows = list(map(json.loads, (data/"history-20261215.jsonl").read_text().splitlines()))
    summary = json.loads((data/"summary-20261215.json").read_text())["all"]
    multiple = [v["states"] for v in rows if len(v["states"]) >= 2]
    selected = [s for s in multiple if all("bytes" in a for a in s)]
    primary = summarize(selected)
    assert all(summary["endpoint"][k] == v for k, v in primary.items() if k != "pooled")
    assert len(multiple) == len(rows)-summary["singleton"]-summary["absent"]
    return dict(primary=primary, available_endpoints=summarize(multiple),
                complete=within(selected), three_or_more=within([s for s in selected if len(s) >= 3]),
                below_cap=within([s for s in selected if len(s) < 20]))


if __name__ == "__main__":
    assert __debug__
    result = analysis()
    output = DATA/"weighting-20261215.json"
    if sys.argv[1:] == ["write"]:
        with output.open("x") as f:
            print(json.dumps(result, indent=2, sort_keys=True), file=f)
    assert result == json.loads(output.read_text())
    print("Checked endpoint selection, pooled lines and within-path contrasts.")
