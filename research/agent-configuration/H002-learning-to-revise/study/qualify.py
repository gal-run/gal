"""M27. Calibration uses only the pinned issue, test patch, base and maintainer solution."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("runner", Path(__file__).with_name("runner.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
F = R.F


def qualify(r, cache, rt, logs=None):
    ident = r["instance_id"]
    info = R.P.build(r, cache)
    record = dict(task=ident, repo=r["repo"], archive_sha256=info["sha256"],
                  modules=len(F.files(r["patch"])), specified=[len(r["FAIL_TO_PASS"]), len(r["PASS_TO_PASS"])])

    def run(tests, target, stage):
        path = logs / (ident + "-" + target + "-" + stage + ".log") if logs else None
        return R.execute(r, cache, rt, tests, None if target == "base" else "gold", log=path)

    try:
        f, p = R.case_names(r, cache)
    except ValueError:
        return record | dict(reason="unmapped_target")
    if len(p) < 4:
        return record | dict(reason="short_regression_list")
    paired = [run(f + p, t, "initial") for t in ("base", "gold")]
    record["exit"] = [r["exit"] for r in paired]
    a, b = [x["outcomes"] for x in paired]
    record["base"], record["gold"] = [[y[i] for i in f + p] for y in (a, b)]
    record["identified"] = [len(f), len(p)]
    stable = [k for k in p if a[k] == b[k] == "passed"]
    changed = [k for k in f if a[k] in ("failed", "error") and b[k] == "passed"]
    if len(changed) != len(f):
        return record | dict(reason="target_not_reproduced")
    if len(stable) < 4:
        return record | dict(reason="too_few_stable_regressions")
    case = R.suites(f, stable)
    for part in ("visible", "hidden"):
        fs = case[part + "_feature"]
        ps = case[part + "_regression"]
        ga = run(fs + ps, "gold", part)
        if not ga["passed"]:
            return record | dict(reason="gold_" + part)
        init = run(fs + ps, "base", part)
        if not (init["complete"] and all(init["outcomes"][k] == "passed" for k in ps) and
                all(init["outcomes"][k] in ("failed", "error") for k in fs)):
            return record | dict(reason="base_" + part)
    names = f + p
    return record | dict(reason="qualified", indices={k: [names.index(t) for t in ts] for k, ts in case.items()})


def selected(r, entry, cache):
    names = sum(R.case_names(r, cache), [])
    assert entry["reason"] == "qualified"
    parts = {k: [names[i] for i in indices] for k, indices in entry["indices"].items()}
    assert len(set(sum(parts.values(), []))) == len(sum(parts.values(), []))
    return parts


def batch(cache, rt, out, start, end, workers=4):
    out.mkdir(parents=True, exist_ok=True)
    rows = list(F.frame(cache).values())[start:end]
    def run(r):
        name = r["instance_id"]
        path = out / (name + ".json")
        if path.exists():
            return json.loads(path.read_text())
        result = qualify(r, cache, rt, logs=out)
        with path.with_suffix(".tmp").open("w") as f:
            json.dump(result, f, sort_keys=True)
        path.with_suffix(".tmp").replace(path)
        return result

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for row in pool.map(run, rows):
            print(row["task"], row["reason"], flush=True)


if __name__ == "__main__":
    batch(*(Path(x).resolve() for x in sys.argv[1:4]), *map(int, sys.argv[4:]))
