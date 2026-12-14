"""M36. Frozen policies on three passes over identical live tasks. No client calls in this file."""
from collections import Counter
import importlib.util
import itertools
from pathlib import Path
from statistics import mean
import sys

spec = importlib.util.spec_from_file_location("report", Path(__file__).with_name("report.py"))
Z = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Z)
T,L,A = Z.T,Z.L,Z.A
DEST = T.DATA/"draws-20261214.json"
PASSES = (1,2,3)


def reader(index):
    # Isolated module instance per directory. Frame, controls and lock keep the same immutable paths.
    if index not in PASSES:
        raise ValueError("unknown pass")
    r = T.R.P.load("retest")
    if index>1:
        r.T.DATA = T.DATA/"draws"/str(index)
    assert r.X.PIN==Z.X.PIN and r.L.C.LOCK==L.C.LOCK and r.B.MANIFEST==L.B.MANIFEST
    r.PANELS = (("transfer","live"),)
    return r


def receipt(x):
    a = x["checks"]["gate"]
    return x["candidate"]["code"],a["state"],tuple(a["outcomes"])


def summarize(passes):
    assert len(passes)==3 and passes[0]
    indicators = Counter()
    cases = []
    pairwise = list(itertools.combinations(range(len(passes)),2))
    changes = dict((k,Counter()) for k in L.ACTIONS)
    for triple in zip(*passes,strict=True):
        assert len({v["task"] for v in triple})==1
        starts = [v["arms"]["start"] for v in triple]
        assert len({v["prompt_digest"] for v in starts})==1
        scores = [{a:L.utility(v,a) for a in L.ACTIONS} for v in triple]
        changed = [int(len(set(u.values()))>1) for u in scores]
        spread = [max(u[a] for a in L.ORDER)-min(u[a] for a in L.ORDER) for u in scores]
        base = [u["start"] for u in scores]
        indicators["responsive_"+str(sum(changed))]+=1
        indicators["changed_receipt"]+=len(set(map(receipt,starts)))>1
        indicators["changed_admission"]+=len({L.ok(x,"gate") for x in starts})>1
        indicators["changed_initial_utility"]+=len(set(base))>1
        indicators["changed_review_choice"]+=any(spread)
        for s in spread:
            indicators["review_spread_"+str(s)]+=1
        for a,z in changes.items():
            vals = [u[a] for u in scores]
            calls = [v["arms"][a] for v in triple]
            z["issue_changes"]+=len(set(vals))>1
            for i,j in pairwise:
                z["pairs"]+=1
                z["same_prompt"]+=calls[i]["prompt_digest"]==calls[j]["prompt_digest"]
                z["same_reply"]+=calls[i]["response_digest"]==calls[j]["response_digest"]
                z["different_utility"]+=vals[i]!=vals[j]
                z["absolute_run_gap"]+=abs(vals[i]-vals[j])
            for v,b in zip(vals,base,strict=True):
                z["decisions"]+=1
                z["changed_vs_keep"]+=v!=b
                z["absolute_decision_gap"]+=abs(v-b)
                z["net_vs_keep"]+=v-b
        cases.append(dict(task=triple[0]["task"],scores=scores,responsive=changed,review_spread=spread))
    for v in changes.values():
        assert v["pairs"]==v["decisions"]==3*len(cases)
    return dict(issues=len(cases),counts=dict(indicators),by_action={k:dict(v) for k,v in changes.items()},cases=cases)


def summary(panel):
    main = panel["contrasts"]
    fresh = panel["common"]["contrasts"]
    r = panel["matched"]["recursive"]
    n = panel["n"]
    return dict(endpoint=main["independent"]["per100"],vs_constant=main["constant"]["per100"],
                vs_initial=fresh["recursive-vs-original"]["per100"],
                fresh=fresh["recursive-vs-independent"]["per100"],
                mandatory=A.pct(r["new_net"]-panel["matched"]["independent"]["new_net"],n),
                recursive=r["per100"],independent=panel["matched"]["independent"]["per100"],
                constant=panel["matched"]["constant"]["per100"],keep=panel["universal"]["start"]["per100"],
                responsive=None)


def collect():
    original = T.load(Z.RESULT)
    meta = L.verify_meta("transfer")
    lock = T.load(L.C.LOCK)
    samples,per_pass,details = [],[],{}
    last = None
    for index in PASSES:
        v = reader(index)
        cfg = v.L.verify_meta("transfer")
        assert all(cfg[k]==meta[k] for k in meta if k not in ("created","table"))
        rows = v.L.read("transfer")
        assert len(rows)==36
        ledger = Z.accounting(rows)
        assert ledger["calls"]==144 and not ledger["tools"] and not ledger["changed"]
        assert last is None or last<ledger["first"]
        last = ledger["last_start"]
        wider = T.load(v.T.DATA/"extended-live-20261214.json")
        controls = v.X.verify(wider,rows)
        panel = Z.check_panel(A.panel(rows,lock,wider))
        if index==1:
            assert A.rounded(panel)==original["panels"]["live"]
        else:
            replay = v.validate(T.load(v.T.DATA/"retest-20261214.json"))
            details[str(index)] = dict(panel=panel,accounting=ledger,feedback=Z.paired_feedback(rows),
                                       wider=Z.broad_summary(controls,{"live":wider}),retest=replay)
        scores = summary(panel)
        scores["responsive"] = sum(len({L.utility(x,a) for a in L.ACTIONS})>1 for x in rows)
        samples.append(rows)
        per_pass.append(scores)
    observed = summarize(samples)
    assert sum(v["responsive"] for v in per_pass)==sum(sum(x["responsive"]) for x in observed["cases"])
    average = {k:mean(x[k] for x in per_pass) for k in per_pass[0]}
    return A.rounded(dict(contrasts=per_pass,mean=average,variability=observed,additional=details))


def offline(index,operation,args):
    # Write secondary tables in separate directories. Never export over the original.
    if index not in (2,3):
        raise ValueError("secondary pass only")
    v = reader(index)
    dest = v.T.DATA
    dest.mkdir(parents=True,exist_ok=True)
    if operation=="table":
        path = v.L.export(Path(args[0]),"transfer","live","codex","20261214")
        v.L.verify_meta("transfer")
        print(path.name, v.F.sha(path.read_bytes()))
    elif operation=="extended":
        v.X.finish(Path(args[0]),"live","20261214")
    elif operation=="repeat":
        v.batch(*(Path(x) for x in args[:4]),"transfer","live",*map(int,args[4:7]))
    elif operation=="compare":
        check = [v.summary(Path(args[0]),"transfer","live",False)]
        path = dest/"retest-20261214.json"
        if not path.exists():
            T.write(path,check)
        assert T.canonical(T.load(path))==T.canonical(check)
        print(v.validate(check))
    else:
        raise ValueError("unknown operation")


if __name__=="__main__":
    if sys.argv[1:] and sys.argv[1]!="--create":
        offline(int(sys.argv[1]),sys.argv[2],sys.argv[3:])
    else:
        out = collect()
        if sys.argv[1:]==["--create"]:
            if DEST.exists():
                raise FileExistsError(DEST.name)
            T.write(DEST,out)
        assert out==T.load(DEST)
        print("M36",out["contrasts"],out["mean"],out["variability"]["counts"])
