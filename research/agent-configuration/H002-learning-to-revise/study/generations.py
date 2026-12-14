"""M33. Trace incumbent updater quality at every slot. No new selection or agent calls."""
from __future__ import annotations

from collections import defaultdict
import concurrent.futures
import importlib.util
import json
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("readout",Path(__file__).with_name("readout.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
L,R,T,F = A.L,A.R,A.T,A.F
TRACK = ("recursive","independent")
PIN = T.DATA/"path-lock-20261214.json"
OUT = T.DATA/"generations-20261214.json"


def rebuild(run, trace, fit):
    seed = run["seed"]
    tr = R.Surface(fit,"fit")
    stats = R.statistics(tr)
    schedule = {}
    reg = {}
    policy_index = {}
    for mode in TRACK:
        incumbent = None
        path = []
        for j, row in enumerate(trace[mode]):
            assert row["slot"] == j and row["seed"]==seed
            if row["adopt"]:
                incumbent = row["rule"]
            label = T.canonical(incumbent)
            if label not in reg:
                reg[label] = len(reg)
            path.append(reg[label])
        assert len(path)==R.SLOTS
        schedule[mode] = path
    # Every anchor, inner proposal stream and empirical feature advantage is identical across slots.
    rules = list(reg)
    for rep, group in enumerate(run["anchors"]):
        start = tuple(group["untouched"]["policy"])
        bank = R.bank(stats,R.rng("new",seed,rep))
        cache = {}
        for j,label in enumerate(rules):
            indices = R.choose(json.loads(label),bank)
            if indices not in cache:
                w,score,_,_ = R.experiment(tr,start,bank,indices)
                cache[indices] = (w,score)
            policy_index[j,rep] = cache[indices]
        assert list(policy_index[0,rep][0])==group["original"]["policy"]
        for name in TRACK:
            chosen = T.canonical(run["chosen"][name]["rule"])
            if chosen in reg:
                assert list(policy_index[reg[chosen],rep][0])==group[name]["policy"]
    # Only training inputs enter this object. Eliminate repeated points without changing multiplicities.
    matrix = [[policy_index[j,rep] for rep in range(R.ANCHORS)] for j in range(len(rules))]
    return dict(seed=seed,labels=rules,paths=schedule,policies=matrix)


def compute(args):
    run,trace = args
    return rebuild(run,trace,L.read("fit"))


def calculate(workers):
    state = T.load(L.C.LOCK)
    source = T.DATA/"search-20261214.jsonl"
    assert F.sha(source.read_bytes())==state["trace"]
    trace = defaultdict(lambda:{m:[] for m in TRACK})
    for line in source.read_text().splitlines():
        row = json.loads(line)
        if row["method"] in TRACK:
            trace[row["seed"]][row["method"]].append(row)
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        paths = list(pool.map(compute,[(run,trace[run["seed"]]) for run in state["runs"]]))
    assert [p["seed"] for p in paths] == list(R.SEEDS)
    return dict(lock=F.sha(L.C.LOCK.read_bytes()),trace=state["trace"],entries=paths)


def series(path, rows):
    obs = R.observations(rows)
    grades = [[sum(L.utility(r,a) for r,a in zip(rows,R.decisions(w,obs),strict=True)) for w,_ in bank]
              for bank in path["policies"]]
    scores = [sum(v) for v in grades]
    fitting = [sum(x[1] for x in bank) for bank in path["policies"]]
    dest = {}
    for m,indices in path["paths"].items():
        dest[m] = dict(net=[scores[i] for i in indices],fit=[fitting[i] for i in indices],
                       edits=sum(i!=j for i,j in zip(indices,indices[1:])))
    return dest


def shape(values):
    change = [b-a for a,b in zip(values,values[1:])]
    return dict(up=sum(x>0 for x in change),down=sum(x<0 for x in change),
                flat=sum(x==0 for x in change),gained=values[-1]>values[0],
                lost=values[-1]<values[0],same=values[-1]==values[0],
                monotone=all(x>=0 for x in change),constant=all(x==0 for x in change),
                both=min(change)<0<max(change))


def summarize(paths,rows):
    table = [series(p,rows) for p in paths["entries"]]
    readings = {}
    for m in TRACK:
        view = [z[m] for z in table]
        points = list(zip(*(x["net"] for x in view),strict=True))
        assert len(points)==R.SLOTS
        sequence = [A.pct(sum(y),len(rows)*len(table)*R.ANCHORS) for y in points]
        fit = [A.pct(sum(y),len(table)*R.ANCHORS*len(L.B.sample(T.load(L.B.MANIFEST),"fit")))
               for y in zip(*(x["fit"] for x in view),strict=True)]
        stats = [shape(z["net"]) for z in view]
        by_seed = {k:sum(s[k] for s in stats) for k in stats[0]}
        changes = [A.pct(final-first,len(rows)*R.ANCHORS) for first,final in zip(points[0],points[-1],strict=True)]
        assert by_seed["up"]+by_seed["down"]+by_seed["flat"] == len(table)*(R.SLOTS-1)
        readings[m] = dict(seed_steps=view,seed_totals=by_seed,net100=sequence,fit100=fit,
                           changes=A.dispersion(changes),overall=shape(sequence),
                           first=sequence[0],final=sequence[-1],difference=sequence[-1]-sequence[0])
    assert readings["recursive"]["first"] == readings["independent"]["first"]
    return A.rounded(readings)


if __name__ == "__main__":
    if sys.argv[1] == "score":
        p = T.load(PIN)
        assert p["lock"] == F.sha(L.C.LOCK.read_bytes())
        result = summarize(p,L.read("transfer"))
        dest = OUT
    else:
        result = calculate(int(sys.argv[1]))
        dest = PIN
    if sys.argv[2:]==["--create"]:
        if dest.exists():
            raise FileExistsError(dest.name)
        T.write(dest,result)
    assert T.canonical(result)==T.canonical(T.load(dest))
    print("verified",dest.name,F.sha(dest.read_bytes()))
