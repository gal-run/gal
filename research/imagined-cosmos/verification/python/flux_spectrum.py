"""Count distinct energies before multiplicities, and bound coverage of independent offsets."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import json
import mpmath as mp
import sympy as sp

def branch_minimum(Q,P,alpha,z,beta):
    x=(alpha-z*Q-beta*P)/(z+beta)
    return -alpha*(x+Q)+z*(x+Q)**2/2+beta*(x+P)**2/2
def energy(d,q,alpha,z,beta):
    D=q*d
    return -alpha**2/(2*(z+beta))+beta*D*(alpha+z*D/2)/(z+beta)
def coverage(levels,tol,low,high):
    intervals=sorted((max(low,-e),min(high,tol-e)) for e in levels if -e<=high and tol-e>=low)
    end=low;total=F(0);gaps=[]
    for a,b in intervals:
        if a>end:gaps.append((end,a))
        total+=max(F(0),b-max(a,end));end=max(end,b)
    if end<high:gaps.append((end,high))
    return total/(high-low),gaps
def enumerate_box(R,J):
    cs=[(F(1,7+i*2),F(2*i+7,3),F(i+1,13),F(3+i,2)) for i in range(J)]
    pairs=list(product(range(R+1),repeat=2))
    direct=Counter()
    for rows in product(pairs,repeat=J):
        val=sum(branch_minimum(q*n,q*m,a,z,b) for (n,m),(q,a,z,b) in zip(rows,cs))
        direct[val]+=1
    quotient=Counter()
    for ds in product(range(-R,R+1),repeat=J):
        val=sum(energy(d,*cs[i]) for i,d in enumerate(ds))
        quotient[val]+=prod(R+1-abs(d) for d in ds)
    assert direct==quotient and sum(direct.values())==(R+1)**(2*J)
    W=max(direct)-min(direct);low=-max(direct);high=-min(direct);tol=W/(R+1)**(2*J)
    frac,gaps=coverage(direct,tol,low,high)
    assert frac<=min(1,F(len(direct))*tol/W)
    bad=max(gaps,key=lambda t:t[1]-t[0]);miss=sum(bad)/2
    assert all(not(0<=miss+e<=tol) for e in direct)
    return dict(radius=R,pairs=J,microstates=sum(direct.values()),difference_vectors=(2*R+1)**J,
                unique_energies=len(direct),largest_multiplicity=max(direct.values()),
                offset_fraction_covered=float(frac),tolerance_width_fraction=float(tol/W),
                explicit_uncovered_offset=str(miss),minimum_positive_residual=str(min(v for e in direct if (v:=miss+e)>0)))
def guaranteed(cap,W,eps):
    W=mp.mpf(W);eps=mp.mpf(eps)
    return dict(log10_one_sided_coverage_bound=float(mp.log10(cap*eps/W)),
                log10_two_sided_coverage_bound=float(mp.log10(2*cap*eps/W)),
                minimum_width_for_complete_lifting_M4=float(max(0,(W/cap-eps)/2)),
                log10_mean_width_lower_bound=float(mp.log10(W/cap)))
def benchmark(name,par,eps):
    B,J=par['B'],par['J'];N=2*B+1;cap=N**J
    needed=lambda w:int(mp.ceil(mp.log(mp.mpf(w)/mp.mpf(eps))/mp.log(N)))
    return dict(name=name,pairs=J,max_abs_difference=B,modes_per_pair=N,capacity=str(cap),
                log10_capacity=float(mp.log10(cap)),tight_interval=guaranteed(cap,par['W'],eps),
                unit_interval=guaranteed(cap,'1',eps),necessary_pairs_tight=needed(par['W']),necessary_pairs_unit=needed('1'),
                doubled_difference_cap_tight=guaranteed((4*B+1)**J,par['W'],eps),
                tenfold_difference_cap_tight=guaranteed((20*B+1)**J,par['W'],eps))
def run():
    mp.mp.dps=125
    cfg=json.loads(Path('inputs/flux-spectrum.json').read_text())
    x,Q,P,a,z,b=sp.symbols('x Q P a z b', real=True)
    v=-a*(x+Q)+z*(x+Q)**2/2+b*(x+P)**2/2
    x0=sp.solve(sp.diff(v,x),x)[0]
    delta=P-Q
    ans=-a*a/(2*(b+z))+b*delta*(a+z*delta/2)/(b+z)
    assert sp.factor(v.subs(x,x0)-ans)==0 and sp.factor(v-ans-(b+z)*(x-x0)**2/2)==0
    rows=[enumerate_box(R,J) for R,J in [(7,1),(2,2),(3,2),(2,3)]]
    # Independent binary example with a positive quadratic coefficient at each site.
    h=F(1,512);J=9
    energies={sum((2**j)*h*(d+d*d)/2 for j,d in enumerate(ds)) for ds in product(range(2),repeat=J)}
    assert energies=={h*i for i in range(2**J)}
    frac,gaps=coverage(energies,h,-h*(2**J-1),h);assert frac==1 and not gaps
    return dict(symbolic_minimum_checked=True,finite_boxes=rows,
        benchmarks=[benchmark(k,v,cfg['precision']) for k,v in cfg['inputs'].items()],
        constructive_escape=dict(binary_directions=J,energies=len(energies),chosen_spacing=str(h),offset_width=1,coverage=1),
        assumptions='One-sided acceptance 0<=rho<=epsilon; independent additive offset over an interval. Normalized Lebesgue length is prior-free as a coverage fraction. A probability interpretation requires a uniform offset. No distribution of the actual vacuum is measured.')
if __name__=='__main__': print(json.dumps(run(),indent=2))
