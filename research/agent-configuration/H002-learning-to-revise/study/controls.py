"""Recheck both sides of the control on the exact three groups used for estimation."""
from __future__ import annotations

import concurrent.futures
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("tasks", Path(__file__).with_name("tasks.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def verify(r, cache, rt, entry):
    groups = T.parts(r, entry, cache)
    results = {}
    passed = True
    for stage, (feature, regression) in groups.items():
        for target in ("base", "gold"):
            x = T.R.execute(r, cache, rt, feature + regression, "gold" if target == "gold" else None)
            outcomes = x["outcomes"]
            ok = (x["complete"] and all(outcomes[t] == "passed" for t in regression)
                  and (x["passed"] if target == "gold" else
                       all(outcomes[t] in ("failed", "error") for t in feature)))
            results[stage + "_" + target] = dict(exit=x["exit"], complete=x["complete"],
                                                  outcomes=[outcomes[t] for t in feature + regression])
            passed &= ok
    return dict(accepted=passed, results=results)


def check(entry):
    q = entry["recheck"]
    for stage, row in entry["tests"].items():
        f, p = row["counts"]
        a, b = [q["results"][stage + "_" + target] for target in ("base", "gold")]
        assert a["complete"] and b["complete"] and b["exit"] == 0 and a["exit"] == int(f > 0)
        assert len(a["outcomes"]) == len(b["outcomes"]) == f + p
        assert all(x in ("failed", "error") for x in a["outcomes"][:f])
        assert a["outcomes"][f:] == ["passed"] * p
        assert b["outcomes"] == ["passed"] * (f+p)
    assert q["accepted"]


def run(cache, rt, screen, start, stop, workers):
    out = screen / "recheck"
    out.mkdir(exist_ok=True)
    eligible = [(r, T.load(screen/(name+".json"))) for name, r in T.F.frame(cache).items()]
    eligible = [(r, e) for r, e in eligible if e["reason"] == "qualified"]
    def one(pair):
        row, entry = pair
        path = out / (entry["task"] + ".json")
        if not path.exists():
            data = verify(row, cache, rt, entry)
            T.write(path.with_suffix(".tmp"), data)
            path.with_suffix(".tmp").replace(path)
        return entry["task"], T.load(path)["accepted"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for name, ok in pool.map(one, eligible[start:stop]):
            print(name, ok, flush=True)


if __name__ == "__main__":
    run(*(Path(x).resolve() for x in sys.argv[1:4]), *map(int, sys.argv[4:]))
