#!/usr/bin/env python3
"""Counts the classes and compares both coders: python3 study/count.py data"""
import collections, json, pathlib, sys


def kappa(a, b):
    n = len(a); same = sum(x == y for x, y in zip(a, b)) / n; ca, cb = collections.Counter(a), collections.Counter(b); chance = sum(ca[k] * cb[k] for k in ca) / n ** 2; return {"agree": round(100 * same, 1), "kappa": round((same - chance) / (1 - chance), 3)}


def main(folder):
    d = pathlib.Path(folder); mine = json.loads((d / "codes.json").read_text()); second = json.loads((d / "second.json").read_text())["answers"]; c = collections.Counter; run = [r for r in mine if r["change"] == "run"]
    r = {"fields": len(mine), "by kind": c(r["kind"] for r in mine), "change": c(r["change"] for r in mine).most_common(), "words": c("decide" if r["word"] == "stop" else r["word"] for r in run).most_common(), "missing in the first form": c(r["missing"] for r in run if r["missing"]).most_common(),
         "run, by kind": c(r["kind"] for r in run), "run against the rest": kappa([r["change"] == "run" for r in mine], [s == "run" for s in second]), "all six classes": kappa([r["change"] for r in mine], second),
         "run for the second coder": sum(s == "run" for s in second), "differ on run": [[r["kind"], r["name"], r["change"], s] for r, s in zip(mine, second) if (r["change"] == "run") != (s == "run")]}
    (d / "summary.json").write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps({k: v for k, v in r.items() if k != "differ on run"})); [print(*x, sep=" | ") for x in r["differ on run"]]


if __name__ == "__main__": main(sys.argv[1])
