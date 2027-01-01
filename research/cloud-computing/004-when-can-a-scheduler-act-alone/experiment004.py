"""Enumerate local rules, peak combinations and demand vectors independently."""
from collections import Counter
from itertools import product
from pathlib import Path
import csv
import io
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from quotas import independent, guaranteed, local


def require(ok, why):
    if not ok:
        raise ValueError(why)


def references(log):
    names=set("simultaneous dominated conserved overlap concentrated lower attained bestSplit balanced forty".split())
    expected, curve = {}, {}
    for line in log.splitlines():
        if line.startswith("two "):
            c,p,q,r,s = map(int,line[4:].split(","))
            require((c,p,q,r) not in expected, "duplicate input")
            expected[c,p,q,r]=s
        elif line.startswith("forty "):
            p,j = map(int,line[6:].split(","))
            require(p not in curve, "duplicate peak")
            curve[p]=j
        else:
            name,rest=line.split("' ",1)
            names.remove(name.removeprefix("'Rights."))
            if rest!="does not depend on any axioms":
                require(rest.startswith("depends on axioms: [") and rest.endswith("]"), "unknown proof")
                ax=set(rest.split("[")[1][:-1].split(", "))
                require(ax <= {"propext","Classical.choice","Quot.sound"},"unreviewed axiom")
    require(not names and expected.pop((0,0,0,0))==local(0,[0,0],[0,0]), "incomplete proof")
    return expected,curve


def all_rules():
    log = []
    for c in (1,2,3):
        functions=list(product(*(range(i+1) for i in range(c+1))))
        good=unsafe=0
        for f,g in product(functions,repeat=2):
            valid=all(f[a]+g[b]<=c for a,b in product(range(c+1),repeat=2))
            require(valid==independent(c,(f,g)), "local maxima mismatch")
            if valid:
                good+=1
                require(min(f[c]+g[0], f[0]+g[c])<=c//2, "concentration violation")
                for h in (f,g):
                    require(all(h[x]<=min(x,max(h)) for x in range(c+1)), "domination violation")
            else:
                unsafe+=1
        log.append(dict(capacity=c,safe=good,unsafe=unsafe))
    return log


def check(n, stop, oracle, writer):
    stats=Counter()
    for c in range(1,stop+1):
        vectors=list(product(range(c+1),repeat=n))
        full=[v for v in vectors if sum(v)==c]
        for peaks in vectors:
            if sum(peaks)<c:
                continue
            possible=[d for d in full if all(x<=p for x,p in zip(d,peaks))]
            for quotas in full:
                count,witness=guaranteed(c,quotas,peaks)
                direct=min(sum(min(x,r) for x,r in zip(d,quotas)) for d in possible)
                require(count==direct and witness in possible and local(c,quotas,witness)==count,
                        "unattainable subset result")
                if n==2:
                    require(count==oracle.pop((c,*peaks,quotas[0])), "Lean boundary differs")
                stats["cases"]+=1
                stats["bursts"]+=len(possible)
                stats["shortfall"]+=count<c
                writer.writerow([c,n,*["/".join(map(str,v)) for v in (peaks,quotas,witness)],count,c,c-count])
    return stats


def trial(log):
    expected, prediction = references(log)
    table,series = io.StringIO(),io.StringIO()
    writer = csv.writer(table,lineterminator="\n")
    writer.writerow(["capacity","schedulers","peaks","quotas","attaining_burst","minimum","serialized","waiting"])
    summary = {"rules":all_rules(),"two":check(2,8,expected,writer),"three":check(3,5,expected,writer)}
    require(not expected,"unused reference")
    writer=csv.writer(series,lineterminator="\n")
    writer.writerow(["peak","min_at_best_split","max_wait_at_best_split","at_least_38","first_best_a","last_best_a"])
    meets=[]
    for p in range(20,41):
        guarantees=[]
        for r in range(41):
            exact=min(min(a,r)+min(40-a,40-r) for a in range(40-p,p+1))
            require(exact==guaranteed(40,(r,40-r),(p,p))[0],"frontier error")
            guarantees.append(exact)
        best=max(guarantees)
        splits=[r for r,v in enumerate(guarantees) if v==best]
        require(best==prediction.pop(p) and 20 in splits, "best split mismatch")
        if best>=38:
            meets.append(p)
        writer.writerow([p,best,40-best,int(best>=38),min(splits),max(splits)])
    require(not prediction, "unused reference")
    summary["peaks_guaranteeing_38"]=meets
    return {"summary-20270101.json":json.dumps(summary,indent=2,sort_keys=True)+"\n",
            "cases-20270101.csv":table.getvalue(), "frontier-20270101.csv":series.getvalue()}


if __name__=="__main__":
    output=trial(Path(sys.argv[1]).read_text())
    print(output["summary-20270101.json"],end="")
    if len(sys.argv)==3:
        folder=Path(sys.argv[2])
        folder.mkdir()
        for name,text in output.items():
            (folder/name).write_text(text)
    else:
        folder=HERE/"data"
        require(set(output)=={p.name for p in folder.iterdir()},"unexpected files")
        for name,text in output.items():
            require((folder/name).read_bytes()==text.encode(),"changed "+name)
