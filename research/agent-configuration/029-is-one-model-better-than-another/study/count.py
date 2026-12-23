#!/usr/bin/env python3
"""Counts what one file did to two models, and which programming tasks only the lower of two models solved.

    python3 study/count.py ANSWERS.json LAST.json EXPERIMENTS > data/summary.json     ANSWERS and LAST are from ask.py, EXPERIMENTS is a copy of github.com/swe-bench/experiments"""
import itertools, json, math, pathlib, statistics, sys
FILES = {"H": ("haiku", "opus"), "O": ("opus", "haiku"), "V": ("old", "opus")}  # first the model that it was written for
TWICE = {"claude-4-5-opus-high": "20251124_mini-v1.16.0_claude-opus-4-5-20251101", "claude-4-5-sonnet-high": "20250929_mini-v1.13.3_sonnet-4-5-20250929", "gpt-5-2-high": "20251211_mini-v1.17.2_gpt-5.2-2025-12-11-high",
         "gpt-5-mini": "20250807_mini-v1.7.0_gpt-5-mini", "deepseek-3-2-high": "20251201_mini-v1.17.1_deepseek-v3.2-reasoner"}


def mcnemar(a, b):
    """Two-sided exact test for a and b decisions that only one of two gets right."""
    return min(1.0, 2 * sum(math.comb(a + b, i) for i in range(min(a, b) + 1)) / 2 ** (a + b)) if a + b else 1.0


def knows(a, b):
    """Test 3 for two models with two runs each, given as sets of what was right: does the lower one know something that the better one doesn't?"""
    low, high = sorted((a, b), key=lambda runs: sum(map(len, runs))); x = len((low[0] & low[1]) - high[0] - high[1]); y = len((low[0] ^ low[1]) & (high[0] ^ high[1])); n = x + y
    return {"lower is the first": low is a, "only the lower, twice": x, "only the better, twice": len((high[0] & high[1]) - low[0] - low[1]), "mixed": y, "p": round(sum(math.comb(n, i) * 4 ** (n - i) for i in range(x, n + 1)) / 5 ** n, 6)}


def decisions(path):
    d = json.loads(pathlib.Path(path).read_text()); truth = {(k, p): v for k, p, v in d["choice"]}; right = lambda rows: {(k, p) for k, p, v in rows if v == truth[k, p]}; out = {"decisions": len(truth), "alone": {m: [len(right(r)) for r in rs] for m, rs in d["rounds"].items()}, "files": {}}
    for f, pair in FILES.items():
        lines = {tuple(x) for x in d["files"][f]}; got = {m: right(d["with"][f"{f} {m}"]) for m in pair}; a, b = (got[m] for m in pair)
        out["files"][f] = {"written for": pair[0], "lines": len(lines), "right": {m: len(g) for m, g in got.items()}, "union rule": {m: len(right(d["rounds"][m][-1]) | lines) for m in pair}, "lines followed": {m: len(g & lines) for m, g in got.items()},
                           "disturbed": {m: len(set.intersection(*map(right, d["rounds"][m])) - g) for m, g in got.items()}, "only the one it was written for": len(a - b), "only the other": len(b - a), "p": round(mcnemar(len(a - b), len(b - a)), 5)}
    out["knows"] = {f"{m} and opus": knows(*([right(r) for r in d["rounds"][n][-2:]] for n in (m, "opus"))) for m in ("haiku", "old")}
    return out


def last(path, new):
    """Test 4: two rounds of two models with the same file."""
    truth = {(k, p): v for k, p, v in json.loads(pathlib.Path(path).read_text())["choice"]}; got = {c: [{(k, p) for k, p, v in r if v == truth[k, p]} for r in rs] for c, rs in json.loads(pathlib.Path(new).read_text()).items()}; out = {}
    for f in "HV":
        times = {m: {d: sum(d in r for r in got[f"{f} {m}"]) for d in truth} for m in ("haiku", "old")}; a, b = (sum(times[m][d] > times[n][d] for d in truth) for m, n in (("haiku", "old"), ("old", "haiku")))
        out[f] = {"right": {m: [len(r) for r in got[f"{f} {m}"]] for m in times}, "haiku more often": a, "old more often": b, "p": round(mcnemar(a, b), 5)}
    return out


def tasks(root):
    base = pathlib.Path(root) / "evaluation/verified"; solved = lambda name: {t for t, r in json.loads((base / name / "per_instance_details.json").read_text()).items() if r["resolved"]}
    runs = {p.parent.name.split("mini-v2.0.0_")[1]: solved(p.parent.name) for p in sorted(base.glob("*_mini-v2.0.0_*/per_instance_details.json"))}; runs = {m: r for m, r in runs.items() if r}  # one record says 0 solved, against its own description
    low = lambda a, b: sorted((a, b), key=len); chance = {m: (lambda x, y: {"runs": [len(x), len(y)], "only the lower": len(x - y)})(*low(runs[m], solved(old))) for m, old in TWICE.items()}; twice = {m: (runs[m], solved(old)) for m, old in TWICE.items()}
    pairs = [(m, n, *low(runs[m], runs[n])) for m, n in itertools.combinations(sorted(runs), 2)]; only = [len(x - y) for *_, x, y in pairs]; limit = max(c["only the lower"] for c in chance.values())
    return {"models": {m: len(s) for m, s in sorted(runs.items(), key=lambda r: -len(r[1]))}, "pairs": len(pairs), "absolute": sum(o == 0 for o in only), "only the lower: least, middle, most": [min(only), statistics.median(only), max(only)], "at least 10": sum(o >= 10 for o in only), "chance": chance, "above chance": sum(o > limit for o in only),
            "above chance, by lead of at least 25 tasks": [sum(o > limit and len(y) - len(x) >= 25 for o, (*_, x, y) in zip(only, pairs)), sum(len(y) - len(x) >= 25 for *_, x, y in pairs)], "can be first": sum(not any(s <= t for n, t in runs.items() if n != m) for m, s in runs.items()), "shortest help: middle": statistics.median(len(y) - len(x) + 1 for *_, x, y in pairs),
            "knows": {f"{m} and {n}": knows(twice[m], twice[n]) for m, n in itertools.combinations(sorted(twice), 2)}}


if __name__ == "__main__": print(json.dumps({"decisions": decisions(sys.argv[1]), "last": last(*sys.argv[1:3]), "tasks": tasks(sys.argv[3])}, indent=1))
