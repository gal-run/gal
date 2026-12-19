"""Certify the complete normalized bounce branch and an exact local counterexample."""
import json
import numpy as np
import sympy as s
from scipy.optimize import brentq
from pathlib import Path

def solve():
    n=s.symbols("n",positive=True)
    a,b,c,d=s.symbols("A B C D",positive=True)
    R=c-d/n+a*n**2+(-a+b-c+d)*n**3-b*n**4
    rho=R.subs({a:1,b:1,c:1,d:s.Rational(1,10)})
    def isolate(f):
        p=s.Poly(s.fraction(s.cancel(f))[0],n)
        return [(float((l+r)/2),str(l),str(r)) for (l,r),m in p.intervals(eps=s.Rational(1,10**22)) if 0<l<=r<=1]
    outer=isolate(rho)[0][0];peak=isolate(s.diff(rho,n))[0][0]
    fn=s.lambdify(n,rho);dn=s.lambdify(n,rho.diff(n));ddn=s.lambdify(n,rho.diff(n,2))
    assert abs(brentq(fn,.01,.5)-outer)<1e-12 and abs(brentq(dn,.2,.99)-peak)<1e-12
    ratio=s.factor(n*s.diff(rho,n,2)/s.diff(rho,n))
    t=s.Rational(1,10);S=1+t+t*t+t**3
    # Select the zero first and derive D. Positive, stable interior is checked with exact fractions.
    aa,bb,cc=s.Rational(1,1000),1000,s.Rational(1,1000)
    dd=(aa*t**3+bb*t**4+cc*t*(1+t+t**2))/S
    rex=s.factor(R.subs({a:aa,b:bb,c:cc,d:dd}))
    inside=s.Rational(101,1000)
    h=inside*rex.diff(n).subs(n,inside);u=(n*rex.diff(n,2)/rex.diff(n)).subs(n,inside)
    assert rex.subs(n,t)==0 and rex.subs(n,1)==0 and rex.subs(n,inside)>0 and h>0 and 0<u<1
    # Positive roots and positive density throughout this example's expanding branch.
    assert len(isolate(rex))==2
    residual=c-d/n
    assert s.simplify(n*residual.diff(n)-residual-(c-2*residual))==0
    assert s.simplify(n*residual.diff(n,2)/residual.diff(n))==-2
    return dict(benchmark=dict(outer_n=outer,maximum_density_n=peak,turn_volume=1/outer,peak_volume=1/peak,
        maximum_density=float(fn(peak)),root_certificates=isolate(rho),peak_certificates=isolate(rho.diff(n)),
        exact_sound_squared=str(ratio),samples=[dict(n=k,rho=float(fn(k)),enthalpy=k*dn(k),ca_squared=k*ddn(k)/dn(k)) for k in [.101,.2,.4,.6,.8,.99]],
        curvature_numerator=str(s.expand(10*n**3*rho.diff(n,2))),curvature_zeros_positive_unit=isolate(rho.diff(n,2))),
        counterexample=dict(A=str(aa),B=str(bb),C=str(cc),D=str(dd),lower_n=str(t),sample_n=str(inside),
        rho=str(rex.subs(n,inside)),enthalpy=str(h),sound_squared=str(u),speed_squared_decimal=float(u)),
        residual_pressure=str(s.expand(n*residual.diff(n)-residual)),residual_sound_squared=-2,
        example_wkb=dict(k_h_Mpc=.1,h=.7,expansion_rate_ignored=True,efold_Myr=3.261563777/(np.sqrt(2)*.07),seed_1e5_to_unit_Myr=3.261563777*np.log(1e5)/(np.sqrt(2)*.07)))
if __name__=="__main__":print(json.dumps(solve(),indent=2))
