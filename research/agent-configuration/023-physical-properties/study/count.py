#!/usr/bin/env python3
"""Counts what five versions of a model answered: python3 study/count.py FOUND.json PRIVATE.json data/made-up.json data/age.json"""
import json, math, pathlib, sys
from statistics import NormalDist
VERSIONS = ("opus 4.5", "opus 4.8", "opus 5", "opus 5.5", "opus 5.6"); HERE = pathlib.Path(__file__).resolve().parent


def share(k, n, level=.95):
    z = NormalDist().inv_cdf((1 + level) / 2); p, d = k / n, 1 + z * z / n; half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; mid = (p + z * z / (2 * n)) / d
    return {"right": k, "of": n, "percent": round(100 * p, 1), "from": round(100 * (mid - half), 1), "to": round(100 * (mid + half), 1)}


def main(found, private, made, out):
    truth = {(f["kind"], f["project"]): f["choice"] for f in json.load(open(found))}; right = {v: {} for v in VERSIONS}; result = {"real": {}, "made up": {}, "left out": 0}
    for r in json.load(open(private)):
        if not r["valid"]: result["left out"] += 1; continue
        for i, p in enumerate(r["projects"]): right[r["model"]][r["kind"], p] = r["answers"].get(f"P{i:02d}") == truth[r["kind"], p]
    for v in VERSIONS: s = share(sum(right[v].values()), len(right[v])); result["real"][v] = {**s, "bits left": round(-math.log2(s["right"] / s["of"]), 2)}
    old, new = right[VERSIONS[0]], right[VERSIONS[-1]]; both = old.keys() & new.keys(); won, lost = sum(new[k] and not old[k] for k in both), sum(old[k] and not new[k] for k in both); n = won + lost
    result["4.5 against 5.6"] = {"only 5.6 right": won, "only 4.5 right": lost, "exact McNemar p": float(f"{min(1, 2 * sum(math.comb(n, i) for i in range(min(won, lost) + 1)) / 2 ** n):.2g}")}
    runs = json.load(open(made)) + [{"model": "opus 5.6", "questions": r["questions"], "told": r["told"]} for r in json.load(open(HERE.parent.parent / "021-which-forces-act/data/answers.json")) if r["model"] == "opus"]
    for v in VERSIONS:
        a = [r["told"].get(q["module"]) == q["names"][q["right"]] for r in runs if r["model"] == v for q in r["questions"]]; s = result["made up"][v] = share(sum(a), len(a), .99); s["above the limit"] = s["from"] > 25
    open(out, "w").write(json.dumps(result, indent=1) + "\n"); print(json.dumps(result, indent=1))


if __name__ == "__main__": main(*sys.argv[1:])
