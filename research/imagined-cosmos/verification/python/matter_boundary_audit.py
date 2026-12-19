"""Two independent coordinate reductions of an FLRW null-boundary action.

The regular reference fluid has L_m=p. The diagnostic uses the null density
sqrt(h) exp(sigma) (K_null + nu) specified in Shaw & Barrow, section III.A.
It compares the result with the published leading homogeneous kernel.
"""
from fractions import Fraction
import json
from math import sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.special import roots_legendre


def rule(n,end=1):
    x,w=roots_legendre(n)
    return (x+1)*end/2,w*end/2


def radial(r,k):
    """S_k, S'_k, integral of S_k^2, and f''/f' evaluated at r."""
    if k==0:
        return r,np.ones_like(r),r**3/3,np.zeros_like(r)
    d=sqrt(abs(k))
    if k>0:
        s,c,ratio=np.sin(d*r)/d,np.cos(d*r),d*np.tan(d*r/2)
    else:
        s,c,ratio=np.sinh(d*r)/d,np.cosh(d*r),-d*np.tanh(d*r/2)
    x=k*r*r
    series=r**3*(1/3-x/15+2*x*x/315-x**3/2835)
    volume=np.where(abs(x)<.001,series,(r-s*c)/(2*k))
    return s,c,volume,ratio


def f(k,q):
    if k==0:
        return q
    d=sqrt(abs(k))
    return 2*(np.tan(d*q/2) if k>0 else np.tanh(d*q/2))/d


def inverse(k,q):
    if k==0:
        return q
    d=sqrt(abs(k))
    return 2*(np.arctan(d*q/2) if k>0 else np.arctanh(d*q/2))/d


def synthetic(eta,v):
    return eta+v*eta**5,1+5*v*eta**4,20*v*eta**3


def comoving(k,v,n):
    eta,w=rule(n)
    r=1-eta
    a,ad,add=synthetic(eta,v)
    s,c,vol,_=radial(r,k)
    _,_,_,parameter=radial(2*eta-1,k)
    # On shell R/2 - Lambda + kappa p = R^chi_chi in the matter rest chart.
    bulk=(ad**2+a*add+2*k*a*a)*vol
    # Lie derivative of the area and inaffinity evaluated on the generator.
    face=a*a*(2*s*c+s*s*parameter)-3*a*ad*s*s
    reduced=a*a*(2*k*vol+s*s*parameter)
    published=a*a*k*(2*r**3/3+eta*r*r)
    return {key:float(w@val) for key,val in (
        ("raw_bulk",bulk),("raw_null",face),("raw_total",bulk+face),
        ("reduced",reduced),("published_leading_form",published))}


def null_chart(k,v,n):
    # Each slice has intrinsic angular radius C r. Compute its 4D Ricci
    # scalar as R/2=3 C^-3(C_tt-C_rr-2 C_r/r) with four independent metric
    # derivatives built from P=t+r,Q=t-r, where eta=(g(P)+g(Q))/2.
    upper=f(k,1.0)
    t,wt=rule(n,upper)
    s,ws=rule(n)
    tau=t[:,None]
    r=(upper-tau)*s
    def metric(tau,r):
        p,q=tau+r,tau-r
        gp,gq=1/(1+k*p*p/4),1/(1+k*q*q/4)
        eta=(inverse(k,p)+inverse(k,q))/2
        a,ad,add=synthetic(eta,v)
        hc=ad/a
        hp=add/a-hc**2
        C=a*np.sqrt(gp*gq)
        dp=hc*gp/2-k*p*gp/4
        dq=hc*gq/2-k*q*gq/4
        cpq_over_c=dp*dq+hp*gp*gq/4
        return a,hc,hp,C,dp,dq,cpq_over_c
    a,h,hp,C,dp,dq,cpq=metric(tau,r)
    geometric=3*C**2*(4*cpq*r*r-2*(dp-dq)*r)
    pressure_minus_lambda=-(2*hp+h*h+k)/a**2
    bulk=float(wt@((upper-t)*( (geometric+C**4*r*r*pressure_minus_lambda)@ws)))
    r=upper-t
    _,_,_,C,_,dq,_=metric(t,r)
    face=float(wt@(C**2*(2*r-6*r*r*dq)))
    regulator=[]
    for eps in [1e-3,1e-4,1e-5]:
        r=(upper-eps)*s
        _,_,_,C,dp,dq,_=metric(eps,r)
        cap=abs((upper-eps)*(ws@(C**2*r*r*(dp+dq))))
        radius=upper-eps
        _,_,_,C,_,_,_=metric(eps,radius)
        corner=float(C**2*radius**2*abs(np.log(C)))
        regulator.append({"initial_conformal_time":eps,"absolute_York_per_4pi":float(cap),
                          "area_times_absolute_log_lapse":corner})
    return {"raw_bulk":bulk,"raw_null":face,"raw_total":bulk+face,"cap_regulator":regulator}


def main(dest):
    controls=[]
    for v in (0,.2,-.05):
        for k in (0.0,0.035,-0.035):
            c=comoving(k,v,72)
            d=null_chart(k,v,64)
            d_fine=null_chart(k,v,104)
            scale=abs(c["raw_bulk"])+abs(c["raw_null"])
            assert scale>0
            integration_err=abs(c["raw_total"]-c["reduced"])/scale
            coordinate_err=abs(c["raw_total"]-d_fine["raw_total"])/scale
            # The split into bulk and boundary also agrees between charts.
            split=max(abs(c[key]-d_fine[key]) for key in ("raw_bulk","raw_null"))/scale
            resolution=abs(d["raw_total"]-d_fine["raw_total"])/scale
            assert max(integration_err,coordinate_err,split,resolution)<2e-10
            caps=d_fine["cap_regulator"]
            assert caps[-1]["absolute_York_per_4pi"]<.012*caps[0]["absolute_York_per_4pi"]
            assert caps[-1]["area_times_absolute_log_lapse"]<.0003*caps[0]["area_times_absolute_log_lapse"]
            controls.append({"coefficient_v":v,"curvature":k,"comoving":c,"null_chart":d_fine,
                             "coordinate_error_over_bulk_plus_abs_null":coordinate_err,
                             "split_bulk_face_error":split,"resolution_relative_error":resolution,
                             "integration_by_parts_relative_error":integration_err})
    tests=[]
    for v in (0.,.2,-.05):
        eta,w=rule(96)
        r=1-eta
        a=synthetic(eta,v)[0]
        direct=float(w@(a*a*(r**3/6+eta*r*r/2)))
        published=float(w@(a*a*(2*r**3/3+eta*r*r)))
        slopes=[]
        for step in [.02,.002,.0002]:
            plus=null_chart(step,v,80)["raw_total"]
            minus=null_chart(-step,v,80)["raw_total"]
            slopes.append((plus-minus)/(2*step))
        assert abs(slopes[-1]/direct-1)<1e-7
        tests.append({"coefficient_v":v,"small_K_slope_from_two_dimensional_action":slopes,
                      "linear_slope_reduced":direct,"linear_slope_published":published,
                      "ratio":direct/published})
    assert abs(tests[0]["linear_slope_reduced"]-float(Fraction(1,90)))<1e-13
    assert abs(tests[0]["linear_slope_published"]-float(Fraction(1,36)))<1e-13
    r=np.linspace(0.01,1.,51)
    area_errors=[]
    for k in (.035,-.035):
        s=radial(r,k)[0]
        rr=f(k,r)
        fp=1+k*rr**2/4
        area_errors.append(float(np.max(abs(s*fp/rr-1))))
    assert max(area_errors)<1e-14
    dest.write_text(json.dumps({"prior_expectation":"A possible first-order mismatch was stated before the audit.",
        "controls":controls,"small_curvature_slopes":tests,"initial_conformal_radius_max_error":max(area_errors),
        "reference":"On-shell pressure reference; fixed null chart normalization f(0)=0 and f'(0)=1, past endpoint, regular initial data, unit ordinary conformal depth.",
        "scope":"Two coordinate calculations of the explicitly stated Einstein-Hilbert plus null surface functional. Boundary-state terms beyond the stated regular reference, corrections to homogeneous spacetime, and an independent external derivation remain open."},indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
