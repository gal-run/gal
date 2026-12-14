"""M29–M30. Fit on two panels, lock every seed before transfer. Never read a transfer outcome."""
from __future__ import annotations

import concurrent.futures
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("router", HERE / "router.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
L, T, F = R.L, R.T, R.F
LOCK = L.C.LOCK
TRACE = T.DATA / "search-20261214.jsonl"
MECHANISM = T.DATA / "mechanism-20261214.json"


def per_seed(seed):
    return R.fit_seed(seed,L.read("fit"),L.read("select"))


def details(trace):
    by = {}
    for name in R.METHODS:
        rows = [z for z in trace if z["method"]==name]
        programs = set(T.canonical(x["rule"]) for x in rows)
        policies = set(T.canonical(x["policy"]) for x in rows)
        by[name] = dict(attempts=len(rows),programs=len(programs),policies=len(policies),
                        max_depth=max(R.height(x["rule"]) for x in rows),
                        composite=sum(R.nodes(x["rule"])>1 for x in rows),
                        adopted=sum(x["adopt"] for x in rows if x["slot"]))
        if name in ("recursive","independent"):
            offers = [x["offer"] for x in rows if x["slot"]]
            by[name]["offers"] = dict(n=len(offers),same=sum(x["same"] for x in offers),
                                       changed=sum(x["changed"] for x in offers),
                                       disputed=sum(x["best"]!=x["draw"] for x in offers),
                                       total_disagreement=sum(x["disagreement"] for x in offers))
            for label,subset in (("initial",[x["offer"] for x in rows if x["slot"]==1]),
                                 ("gain",[x for x in offers if x["parent_gain"]])):
                by[name][label] = dict(n=len(subset),exact_option=sum(x["exact_copy"] for x in subset),
                                       same=sum(x["same"] for x in subset),changes=sum(x["changed"] for x in subset),
                                       unique=sum(x["tied_maxima"]==0 for x in subset),
                                       both=sum(x["tied_maxima"]==0 and x["exact_copy"] for x in subset),
                                       aggregate_gap=sum(x["gap"] for x in subset),
                                       best_gap=sum(x["choice_gap"] for x in subset),
                                       random_gap=sum(x["draw_gap"] for x in subset))
    for field in ("n","exact_option","best_gap","random_gap"):
        assert by["recursive"]["initial"][field] == by["independent"]["initial"][field]
    return by


def compute(workers):
    files = {phase:L.verify_meta(phase)["table"] for phase in ("fit","select")}
    fixed = R.constants(L.read("fit"),L.read("select"))
    packed,trace = [],[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        for result, traces in pool.map(per_seed,R.SEEDS):
            packed.append(result)
            for method in R.METHODS:
                trace.extend(traces[method])
    text = "".join(T.canonical(x)+"\n" for x in trace)
    sigs = {name:F.sha((HERE/(name+".py")).read_bytes()) for name in ("router","table","freeze")}
    result = dict(frame=F.sha(L.B.MANIFEST.read_bytes()),data=files,code=sigs,fixed=fixed,
                  settings=dict(seeds=len(R.SEEDS),slots=R.SLOTS,arms=R.ARMS,anchors=R.ANCHORS,steps=R.STEPS,
                                choices=R.CHOICES,height=R.HEIGHT,features=L.FEATURES,methods=R.METHODS),
                  trace=F.sha(text.encode()),runs=packed)
    return result,text,details(trace)


def run(workers, create=False):
    lock, text, summary = compute(workers)
    if create:
        if any(p.exists() for p in (LOCK,TRACE,MECHANISM)):
            raise FileExistsError("lock already exists")
        with TRACE.open("x") as file:
            file.write(text)
        T.write(MECHANISM,summary)
        T.write(LOCK,lock)
    assert TRACE.read_text() == text
    assert T.canonical(lock) == T.canonical(T.load(LOCK))
    assert summary == T.load(MECHANISM)
    print("verified",len(lock["runs"]),"seeds", F.sha(LOCK.read_bytes()))


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv)>1 else 4,sys.argv[2:]==["--create"])
