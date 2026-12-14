"""Post-fit diagnostic. Enumerate the first eight offered update programs on each common menu."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys

spec=importlib.util.spec_from_file_location("router",Path(__file__).with_name("router.py"))
R=importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
T,L=R.T,R.L
OUTPUT=T.DATA/"identity-20261214.json"


def first(seed,stats,trace):
    menus=R.bank(stats,R.rng("menus",seed,0))
    g=R.rng("neighbors",seed)
    scripts=tuple(R.instructions(g) for _ in range(R.CHOICES))
    draw=g.randrange(R.CHOICES)
    programs=[R.rewrite("gain",s) for s in scripts]
    assert T.digest(programs)==trace["recursive"]["offer"]["menu"]==trace["independent"]["offer"]["menu"]
    assert draw==trace["independent"]["offer"]["picked"]
    profiles=[R.choose(p,menus) for p in programs]
    parent=R.choose("gain",menus)
    def loss(x):
        return [row[p][1][0]-row[q][1][0] for row,p,q in zip(menus,parent,x,strict=True)]
    losses=list(map(loss,profiles))
    assert min(min(d) for d in losses)>=0
    gaps=list(map(sum,losses))
    assert all(d%R.STEPS==0 for d in gaps)
    best=gaps.index(min(gaps))
    copies=[x==parent for x in profiles]
    exact=sum(copies)
    maximizing=sum(d==min(gaps) for d in gaps)
    assert best==trace["recursive"]["offer"]["picked"]
    for method,i in (("recursive",best),("independent",draw)):
        t=trace[method]
        assert T.canonical(t["rule"])==T.canonical(programs[i]) and tuple(t["profile"])==profiles[i]
        assert t["offer"]["same"]==copies[i] and t["offer"]["gap"]==gaps[i]//R.STEPS
    tied=[i for i,v in enumerate(gaps) if v==0 and not copies[i]]
    forced=exact>0 and not tied
    # Within the offered set, if all pointwise maximizers copy the parent, tie-breaking cannot matter.
    assert forced==all(copies[i] for i in range(R.CHOICES) if gaps[i]==min(gaps))
    return dict(seed=seed,parent=parent,profiles=profiles,child_programs=programs,gaps=gaps,draw=draw,best=best,
                copies=exact,best_count=maximizing,forced=forced,tied_different=len(tied),
                recursive=copies[best],independent=copies[draw],
                changed_same=[programs[i]!="gain" and copies[i] for i in (best,draw)])


def diagnostic():
    tr=R.Surface(L.read("fit"),"fit")
    stats=R.statistics(tr)
    logged=[json.loads(line) for line in (T.DATA/"search-20261214.jsonl").read_text().splitlines()]
    records=[]
    for seed in R.SEEDS:
        trace={e["method"]:e for e in logged if e["seed"]==seed and e["slot"]==1}
        records.append(first(seed,stats,trace))
    assert tr.evals==0
    # An exact conditional reference law. There is no rerunning or scoring of hypothetical training rollouts.
    law={0:1}
    for entry in records:
        count=entry["copies"]
        tmp=Counter()
        for x,ways in law.items():
            tmp[x]+=ways*(R.CHOICES-count)
            tmp[x+1]+=ways*count
        law={x:v for x,v in tmp.items() if v}
    total=R.CHOICES**len(records)
    options=sum(z["copies"] for z in records)
    recursive=sum(z["recursive"] for z in records)
    assert sum(law.values())==total
    assert R.CHOICES*sum(x*w for x,w in law.items())==total*options
    return dict(n=len(records),children=len(records)*R.CHOICES,copy_options=options,
                available=sum(z["copies"]>0 for z in records),forced=sum(z["forced"] for z in records),
                alternate_tie=sum(z["tied_different"]>0 for z in records),
                recursive=recursive,independent=sum(z["independent"] for z in records),
                changed_same=[sum(z["changed_same"][i] for z in records) for i in range(2)],
                denominator=total,law={str(k):v for k,v in law.items()},expected=options/R.CHOICES,
                tail_count=sum(v for k,v in law.items() if k>=recursive),records=records)


if __name__=="__main__":
    result=diagnostic()
    if sys.argv[1:]==["--create"]:
        if OUTPUT.exists():
            raise FileExistsError(OUTPUT.name)
        T.write(OUTPUT,result)
    assert T.canonical(result)==T.canonical(T.load(OUTPUT))
    print({k:v for k,v in result.items() if k not in ("law","records")})
