"""M39. Exact expectations with the assignment shared by batch, repository or issue."""
from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys

spec=importlib.util.spec_from_file_location("recount",Path(__file__).with_name("recount.py"))
C=importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
OUT=C.DATA/"recombination-20261214.json"
COMPARISONS={"endpoint":("independent","constant"),"fresh":("independent","original","untouched")}


def policies(lock):
    runs=lock["runs"]
    fixed=lock["fixed"]
    assert len(runs)==32 and fixed["chosen"]=="probe"
    w=next(x["policy"] for x in fixed["all"] if x["arm"]==fixed["chosen"])
    endpoint={k:[tuple(r["chosen"][k]["policy"]) for r in runs] for k in ("recursive","independent")}
    endpoint["constant"]=[tuple(w)]*len(runs)
    fresh={k:[tuple(a[k]["policy"]) for r in runs for a in r["anchors"]]
           for k in ("recursive","independent","original","untouched","fresh")}
    assert all(len(v)==256 for v in fresh.values())
    return dict(endpoint=endpoint,fresh=fresh)


def order(w,passes):
    """For each issue, a list of (priority key, keep utility, preferred review gain) by pass."""
    def cell(observation):
        x,tie,u=observation
        value=[sum(w[16*j+i] for i,active in enumerate(x) if active) for j in range(3)]
        high=max(value)
        mode=C.ACTIONS[value.index(high)]
        return (high,-int.from_bytes(tie,"big")),u["start"],u[mode]-u["start"]
    assert len(w)==48
    return [[cell(row) for row in group] for group in zip(*passes,strict=True)]


def polynomial(widths,limit,d):
    """Count assignments with strictly fewer than limit predecessors in the other blocks."""
    if limit<=0:
        return 0
    # Remove deterministic powers of z and keep repeated choices distinct.
    shift=0
    factors=[]
    for alternatives in widths:
        lo=min(alternatives)
        shift+=lo
        if min(alternatives)!=max(alternatives):
            factors.append(Counter(t-lo for t in alternatives))
    limit-=shift
    if limit<=0:
        return 0
    if sum(max(f) for f in factors)<limit:
        return d**len(widths)
    coefficients=[1]
    for f in factors:
        nxt=[0]*min(limit,len(coefficients)+max(f))
        for delta,mult in f.items():
            for i in range(min(len(coefficients),limit-delta)):
                nxt[i+delta]+=mult*coefficients[i]
        coefficients=nxt
    return sum(coefficients)*d**(len(widths)-len(factors))


def counts(rows,blocks,k):
    """Exact review counts for an arbitrary partition. Labels need not be consecutive."""
    n,d=len(rows),len(rows[0])
    assert n==len(blocks) and 0<=k<=n and all(len(u)==d for u in rows)
    labels=sorted(set(blocks))
    members={b:[i for i,a in enumerate(blocks) if a==b] for b in labels}
    result=[]
    for i,choices in enumerate(rows):
        c=[]
        own=blocks[i]
        for p,(threshold,_,_) in enumerate(choices):
            within=sum(rows[j][p][0]>threshold for j in members[own])
            widths=[]
            for b in labels:
                if b==own:
                    continue
                group=members[b]
                if len(group)==1:
                    widths.append([int(key>threshold) for key,_,_ in rows[group[0]]])
                else:
                    widths.append([sum(rows[j][q][0]>threshold for j in group) for q in range(d)])
            c.append(polynomial(widths,k-within,d))
        result.append(c)
    assert sum(map(sum,result))==k*d**len(labels)
    return result


def enumerate_all(rows,blocks,k):
    """Sort each complete batch, without using the threshold calculation."""
    n,d=len(rows),len(rows[0])
    labels=sorted(set(blocks))
    positions=[labels.index(b) for b in blocks]
    selected=[[0]*d for _ in rows]
    scores=[]
    for assignment in product(range(d),repeat=len(labels)):
        passes=[assignment[p] for p in positions]
        chosen=[r[p] for r,p in zip(rows,passes,strict=True)]
        net=sum(item[1] for item in chosen)
        for j in sorted(range(n),key=lambda i:chosen[i][0],reverse=True)[:k]:
            selected[j][passes[j]]+=1
            net+=chosen[j][2]
        scores.append(net)
    return selected,scores


def evaluate(rows,blocks,k,exhaustive):
    d=len(rows[0])
    size=d**len(set(blocks))
    selected=counts(rows,blocks,k)
    parts=[sum(keep*(size//d)+gain*c for (_,keep,gain),c in zip(row,cells,strict=True))
           for row,cells in zip(rows,selected,strict=True)]
    if exhaustive:
        actual,scores=enumerate_all(rows,blocks,k)
        assert actual==selected and sum(scores)==sum(parts)
    else:
        scores=None
    return parts,scores


def signs(net):
    return dict(positive=sum(v>0 for v in net),zero=net.count(0),negative=sum(v<0 for v in net),
                lowest=min(net),highest=max(net))


def summarize(values,labels,blocks,weights,permutation):
    n=len(labels)
    size=3**len(set(blocks))
    result=dict(assignments=size)
    for level,methods in weights.items():
        totals={}
        contrasts={}
        baseline={}
        scores={}
        m=len(methods["recursive"])
        for key,batch in methods.items():
            assert len(batch)==m
            baseline[key]=[sum(column) for column in zip(*(values[w][0] for w in batch),strict=True)]
            totals[key]=sum(baseline[key])
            if permutation:
                scores[key]=[sum(column) for column in zip(*(values[w][1] for w in batch),strict=True)]
                assert len(scores[key])==size and sum(scores[key])==totals[key]
        for key in COMPARISONS[level]:
            gap=[x-y for x,y in zip(baseline["recursive"],baseline[key],strict=True)]
            delta=totals["recursive"]-totals[key]
            assert sum(gap)==delta
            record=dict(delta=delta,per100=round(100*delta/(n*m*size),9),
                        contributions={t:v for t,v in zip(labels,gap,strict=True) if v})
            if permutation:
                diffs=[x-y for x,y in zip(scores["recursive"],scores[key],strict=True)]
                assert sum(diffs)==delta
                record["assignment"]=signs(diffs)
            contrasts[key]=record
        result[level]=dict(policies=m,totals=totals,units=n*m*size,contrasts=contrasts)
    return result


def slates():
    directories=[C.DATA]+[C.DATA/"draws"/i for i in ("2","3")]
    raw=[]
    passes=[]
    for folder in directories:
        rows=[json.loads(x) for x in (folder/"transfer-live-20261214.jsonl").read_text().splitlines()]
        assert len(rows)==36
        raw.append([(r["task"],r["repo"],r["arms"]["start"]["prompt_digest"]) for r in rows])
        passes.append(C.read("transfer","live",folder))
    assert raw[0]==raw[1]==raw[2]
    names=[x[0] for x in raw[0]]
    sites=[x[1] for x in raw[0]]
    assert len(set(names))==36 and len(set(sites))==5
    assert all(len(set(x[1] for x in p))==36 for p in passes)
    return passes,names,sites


def compute(passes,names,sites,weights):
    n=len(names)
    catalog=set(w for methods in weights.values() for batch in methods.values() for w in batch)
    ranked={w:order(w,passes) for w in catalog}
    results={}
    for scheme,blocks in (("batch",[0]*n),("repository",sites),("issue",names)):
        permutation=scheme!="issue"
        values={w:evaluate(r,blocks,n//2,permutation) for w,r in ranked.items()}
        if scheme=="batch":
            for w,(_,net) in values.items():
                assert net==[C.run(w,p)[0] for p in passes]
        results[scheme]=summarize(values,names,blocks,weights,permutation)
    return dict(distinct_policies=len(catalog),schemes=results)


def main():
    data=compute(*slates(),policies(C.get("frozen")))
    z=data["schemes"]["batch"]
    ref=C.get("draws")["mean"]
    for field,level,key in (("endpoint","endpoint","independent"),("vs_constant","endpoint","constant"),
                            ("fresh","fresh","independent"),("vs_initial","fresh","original")):
        assert abs(ref[field]-z[level]["contrasts"][key]["per100"])<1e-6
    if sys.argv[1:]==["--create"]:
        with OUT.open("x") as f:
            json.dump(data,f,indent=2,sort_keys=True)
            f.write("\n")
    assert json.loads(OUT.read_text())==data
    print("M39",data["distinct_policies"],"distinct frozen policies")
    for k,t in data["schemes"].items():
        print(k,t["assignments"],[r["per100"] for level in COMPARISONS for r in t[level]["contrasts"].values()])


if __name__=="__main__":
    main()
