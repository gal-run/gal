"""Independent scalar calculation in canonical quadratures, using a Gaussian trace.

The two real components of the complex mode propagate with the same symplectic
matrix. We compare vacuum-subtracted coherent-state overlaps on a common
canonical coordinate chart, independently integrating scale-factor and conformal
time backgrounds. No tangent variables or C++ action quadratures are reused.
"""
import json
from math import ceil, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

from cold_charge_field import native


def overlap(Wn,Wp,qn,pn,qp,pp):
    # Vacuum normalizations and determinants cancel in this displacement-only ratio.
    wm=np.conjugate(Wn)
    return (-(wm*qn**2+Wp*qp**2)/2+0.5j*(pn*qn-pp*qp)
            +(wm*qn+Wp*qp+1j*(pp-pn))**2/(2*(wm+Wp)))


def run(cfg,binary,ratio,e,L,x,number_detector=None):
    a0=.35;B,C,K,R=[cfg[k] for k in ("baryons","cold","curvature","radiation")]
    H=sqrt(R/a0**4+(B+C)/a0**3-K/a0**2+L);m=ratio*H
    dq=(1+e)/sqrt(1+e*e);dp=(1-e)/sqrt(1+e*e);Q=dq*dp
    def density(a,S,l):
        s,b,c,d=S
        xx=(dq*dq*s*s+dp*dp*b*b)/a0**3
        yy=(dq*dq*c*c+dp*dp*d*d)*a0**3
        return np.sqrt(R+B*a-K*a*a+l*a**4+C*.5*(yy/a**2+a**4*xx))
    def generator(a,S):
        s,b,c,d=S
        k=m*a0**3/a**2;g=m*a**4/a0**3
        return np.array([k*c,k*d,-g*s,-g*b])
    unit=[1.,0.,0.,1.]
    def by_scale(a,v):
        S=v[:4];f=density(a,S,L)
        return [*generator(a,S)/f,1/f]
    opts={"method":"DOP853","rtol":1.3e-13,"atol":1.8e-14}
    if x is None:
        depth=solve_ivp(by_scale,(a0,1.),[*unit,0.],**opts)
        assert depth.success
        T=depth.y[-1,-1]
    else:T=x/(m*a0)
    n=max(110,ceil(4.5*m*T))
    nodes,weights=roots_legendre(n);u=(1+nodes)*T/2
    w=weights*T/2;r=T-u;dK=np.sqrt(K);Srad=np.sin(dK*r)/dK
    area=Srad*Srad;kr2=K*r*r
    vol=np.where(kr2<.001,r**3*(1/3-kr2/15+2*kr2**2/315-kr2**3/2835),
                 (r-Srad*np.cos(dK*r))/(2*K))
    def shoot(l):
        astart=brentq(lambda a:density(a,unit,l)**2/a**4-H**2,a0*.98,a0*1.02,xtol=5e-16)
        def by_time(t,y):
            a=y[0];S=y[1:]
            return np.r_[density(a,S,l),generator(a,S)]
        fit=solve_ivp(by_time,(0,T),[astart,*unit],t_eval=u,**opts)
        assert fit.success
        a,s,b,c,d=fit.y
        width=(d-1j*c)/(s+1j*b)
        qs=np.array([dq*s,dp*b]);ps=np.array([dq*c,dp*d])
        X=qs[0]+1j*qs[1]
        kinetic=(ps[0]**2+ps[1]**2)*a0**3/a**2
        potential=(qs[0]**2+qs[1]**2)*a**4/a0**3
        pressure=(kinetic-potential)/2
        return a,width,qs,ps,X,pressure,float(np.max(abs(s*d-b*c-1)))
    ref=native(binary,m,e,L,a0,cfg,max(3000,ceil(130*m)),True,window=x)
    if number_detector is not None:
        return number_detector(m,a0,L,T,w,vol,area,shoot,ref)
    charge_ref=ref["angular_face"]/ref["world_tangent"]
    inclusive_ref=ref["face"]/ref["world_tangent"]
    def estimate(h):
        am,wn,qn,pn,Xn,prn,dm=shoot(L-h/2)
        ap,wp,qp,pp,Xp,prp,dpd=shoot(L+h/2)
        wscale=float(w@(vol*(ap-am)/h))
        phi=overlap(wn,wp,qn,pn,qp,pp).sum(axis=0).imag
        phase=float(w@(area*phi))/(h*m)
        zero=float(np.max(abs(overlap(wn,wn,qn,pn,qn,pn))))
        pressure=float(w@(vol*(prp-prn)/h))
        zeta_q=float(w@(area*np.angle(Xp/Xn)))*Q/(h*m*wscale)
        return [(pressure-phase)/wscale,zeta_q,abs(phase-ref["metric"])/wscale,
                abs(wscale/ref["world_tangent"]-1),max(dm,dpd),zero]
    h=min(.00012,.004/m)
    one=estimate(h);two=estimate(h/2)
    # Finite-step stability and two independent action derivatives.
    inc,charge,metric,den,sym,equal=two
    error=max(abs(inc-inclusive_ref),abs(charge-charge_ref))
    change=max(abs(one[i]-two[i]) for i in range(2))
    if max(error,metric,den,change)>2e-5 or sym>1e-9 or equal>8e-11:
        raise ValueError(("overlap mismatch",ratio,e,L,x,one,two,inc-inclusive_ref,charge-charge_ref))
    return dict(mass_per_initial_H=ratio,initial_counterrotation_ratio=e,vacuum=L,short_window=x,
                conformal_depth=T,gauss_legendre_nodes=n,centered_difference_spacing=h/2,
                overlap_inclusive=inc,independent_charge=charge,normalized_canonical_mismatch=error,
                metric_phase_mismatch=metric,dust_normalization_mismatch=den,symplectic_determinant_error=sym,
                equal_history_log_overlap=equal,spacing_halving_change=change)


def main(inputs,binary,target):
    cfg=json.loads(inputs.read_text())["background"]
    rows=[]
    for L in cfg["vacua"]:
        for ratio,e in ((4,0),(12,1/3),(36,-1/3)):
            rows.append(run(cfg,binary,ratio,e,L,None))
        for x in (.3,2.7,4.,8.):
            rows.append(run(cfg,binary,108,0,L,x))
    info=dict(cases=rows,count=len(rows),largest_normalized_mismatch=max(r["normalized_canonical_mismatch"] for r in rows),
              largest_metric_phase_mismatch=max(r["metric_phase_mismatch"] for r in rows),
              largest_equal_history_log_overlap=max(r["equal_history_log_overlap"] for r in rows),
              definition="Gaussian trace divided by the zero-displacement trace on the same two metrics")
    target.write_text(json.dumps(info,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("OVERLAP",json.dumps({k:v for k,v in info.items() if k!="cases"}))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
