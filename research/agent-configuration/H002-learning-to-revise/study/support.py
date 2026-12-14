"""Exploratory after fitting inspection. How many recorded decisions can change measured utility?"""
from __future__ import annotations

from collections import Counter
import importlib.util
from itertools import product
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("readout",Path(__file__).with_name("readout.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
R,L,T = A.R,A.L,A.T
PATH = T.DATA/"support-20261214.json"


def limits(values, quota):
    base = sum(v[0] for v in values)
    low = sorted(min(v[1:])-v[0] for v in values)
    high = sorted((max(v[1:])-v[0] for v in values), reverse=True)
    return [base+sum(low[:quota]),base+sum(high[:quota])]


def support(rows):
    actual = [tuple(L.utility(r,a) for a in L.ACTIONS) for r in rows]
    metrics = Counter()
    for v in actual:
        metrics.update(constant=int(min(v)==max(v)),
                       responsive=int(min(v)!=max(v)),
                       mode_sensitive=int(min(v[1:])!=max(v[1:])),
                       can_help=int(max(v)>v[0]),can_hurt=int(min(v)<v[0]),
                       no_correct=int(max(v)<1),always_correct=int(min(v)==1),
                       all_revisions_help=int(min(v[1:])>v[0]),all_revisions_harm=int(max(v[1:])<v[0]))
    assert metrics["constant"]+metrics["responsive"]==len(rows)
    bounds = limits(actual,len(rows)//2)
    assert bounds[1]==A.bound([{a:{"net":k} for a,k in zip(L.ACTIONS,v)} for v in actual],len(rows)//2)["net"]
    return dict(metrics,n=len(rows),range=bounds)


def paired(rows,lock):
    obs = R.observations(rows)
    weights = A.models(lock)
    routes = A.joint_routes(weights,obs)
    result = {}
    for m in ("independent","constant"):
        counts = Counter()
        responsive = set()
        changed = set()
        for seed,(left,right) in enumerate(zip(routes["recursive"],routes[m],strict=True)):
            same_weights = weights["recursive"][seed]==weights[m][seed]
            xs = [L.utility(r,a)-L.utility(r,b) for r,a,b in zip(rows,left,right,strict=True)]
            assert not same_weights or left==right
            assert left!=right or not any(xs)
            counts.update(seeds=1,weights_differ=int(not same_weights),routes_differ=int(left!=right),
                          case_scores_differ=int(any(xs)),total_differs=int(sum(xs)!=0),
                          decision_pairs=len(rows),different_actions=sum(a!=b for a,b in zip(left,right)),
                          different_utilities=sum(x!=0 for x in xs),net=sum(xs))
            if m=="independent":
                pair = lock["runs"][seed]["chosen"]
                counts["rules_differ"] += int(pair["recursive"]["rule"]!=pair[m]["rule"])
            for r,a,b,x in zip(rows,left,right,xs,strict=True):
                if a!=b:
                    changed.add(r["task"])
                if x:
                    responsive.add(r["task"])
        assert responsive<=changed
        result[m]=dict(counts,issues_switched=len(changed),issues_affected=len(responsive))
    return result


def verify():
    # Compare both extremal policies to full enumeration, including strictly negative gains.
    for z in product((-1,0,1),repeat=4):
        v=[z,tuple(reversed(z)),(1,-1,-1,-1),(-1,0,1,0)]
        choices = [sum(row[a] for row,a in zip(v,q)) for q in product(range(4),repeat=len(v)) if q.count(0)==2]
        assert limits(v,2)==[min(choices),max(choices)]


def outcome():
    verify()
    lock=T.load(L.C.LOCK)
    result={x:support(L.read(x)) for x in ("fit","select")}
    for name in ("live",*L.B.H.SOURCES):
        rows=L.read("transfer",name)
        result["transfer-"+name]=support(rows)|dict(paired=paired(rows,lock))
    return result


if __name__=="__main__":
    data=outcome()
    if sys.argv[1:]==["--create"]:
        if PATH.exists():
            raise FileExistsError(PATH.name)
        T.write(PATH,data)
    assert T.load(PATH)==data
    for k,v in data.items():
        print(k,v["responsive"],"of",v["n"],"responsive",v["range"])
