"""Compare fresh upstream control and candidate tests to both initial executions."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import receipts as R
D = R.D
OUTPUT = D.DATA/"reconstructed-20261215.jsonl"


def recreate(spec, controls, trials, order):
    fresh = R.record(controls, spec, "controls")["checks"]
    again = R.record(trials, spec, "second", order)["results"] if order else {}
    if not order:
        assert not (trials/R.spec_path(spec)).exists()
    assert R.qualify(fresh, spec)
    return dict(task=spec["task"], controls=fresh,
                proposals=[dict(index=again[a]["index"], arm=a, response_digest=again[a]["response_digest"],
                                result=again[a]["test"]) for a in order])


def agrees(a, b):
    return all(a[k] == b[k] for k in a if k != "seconds") and a.keys() == b.keys()


def compare(original, calibration, fresh):
    m, planned = R.design()
    available = R.S.verify(original)
    counts = Counter()
    altered = {"first": [], "second": [], "controls": []}
    rows = {row["task"]: row for row in m["rows"]}
    j = 0
    for control, observed in zip(calibration, fresh, strict=True):
        assert set(observed) == {"task", "controls", "proposals"}
        assert observed["task"] == control["task"]
        key = control["task"]
        s = rows[key]
        assert R.qualify(observed["controls"], s)
        for label in ("base", "gold"):
            if not agrees(observed["controls"][label], control["qualified"][label]):
                altered["controls"].append([key, label])
            counts["controls"] += 1
            counts["control_ms"] += R.timed(observed["controls"][label])
        for arm, item in zip(available[key], observed["proposals"], strict=True):
            assert set(item) == {"index", "arm", "response_digest", "result"}
            prior = original[j]
            assert item["index"] == prior["index"] and planned[item["index"]] == (s, arm)
            assert item["arm"] == prior["arm"] == arm
            assert item["response_digest"] == prior["response_digest"]
            result = item["result"]
            R.validate_test(result, prior["candidate"], s)
            for stage, col in (("first", "test"), ("second", "repeat")):
                if not agrees(result, prior[col]):
                    altered[stage].append(prior["index"])
            counts["proposals"] += 1
            counts["cases"] += len(result["outcomes"])
            counts["proposal_ms"] += R.timed(result)
            j += 1
    assert j == len(original)
    return dict(counts=dict(counts), disagreements=altered)


def run(args):
    assert __debug__
    m, planned = R.design()
    original = [entry for part in R.TABLES for entry in R.read(part)]
    controls = R.read(R.CONTROLS)
    available = R.S.verify(original)
    assert len(original) == R.S.END and len(controls) == len(m["rows"])
    if args.record:
        records = [recreate(s, *args.record, available[s["task"]]) for s in m["rows"]]
        compare(original, controls, records)
        R.write(OUTPUT, records)
    result = compare(original, controls, R.read(OUTPUT))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record", type=Path, nargs=2, metavar=("CONTROLS", "PROPOSALS"))
    run(p.parse_args())
