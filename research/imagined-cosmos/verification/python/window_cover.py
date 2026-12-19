"""Continuous sign and nonlinear endpoint certificates for physical neutrino sectors."""
from collections import Counter
from itertools import product
from math import log
import json
from pathlib import Path
from window_moments import Q,PI,B0,ZERO,ONE,combine,interval,spectrum,node
from micro_thermal import save,V


def intersect(a,b):
    if a.upper()<b.lower() or b.upper()<a.lower():return None
    return max(a.lower(),b.lower()).union(min(a.upper(),b.upper()))


def cubic(u,v,x,h):
    b=1-7*x;a=1-3*x
    return 18*h*a*a-8+32*x+b*(3*h*a-Q(7)/6)*u+h*(b*u)**2/8-b*v/12


def attempt(which,mom,weights,raw,t,a,cut,order):
    c,l,s,j,k=mom;d=4*c+l;A=2*l+s
    if c>0 or d<0:return "stationary",None
    # Positive four-dimensional source requires C<0 and 6C+L<0.
    if 6*c+l>0:return "source",None
    if which=="fourth":
        # At y>=12 the pointwise Bessel inequality forces 36B+7L-S<0.
        # Each light state gives <=36B0; both other states beyond 12 suffice.
        light=0 if order=="normal" else 2
        if all((z/t)>12 for i,z in enumerate(raw) if i!=light):return "heavy",None
        if s>l:return "sign",float((s-l).lower())
        gap=36*c+7*l-s
        if gap>0 or gap<0:return "frequency",None
        return None,None
    # Algebraic form valid up to the limiting degenerate-mass shape a=1.
    delta=interval(".00240",".00256")
    source=interval("2e-11","3.5e-11")*(1-a**2)**2/(t**4*delta**2)
    gap=6*c+l+2*source
    if gap>0 or gap<0:return "density",None
    if 29*d>A:return "frequency",None
    if not A>0:return None,None
    # Ratios at a stationary point use a better denominator for the frequency.
    # Substitution of C=-(L+2rho/h4)/6 removes its pressure cancellation.
    ds=(l-4*source)/3
    den=7*ds+A
    xbase=interval("0",str(1/36+1e-16))
    if den>0:
        x=intersect(ds/den,xbase)
        if x is None:return "frequency",None
    else:x=xbase
    u=j/A;v=k/A
    hh=interval(".5455",".55")
    # A second interval computation uses the noncancelling collected polynomial.
    # Partition only the inverse-frequency range; actual even frequencies are included.
    ps=[]
    for i in range(4):
        xx=intersect(x,interval(str(i/144-1e-15),str((i+1)/144+1e-15)))
        if xx is not None:ps.append(cubic(u,v,xx,hh))
    if ps and all(z>0 for z in ps):return "cubic+",min(float(z.lower()) for z in ps)
    if ps and all(z<0 for z in ps):return "cubic-",max(float(z.upper()) for z in ps)
    return None,None


LABELS={"stationary":"A","heavy":"H","source":"S","sign":"L","frequency":"F","density":"D","cubic+":"P","cubic-":"M"}
def main():
    stats={};forest={}
    def weightname(w):return "".join("M" if n==2 else "D" for n in w)
    for order,which in product(["normal","inverted"],["fourth","even"]):
        status=Counter();incomplete=[];bounds={};tree=[]
        def walk(al,au,tl,tu,ql,qu,weights,depth):
            a=interval(al,au);t=interval(tl,tu);q=interval(ql,qu)
            rows,masses=spectrum(a,q,order,t);pending=[];codes=[]
            for w in weights:
                mom=combine(rows,w);res,val=attempt(which,mom,w,masses,t,a,depth,order)
                codes.append(LABELS.get(res,"?"))
                if res:
                    status[res]+=1
                    if val is not None:
                        key=weightname(w)+":"+res
                        if key not in bounds or (val>bounds[key] if res=="cubic-" else val<bounds[key]):bounds[key]=val
                else:pending.append(w)
            marks="".join(codes)
            if not pending:return marks
            widths=[(au-al)/max(.035,al),(tu-tl)/tl,(qu-ql)/max(.03,ql)*.16]
            i=max(range(3),key=widths.__getitem__)
            if depth>=18 or max(widths)<.0004:
                incomplete.append([al,au,tl,tu,ql,qu,[weightname(w) for w in pending]])
                if len(incomplete)>60:raise RuntimeError(("too many unresolved",order,which,incomplete[:2]))
                return
            params=[al,au,tl,tu,ql,qu];v=(params[2*i]+params[2*i+1])/2
            left=params[:];right=params[:];left[2*i+1]=v;right[2*i]=v
            return [marks,i,str(v),walk(*left,pending,depth+1),walk(*right,pending,depth+1)]
        edges=[0,.003,.01,.025,.05,.08,.12,.18,.26,.38,.52,.68,.82,.93,1.]
        ts=[.01,.018,.03,.045,.065,.09,.12,.16,.20,.25,.31,.38,.46,.58,.72,.9,1.2,1.6,2.3,4.]
        weights=list(product((2,4),repeat=3))
        for al,au in zip(edges,edges[1:]):
            for tl,tu in zip(ts,ts[1:]):tree.append(walk(al,au,tl,tu,.028,.032,weights,0))
        key=order+"_"+which
        assert not incomplete,(key,incomplete[:1])
        forest[key]=tree
        stats[key]=dict(leaves=dict(status),unresolved=incomplete,bounds=bounds)
        print("COVER",key,dict(status),"unresolved",len(incomplete),bounds,flush=True)
    tree_path=V/"results"/"micro-window-tree.json"
    tree_path.write_text(json.dumps(dict(a=edges,t=ts,q=[.028,.032],weights=weights,labels=LABELS,forest=forest),sort_keys=True,separators=(",",":"))+"\n")
    save("window-cover",dict(results=stats,tails="Fourth-mode low t: at most four light polarizations, all others y>=12 (second mass >=sqrt(.028)); high t gives C>0. Higher even modes: t<.01 excludes the density when m0<.01 eV and gives d<0 for m0>=.01 eV. Further details and independent algebra in paper.",normalized_circumference_parameter=[.01,4.],solar_fraction=[.028,.032],lightest_to_heaviest=[0,1],cache_size=node.cache_info().currsize))


if __name__=="__main__":main()
