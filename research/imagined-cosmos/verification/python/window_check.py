"""Independently replay the binary partition; integrate every spectral lattice node in rapidity."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import ceil
import numpy as np
from scipy.special import spence
from micro_thermal import V,read,save
from window_moments import ACCESSED,Q,B0,combine,interval,node,spectrum
from window_cover import attempt,LABELS


@lru_cache(None)
def quadrature_nodes(n):
    return np.polynomial.legendre.leggauss(n)


def direct(y,degree):
    if y==0:return np.array([np.pi**2/90,0.,0.,0.,0.])
    maxu=np.arccosh(1+105/y);nseg=int(ceil(maxu))
    z,wt=quadrature_nodes(degree);edges=np.linspace(0,maxu,nseg+1)
    u=(.5*(edges[:-1,None]+edges[1:,None])+.5*np.diff(edges)[:,None]*z).ravel()
    w=(.5*np.diff(edges)[:,None]*wt).ravel()/(2*np.pi*np.pi)
    c=np.cosh(u);E=y*c;e=np.exp(-E);d=-np.expm1(-E)
    # Avoid cancellation in dilog(1-d), and in -log(1-exp(-E)), at large E.
    series=np.polynomial.polynomial.polyval(e,[0.]+[1/k**2 for k in range(1,17)])
    li=np.where(E>3,series,spence(d))
    log=np.where(E>.5,-np.log1p(-e),-np.log(d))
    return np.array([y*y*(w@(np.cosh(2*u)*li)),y**3*(w@(c*log)),y**4*(w@(e/d)),
                     y**5*(w@(c*e/d**2)),y**6*(w@(e*(1+e)/d**3))])


def main():
    cert=read("results","micro-window-tree");report=read("results","micro-window-cover")
    assert cert["weights"]==[list(w) for w in product((2,4),repeat=3)]
    assert cert["q"]==[.028,.032] and [cert["a"][0],cert["a"][-1]]==[0,1] and [cert["t"][0],cert["t"][-1]]==[.01,4.]
    weights=cert["weights"];independent={};total_nodes=0
    for key,forest in cert["forest"].items():
        order,which=key.split("_");counts=Counter();nodes=0
        def visit(bounds,active,branch):
            nonlocal nodes
            nodes+=1; a,t,q=[interval(l,h) for l,h in zip(bounds[::2],bounds[1::2])]
            rows,m=spectrum(a,q,order,t)
            marks=branch if isinstance(branch,str) else branch[0]
            assert len(marks)==len(active)
            pending=[]
            for mark,w in zip(marks,active):
                actual,value=attempt(which,combine(rows,w),w,m,t,a,0,order)
                if mark=="?":
                    assert actual is None;pending.append(w);continue
                assert actual and LABELS[actual]==mark
                counts[actual]+=1
            if isinstance(branch,str):
                assert not pending;return
            assert pending and len(branch)==5
            _,axis,middle,left,right=branch
            i=2*axis;v=float(middle);assert bounds[i]<v<bounds[i+1]
            low=bounds[:];high=bounds[:];low[i+1]=v;high[i]=v
            visit(low,pending,left);visit(high,pending,right)
        roots=[[a,b,t,u,*cert["q"]] for a,b in zip(cert["a"],cert["a"][1:]) for t,u in zip(cert["t"],cert["t"][1:])]
        assert len(forest)==len(roots)
        for bounds,branch in zip(roots,forest):visit(bounds,weights,branch)
        assert dict(counts)==report["results"][key]["leaves"]
        independent[key]=dict(partition_nodes=nodes,terminal_weight_claims=sum(counts.values()),roots=len(roots));total_nodes+=nodes
    outside=0.;agree=0.;worst=None
    points=sorted(ACCESSED)
    for i,exp in points:
        y=i*2.**exp;ref=direct(y,40);second=direct(y,28);balls=node(i,exp)
        lo=np.array([float(b.lower()) for b in balls]);hi=np.array([float(b.upper()) for b in balls])
        scale=np.maximum(np.abs(ref),1e-290)
        err=float(np.max(np.maximum(np.maximum(lo-ref,ref-hi),0)/scale))
        if err>outside:outside=err;worst=[y,err]
        agree=max(agree,float(np.max(np.abs(ref-second)/scale)))
    assert len(points)>100 and outside<2e-9 and agree<2e-9,(len(points),worst,agree)
    # Tail inequalities used beyond the finite t partition.
    b,l,*_=node(256,-4);assert 12*(4*b+l)<16*B0
    assert 6*(B0-Q(".25")**2/24)>4*B0
    upper=(Q(".01")*(Q(".01")**2+Q(".00256")).sqrt())**4*4*B0
    assert upper<Q("2e-11") and Q(".01")/((Q(".01")**2+Q(".00256")).sqrt()*Q(".01"))>16
    print("CHECK",total_nodes,len(points),outside,agree,float(upper),flush=True)
    save("window-check",dict(coverage=independent,lattice_nodes=len(points),tree_nodes=total_nodes,
        winding_vs_rapidity_max_relative_distance=outside,quadrature_order_difference=agree,worst_node=worst,
        low_t_density_upper_eV4=float(upper.upper()),tree_sha256=sha256((V/"results"/"micro-window-tree.json").read_bytes()).hexdigest(),
        scope="Arb signs replayed across a complete shared-endpoint partition. Numerical independent continuum integrals at every spectral lattice node test B,L,S,J,K; they do not replace the directed interval enclosures."))


if __name__=="__main__":main()
