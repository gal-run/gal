"""Post hoc. Re-sort all distinct inputs to the 608 policies and certify the score differences."""
from collections import Counter
from fractions import Fraction
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys

spec=importlib.util.spec_from_file_location("recombine",Path(__file__).with_name("recombine.py"))
R=importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
OUT=R.C.DATA/"reduction-20261214.json"


def compress(passes,names):
    """Profiles retain exactly the variables needed by the ranking and scoring routine."""
    changes={}
    for i,triple in enumerate(zip(*passes,strict=True)):
        assert len({row[1] for row in triple})==1
        multiplicity=[triple.count(x) for x in triple]
        if min(multiplicity)==3:
            continue
        assert sorted(multiplicity)==[1,2,2]
        unique=multiplicity.index(1)
        frequent=triple[multiplicity.index(2)]
        rare=triple[unique]
        changes[i]=dict(task=names[i],singleton=unique+1,
                        features=[j for j,(x,y) in enumerate(zip(frequent[0],rare[0],strict=True)) if x!=y],
                        utility={a:[frequent[2][a],v] for a,v in rare[2].items() if frequent[2][a]!=v})
    assert len(changes)==4
    return changes


def enumerate_states(passes,changes,weights):
    catalog={w for methods in weights.values() for batch in methods.values() for w in batch}
    states={}
    for bits in product(range(2),repeat=len(changes)):
        batch=passes[0].copy()
        for (i,row),bit in zip(changes.items(),bits,strict=True):
            p=row["singleton"]-1
            batch[i]=passes[p if bit else (p+1)%3][i]
        # Run the ordinary policy scorer. Do not use polynomial counts or frozen routes.
        score={w:R.C.run(w,batch)[0] for w in catalog}
        states[bits]={level:{key:sum(score[w] for w in ws) for key,ws in methods.items()}
                      for level,methods in weights.items()}
    return states


def assignments(changes,blocks):
    # Inactive blocks contribute only a multiplicity. Preserve any linkage among active issues.
    selected=[blocks[i] for i in changes]
    active=sorted(set(selected))
    size=3**len(set(blocks))
    factor=3**(len(set(blocks))-len(active))
    weights=Counter()
    for draws in product(range(1,4),repeat=len(active)):
        choice=dict(zip(active,draws,strict=True))
        bits=tuple(int(choice[b]==row["singleton"]) for b,row in zip(selected,changes.values(),strict=True))
        weights[bits]+=factor
    assert sum(weights.values())==size
    return weights


def certificate(states,level,key):
    """Derive first differences at zero, then check equality at every vertex."""
    gaps={bits:val[level]["recursive"]-val[level][key] for bits,val in states.items()}
    n=len(next(iter(states)))
    base=gaps[(0,)*n]
    terms=[gaps[tuple(int(j==i) for j in range(n))]-base for i in range(n)]
    for bits,delta in gaps.items():
        assert delta==base+sum(k*v for k,v in zip(terms,bits,strict=True))
    return dict(intercept=base,coefficients=terms,minimum=min(gaps.values()),maximum=max(gaps.values()))


def summarize(states,counts,multiplicity,level,other,affine,reference):
    hist=Counter()
    for bits,weight in counts.items():
        val=states[bits][level]
        hist[val["recursive"]-val[other]]+=weight
    assert all(v%multiplicity==0 for v in hist.values())
    brief={str(k):v//multiplicity for k,v in sorted(hist.items())}
    delta=sum(k*v for k,v in hist.items())
    mean=Fraction(delta,sum(hist.values()))
    expected=affine["intercept"]+Fraction(sum(affine["coefficients"]),3)
    assert delta==reference["delta"] and mean==expected
    if "assignment" in reference:
        assert R.signs(list(hist.elements()))==reference["assignment"]
    return brief


def compute():
    passes,names,sites=R.slates()
    changes=compress(passes,names)
    states=enumerate_states(passes,changes,R.policies(R.C.get("frozen")))
    ref=R.C.get("recombination")
    facts={level:{k:certificate(states,level,k) for k in keys} for level,keys in R.COMPARISONS.items()}
    outputs={}
    for name,blocks in (("batch",[0]*len(names)),("repository",sites),("issue",names)):
        counts=assignments(changes,blocks)
        repeat=3**(len(names)-len(changes)) if name=="issue" else 1
        t=ref["schemes"][name]
        assert sum(counts.values())==t["assignments"]
        hist={}
        for level,methods in facts.items():
            row=t[level]
            for key,x in row["totals"].items():
                assert sum(states[bits][level][key]*w for bits,w in counts.items())==x
            hist[level]={k:summarize(states,counts,repeat,level,k,v,row["contrasts"][k]) for k,v in methods.items()}
        outputs[name]=dict(multiplicity=repeat,distinct_states=len(counts),frequencies=hist)
    return dict(changes=list(changes.values()),states=len(states),contrasts=facts,schemes=outputs)


if __name__=="__main__":
    data=compute()
    if sys.argv[1:]==["--create"]:
        with OUT.open("x") as f:
            json.dump(data,f,sort_keys=True,indent=2)
            f.write("\n")
    assert json.loads(OUT.read_text())==data
    print("M39 post hoc check.",data["states"],"distinct inputs. All affine identities and score totals verified.")
