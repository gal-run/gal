"""Compare causal finite-time curvature measurements with the normal-mode prediction."""
import argparse
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import solve_ivp
from scipy.linalg import eigh


def grid(n):
    faces=np.linspace(0,1,n+1)
    r=(faces[1:]+faces[:-1])/2
    volume=np.diff(faces**3)/3
    off=n*faces[1:-1]**2*(1-faces[1:-1]**2)
    stiffness=np.diag(np.r_[0.,off]+np.r_[off,0.])-np.diag(off,1)-np.diag(off,-1)
    return r,volume,1-r*r,stiffness


def ramp(t,turn,kind):
    if kind=="step" or t>=turn:
        return 1.,0.
    a=t/turn
    if kind=="linear":
        return a,1/turn
    return a-np.sin(2*np.pi*a)/(2*np.pi),(1-np.cos(2*np.pi*a))/turn


def mode_fraction(lam,T,turn,kind):
    if kind=="step":
        return 1-np.sinc(np.sqrt(lam)*T/(2*np.pi))**2,1.
    # Mixture of delayed step responses. Normalize by the measured input exposure.
    x,v=leggauss(100);end=min(T,turn);times=(1+x)*end/2
    weights=v*end/2*np.array([ramp(t,turn,kind)[1] for t in times])*(1-times/T)**2
    modal=1-np.sinc(np.sqrt(lam[:,None])*(T-times)/(2*np.pi))**2
    return (modal@weights)/sum(weights),sum(weights)


def compare(s,T,kind,profile):
    r,v,A,L=grid(36)
    source=np.exp(-r*r/.075)
    if profile=="compensated":
        source=source-2.3*np.exp(-r*r/.018)
    norm=v@source**2
    mat=L+np.diag(s*v);a=np.sqrt(A/v)
    lam,U=eigh(a[:,None]*mat*a)
    assert min(lam)>0
    F=U.T@(np.sqrt(A*v)*source)
    turn=.55*T
    frac,exp=mode_fraction(lam,T,turn,kind)
    predicted=(F**2/lam)@frac/norm
    steady=sum(F**2/lam)/norm
    n=len(r)
    def evolve(t,y):
        q=ramp(t,turn,kind)[0]
        return np.r_[y[n:2*n],A*(q*source-(mat@y[:n])/v),
                     2*(T-t)/T**2*(v*source)@y[:n]/norm,
                     2*(T-t)/T**2*q]
    sol=solve_ivp(evolve,(0,T),np.zeros(2*n+2),rtol=2e-10,atol=3e-13,
                  method="DOP853",max_step=T/59)
    assert sol.success
    observed=sol.y[-2,-1]/sol.y[-1,-1]
    assert abs(observed-predicted)<1e-8 and abs(sol.y[-1,-1]-exp)<1e-8
    # Independent local R+alpha R² trace action; normalized uniform response = 1.
    assert 0<=s*observed<=s*steady+1e-9 and s*steady<=1+1e-11
    return dict(s_over_K=s,time_in_Hubble_units=T,turn_on=kind,profile=profile,
                finite_time_Z=s*observed,spectral_Z=s*predicted,static_Z=s*steady,vacuum_Z=1.,
                input_exposure=exp,stable_modal_fraction=[float(min(frac)),float(max(frac))],
                discrepancy=float(abs(s*(observed-predicted))))


def run():
    rows=[compare(s,T,kind,profile) for s,T in ((.03,.6),(1.,1.7),(20.,2.3))
          for kind in ("step","linear","smooth") for profile in ("gaussian","compensated")]
    phase=1.5*np.pi
    box=1-np.sin(phase)/phase
    triangle=1-np.sinc(phase/(2*np.pi))**2
    # The same free initial displacement enters both source-on and source-off records.
    free=4*(np.sinc(phase/(2*np.pi))**2)
    assert box>1 and triangle<1<triangle+free
    return dict(cases=rows,control=dict(phase=phase,uniform_window=box,triangular_window=triangle,
               with_initial_displacement=triangle+free,paired_initial_state_subtraction=triangle),
               scope="Linear retarded solution with a static background, positive spectral weights and the same spatial source and detector. The two temporal records must have the same initial state for paired cancellation.")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path)
    a=p.parse_args();a.out.write_text(json.dumps(run(),indent=2)+"\n")
