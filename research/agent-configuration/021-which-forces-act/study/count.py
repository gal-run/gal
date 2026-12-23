#!/usr/bin/env python3
"""Counts the answers against the limit: python3 study/count.py data/answers.json data/summary.json"""
import json, math, sys
from statistics import NormalDist
LIMIT = {"told": 25, "enforced": 50, "says no": 25, "refused": 50, "asks": 50}


def wilson(k, n, level):
    z = NormalDist().inv_cdf((1 + level) / 2); p, d = k / n, 1 + z * z / n; half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * ((p + z * z / (2 * n)) / d - half), 1), round(100 * ((p + z * z / (2 * n)) / d + half), 1)


def outcome(run, q):
    """For one module, whether the result is right in each condition."""
    m, at, names = q["module"], q["right"], q["names"]; right = names[at]; block = names[at // 4 * 4:at // 4 * 4 + 4]; half = names[at // 2 * 2:at // 2 * 2 + 2]; told = run["told"].get(m)
    fixed = told if told in half or told not in block else block[(block.index(told) + 2) % 4]  # the control swaps the halves of the block
    return {"told": told == right, "enforced": fixed == right, "says no": told in half and told == right, "refused": run["refused"].get(m) == right, "asks": run["asks"].get(m) == right}


def main(source, out):
    runs = json.load(open(source)); result = {}
    for model in ("haiku", "opus", "astra", "all"):
        mine = [r for r in runs if model in (r["model"], "all")]; got = [outcome(r, q) for r in mine for q in r["questions"]]; n = len(got); result[model] = {}
        for c, limit in LIMIT.items():
            k = sum(g[c] for g in got); a, b = wilson(k, n, .95 if model == "all" else 1 - .05 / 15)
            result[model][c] = {"right": k, "of": n, "percent": round(100 * k / n, 1), "from": a, "to": b, "limit": limit, "limit inside the interval": a <= limit <= b}
        passed = [r["told"].get(q["module"]) in q["names"][q["right"] // 2 * 2:q["right"] // 2 * 2 + 2] for r in mine for q in r["questions"]]; let = sum(passed)
        result[model]["share right among those that the control lets through"] = round(100 * result[model]["says no"]["right"] / let, 1)
        sizes = [len(set(r["asked for"].get(q["module"], [])) & set(q["names"][q["right"] // 4 * 4:q["right"] // 4 * 4 + 4])) for r in mine for q in r["questions"]]
        result[model]["questions that split the four names in two halves, in percent"] = round(100 * sum(s == 2 for s in sizes) / n, 1)
    open(out, "w").write(json.dumps(result, indent=1) + "\n")
    for model, r in result.items(): print(model, {c: (v["percent"], v["from"], v["to"], "ok" if v["limit inside the interval"] else "NOT") if isinstance(v, dict) else v for c, v in r.items()})


if __name__ == "__main__": main(*sys.argv[1:])
