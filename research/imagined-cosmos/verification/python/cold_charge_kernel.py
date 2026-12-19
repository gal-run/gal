"""Signed time density of the scalar response on static and expanding light cones."""
import json
from math import ceil, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.constants import physical_constants
from scipy.integrate import quad, simpson, solve_ivp
from scipy.optimize import brentq

from cold_charge_field import native


def flat_checks():
    rows=[]
    for m in (2.,6.,20.):
        profiles={"constant":lambda s:1.,"rising":lambda s:.01+s**4,
                  "late narrow":lambda s:np.exp(-((1-s)/.035)**2)}
        for name,z in profiles.items():
            moment=lambda n:quad(lambda s:z(s)*(1-s)**n,0,1,epsabs=1e-17)[0]
            t2=moment(3)/moment(1)
            def K(y):
                if abs(y)<.012:return -2+3*y*y/5-2*y**4/35+y**6/315
                return 1-4.5/y**2*(1-np.sinc(2*y/np.pi))
            k=quad(lambda s:(1-s)**3*z(s)*K(m*(1-s)),0,1,epsabs=1e-17)[0]/moment(3)
            # Direct canonical perturbation for an externally prescribed change in a.
            def rhs(s,h):
                X,Y,dx,dy,area=h
                return [m*Y,-m*X,m*(dy-2*z(s)*Y),-m*(dx+4*z(s)*X),
                        (1-s)**2*np.real(np.conjugate(Y)*dx)/m]
            fit=solve_ivp(rhs,(0,1),[1+0j,1j,0,0,0],method="DOP853",atol=1e-16,rtol=1e-13)
            actual=fit.y[-1,-1].real*3/moment(3)
            lb=1-9/(m*m*t2)
            assert fit.success and abs(actual-k)<1e-7 and lb-1e-10<=k<=1+1e-10
            rows.append(dict(mass_times_depth=m,profile=name,mass_times_effective_depth=m*sqrt(t2),
                             lower_bound=lb,integrated_response=k,forward_mode_error=abs(actual-k)))
    return rows


def radial(r,K):
    b=sqrt(K);s=np.sin(b*r)/b
    x=K*r*r
    v=np.where(x<.001,r**3*(1/3-x/15+2*x*x/315-x**3/2835),(r-s*np.cos(b*r))/(2*K))
    return s*s,v


def expanding(cfg,binary,ratio,e,L):
    cut=.35; B,C,R,K=[cfg[k] for k in ("baryons","cold","radiation","curvature")]
    H=sqrt(R/cut**4+(B+C)/cut**3-K/cut**2+L);m=ratio*H
    x0=(1+e)/(cut**1.5*sqrt(1+e*e));p0=(1-e)*cut**1.5/sqrt(1+e*e)
    z0=1/(4*R/cut**5+3*B/cut**4-2*K/cut**3+3*C*p0**2/cut**7)
    y0=[cut,x0,0.,0.,p0,z0,0.,0.,0.,0.]
    Q=x0*p0
    def evolve(t,y):
        a,xx,xi,px,pi,z,tx,ti,ux,ui=y
        rho_x=xx*xx+xi*xi;rho_y=px*px+pi*pi;a2=a*a;a3=a2*a;a4=a2*a2
        ay=np.sqrt(R+B*a-K*a2+L*a4+C*.5*(rho_y/a2+a4*rho_x))
        dF=B-2*K*a+4*L*a3+C*(-rho_y/a3+2*a3*rho_x)
        az=(a4+dF*z+C*((px*ux+pi*ui)/a2+a4*(xx*tx+xi*ti)))/(2*ay)
        return [ay,m*px/a2,m*pi/a2,-m*a4*xx,-m*a4*xi,az,
                m*(ux/a2-2*px*z/a3),m*(ui/a2-2*pi*z/a3),-m*(a4*tx+4*a3*xx*z),-m*(a4*ti+4*a3*xi*z)]
    def stop(t,y):return y[0]-1.
    stop.terminal=True
    common={"method":"DOP853","rtol":1.5e-12,"atol":1e-14,"dense_output":True}
    fwd=solve_ivp(evolve,(0,5),y0,events=stop,**common)
    assert fwd.success and len(fwd.t_events[0])==1
    T=fwd.t_events[0][0]
    def adjoint(t,y):
        a,x,xi,p,pi=fwd.sol(t)[:5];area=radial(T-t,K)[0];norm=x*x+xi*xi
        # For each observable there is one final readout per real scalar component.
        b=area/m*np.array([[p,pi],[-Q*xi/norm,Q*x/norm]])
        la=y.reshape(2,2,2);dl=np.empty_like(la)
        dl[:,0,:]=m*a**4*la[:,1,:]-b
        dl[:,1,:]=-m/a**2*la[:,0,:]
        return dl.flatten()
    adj=solve_ivp(adjoint,(T,0),np.zeros(8),**common)
    assert adj.success
    def integrate(n):
        t=np.linspace(0,T,n+1)
        a,x,xi,p,pi,z=fwd.sol(t)[:6]
        assert z.min()>0
        v=radial(T-t,K)[1]
        la=adj.sol(t).reshape(2,2,2,-1)
        forcing0=(-2*m/a**3)*np.array([p,pi])
        forcing1=(-4*m*a**3)*np.array([x,xi])
        density=np.sum(la[:,0]*forcing0+la[:,1]*forcing1,axis=1)*z
        denom=simpson(v*z,x=t)
        positive=simpson(np.maximum(density,0),x=t)/denom
        negative=simpson(np.maximum(-density,0),x=t)/denom
        return positive,negative
    n=max(12000,ceil(240*m*T/2)*2)
    p1,n1=integrate(n);p2,n2=integrate(2*n)
    native_result=native(binary,m,e,L,cut,cfg,max(3000,ceil(130*m)),True)
    baseline=np.array([native_result[k]/native_result["world_tangent"] for k in ("face","angular_face")])
    err=float(np.max(abs(p2-n2-baseline)))
    quadr=float(max(np.max(abs(p2-p1)),np.max(abs(n2-n1))))
    relative=float(np.max(abs(n1-n2)/np.maximum(n2,1e-30)))
    if err>2e-6 or quadr>1e-6 or relative>.015 or np.any(n2<=0):
        raise ValueError(("signed kernel check",ratio,e,L,err,quadr,relative,n2))
    entries={}
    for j,key in enumerate(("inclusive","net_charge")):
        pos=float(p2[j]);neg=float(n2[j])
        entries[key]={"positive":pos,"negative_magnitude":neg,"signed":pos-neg,
                      "critical_max_over_min_weight":pos/neg,
                      "critical_symmetric_fraction":(pos-neg)/(pos+neg)}
    return dict(vacuum=L,initial_counterrotation_ratio=e,mass_per_initial_H=ratio,
                mass=m,depth=T,quadrature_panels=2*n,results=entries,
                signed_mismatch=err,absolute_mesh_change=quadr,relative_negative_weight_mesh_change=relative)


def main(inputs,binary,target):
    cfg=json.loads(inputs.read_text())["background"]
    flat=flat_checks()
    rows=[]
    for L in cfg["vacua"]:
        for ratio,es in ((4,(0,)),(36,(0,1/3,-1/3)),(108,(0,1/3,-1/3))):
            for e in es:rows.append(expanding(cfg,binary,ratio,e,L))
    root=brentq(lambda x:1-9/x**2+9*np.sin(x)**2/x**4,2,3)
    hbar=physical_constants["reduced Planck constant in eV s"][0]
    limit=2e-21;days=root*hbar/limit/86400
    all_ratios={k:{str(r):[min(v["results"][k]["critical_max_over_min_weight"] for v in rows if v["mass_per_initial_H"]==r),
                           max(v["results"][k]["critical_max_over_min_weight"] for v in rows if v["mass_per_initial_H"]==r)]
                   for r in (4,36,108)} for k in ("net_charge","inclusive")}
    doc=dict(cases=rows,count=len(rows),static_profiles=flat,critical_ratios=all_ratios,
             maximum_signed_mismatch=max(v["signed_mismatch"] for v in rows),
             maximum_relative_negative_weight_mesh_change=max(v["relative_negative_weight_mesh_change"] for v in rows),
             dimensional_example={"model":"published all-fuzzy-dark-matter analysis, conservative combined 2-sigma limit",
                                  "source":"https://doi.org/10.1103/PhysRevLett.119.031302",
                                  "input_mass_floor_eV":limit,"hbar_eV_second":hbar,"static_crossing_days_upper":days})
    target.write_text(json.dumps(doc,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("KERNEL",json.dumps({k:v for k,v in doc.items() if k not in ("cases","static_profiles")}),flush=True)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
