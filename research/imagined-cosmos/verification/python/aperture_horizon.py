"""A pair of smooth canonical scalar cosmologies with identical pasts and different horizons.

Set reduced Planck mass, H(today), a(today) and c to unity. The canonical
scalar equations are evolved independently in cosmic time on the reconstructed
potential, then compared at the same scale factor.
"""
import argparse
import json
from math import exp, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import expit


def profile(n,branch):
    if branch=="eternal" or n<=0:
        return .5,0.
    if n>=1:
        return 1.5,0.
    step=expit(-1/n+1/(1-n))
    return .5+step,step*(1-step)*(1/n**2+1/(1-n)**2)


def run_model(branch):
    def e(n):return profile(n,branch)[0]
    def Ephi(n,y):return [e(n),sqrt(2*e(n))]
    tab=solve_ivp(Ephi,[0,1],[0,0],dense_output=True,method="DOP853",rtol=3e-13,atol=2e-15,max_step=.02)
    assert tab.success
    I1,phi1=tab.y[:,-1]
    assert abs(I1-(.5 if branch=="eternal" else 1))<3e-13
    def bg(n):
        if n<=0:return .5*n,n
        if n>=1:return I1+e(1)*(n-1),phi1+sqrt(2*e(1))*(n-1)
        return tab.sol(n)
    def inv(f):
        if f<=0:return f
        if f>=phi1:return 1+(f-phi1)/sqrt(2*e(1))
        return brentq(lambda n:bg(n)[1]-f,0,1,xtol=5e-15)
    def deriv(t,y):
        n,f,vel,chi=y
        x=inv(f);I,_=bg(x);Hparam=exp(-I);eps,deps=profile(x,branch)
        v=Hparam**2*(3-eps)
        dv=Hparam**2*(-2*eps*(3-eps)-deps)/sqrt(2*eps)
        H=sqrt((vel*vel/2+v)/3)
        return [H,vel,-3*H*vel-dv,exp(-n)]
    # Primitive for the conformal and cosmic time in the expansion history;
    # evaluate using independent adaptive quadrature without the scalar ODE.
    def quadr(n,light):
        fn=lambda x:exp(bg(x)[0]-(x if light else 0))
        return quad(fn,0,n,points=[x for x in (0.,1.) if 0<x<n],epsabs=3e-12)[0]
    stops=[.20,.65,1.,1.5,2.,4.,6.]
    times=[quadr(n,False) for n in stops]
    sol=solve_ivp(deriv,(0,times[-1]),[0.,0.,1.,0.],t_eval=times,method="DOP853",rtol=5e-12,atol=4e-14)
    assert sol.success
    rows=[]
    for (n,t,(nr,fr,vel,eta)) in zip(stops,times,sol.y.T):
        I,phi=bg(n);H=exp(-I);eps=e(n);distance=quadr(n,True)
        errors=[abs(nr-n),abs(fr-phi),abs(vel/H-sqrt(2*eps)),abs(eta-distance)/max(1,distance)]
        assert max(errors)<2e-8
        rows.append(dict(log_scale=n,cosmic_time=t,H=H,phi=phi,w=-1+2*eps/3,
                         conformal_distance=distance,cosmic_ode_distance=eta,max_check_error=max(errors)))
    # Tail from N=1, expressed in terms of y=exp((N-1)/2).
    coefficient=2*exp(I1-1)
    for n in (1.,2.,6.,10.):
        y=exp((n-1)/2)
        predicted=quadr(1,True)+coefficient*((1-1/y) if branch=="eternal" else (y-1))
        assert abs(predicted-quadr(n,True))<2e-10
    return dict(rows=rows,common_history=[dict(log_scale=n,H=exp(-.5*n),phi=n,tidal_acceleration=.5*exp(-n)) for n in (-4,-1,0)],
                dimensionless_future_reach=2. if branch=="eternal" else "unbounded",
                tail_coefficient=coefficient,tail_coordinate="y=exp((N-1)/2)",tail_switch_distance=quadr(1,True))


def run():
    a,b=run_model("eternal"),run_model("transition")
    assert a["common_history"]==b["common_history"]
    return dict(eternal=a,transition=b,scale="H0 is freely normalized to one; restoring units gives the finite horizon 2 c/H0. This construction does not predict dark energy density.",
                assumption="Canonical minimally coupled scalar in GR on infinite spatially flat slices. Distinct smooth potentials agree identically on all field values attained through today. The example is not a fit of either toy model to the actual universe.")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);a=p.parse_args()
    a.out.write_text(json.dumps(run(),indent=2)+"\n")
