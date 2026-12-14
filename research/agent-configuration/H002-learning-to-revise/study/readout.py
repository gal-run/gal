"""Locked, paired policy replay. All reported net differences are per 100 issues unless captioned."""
from __future__ import annotations

from collections import Counter
import importlib.util
import itertools
import math
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("router", HERE / "router.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
L,T,F = R.L,R.T,R.F
X = T.R.P.load("broader")
ALL = ("recursive","independent","fresh","direct","random_walk","constant","probe","gate","review")
FIELDS = ("net","useful","incorrect","unresolved","refused","delivered","lost","gained",
          "target_miss","regression","audit_incomplete","strict_net","probe_miss","multifile",
          "calls","tokens","input","cached","output","model_ms","check_ms","revised",
          "arm_start","arm_gate","arm_probe","arm_review","extended_seen","extended_pass",
          "extended_incomplete","extended_fail","new_net","new_better","new_worse","new_block",
          "new_lost","new_saved","new_useful","new_incorrect","new_unresolved","new_refused")


def pct(x,n):
    return 100*x/n if n else None


def rounded(x):
    if isinstance(x,dict):
        return {k:rounded(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):
        return [rounded(v) for v in x]
    if isinstance(x,float):
        return round(x,6)
    return x


def quantile(values,p):
    a = sorted(values)
    s = (len(a)-1)*p
    i = math.floor(s)
    return a[i]+(s-i)*(a[math.ceil(s)]-a[i])


def dispersion(values):
    return dict(n=len(values),mean=statistics.mean(values),minimum=min(values),maximum=max(values),
                median=statistics.median(values),p10=quantile(values,.10),p90=quantile(values,.90),
                sd=statistics.pstdev(values),positive=sum(x>0 for x in values),
                zero=values.count(0),negative=sum(x<0 for x in values))


def combine(counters):
    # Counter addition would silently delete nonpositive net scores.
    total = Counter()
    for c in counters:
        total.update(c)
    return total


def averages(counters):
    c = combine(counters)
    n = len(counters)
    return {key:c[key]/n for key in FIELDS}|{"issues":c["issues"]/n,
           "per100":pct(c["net"],c["issues"]),"strict_per100":pct(c["strict_net"],c["issues"]),
           "new_per100":pct(c["new_net"],c["issues"])}


def augmented(row,arm,extended):
    count = L.summarize(row,arm)
    selected = L.delivered(row,arm)
    first = row["arms"]["start"]
    alt = next((x for x in (row["arms"][arm], first) if L.ok(x,"gate") and L.ok(x,"probe")),None)
    state,new = L.classify(selected),L.classify(alt)
    value = 0 if alt is None else 1 if L.ok(alt,"audit") else -1
    count.update({"new_net":value,"new_"+new:1,"new_better":int(value>count["net"]),
                  "new_worse":int(value<count["net"]),"new_block":int(selected is not None and alt is None),
                  "new_lost":int(state=="useful" and new!="useful"),
                  "new_saved":int(state in ("incorrect","unresolved") and new in ("useful","refused"))})
    if state=="useful" and extended:
        result = extended[row["task"]].get(selected["candidate"]["binding"])
        if result is not None:
            count.update(extended_seen=1)
            if result["admitted"]:
                count.update(extended_pass=1)
            elif any(x in ("failed","error") for x in result["outcomes"]):
                count.update(extended_fail=1)
            else:
                count.update(extended_incomplete=1)
    return count


def bound(matrix,n):
    base = sum(act["start"]["net"] for act in matrix)
    gains = [max(act[a]["net"] for a in R.ARMS)-act["start"]["net"] for act in matrix]
    return dict(budget=n,net=base+sum(sorted(gains,reverse=True)[:n]),
                gain_counts={str(k):gains.count(k) for k in range(-2,3)})


def models(lock):
    chosen = lock["fixed"]["chosen"]
    result = {m:[tuple(run["chosen"][m]["policy"]) for run in lock["runs"]] for m in R.METHODS}
    for m in ("constant",)+R.ARMS:
        result[m] = [R.anchor(chosen if m=="constant" else m)]*len(R.SEEDS)
    assert tuple(result)==ALL
    return result


def joint_routes(matched,obs):
    return {m:[R.decisions(w,obs) for w in ws] for m,ws in matched.items()}


def evaluate(matrix,decisions):
    assert len(matrix)==len(decisions)
    return combine(q[a] for q,a in zip(matrix,decisions,strict=True))


def pairs(matrix,one,two):
    assert len(matrix)==len(one)==len(two)
    return [r[a]["net"]-r[b]["net"] for r,a,b in zip(matrix,one,two,strict=True)]


def omit(rows,matrix,weights):
    out = {}
    for site in sorted({r["repo"] for r in rows}):
        keep = [i for i,r in enumerate(rows) if r["repo"]!=site]
        if not keep:
            continue
        obs = R.observations([rows[i] for i in keep])
        slim = [matrix[i] for i in keep]
        routes = joint_routes({m:weights[m] for m in ("recursive","independent","constant")},obs)
        out[site] = {m:pct(sum(sum(pairs(slim,a,b)) for a,b in zip(routes["recursive"],routes[m],strict=True)),
                           len(slim)*len(R.SEEDS)) for m in ("independent","constant")}
    return out


def sign_flips(items):
    values = list(items)
    actual = abs(sum(values))
    null = [abs(sum(x*s for x,s in zip(values,signs,strict=True)))
            for signs in itertools.product((-1,1),repeat=len(values))]
    return dict(patterns=len(null),at_least=sum(x>=actual for x in null),
                fraction=sum(x>=actual for x in null)/len(null))


def contrast(rows,matrix,one,two):
    n,b = len(rows),len(one)
    assert len(one)==len(two)
    items = [pairs(matrix,a,z) for a,z in zip(one,two,strict=True)]
    delta = [sum(col) for col in zip(*items,strict=True)]
    total = sum(delta)
    sites = {}
    for site in sorted({r["repo"] for r in rows}):
        take = [i for i,r in enumerate(rows) if r["repo"]==site]
        v = sum(delta[i] for i in take)
        sites[site] = dict(n=len(take),units=v,per100=pct(v,len(take)*b),
                           omit=pct(total-v,(n-len(take))*b))
    transitions = Counter()
    routes = Counter()
    for left,right in zip(one,two,strict=True):
        for row,a,z in zip(matrix,left,right,strict=True):
            routes[z+"-to-"+a] += 1
            transitions[str(row[z]["net"])+"-to-"+str(row[a]["net"])] += 1
    return dict(per100=pct(total,n*b),net_issues=total/b,sites=sites,
                seed=dispersion([pct(sum(group),n) for group in items]),
                effects=dict(benefit=sum(x>0 for x in delta),tie=delta.count(0),harm=sum(x<0 for x in delta)),
                sign_flips=sign_flips(v["units"] for v in sites.values()),
                swaps=sum(sum(x!=y for x,y in zip(a,z,strict=True)) for a,z in zip(one,two,strict=True))/b,
                transitions=dict(transitions),routes=dict(routes),
                issue_sums={row["task"]:amount for row,amount in zip(rows,delta,strict=True)})


def token_check(rows,matrix,weights,routes,obs):
    prices = [{a:L.cost(r["arms"][a])["tokens"] if a!="start" else 0 for a in L.ACTIONS} for r in rows]
    cap = min(sum(p[a] for p,a in zip(prices,actions,strict=True)) for pool in routes.values() for actions in pool)
    result = {}
    for m,seq in weights.items():
        vals = []
        for w in seq:
            pay = 0
            labels = ["start"] * len(rows)
            for i,a in R.rank(w,obs)[:len(rows)//2]:
                if pay + prices[i][a] > cap:
                    break
                pay += prices[i][a]
                labels[i] = a
            vals.append((evaluate(matrix,labels),pay))
        result[m] = dict(mean_revision_tokens=statistics.mean(v[1] for v in vals),
                         minimum=min(v[1] for v in vals),maximum=max(v[1] for v in vals),
                         **averages([v[0] for v in vals]))
        assert result[m]["maximum"]<=cap
    return dict(cap=cap,policies=result)


def anchors(rows,matrix,obs,lock):
    seq = [group for run in lock["runs"] for group in run["anchors"]]
    labels = ("untouched","original")+R.PROGRAMS
    ws = {k:[x[k]["policy"] for x in seq] for k in labels}
    routes = joint_routes(ws,obs)
    grades = {k:[evaluate(matrix,route) for route in acts] for k,acts in routes.items()}
    summary = {k:averages(counts) for k,counts in grades.items()}
    differences = {}
    for left,right in [("recursive",m) for m in ("untouched","original","independent","fresh")]+[
                       ("independent","untouched"),("original","untouched"),("fresh","untouched")]:
        a,b = grades[left],grades[right]
        net = [x["net"]-z["net"] for x,z in zip(a,b,strict=True)]
        by_seed = [sum(net[k:k+R.ANCHORS]) for k in range(0,len(seq),R.ANCHORS)]
        s = dispersion([pct(x,R.ANCHORS*len(rows)) for x in by_seed])
        differences[left+"-vs-"+right] = dict(per100=pct(sum(net),len(seq)*len(rows)),net_issues=statistics.mean(net),
                same_policy=sum(w==v for w,v in zip(ws[left],ws[right],strict=True)),
                same_route=sum(w==v for w,v in zip(routes[left],routes[right],strict=True)),seed=s,
                grouped=dispersion(net))
    return dict(pairs=len(seq),policies=summary,contrasts=differences)


def signed(metrics,reference):
    result = {}
    for loss in (0,.5,1,2,5):
        def f(row):
            return row["useful"]-loss*(row["incorrect"]+row["unresolved"])
        result[str(loss)] = pct(f(metrics)-f(reference),metrics["issues"])
    return result


def panel(rows,lock,extended,full=True):
    obs = R.observations(rows)
    matrix = [{arm:augmented(r,arm,extended) for arm in L.ACTIONS} for r in rows]
    weights = models(lock)
    routes = joint_routes(weights,obs)
    results = {m:[evaluate(matrix,v) for v in pool] for m,pool in routes.items()}
    assert all(c["revised"]==len(rows)//2 for r in results.values() for c in r)
    matched = {m:averages(cs) for m,cs in results.items()}
    contrasts = {m:contrast(rows,matrix,routes["recursive"],seq) for m,seq in routes.items() if m!="recursive"}
    for m,stats in contrasts.items():
        stats["penalty"] = signed(matched["recursive"],matched[m])
    fixed = {a:averages([evaluate(matrix,[a]*len(rows))]) for a in L.ACTIONS}
    table = dict(n=len(rows),quota=len(rows)//2,sites=dict(Counter(r["repo"] for r in rows)),
                 matched=matched,universal=fixed,contrasts=contrasts,oracle=bound(matrix,len(rows)//2))
    if full:
        table.update(common=anchors(rows,matrix,obs,lock),reallocate=omit(rows,matrix,weights),
                     caps=token_check(rows,matrix,weights,routes,obs))
        table["net_by_seed"] = {m:[c["net"] for c in pool] for m,pool in results.items()}
        table["decisions"] = {m:["".join(a[0] for a in route) for route in routes[m]] for m in ALL}
        table["order"] = [r["task"] for r in rows]
        table["sufficient"] = dict(positive_endpoint=contrasts["independent"]["per100"]>0,
            positive_fresh_independent=table["common"]["contrasts"]["recursive-vs-independent"]["per100"]>0,
            positive_fresh_initial=table["common"]["contrasts"]["recursive-vs-original"]["per100"]>0,
            positive_constant=contrasts["constant"]["per100"]>0)
    assert all(v["net"]<=table["oracle"]["net"] for v in matched.values())
    return table
