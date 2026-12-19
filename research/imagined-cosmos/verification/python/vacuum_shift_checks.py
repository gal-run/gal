"""Symbolic and dynamical replay of the two-universe vacuum-shift test."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
import sympy as s

ROOT=Path(__file__).resolve().parents[1]


def run():
    x,R,T,b,c,k,m=s.symbols("x R T b c k m",real=True)
    p,q,A=s.symbols("p q A",positive=True)
    u=x+R;v=x+T
    n=q**2*u**2-p**2*v**2;d=2*(b-c)*u**2*v**2
    z=-(q*R+p*T)/(p+q)
    root=s.factor(n.subs(x,z));slope=s.factor(s.diff(n,x).subs(x,z));den=s.factor(d.subs(x,z))
    assert root==0 and s.simplify(slope-2*p*q*(R-T))==0
    assert s.simplify(den-2*(b-c)*p**2*q**2*(R-T)**4/(p+q)**4)==0
    f=s.Function('f')(x)
    a=s.Function('a')(x)
    lhs=2*f*s.diff(f,x,2)-s.diff(f,x)**2 +4*k*f**2-8*b*f**3-4*p**2*f**2/u**2
    replaced=lhs.subs(f,a*a).doit()
    assert s.simplify(replaced.subs(s.diff(a,x,2),m/2+2*b*a**3-k*a+p**2*a/u**2)-2*m*a**3)==0
    tan=s.factor((s.diff(n,x)*d-n*s.diff(d,x)).subs(x,z))
    assert s.simplify(tan-slope*den)==0
    B=s.factor((-u.subs(x,z)**2*tan**2)**2)
    assert s.simplify(B/(u.subs(x,z)**4*slope**4*den**4)-1)==0
    profile=A/u
    gamma=2-2*b*A**2
    assert s.simplify(s.diff(profile,x,2)-2*b*profile**3-gamma*profile/u**2)==0
    concrete=[]
    for rad,ext in [(1,-s.Rational(1,2)),(2,-s.Rational(1,8))]:
        vel=-s.Rational(1,2);k0=s.Rational(1,12);mass=1
        rhs=lambda a,v,x: mass/2 + 2*float(ext)*a**3-float(k0)*a+a/(x+rad)**2
        accel=s.Rational(1,2)+2*ext-k0+s.Rational(1,rad**2)
        third=6*ext*vel-k0*vel+vel/rad**2-s.Rational(2,rad**3)
        high=solve_ivp(lambda x,state:(state[1],rhs(*state,x)),(0,.4),[1.,-.5],method="DOP853",rtol=5e-13,atol=1e-14)
        assert high.success
        concrete.append(dict(R=rad,b=str(ext),scale=1,local_expansion="1/2",
                             local_tidal_acceleration=str(accel-vel**2),radial_curvature=str(accel),
                             radial_third_derivative=str(third),scale_at_chi_point_four=float(high.y[0,-1])))
    assert concrete[0]['local_tidal_acceleration']==concrete[1]['local_tidal_acceleration']=='1/6'
    assert s.Rational(concrete[1]['radial_third_derivative'])-s.Rational(concrete[0]['radial_third_derivative'])==1
    assert abs(concrete[1]['scale_at_chi_point_four']-concrete[0]['scale_at_chi_point_four'])>.002
    result=dict(numerator_at_external_root=str(root),numerator_derivative=str(slope),denominator_at_root=str(den),
                squared_polynomial_residual_at_root=str(B),desitter_retuning=str(gamma),two_tidal_observers=concrete,
                scope="Exact homogeneous Li–Miao optical histories at the same matter content and spatial curvature, under a constant additive vacuum shift. Identical instantaneous expansion and relative free-fall acceleration can coexist with distinct histories. The control uses dimensionless units.")
    (ROOT/'results/vacuum-shift.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':run()
