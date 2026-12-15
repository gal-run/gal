"""Post hoc decomposition of the primary contrast under a fixed or permissive receiver."""
from collections import Counter
import json
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1]/"data"
FILE = "receiver-20261215.json"


def partition(pairs):
    # Each record is (uses assigned key, passes tests), for Rule and Blank.
    def outcomes(a):
        c,p = a
        assert type(c) is bool and type(p) is bool
        return dict(tests=int(p), delivery=int(c and p), wrong_key_pass=int(p and not c))
    summary = {"n":len(pairs)}
    for label,side in (("left",0),("right",1)):
        total = Counter()
        for item in pairs:
            total.update(outcomes(item[side]))
        summary[label] = dict(total)
    if not pairs:
        return summary
    a,b=summary["left"],summary["right"]
    test = a["tests"]-b["tests"]
    recovered = b["wrong_key_pass"]-a["wrong_key_pass"]
    delivery = a["delivery"]-b["delivery"]
    assert delivery == test+recovered
    summary["net"] = dict(delivery=delivery,tests=test,reduction_in_wrong_key_passes=recovered)
    return summary


def read(root=DATA, data=DATA):
    specs = json.loads((data/"manifest-20261215.json").read_text())["rows"]
    lookup = {}
    for part in "ab":
        for row in map(json.loads,(root/f"issues-{part}-20261215.jsonl").read_text().splitlines()):
            k = (row["task"],row["arm"])
            assert k not in lookup
            lookup[k] = row
    info = {}
    for name,arms in (("rule-blank",("rule","blank")), ("enabled-note",("enabled","note")),
                      ("skill-blank",("skill","blank")), ("nested-reverse",("nested","reverse"))):
        groups = {"first":[], "last":[]}
        chosen = Counter()
        for spec in specs:
            keys = [(spec["task"],a) for a in arms]
            if not all(k in lookup for k in keys):
                continue
            pair = []
            for k in keys:
                row = lookup[k]
                chosen[k[1]] += row["convention"] == spec["first"]
                pair.append((row["convention"]==spec["target"], row["test"]["admitted"]))
            groups["first" if spec["target"] == spec["first"] else "last"].append(pair)
        first, last = groups.values()
        info[name] = dict(first=partition(first),last=partition(last),all=partition(first+last),
                          chose_first=dict(chosen))
        for k in info[name]["all"]["net"]:
            assert info[name]["all"]["net"][k]==sum(info[name][g]["net"][k] for g in groups)
    result = json.loads((root/"summary-20261215.json").read_text())
    for name,panel in info.items():
        comparison = result["contrasts"][name]
        assert comparison["n"] == panel["all"]["n"]
        for field,endpoint in (("tests","passed"),("delivery","delivered")):
            x = comparison[endpoint]
            assert x["wins"]-x["losses"] == panel["all"]["net"][field]
            for key in ("left","right"):
                assert x[key] == panel["all"][key][field]
    return info


def self_test():
    from itertools import product
    scores = list(product((True,False),repeat=2))
    assert partition([])["n"]==0
    for a,b in product(scores,repeat=2):
        p = partition([(a,b)])["net"]
        assert p["delivery"] == int(all(a))-int(all(b))
        assert p["tests"] == int(a[1])-int(b[1])
        assert p["reduction_in_wrong_key_passes"] == int(b==(False,True))-int(a==(False,True))


if __name__ == "__main__":
    assert __debug__ and sys.argv[1:] in ([],["write"])
    self_test()
    panel = read()
    if sys.argv[1:]:
        with (DATA/FILE).open("x") as out:
            print(json.dumps(panel,sort_keys=True,indent=2),file=out)
    assert panel == json.loads((DATA/FILE).read_text())
    print("Checked receiver arithmetic in all 16 states and four comparisons by target position.")
