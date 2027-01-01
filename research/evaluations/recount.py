"""Secondary analysis. No original agent or grading code is run."""
import json
from collections import Counter
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
A = BASE.parent / "agent-configuration"


def load(folder, pattern):
    path, = (A / folder / "data").glob(pattern)
    if path.suffix == ".json":
        return json.loads(path.read_text())
    return list(map(json.loads, path.read_text().splitlines()))


def table(pairs, states):
    data = Counter(pairs)
    assert all(x in states and y in states for x, y in data)
    return {x: {y: data[x,y] for y in states} for x in states}


def configurations():
    folder = "010-configuration-effectiveness"
    keys = {x["task"]:x["target"] for x in load(folder, "manifest-20261215.json")["rows"]}
    records = {}
    for row in load(folder, "issues-a-20261215.jsonl") + load(folder, "issues-b-20261215.jsonl"):
        task, arm = row["task"], row["arm"]
        if arm not in {"blank","rule"}:
            continue
        assert task in keys and arm not in records.setdefault(task, {})
        passed = row["test"]["admitted"]
        assert type(passed) is bool and passed == row["repeat"]["admitted"]
        records[task][arm] = dict(test=passed, delivered=passed and row["convention"]==keys[task],
                                  edit=row["candidate"]["binding"])
    pairs = [(x["blank"],x["rule"]) for x in records.values() if len(x)==2]
    wins = [(a,b) for a,b in pairs if not a["delivered"] and b["delivered"]]
    def yn(test):
        return "yes" if test else "no"
    def cross(rows):
        return table(((yn(a),yn(b)) for a,b in rows), ["no","yes"])
    return dict(frame=len(keys), paired=len(pairs), missing=len(keys)-len(pairs),
                blank_to_rule={k:cross([(a[k],b[k]) for a,b in pairs]) for k in ("test","delivered")},
                test_to_delivery={k:cross([(p[i]["test"],p[i]["delivered"]) for p in pairs])
                                  for i,k in enumerate(("blank","rule"))},
                wins=len(wins), wins_same_edit=sum(a["edit"] is not None and a["edit"]==b["edit"] for a,b in wins))


def revisions():
    # H002, first transfer panel. All reviews of each type, on the same starts.
    rows = load("H002-learning-to-revise","transfer-live-20261214.jsonl")
    assert len({r["task"] for r in rows}) == len(rows)
    def outcome(arms, arm):
        for k in (arm,"start"):
            check = arms[k]["checks"]
            if check["gate"]["admitted"]:
                if check["audit"]["admitted"]:
                    return "pass"
                assert set(check["audit"]["outcomes"]) & {"failed","error"}
                return "fail"
        return "held"
    output = {}
    for arm in ("review","gate","probe"):
        counts = [(outcome(r["arms"],"start"),outcome(r["arms"],arm)) for r in rows]
        output[arm] = table(counts,["pass","fail","held"])
    return dict(n=len(rows),initial_to_delivered=output)


if __name__ == "__main__":
    value = json.dumps({"010":configurations(), "H002":revisions()},indent=2,sort_keys=True)
    if sys.argv[1:] == ["--check"]:
        assert value == (BASE / "data/recount-20261230.json").read_text().rstrip()
        print("Both source panels reproduce.")
    else:
        print(value)
