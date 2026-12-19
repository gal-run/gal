"""Global lower bound on the potential and a finite-distance singularity test for reflected shots."""
from math import exp,sqrt
import numpy as np
from scipy.integrate import solve_ivp
from micro_thermal import read,save
from micro_neutrino import masses,osc
from window_finite import Well
from window_moments import Q, B0, combine, jets, interval


def lower_bound(w):
    # Covers a neighborhood of each input. Absolute masses equal to zero are exact.
    m=[interval(v*(1-1e-9),v*(1+1e-9)) for v in w.m]
    h=interval(w.h0*(1-1e-9),w.h0*(1+1e-9));rho=Q(str(w.rho))
    mom=combine([jets(v/h) for v in m],list(map(int,w.g)))
    norm=(4*mom[0]+mom[1])/2
    assert norm>0 and norm.contains(Q(str(w.norm)))
    src=rho/h**4
    # x here is h/h0. The high tail has C>0 and the low tail uses C>=-4B0.
    low=Q(".05");large=4*max(float(t.upper()) for t in m)/float(h.lower())+1.
    assert 6*(B0-Q(".25")**2/24)>4*B0 and max(m)/(h*Q(str(large)))<Q(".25")
    lower=(-4*B0*low**6/norm).lower()
    xs=np.geomspace(.05,large,450)
    for lo,hi in zip(xs,xs[1:]):
        p=interval(lo,hi)
        # B increases with h, so both endpoints bracket every finite pressure.
        a=[jets(v/(h*p)) for v in m]
        c=combine(a,list(map(int,w.g)))[0]
        bound=(p**2*(src+p**4*c)/norm).lower()
        if bound<lower:lower=bound
    B=float(-lower)+1e-8;assert B>0
    return B


def extension(w,amp,B,direct=False):
    eps=1e-5;U,F=w.potential(amp,direct)
    def rhs(t,q):
        a,p,x,v=q;u,g=w.potential(x,direct)
        return [p,-a*(u+v*v/2),v,-2*p*v/a+g]
    def trap(t,q):
        a,p,x,v=q;u,_=w.potential(x,direct)
        return max(p,2*B-(v*v/2-u))
    trap.direction=-1;trap.terminal=True
    def field(t,q):return min(2.15-q[2],q[2]+9.4)
    field.direction=-1;field.terminal=True
    y0=[eps-U*eps**3/6,1-U*eps*eps/2,amp+F*eps*eps/6,F*eps/3]
    sol=solve_ivp(rhs,(eps,30000),y0,method="DOP853" if not direct else "RK45",
           atol=1e-12 if not direct else 6e-12,rtol=2e-10 if not direct else 4e-10,
           events=(trap,field),max_step=2.0 if not direct else 4.)
    assert sol.success,sol.message
    t=sol.t[-1];a,p,x,v=sol.y[:,-1];u,_=w.potential(x,direct);E=v*v/2-u
    result="trapped" if len(sol.t_events[0]) else ("field cutoff" if len(sol.t_events[1]) else "proper-distance cutoff")
    deficit=p*p-1-a*a*E
    if result=="trapped":assert p < -1 and E>B and abs(deficit)<2e-6*max(1.,p*p)
    return dict(classification=result,time=t,radius=a,ap=p,field=x,velocity=v,E=E,ricci=v*v+6*u,
                remaining_distance_upper=a if result=="trapped" else None,constraint=deficit)


def main():
    finite=read("results","micro-window-finite");out=[]
    for r in finite["cases"]:
        if not r.get("solutions"):continue
        o=r["order"];g=np.array([2 if u=="M" else 4 for u in r["sector"]]);m=masses(o,osc["solar"]["d21"],abs(osc[o]["d32"]))
        w=Well(m,g,finite["reference"]);B=lower_bound(w)
        for sol in r["solutions"]:
            fast=extension(w,sol["amp"],B);ind=extension(w,sol["amp"],B,True)
            assert fast["classification"]==ind["classification"] and abs(fast["time"]-ind["time"])<.002*max(1.,ind["time"]),(fast,ind)
            out.append(dict(order=o,sector=r["sector"],amp=sol["amp"],minus_V_lower_bound=B,first=fast,independent=ind))
            print("PARENT",o,r["sector"],sol["amp"],B,ind["classification"],ind["time"],ind["remaining_distance_upper"],flush=True)
    save("window-cap",dict(rows=out,euclidean= "Two independently integrated continuations per finite-amplitude shot. With V>=-B, a'<0 and E>B imply a'<=-1; a^4(E-B) grows, and the Ricci scalar is at least 2(E-B)-6B. A trapped section must develop a curvature singularity in finite remaining proper distance. ODE trajectories are numerical; the implication from the criterion is analytic."))


if __name__=="__main__":main()
