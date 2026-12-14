"""M34. Exact fixed-budget score distribution and extrema for controllers sharing a feature map."""
from __future__ import annotations

from collections import Counter,defaultdict
import importlib.util
from itertools import product
from math import comb
from pathlib import Path
import sys

spec=importlib.util.spec_from_file_location("support",Path(__file__).with_name("support.py"))
S=importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
R,L,T=S.R,S.L,S.T
PATH=T.DATA/"opportunity-20261214.json"


def distribution(values,k):
    # Coefficient of t^k in the product of (z^keep + t * sum_a z^reward_a).
    frontier={(0,0):1}
    for i,arms in enumerate(values):
        remaining=len(values)-1-i
        new=Counter()
        for (used,net),weight in frontier.items():
            for j,w in enumerate(arms):
                next_used=used+int(j!=0)
                if next_used<=k<=next_used+remaining:
                    new[next_used,net+w]+=weight
        frontier=new
    result={net:count for (used,net),count in frontier.items() if used==k}
    assert sum(result.values())==comb(len(values),k)*3**k
    assert [min(result),max(result)]==S.limits(values,k)
    return result


def feature_extrema(values,features,tie,k):
    """Allow arbitrary deterministic action and priority by feature class. Tie order stays fixed."""
    assert len(values)==len(features)==len(tie)==len(set(tie))
    groups=defaultdict(list)
    for i in sorted(range(len(tie)),key=tie.__getitem__):
        groups[features[i]].append(i)
    first=sum(x[0] for x in values)
    low,high=None,None
    for cutoff in sorted(tie):
        # A class is above, below or tied at the boundary. All tied classes share one hash cutoff.
        frontier={0:(first,first)}
        for indices in groups.values():
            prefix=sum(tie[j]<=cutoff for j in indices)
            possible={0,len(indices),prefix}
            updates={}
            for q in possible:
                gains=[sum(values[i][a]-values[i][0] for i in indices[:q]) for a in (1,2,3)]
                for used,(a,b) in frontier.items():
                    if used+q>k:
                        continue
                    l,h=a+min(gains),b+max(gains)
                    previous=updates.get(used+q,(l,h))
                    updates[used+q]=(min(l,previous[0]),max(h,previous[1]))
            frontier=updates
        if k in frontier:
            a,b=frontier[k]
            low=a if low is None else min(a,low)
            high=b if high is None else max(b,high)
    assert low is not None and high is not None
    return [low,high]


def panel(rows):
    values=[tuple(L.utility(r,a) for a in L.ACTIONS) for r in rows]
    features,tie=R.observations(rows)
    n=len(rows)
    k=n//2
    law=distribution(values,k)
    size=sum(law.values())
    lo,hi=min(law),max(law)
    bounds=feature_extrema(values,features,tie,k)
    assert lo<=bounds[0]<=bounds[1]<=hi
    mean=sum(x*w for x,w in law.items())/size
    base=sum(x[0] for x in values)
    signal=sum(sum(y-r[0] for y in r[1:]) for r in values)
    assert (sum(x*w for x,w in law.items())-base*size)*3*n==k*size*signal
    return dict(n=n,budget=k,features=len(set(features)),scores=len(law),schedules=size,
                distribution={str(x):law[x] for x in sorted(law)},start=base,minimum=lo,maximum=hi,
                average=mean,hit=law[hi]/size,constant_case=sum(len(set(v))==1 for v in values),
                improve=sum(w for x,w in law.items() if x>base)/size,
                tie=sum(w for x,w in law.items() if x==base)/size,feature_extrema=bounds)


def exhaustive():
    for n in range(2,7):
        examples=[((x%3)-1,1,1-(x%3),-1) for x in range(n)]
        tie=[(i*3)%7 for i in range(n)]
        x=[i%min(3,n) for i in range(n)]
        for k in range(n+1):
            scores=Counter(sum(v[a] for v,a in zip(examples,seq))
                           for seq in product(range(4),repeat=n) if seq.count(0)==n-k)
            assert scores==distribution(examples,k)
            possible=[]
            # Three ordered priority levels can realize above, on and below any cutoff.
            for options in product(range(9),repeat=len(set(x))):
                ranking=sorted(range(n),key=lambda j:(-int(options[x[j]]//3),tie[j]))
                keep=set(ranking[:k])
                possible.append(sum(v[1+options[x[i]]%3 if i in keep else 0] for i,v in enumerate(examples)))
            assert [min(possible),max(possible)]==feature_extrema(examples,x,tie,k)


def results():
    exhaustive()
    out={phase:panel(L.read(phase)) for phase in ("fit","select")}
    for tag in ("live",*L.B.H.SOURCES):
        out["transfer-"+tag]=panel(L.read("transfer",tag))
    return S.A.rounded(out)


if __name__=="__main__":
    data=results()
    if sys.argv[1:]==["--create"]:
        if PATH.exists():
            raise FileExistsError(PATH.name)
        T.write(PATH,data)
    assert T.load(PATH)==data
    for k,v in data.items():
        print(k,v["schedules"],"schedules",v["scores"],"scores",v["feature_extrema"])
