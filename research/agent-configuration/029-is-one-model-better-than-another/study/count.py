#!/usr/bin/env python3
"""Counts what one file did to two models, and which programming tasks only the lower of two models solved.

    python3 study/count.py ANSWERS.json EXPERIMENTS > data/summary.json     ANSWERS is from ask.py, EXPERIMENTS is a copy of github.com/swe-bench/experiments"""
import itertools, json, math, pathlib, statistics, sys
FILES = {"H": ("haiku", "opus"), "O": ("opus", "haiku"), "V": ("old", "opus")}  # first the model that it was written for
TWICE = {"claude-4-5-opus-high": "20251124_mini-v1.16.0_claude-opus-4-5-20251101", "claude-4-5-sonnet-high": "20250929_mini-v1.13.3_sonnet-4-5-20250929", "gpt-5-2-high": "20251211_mini-v1.17.2_gpt-5.2-2025-12-11-high",
         "gpt-5-mini": "20250807_mini-v1.7.0_gpt-5-mini", "deepseek-3-2-high": "20251201_mini-v1.17.1_deepseek-v3.2-reasoner", "gemini-3-pro-high": "20251118_mini-v1.15.0_gemini-3-pro-preview-20251118"}


def mcnemar(a, b):
    """Two-sided exact test for a and b decisions that only one of two gets right."""
    return min(1.0, 2 * sum(math.comb(a + b, i) for i in range(min(a, b) + 1)) / 2 ** (a + b)) if a + b else 1.0


def decisions(path):
    d = json.loads(pathlib.Path(path).read_text()); truth = {(k, p): v for k, p, v in d["choice"]}; right = lambda rows: {(k, p) for k, p, v in rows if v == truth[k, p]}; out = {"decisions": len(truth), "alone": {m: [len(right(r)) for r in rs] for m, rs in d["rounds"].items()}, "files": {}}
    for f, pair in FILES.items():
        lines = {tuple(x) for x in d["files"][f]}; got = {m: right(d["with"][f"{f} {m}"]) for m in pair}; a, b = (got[m] for m in pair)
        out["files"][f] = {"written for": pair[0], "lines": len(lines), "right": {m: len(g) for m, g in got.items()}, "union rule": {m: len(right(d["rounds"][m][-1]) | lines) for m in pair}, "lines followed": {m: len(g & lines) for m, g in got.items()},
                           "only the one it was written for": len(a - b), "only the other": len(b - a), "p": round(mcnemar(len(a - b), len(b - a)), 5)}
    return out


def tasks(root):
    base = pathlib.Path(root) / "evaluation/verified"; solved = lambda name: set(json.loads((base / name / "results/results.json").read_text())["resolved"]); runs = {p.name.split("mini-v2.0.0_")[1]: solved(p.name) for p in sorted(base.glob("*_mini-v2.0.0_*")) if (p / "results/results.json").exists()}
    low = lambda a, b: sorted((a, b), key=len); chance = {m: (lambda x, y: {"runs": [len(x), len(y)], "only the lower": len(x - y)})(*low(runs[m], solved(old))) for m, old in TWICE.items() if (base / old / "results/results.json").exists()}
    pairs = [(m, n, *low(runs[m], runs[n])) for m, n in itertools.combinations(sorted(runs), 2)]; only = [len(x - y) for *_, x, y in pairs]; limit = max(c["only the lower"] for c in chance.values())
    return {"models": {m: len(s) for m, s in sorted(runs.items(), key=lambda r: -len(r[1]))}, "pairs": len(pairs), "absolute": sum(o == 0 for o in only), "only the lower: least, middle, most": [min(only), statistics.median(only), max(only)], "at least 10": sum(o >= 10 for o in only), "chance": chance, "above chance": sum(o > limit for o in only),
            "above chance, by lead of at least 25 tasks": [sum(o > limit and len(y) - len(x) >= 25 for o, (*_, x, y) in zip(only, pairs)), sum(len(y) - len(x) >= 25 for *_, x, y in pairs)], "can be first": sum(not any(s <= t for n, t in runs.items() if n != m) for m, s in runs.items()), "shortest help: middle": statistics.median(len(y) - len(x) + 1 for *_, x, y in pairs)}


if __name__ == "__main__": print(json.dumps({"decisions": decisions(sys.argv[1]), "tasks": tasks(sys.argv[2])}, indent=1))
