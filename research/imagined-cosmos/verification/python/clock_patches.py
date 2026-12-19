"""Correlated dust-proper-time patch ensembles checked against finite-gradient evolution."""
from math import log1p,sqrt
import json

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad, trapezoid
from scipy.optimize import brentq
from scipy.special import ndtri
from scipy.stats import qmc
from clock_spatial import K,RADII,Z0,clock_solution
from transient_response import BASE,B,CFG,M,background

GL,WG=leggauss(14)


def bg(w,d):
    a1=1+d*np.expm1(w)
    inv=np.exp(-w)
    f=-np.sqrt(B*a1)*inv
    r=1-M+B*d*(1-inv)
    H=np.sqrt(M*a1**3+r)
    V=3*r-f*f/2
    grad=-H*f*(2.5+a1*inv/d)
    return f,H,V,grad,np.sqrt(B)/(np.sqrt(a1)*H)


def patch_map(initial,d,xi,steps=120):
    """Apply a fully nonlinear FLRW evolution to each finite correlated initial vector."""
    D,dH,X,Y=np.asarray(initial).T
    wi=log1p(xi);z0=xi*d;ai=1/(1+z0)
    fi,Hi,Vi,_,dpdw=bg(wi,d)
    offset=X/(d*dpdw)
    for i in range(5):
        mid=wi+offset[:,None]*(1+GL)/2
        diff=d*offset*np.sum(WG*bg(mid,d)[4],axis=1)/2-X
        offset-=diff/(d*bg(wi+offset,d)[4])
    assert np.max(abs(diff))<2e-11
    wf=wi+offset
    rho=3*M/ai**3*(1+D)
    v=fi+Y
    curv=ai**2*((rho+.5*v*v+bg(wf,d)[2])/3-(Hi+dH)**2)
    assert min(rho)>0
    age=quad(lambda z:1/((1+z)*background(z,d).H),0,z0,epsabs=1e-14)[0]
    # The logarithmic field coordinate is regular throughout the transition and tail.
    def deriv(s):
        a,w,p=s;f,H,V,g,Pw=bg(w,d)
        Hloc=np.sqrt((rho*(ai/a)**3+.5*p*p+V)/3-curv/a**2)
        return np.array([d*a*Hloc,p/Pw,d*(-3*Hloc*p-g)])
    state=np.array([np.full(len(D),ai),wf,v])
    h=age/(d*steps)
    for _ in range(steps):
        a=deriv(state);b=deriv(state+h*a/2);c=deriv(state+h*b/2);e=deriv(state+h*c)
        state+=h*(a+2*b+2*c+e)/6
    a,w,p=state;V=bg(w,d)[2]
    rr=rho*(ai/a)**3
    H2=(rr+.5*p*p+V)/3-curv/a**2
    return (rr+2*p*p-2*V)/(6*H2)


def modes(d,xi):
    mid,end=clock_solution(d,K,[xi*d,0.])
    b=background(xi*d,d)
    return np.array([mid["D"],-mid["P"]*b.H/3,b.f*mid["T"],b.f_t*mid["T"]+b.f*mid["Z"]]).T,end["q"]


def run():
    p=np.load(BASE/"inputs/transient-camb-spectrum.npz")
    k=p["k_h_Mpc"];lk=np.log(k);Delta=p["P30"]*k**3/(2*np.pi**2)*(1+Z0)**2
    redshifts=[]
    for d in (.001,.0003):
        q=lambda z:background(z,d).q
        zflip=brentq(q,0.,d)
        ch=CFG["c_km_s"]/CFG["background"]["H0_km_s_Mpc"]*quad(lambda z:1/background(z,d).H,0,zflip)[0]
        redshifts.append(dict(width=d,z_flip=zflip,today_comoving_light_distance_Mpc=ch))
    sample=[ndtri(qmc.Sobol(4,scramble=True,seed=s).random_base2(12)) for s in (1771,31627)]
    allrows=[]
    for d in (.001,.0003):
        for xi in (10.,5.):
            states,end=modes(d,xi)
            kk=np.log(k*CFG["c_km_s"]/100)
            regress=np.column_stack([np.interp(kk,np.log(K),c) for c in states.T])
            total=np.interp(kk,np.log(K),end)
            # Partial derivatives in physical initial variables. Central differences
            # about zero displacement are checked against the full finite-k transfer.
            scales=np.array([1.,1.,d,1.])*1e-5
            initial=np.vstack([np.diag(scales),-np.diag(scales),np.zeros(4)])
            qp=patch_map(initial,d,xi,steps=400)
            jac=(qp[:4]-qp[4:8])/(2*scales)
            assert abs(qp[-1]-.1)<3e-8
            for radius in RADII:
                power=Delta*np.exp(-(radius*k)**2)
                cov=trapezoid(power[:,None,None]*regress[:,:,None]*regress[:,None,:],x=lk,axis=0)
                s=np.sqrt(np.diag(cov));corr=cov/np.outer(s,s)
                ev,V=np.linalg.eigh(corr)
                assert min(ev)>-1e-10
                transform=(V*np.sqrt(np.maximum(ev,0))).T*s
                grads=regress@jac-total
                variance=trapezoid(power*total**2,x=lk)
                err=sqrt(trapezoid(power*grads**2,x=lk)/variance)
                ensembles=[]
                for kseed,normal in enumerate(sample):
                    initials=normal@transform
                    a=patch_map(initials,d,xi,steps=160)
                    if kseed==0:
                        b=patch_map(initials[::16],d,xi,steps=320)
                        err_t=float(max(abs(b-a[::16])))
                        assert err_t<1.5e-5,(d,xi,radius,err_t)
                    ensembles.append(dict(n=len(a),fraction_accelerating=float(np.mean(a<0)),
                        q_mean=float(np.mean(a)),q_std=float(np.std(a)),
                        percentiles=np.percentile(a,[2.5,16,50,84,97.5]).tolist()))
                allrows.append(dict(d=d,xi=xi,R_hinv_Mpc=radius,covariance=cov.tolist(),jacobian=jac.tolist(),
                    finite_k_linear_rms=sqrt(variance),rms_linear_difference_relative=err,
                    doubling_steps_q_error=err_t,ensembles=ensembles))
    return dict(rows=allrows,light_cone=redshifts,normal_draws="Two independent scrambled Sobol sets of 4096 four-dimensional Gaussian draws. The same draws pair comparisons between radii, epochs and widths.",
               limitation="Leading gradient evolution of smoothed initial conditions on equal dust-proper-time slices. Nonlinear spatial gradients and sub-resolution averaging are omitted.")
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
