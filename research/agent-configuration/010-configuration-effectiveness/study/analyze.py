"""Evaluate the fixed contrasts and all resource accounts from sanitized data."""
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired as P
import receipts as R
D = R.D

REPORT = D.DATA/"summary-20261215.json"
CONTRASTS = (("rule", "blank"), ("replica", "rule"), ("review", "rule"), ("review", "replica"),
             ("nested", "reverse"), ("override", "rule"), ("nested", "rule"), ("enabled", "note"),
             ("note", "blank"), ("skill", "blank"), ("combined", "stale"), ("stale", "rule"), ("enabled", "rule"))
SCORES = ("current", "passed", "delivered")


def fields(row, spec):
    t = row["test"]
    f = t["feature"]
    regular = t["state"] in {"pass", "fail"}
    features = regular and set(t["outcomes"][:f]) == {"passed"}
    regression = regular and set(t["outcomes"][f:]) == {"passed"}
    key = row["convention"]
    correct = key == spec["target"]
    ok = t["admitted"]
    assert ok == (features and regression)
    if key is None:
        reason = "malformed"
    elif row["candidate"]["code"] != "valid":
        reason = row["candidate"]["code"]
    elif not regular:
        reason = "incomplete"
    elif not features and not regression:
        reason = "both"
    elif not features:
        reason = "feature"
    elif not regression:
        reason = "regression"
    elif not correct:
        reason = "wrong_key_only"
    else:
        reason = "delivered"
    return dict(current=correct, passed=ok, delivered=ok and correct, recognized=key is not None,
                valid=row["candidate"]["code"] == "valid", empty=row["candidate"]["code"] == "empty",
                feature_passed=features, regressed=regular and not regression,
                first_named=key == spec["first"], delta=key == "delta", reason=reason)


def totals(pairs):
    n = len(pairs)
    results = [fields(t, s) for t, s in pairs]
    counts = Counter(k for rec in results for k, v in rec.items() if v is True)
    return dict(n=n, **{k: counts[k] for k in (
        "current", "passed", "delivered", "recognized", "valid", "empty", "feature_passed", "regressed",
        "first_named", "delta")},
        outcomes=dict(Counter(rec["reason"] for rec in results)),
        client_ms=sum(R.timed(t) for t, _ in pairs),
        usage={k: sum(t["usage"][k] for t, _ in pairs) for k in R.USAGE},
        case_counts={key: sum(len(t[key]["outcomes"]) for t, _ in pairs) for key in ("test", "repeat")},
        test_ms={key: sum(R.timed(t[key]) for t, _ in pairs) for key in ("test", "repeat")})


def paired(left, right, records, mapping):
    joined = [(item[left], item[right], mapping[name]) for name, item in records.items()
              if left in item and right in item]
    both_valid = [(a, b) for a, b, _ in joined if a["candidate"]["binding"] and b["candidate"]["binding"]]
    same = [(a, b) for a, b in both_valid if a["candidate"]["binding"] == b["candidate"]["binding"]]
    def sequences(k):
        return [(s["repo"], fields(a, s)[k], fields(b, s)[k]) for a, b, s in joined]
    def part(key, test):
        small = [(a, b, s) for a, b, s in joined if test(a, b, s)]
        return dict(n=len(small), left=sum(fields(a, s)[key] for a, b, s in small),
                    right=sum(fields(b, s)[key] for a, b, s in small))
    return dict(n=len(joined), both_valid=len(both_valid), identical_patch=len(same),
                same_patch_new_key=sum(a["convention"] != b["convention"] for a, b in same),
                same_answer=sum(a["response_digest"] == b["response_digest"] for a, b, _ in joined),
                same_patch_test_changes=sum(a["test"]["outcomes"] != b["test"]["outcomes"] for a, b in same),
                left_first={k: part(k, lambda a, b, s: a["index"] < b["index"]) for k in SCORES},
                right_first={k: part(k, lambda a, b, s: a["index"] > b["index"]) for k in SCORES},
                **{k: P.compare(sequences(k)) for k in SCORES})


def comparable(a, b):
    def stable(t):
        return {k: v for k, v in t.items() if k != "seconds"}
    return stable(a) == stable(b)


def validate(root, partial):
    manifest, planned = R.design()
    env = D.load(root/R.RUNTIME.name)
    assert env["interpreter"] == "3.10.22" and env["qualified"] == 87
    assert env["lock_sha256"] == D.sha((D.H2/"study"/"dependencies.txt").read_bytes())
    assert env["source"]["campaign"] == R.LOCK and env["source"]["binary"] == R.MODEL_BIN
    mapping = {s["task"]: s for s in manifest["rows"]}
    controls = R.read(root/R.CONTROLS.name)
    fails, changes, overlaps = [], [], Counter()
    for c, spec in zip(controls, manifest["rows"], strict=True):
        assert c["task"] == spec["task"] and c["group"] == spec["checks"]
        assert R.qualify(c["qualified"], spec)
        if not R.qualify(c["preliminary"], spec):
            fails.append(spec["task"])
        for stage in R.STAGES:
            assert not c[stage] or set(c[stage]) == set(spec["order"])
            overlaps[stage] += len(c[stage])
    inputs = [r for path in R.TABLES for r in R.read(root/path.name)]
    indexed = {r["index"]: r for r in inputs}
    assert len(indexed) == len(inputs) and list(indexed) == sorted(indexed)
    recorded = R.S.orders(list(planned.values()), R.S.END)
    if not partial:
        assert recorded == R.S.verify(inputs)
        assert env["source"]["binary"] == D.load(R.S.PATH)["interruption"]["executable"]
    start = datetime.fromisoformat(env["source"]["start"])
    prior = start
    issues = defaultdict(dict)
    discrepancies = []
    for index, t in indexed.items():
        s, arm = planned[index]
        R.validate_trial(t, s, arm, index)
        stamp = datetime.fromisoformat(t["started"])
        assert stamp >= prior
        prior = stamp
        issues[s["task"]][arm] = t
        if not comparable(t["test"], t["repeat"]):
            discrepancies.append(index)
    for task, entries in issues.items():
        assert list(entries) == recorded[task]
    for c in controls:
        for stage, tag in zip(R.STAGES, ("test", "repeat")):
            for arm, initial in c[stage].items():
                s = mapping[c["task"]]
                t = issues[c["task"]][arm]
                R.validate_test(initial, t["candidate"], s)
                if not comparable(t[tag], initial):
                    changes.append([t["index"], stage])
    base, gold = (Counter(case for c in controls for case in c["qualified"][key]["outcomes"])
                  for key in ("base", "gold"))
    calibration = dict(qualified=len(controls), preliminary_failures=fails,
                       preliminary_proposals=dict(overlaps), changed_after_rebuild=changes,
                       base=dict(base), gold=dict(gold),
                       tests=[sum(s["counts"][j] for s in manifest["rows"]) for j in (0, 1)],
                       runtime_ms={k: sum(R.timed(v) for c in controls for v in c[k].values())
                                   for k in ("qualified", "preliminary")})
    return inputs, mapping, issues, calibration, discrepancies


def results(root, partial=False):
    inputs, mapping, issues, calibration, differences = validate(root, partial)
    all_rows = [(t, mapping[t["task"]]) for t in inputs]
    arms, strata, transfer, project = {}, {}, {}, {}
    for arm in D.ARMS:
        rows = [(t, s) for t, s in all_rows if t["arm"] == arm]
        arms[arm] = totals(rows)
        transfer[arm] = totals([(t, s) for t, s in rows if "enabled" in s["order"]])
        strata[arm] = {x: {name: totals([(t, s) for t, s in rows if s[x] == name])
                           for name in D.KEYS} for x in ("target", "first")}
    for repo in sorted({s["repo"] for _, s in all_rows}):
        project[repo] = {arm: {k: v for k, v in totals([(t, s) for t, s in all_rows
                                                       if s["repo"] == repo and arm == t["arm"]]).items()
                               if k in SCORES+("n", "client_ms", "valid")} for arm in D.ARMS}
    contrasts = {a+"-"+b: paired(a, b, issues, mapping) for a, b in CONTRASTS}
    signed = [root/name.name for name in [R.CONTROLS, R.RUNTIME, *R.TABLES]] + [R.MANIFEST, R.VISIBILITY, R.S.PATH]
    report = dict(sha256={path.name: D.sha(path.read_bytes()) for path in signed},
                  planned=824, recorded=R.S.END, unobserved=824-R.S.END,
                  issues=len(issues), projects=len(project), transfer_issues=transfer["rule"]["n"],
                  target=dict(Counter(mapping[k]["target"] for k in issues)),
                  first=dict(Counter(mapping[k]["first"] for k in issues)),
                  visibility=R.visibility(), calibration=calibration,
                  overall=totals(all_rows), arms=arms, contrasts=contrasts, strata=strata, transfer=transfer,
                  by_project=project, replay_disagreements=differences,
                  first_started=inputs[0]["started"], last_started=inputs[-1]["started"],
                  valid_bindings=len({t["candidate"]["binding"] for t in inputs if t["candidate"]["binding"]}))
    return report


def main(root, mode):
    assert __debug__ and (mode != "preview" or root != D.DATA)
    report = results(root, mode == "preview")
    out = root/REPORT.name
    if mode in ("write", "preview"):
        D.save(out, report)
    assert D.load(out) == report
    print(report["issues"], "issues in", report["projects"], "projects,", report["overall"]["n"], "trials.",
          len(report["replay_disagreements"]), "replay discrepancies.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("write", "verify", "preview"), default="verify", nargs="?")
    p.add_argument("--root", type=lambda x: Path(x).resolve(), default=D.DATA)
    main(**vars(p.parse_args()))
