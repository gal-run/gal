"""M35. Isolated edit-history transfer. Lock probabilities on training data, integrate over every next edit."""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import importlib.util
import itertools
import json
from pathlib import Path
import sys

spec=importlib.util.spec_from_file_location("router",Path(__file__).with_name("router.py"))
R=importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
L,T,F=R.L,R.T,R.F
SOURCES=("direct","random_walk")
DRAWS=8
WIDTH=16
CELLS=96
SHIFT=WIDTH-1
MODES=("aligned","rotated","empty")
MAGNITUDES=(1,2,4)
MASS=SHIFT*CELLS**DRAWS
PIN=T.DATA/"memory-lock-20261214.jsonl"
OUTPUT=T.DATA/"memory-20261214.json"


def cell(edit):
    j,d=edit
    return 2*j+int(d>0)


def primitive(index,d):
    return index//2,d if index%2 else -d


def masses(levels,draws):
    """Integer numerator per identity. Earliest maximum of uniform i.i.d. candidates."""
    counts=Counter(levels)
    mass={}
    below=0
    for score,size in sorted(counts.items()):
        total=(below+size)**draws-below**draws
        assert total%size==0
        mass[score]=total//size
        below+=size
    out=[mass[x] for x in levels]
    assert sum(out)==len(levels)**draws
    return out


def rotate(i,offset):
    group=2*WIDTH
    return i//group*group+(i%group+2*offset)%group


def weights(record):
    signal=[Fraction(s,n+1) for n,s in record]
    base=masses(signal,DRAWS)
    aligned=[v*SHIFT for v in base]
    rotated=[sum(base[rotate(i,k)] for k in range(1,WIDTH)) for i in range(CELLS)]
    result=dict(aligned=aligned,rotated=rotated,empty=[MASS//CELLS]*CELLS)
    assert all(sum(x)==MASS for x in result.values())
    return result


def recover(rows,seed,source,train,stats):
    history=[[0,0] for _ in range(CELLS)]
    w=R.anchor()
    score=train.value(w)
    signs=Counter()
    for slot,row in enumerate(rows):
        assert (row["slot"],row["method"],row["seed"])==(slot,source,seed)
        assert score==row["curve"][0]
        menus=R.bank(stats,R.rng("menus",seed,slot))
        profile=R.choose(row["rule"],menus)
        assert list(profile)==row["profile"]
        for step,(options,k) in enumerate(zip(menus,profile,strict=True)):
            edit=options[k][0]
            index=cell(edit)
            assert primitive(index,abs(edit[1]))==edit
            proposal=R.change(w,edit)
            value=train.value(proposal)
            delta=value-score
            history[index][0]+=1
            history[index][1]+=delta
            signs["gain" if delta>0 else "loss" if delta<0 else "same"]+=1
            if delta>=0:
                w,score=proposal,value
            assert score==row["curve"][step+1]
        assert list(w)==row["policy"]
    mass=weights(history)
    assert len(rows)==32 and sum(signs.values())==256
    return dict(seed=seed,source=source,observations=history,changes=dict(signs),final=w,
                mass=mass,denominator=MASS,records=sum(n>0 for n,_ in history),signal=sum(g!=0 for _,g in history))


def history():
    assert R.WIDTH==WIDTH and R.CHOICES==DRAWS
    train=R.Surface(L.read("fit"),"fit")
    stats=R.statistics(train)
    files=(T.DATA/"search-20261214.jsonl").read_bytes()
    assert F.sha(files)==T.load(L.C.LOCK)["trace"]
    trace=[json.loads(line) for line in files.splitlines()]
    result=[]
    for seed in R.SEEDS:
        for source in SOURCES:
            entries=[x for x in trace if x["seed"]==seed and x["method"]==source]
            result.append(recover(entries,seed,source,train,stats))
    return result


def one(panel):
    phase,origin=panel
    rows=L.read(phase,origin)
    obs=R.observations(rows)
    ys=[{a:L.utility(r,a) for a in L.ACTIONS} for r in rows]
    cache={}
    def value(w):
        if w not in cache:
            cache[w]=sum(y[a] for y,a in zip(ys,R.decisions(w,obs),strict=True))
        return cache[w]
    def effect(w):
        before=value(w)
        changes=[]
        for i in range(CELLS):
            changes.append([value(R.change(w,primitive(i,d)))-before for d in MAGNITUDES])
        return before,changes
    reset=effect(R.anchor())
    tmp={k:{x:[] for x in ("final","reset")} for k in SOURCES}
    for line in PIN.read_text().splitlines():
        r=json.loads(line)
        assert weights(r["observations"])==r["mass"]
        for k,(original,gains) in [("final",effect(tuple(r["final"]))),("reset",reset)]:
            points={}
            for m,q in r["mass"].items():
                assert sum(q)==MASS
                net=sum(p*sum(g) for p,g in zip(q,gains,strict=True))
                improves=sum(p*sum(a>0 for a in g) for p,g in zip(q,gains,strict=True))
                harms=sum(p*sum(a<0 for a in g) for p,g in zip(q,gains,strict=True))
                points[m]=dict(net=net,helps=improves,harms=harms)
            tmp[r["source"]][k].append(dict(seed=r["seed"],baseline=original,records=r["records"],
                                             signal=r["signal"],effects=points))
    out={}
    for source,columns in tmp.items():
        out[source]={}
        for k,group in columns.items():
            assert len(group)==len(R.SEEDS)
            denom=3*MASS*len(group)
            summary={}
            for m in MODES:
                total={field:sum(x["effects"][m][field] for x in group) for field in ("net","helps","harms")}
                summary[m]=dict(delta100=100*total["net"]/(denom*len(rows)),helps=total["helps"]/denom,
                                harms=total["harms"]/denom,exact=total)
            for m in ("rotated","empty"):
                differences=[x["effects"]["aligned"]["net"]-x["effects"][m]["net"] for x in group]
                summary["vs_"+m]=dict(delta100=100*sum(differences)/(denom*len(rows)),
                                      improved=sum(x>0 for x in differences),ties=differences.count(0),
                                      harmed=sum(x<0 for x in differences))
            out[source][k]=dict(n=len(rows),denominator=denom,baseline=sum(x["baseline"] for x in group)/len(group),
                                summary=summary,measures=group)
    return phase+"-"+origin,out


def verify():
    for n in range(1,6):
        ranks=[(j*j)%3 for j in range(n)]
        for k in range(1,5):
            real=Counter(max(choice,key=ranks.__getitem__) for choice in itertools.product(range(n),repeat=k))
            assert [real[i] for i in range(n)]==masses(ranks,k)
    assert all(rotate(i,WIDTH)==i for i in range(CELLS))
    for shift in range(1,WIDTH):
        assert all(i!=rotate(i,shift) and i%2==rotate(i,shift)%2 and i//32==rotate(i,shift)//32
                   for i in range(CELLS))
    probe=[(1,(7*i)%17-3) for i in range(CELLS)]
    q=weights(probe)
    direct=[Fraction(g,n+1) for n,g in probe]
    shifts=[masses([direct[rotate(i,j)] for i in range(CELLS)],DRAWS) for j in range(1,WIDTH)]
    assert list(map(sum,zip(*shifts,strict=True)))==q["rotated"]


if __name__=="__main__":
    verify()
    if sys.argv[1]=="plan":
        items=history()
        text="".join(T.canonical(x)+"\n" for x in items)
        if sys.argv[2:]==["--create"]:
            with PIN.open("x") as f:
                f.write(text)
        assert PIN.read_text()==text
        print("verified",len(items),"histories",F.sha(text.encode()))
    elif sys.argv[1]=="score":
        jobs=[("fit","live")]+[("transfer",tag) for tag in ("live","s37","s4")]
        with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
            result=dict(pool.map(one,jobs))
        if sys.argv[3:]==["--create"]:
            if OUTPUT.exists():
                raise FileExistsError(OUTPUT.name)
            T.write(OUTPUT,result)
        assert T.load(OUTPUT)==result
        for panel,values in result.items():
            print(panel,"aligned minus empty, direct final",values["direct"]["final"]["summary"]["vs_empty"]["delta100"])
    else:
        raise SystemExit("plan or score")
