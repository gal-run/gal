#!/usr/bin/env python3
"""Counts the guesses, without names of projects: python3 study/count.py FOUND.json ANSWERS.json data/summary.json"""
import json, math, sys
from collections import Counter


def share(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n; half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; mid = (p + z * z / (2 * n)) / d
    return {"right": k, "of": n, "percent": round(100 * p, 1), "from": round(100 * (mid - half), 1), "to": round(100 * (mid + half), 1), "bits left": round(-math.log2(p), 2) + 0 if k else None}


def main(found, answers, out):
    found, runs = json.load(open(found)), json.load(open(answers)); truth = {(f["kind"], f["project"]): f["choice"] for f in found}; kinds = list(dict.fromkeys(f["kind"] for f in found))
    right = {}; result = {"decisions": len(found), "projects": len({f["project"] for f in found}), "requests": len(runs), "asked twice": sum(r["attempts"] == 2 for r in runs), "left out": sum(not r["valid"] for r in runs), "kinds": {}}
    for r in runs:
        for i, p in enumerate(r["projects"]) if r["valid"] else (): right[r["model"], r["level"], r["kind"], p] = r["answers"].get(f"P{i:02d}") == truth[r["kind"], p]
    common = {k: Counter(f["choice"] for f in found if f["kind"] == k).most_common(1)[0] for k in kinds}
    for kind in kinds + ["all"]:
        mine = [f for f in found if kind in (f["kind"], "all")]; row = result["kinds"][kind] = {"choices": dict(Counter(f["choice"] for f in mine)) if kind != "all" else {}}
        row["nothing"] = share(sum(f["choice"] == common[f["kind"]][0] for f in mine), len(mine))
        for level in ("name", "files"):
            for model in ("opus", "astra"):
                got = [v for (m, l, k, _), v in right.items() if m == model and l == level and kind in (k, "all")]; row[f"{level}, {model}"] = share(sum(got), len(got))
    sample = {(f["kind"], f["project"]): f["sample"] for f in found}  # not registered: a model remembers a popular project more easily
    result["with the names of the files, by sample"] = {s: {m: share(sum(v for (a, l, k, p), v in right.items() if (a, l, sample[k, p]) == (m, "files", s)), sum((a, l, sample[k, p]) == (m, "files", s) for a, l, k, p in right)) for m in ("opus", "astra")} for s in ("popular", "ordinary")}
    open(out, "w").write(json.dumps(result, indent=1) + "\n")
    for kind, row in result["kinds"].items(): print(f"{kind:28}", {k: (v["percent"], v["from"], v["to"], v["bits left"]) for k, v in row.items() if k != "choices"})


if __name__ == "__main__": main(*sys.argv[1:])
