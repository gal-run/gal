"""Exploratory sensitivity to starting errors, module count, key preference and order."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1]/"data"
DEST = "robustness-20261215.json"
PAIRS = ("rule-blank", "replica-rule", "review-rule","nested-reverse")
MEASURES = ("current","passed","delivered")


def compare(rows):
    def binary(trial, target):
        ok = trial["convention"] == target
        passed = trial["test"]["admitted"]
        assert type(passed) is bool
        return ok, passed, ok and passed
    group = defaultdict(list)
    for s,a,b in rows:
        l = binary(a,s["target"])
        r = binary(b,s["target"])
        group[s["repo"]].append(tuple((int(x),int(y)) for x,y in zip(l,r)))
    result = {"n":len(rows),"projects":len(group)}
    if not rows:
        return result
    for j,key in enumerate(MEASURES):
        per = {name:[v[j] for v in g] for name,g in group.items()}
        outcome = Counter(pair for x in per.values() for pair in x)
        win,loss = outcome[1,0],outcome[0,1]
        equal = sum(sum(a-b for a,b in items)/len(items) for items in per.values())/len(per)
        result[key] = dict(wins=win,losses=loss,ties=len(rows)-win-loss,left=win+outcome[1,1],
                           right=loss+outcome[1,1],delta=round((win-loss)/len(rows),8),equal=round(equal,8))
    return result


def analyze(root=DATA,data=DATA):
    full = json.loads((root/"summary-20261215.json").read_text())
    specs = json.loads((data/"manifest-20261215.json").read_text())["rows"]
    controls = [json.loads(x) for x in (root/"calibration-20261215.jsonl").read_text().splitlines()]
    pairs = defaultdict(dict)
    for split in ("a","b"):
        for line in (root/f"issues-{split}-20261215.jsonl").read_text().splitlines():
            t = json.loads(line)
            assert t["arm"] not in pairs[t["task"]]
            pairs[t["task"]][t["arm"]] = t
    errors, repos = {}, Counter()
    for s,c in zip(specs,controls,strict=True):
        assert c["task"] == s["task"]
        n,m = s["counts"]
        outcomes = c["qualified"]["base"]["outcomes"]
        assert set(outcomes[:n]) <= {"error","failed"} and outcomes[n:] == ["passed"]*m
        assert c["qualified"]["gold"]["outcomes"] == ["passed"]*(n+m)
        errors[s["task"]] = outcomes.count("error")
        if errors[s["task"]]:
            repos[s["repo"]] += 1
    assert sum(errors.values()) == full["calibration"]["base"].get("error",0)
    result = dict(features_with_errors=sum(errors.values()),issues_with_errors=sum(repos.values()),
                  by_repository=dict(repos),contrasts={})
    for pair in PAIRS:
        left,right = pair.split("-")
        allrows = [(s, pairs[s["task"]][left], pairs[s["task"]][right])
                   for s in specs if {left,right} <= pairs.get(s["task"],{}).keys()]
        primary = compare(allrows)
        summary = full["contrasts"][pair]
        assert primary["n"] == summary["n"]
        for key in MEASURES:
            for k,x in primary[key].items():
                if k=="equal":
                    assert abs(x-summary[key]["sensitivity"]["equal"]["delta"])<1.1e-8
                else:
                    assert x==summary[key][k]
        checks = {"ordinary_failure": lambda s,a,b: not errors[s["task"]],
                  "base_error": lambda s,a,b: bool(errors[s["task"]]),
                  "one_module": lambda s,a,b: s["modules"]==1,
                  "multiple_modules": lambda s,a,b: s["modules"]>1,
                  "first_target": lambda s,a,b: s["target"]==s["first"],
                  "last_target": lambda s,a,b: s["target"]!=s["first"],
                  "left_earlier": lambda s,a,b: a["index"]<b["index"],
                  "right_earlier": lambda s,a,b: a["index"]>b["index"],
                  "key_delta": lambda s,a,b: s["target"]=="delta",
                  "key_steps": lambda s,a,b: s["target"]=="steps"}
        perspectives = {k:compare([row for row in allrows if keep(*row)]) for k,keep in checks.items()}
        names = list(checks)
        for a,b in zip(names[::2],names[1::2]):
            both = [perspectives[a],perspectives[b]]
            assert sum(v["n"] for v in both)==primary["n"]
            for k in MEASURES:
                for field in ("left","right","wins","ties","losses"):
                    assert sum(v[k][field] for v in both if v["n"]) == primary[k][field]
        result["contrasts"][pair] = perspectives
    return result


if __name__=="__main__":
    assert __debug__
    report = analyze()
    if sys.argv[1:]==["write"]:
        with (DATA/DEST).open("x") as f:
            print(json.dumps(report,indent=2,sort_keys=True),file=f)
    assert report == json.loads((DATA/DEST).read_text())
    print("Verified ten strata in each of four contrasts, including base errors.")
