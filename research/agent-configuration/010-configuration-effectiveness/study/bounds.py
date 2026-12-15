"""Sharp marginal limits on the original frame with no assumption about unobserved replies."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1]/"data"
FILE = "bounds-20261215.json"


def limits(pairs):
    """A pair is (project, left, right), with 0, 1 or None on each side."""
    size = Counter(p for p, _, _ in pairs)
    assert pairs and all(x in (None, 0, 1) and y in (None, 0, 1) for _, x, y in pairs)
    # Bound both means by choosing the least and most favorable completions.
    def extreme(v):
        effect = defaultdict(int)
        for p, x, y in pairs:
            effect[p] += (v if x is None else x) - (1-v if y is None else y)
        return (sum(effect.values()), sum(Fraction(t,size[p]) for p,t in effect.items())/len(size))
    lo, hi = extreme(0), extreme(1)
    # Independently add each allowed joint completion to an exact finite set.
    attainable = {(0,Fraction(0))}
    complete = 0
    known = 0
    for p, x, y in pairs:
        if x is not None and y is not None:
            complete += 1
            known += x-y
        d = {a-b for a,b in product((0,1),(0,1)) if x in (None,a) and y in (None,b)}
        attainable = {(k+v, e+Fraction(v, size[p]*len(size))) for k,e in attainable for v in d}
    assert lo in attainable and hi in attainable
    assert all(lo[0] <= k <= hi[0] and lo[1] <= e <= hi[1] for k,e in attainable)
    assert {k for k,e in attainable} == set(range(lo[0],hi[0]+1))
    return dict(planned=len(pairs), complete=complete, observed_net=known,
                projects=len(size), missing_left=sum(x is None for _,x,_ in pairs),
                missing_right=sum(y is None for _,_,y in pairs),
                possible_net=[lo[0],hi[0]],
                issue=[round(v[0]/len(pairs),8) for v in (lo,hi)],
                equal_project=[round(float(v[1]),8) for v in (lo,hi)],
                joint_estimate_count=len(attainable))


def result(root=DATA, data=DATA):
    specs = json.loads((data/"manifest-20261215.json").read_text())["rows"]
    summary = json.loads((root/"summary-20261215.json").read_text())
    planned = [(s["task"],a) for s in specs for a in s["order"]]
    target = {s["task"]:s["target"] for s in specs}
    observed = {}
    for part in "ab":
        path = root/("issues-"+part+"-20261215.jsonl")
        for t in map(json.loads, path.read_text().splitlines()):
            key = t["task"],t["arm"]
            assert key == planned[len(observed)] and key not in observed
            ok = int(t["convention"] == target[t["task"]])
            passed = int(t["test"]["admitted"])
            observed[key] = dict(current=ok, passed=passed, delivered=ok*passed)
    assert len(observed) == 754 and len(planned) == 824
    missing = planned[len(observed):]
    comparisons = {}
    for label,panel in summary["contrasts"].items():
        left,right = label.split("-")
        rows = [s for s in specs if {left,right} <= set(s["order"])]
        assert len(rows) in (36,92)
        table = {}
        for outcome in ("current","passed","delivered"):
            def get(s,arm):
                return observed.get((s["task"],arm),{}).get(outcome)
            score = limits([(s["repo"], get(s,left), get(s,right)) for s in rows])
            original = panel[outcome]
            assert score["complete"] == original["n"]
            assert score["observed_net"] == original["wins"]-original["losses"]
            table[outcome] = score
        comparisons[label] = table
    assert len(comparisons) == 13
    return dict(unobserved=[list(k) for k in missing], contrasts=comparisons)


if __name__ == "__main__":
    assert __debug__ and sys.argv[1:] in ([],["write"])
    report = result()
    if sys.argv[1:]:
        with (DATA/FILE).open("x") as out:
            print(json.dumps(report,indent=2,sort_keys=True),file=out)
    assert report == json.loads((DATA/FILE).read_text())
    print("Verified the full-frame limits for 39 contrasts and both weights by exact enumeration.")
