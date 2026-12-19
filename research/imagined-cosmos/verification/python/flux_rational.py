"""A commensurate unequal-charge escape, tested inside a finite box."""
from collections import Counter
from fractions import Fraction as F
from math import gcd
from pathlib import Path
import json
from flux_spectrum import coverage,energy

def example(p,r,L,P):
    # q1=p q0, q2=r q0 and the smallest common axion period in energy-squared units is P=p r q0.
    unit=P/(p*r);q1=p*unit;q2=r*unit
    modes=Counter(r*m-p*n for n in range(L+1) for m in range(L+1))
    # A kernel step consumes r units of label n and p of label m. The minimal
    # representatives are those to which a negative kernel step cannot be applied.
    count=(L+1)**2-max(0,L+1-r)*max(0,L+1-p)
    assert gcd(p,r)==1 and len(modes)==count and sum(modes.values())==(L+1)**2
    low=min(modes);high=max(modes)
    labels=sorted(modes);gaps=[b-a for a,b in zip(labels,labels[1:])]
    E=[energy(F(k),unit,F(4),F(1,1000),F(1)) for k in labels]
    assert len(set(E))==count
    tol=(max(E)-min(E))/(L+1)**2
    f,_=coverage(E,tol,-max(E),-min(E))
    return dict(p=p,r=r,L=L,smallest_common_axion_shift=str(P),q1=str(q1),q2=str(q2),
        global_gcd_quantum=str(unit),distinct_energies=count,possible_labels=(L+1)**2,
        finite_lattice_minimum_gap_units=min(gaps),finite_lattice_maximum_gap_units=max(gaps),
        fractional_offset_coverage_at_mean_label_spacing=float(f))
def integer_root_ceiling(target,n):
    lo=0;hi=1
    while hi**n<target:hi*=2
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**n<target:lo=mid
        else:hi=mid
    return hi
def run():
    cfg=json.loads(Path('inputs/flux-spectrum.json').read_text());rows=[]
    for k,v in cfg['inputs'].items():
        required=F(v['W'])/F(cfg['precision']);N=integer_root_ceiling(required,v['J'])
        assert (N-1)**v['J']<required<=N**v['J']
        rows.append(dict(benchmark=k,needed_distinct_per_pair_if_uniform_capacity=N,
            equal_period_capacity=2*v['B']+1,maximum_full_signed_label_capacity=(2*v['B']+1)**2,
            minimum_extra_factor_per_pair=N/(2*v['B']+1)))
    cases=[example(p,r,L,F(1)) for p,r,L in [(1,1,25),(2,3,25),(5,7,25),(11,13,25),(101,103,25),(101,103,110)]]
    return dict(cases=cases,budgets=rows,scope='A finite exactly commensurate extension with a fixed common axion shift. Increasing denominators changes the independently required membrane charges. A larger number of distinct energies alone gives no uniform coverage guarantee.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
