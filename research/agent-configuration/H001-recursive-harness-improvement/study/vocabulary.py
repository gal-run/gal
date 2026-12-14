"""Post hoc sensitivity. Re-score the already selected policies without changing admission or fitting."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("search", HERE / "search.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
E = S.E


def main():
    tests = E.groups("test")
    extra = json.loads((E.DATA / "probes-20261214.json").read_text())["counterexamples"]
    misses = {(r["key"], r["action"]) for r in extra}
    policies = json.loads((S.DATA / "frozen-20261214.json").read_text())
    supplemental = json.loads((S.DATA / "controls-20261214.json").read_text())
    memory = json.loads((S.DATA / "edits-20261214.json").read_text())["policies"]
    groups = {a["name"]: [a] for a in policies["constants"]}
    groups.update({name: [p for p in policies["policies"] if p["strategy"] == name] for name in S.SEARCHES})
    groups.update(supplemental["selections"])
    for start in ("retained", "witness"):
        for history in ("empty", "true", "shifted"):
            groups[start + "_" + history] = [
                a for a in memory if a["start"] == start and a["history"] == history
            ]
    baseline = json.loads((S.DATA / "results-20261214.json").read_text())["transfer"]
    report = {}
    for name, rows in groups.items():
        old = []
        new = []
        useful = []
        for p in rows:
            before = after = good = 0
            for t in tests:
                choice = S.ACTIONS[p["table"][t["cell"]]]
                actual = E.proposal(t, choice)["action"]
                result = E.outcome(t, choice)
                before += S.utility(result)
                if (t["key"], actual) in misses:
                    assert result["useful"]
                    result.update(useful=0, violation=1)
                good += result["useful"]
                after += S.utility(result)
            old.append(before / len(tests))
            new.append(after / len(tests))
            useful.append(good)
        if name in baseline:
            assert old == baseline[name]["seed_u5"]
        report[name] = dict(original=mean(old), expanded=mean(new), expanded_useful=mean(useful))
    assert (
        report["examples"]["expanded_useful"]
        == json.loads((E.DATA / "probes-20261214.json").read_text())["summaries"]["test"]["D"]["expanded"]
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
