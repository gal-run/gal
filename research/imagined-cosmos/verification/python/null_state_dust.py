"""Find the fixed-particle saddle and test its inverse with the unreduced action."""

import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sympy as sp

from matter_boundary_audit import f, radial
from null_state_geometry import interval

ETA, WT = interval(72,0,1)
R = 1-ETA


def state(k,d,L):
    def rhs(x,y):
        a,v,z,dz=y
        return v,2*d+2*L*a**3-k*a,dz,(6*L*a*a-k)*z+2*a**3
    sol=solve_ivp(rhs,(0,1),(0,1,0,0),method="DOP853",t_eval=ETA,
                  rtol=8e-14,atol=1e-15,max_step=.07)
    assert sol.success and np.min(sol.y[1])>0
    return sol.y


def variation(k,d,L,prescription="direct"):
    a,v,z,_=state(k,d,L)
    S,C,V,_=radial(R,k)
    if prescription=="direct":
        W=2*k*V+S*S*k*f(k,2*ETA-1)/2
    elif prescription=="leading":
        V=R**3/3
        W=k*(2*R**3/3+ETA*R**2)
    else:
        raise ValueError(prescription)
    return float(WT@(z*(2*a*W-12*d*V)))


def primitive(k,d,L):
    a,v,z,_=state(k,d,L)
    acc=2*d+2*L*a**3-k*a
    S,C,V,_=radial(R,k)
    gravity=3*a*acc+3*k*a*a-3*L*a**4
    radiation=np.ones_like(a)
    worlds=-12*d*a
    boundary=a*a*(2*S*C+S*S*k*f(k,2*ETA-1)/2)-3*a*v*S*S
    return float(WT@((gravity+radiation+worlds)*V+boundary))


def primitive_difference(k,d,L):
    def delta(h):
        return (primitive(k,d,L+h)-primitive(k,d,L-h))/(2*h)
    return (4*delta(.002)-delta(.004))/3


def analytic():
    x=sp.symbols("x")
    r=1-x
    W=x*r*r/2+r**3/6
    Wpub=x*r*r+2*r**3/3
    V=r**3/3
    # a=x + L x^5/10 + L^2 x^9/120 from the radiation equation.
    z=x**5/10
    zz=x**9/60
    integrate=lambda p:sp.integrate(p,(x,0,1))
    N=12*integrate(z*V)
    N1=12*integrate(zz*V)
    out={}
    for key,w in (("direct",W),("leading",Wpub)):
        D=2*integrate(x*z*w)
        D1=2*integrate((z*z+x*zz)*w)
        out[key]=dict(curvature_response=str(D),matter_response=str(-N),
                      ratio=str(N/D),ratio_derivative=str((N1*D-N*D1)/D**2))
    assert out["direct"]["ratio"]=="5/2" and out["direct"]["ratio_derivative"]=="-3/22"
    assert out["leading"]["ratio"]=="10/9"
    return out


def main(dest):
    coeff=analytic()
    roots=[]
    for L in (-.12,0.,.12):
        for d in (.02,.002,.0002,.00002):
            for name in ("direct","leading"):
                k=brentq(lambda v:variation(v,d,L,name),.3*d,4*d,xtol=5e-15)
                roots.append(dict(vacuum=L,dust=d,prescription=name,k=k,ratio=k/d))
    def extrapolate(L,name):
        ratios=[x["ratio"] for x in roots if x["vacuum"]==L and x["prescription"]==name]
        return (10*ratios[-1]-ratios[-2])/9
    for name in coeff:
        exact=float(sp.Rational(coeff[name]["ratio"]))
        assert abs(extrapolate(0.,name)-exact)<4e-8
    def limiting_ratio(L,name):
        a,v,z,_=state(0.,0.,L)
        w=(R**3/6+ETA*R**2/2) if name=="direct" else (2*R**3/3+ETA*R**2)
        return 12*float(WT@(z*R**3/3))/(2*float(WT@(a*z*w)))
    h=.002
    derivatives={}
    for name in coeff:
        def diff(h):
            return (limiting_ratio(h,name)-limiting_ratio(-h,name))/(2*h)
        derivatives[name]=(4*diff(h/2)-diff(h))/3
        assert abs(derivatives[name]-float(sp.Rational(coeff[name]["ratio_derivative"])))<1e-9
    d=.02
    held_L=.13
    # Generate the synthetic curvature using an independently differenced
    # unreduced off-stationary action, then infer L from the tangent equation.
    observed_k=brentq(lambda v:primitive_difference(v,d,held_L),.6*d,3.8*d,xtol=3e-11)
    recovered=brentq(lambda v:variation(observed_k,d,v),-.15,.4,xtol=2e-12)
    assert abs(recovered-held_L)<3e-6,(recovered,held_L)
    probes=[]
    for k in [.6*d,observed_k,3.8*d]:
        exact=variation(k,d,held_L)
        direct=primitive_difference(k,d,held_L)
        assert abs(exact-direct)<4e-11
        probes.append(dict(k=k,tangent=exact,unreduced=direct))
    curvature_grid=np.linspace(.4,3.9,41)
    dust_curve=[dict(k_over_d=float(u),direct=variation(u*d,d,held_L),
                     leading=variation(u*d,d,held_L,"leading")) for u in curvature_grid]
    radiation_curve=[dict(vacuum=float(L),negative=variation(-.05,0.,L),
                          flat=variation(0.,0.,L),positive=variation(.05,0.,L))
                     for L in np.linspace(-.6,.8,37)]
    c0=limiting_ratio(0.,"direct")
    c1=limiting_ratio(.1,"direct")
    sigma=abs(c1-c0)/3
    precision=dict(vacuum_pair=[0.,.1],limiting_ratios=[c0,c1],
                   three_sigma_max_absolute_error_in_k_over_d=sigma,
                   fractional_error_relative_to_zero_vacuum_ratio=sigma/c0,
                   assumptions="Dilute limit, other inputs fixed, Gaussian error on k/d.")
    dest.write_text(json.dumps(dict(conditional_precision=precision,figure=dict(fixed_dust=d,fixed_dust_vacuum=held_L,
        radiation_K_magnitude=.05,radiation_curve=radiation_curve,dust_curve=dust_curve),normalization="k=K T^2, d=mT/s, lambda=(Lambda/3)s^2 T^4, fixed positive particle mass and early charge",
        dilute_limit=coeff,finite_dust=roots,limiting_ratio_derivative_numerical=derivatives,
        synthetic_inverse=dict(held_d=d,generating_lambda=held_L,generated_k=observed_k,
             recovered_lambda=recovered,checks=probes),
        scope="Local saddle branch in a radiation-dominated scalar plus fixed-worldline dust universe. Cosmological data are unused."),
        indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
