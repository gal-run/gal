"""Solve for the limiting relative clock and the loss of a uniform-sign approximation."""
from math import expm1,log1p,sqrt
import json

import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.optimize import brentq
from clock_spatial import K,Z0,RADII,clock_solution
from transient_response import BASE,B,CFG,M,background

# The Gaussian at R=100 h^-1 Mpc suppresses modes above this last node by exp(-36).
ks=K[K<=180]
def limiting(zi=30):
    b=background(zi,0)
    R=(ks/b.a/b.H)**2
    T=b.a/(b.H*(17+R))
    g=(1+zi)/zi-.5
    Z=b.H*T*(3-R/(17+R)-g)
    y0=np.array([np.full(ks.shape,b.a),np.full(ks.shape,b.H*b.a),T,Z]).ravel()
    def rhs(n,y):
        z=expm1(-n);b=background(z,0)
        D,J,T,Z=y.reshape(4,-1)
        return np.array([J/b.H,-2*J+b.rho*D/(2*b.H),Z/b.H,
            J/b.H-2*(1+(1+z)/z)*Z-((ks/b.a)**2+1.5*b.rho)*T/b.H]).ravel()
    stop=-np.log1p([1e-4,1e-6,1e-8])
    sol=solve_ivp(rhs,(-log1p(zi),stop[-1]),y0,t_eval=stop,method="DOP853",rtol=3e-10,atol=2e-14)
    assert sol.success
    return [y.reshape(4,-1)[2] for y in sol.y.T]


def run():
    spec=np.load(BASE/"inputs/transient-camb-spectrum.npz")
    k=spec["k_h_Mpc"];logk=np.log(k);delta=k**3*spec["P30"]/(2*np.pi**2)*(1+Z0)**2
    T=limiting()
    def rms(signal,r):
        s=np.interp(np.log(k*CFG["c_km_s"]/100),np.log(ks),signal)
        return sqrt(trapezoid(delta*s*s*np.exp(-(k*r)**2),x=logk))
    result=[]
    for r in RADII:
        coeff=rms(B*T[-1],r)
        stop_error=abs(rms(B*T[-2],r)/coeff-1)
        def test(d):return rms(clock_solution(d,ks)[1]["q"],r)-.1
        dcrit=brentq(test,3e-5,.003,xtol=3e-10)
        checks=[]
        for d in (.0003,3e-5,3e-6):
            q=clock_solution(d,ks)[1]["q"]
            checks.append(dict(width=d,d_times_rms=d*rms(q,r)))
        assert stop_error<1e-7 and abs(checks[-1]['d_times_rms']/coeff-1)<.003
        result.append(dict(radius_hinv_Mpc=r,limiting_coefficient_d_times_rms_q=coeff,
            limiting_stop_fraction=stop_error,fixed_width_checks=checks,
            width_where_linear_rms_equals_q0=dcrit,threshold_residual=test(dcrit)))
    return dict(rows=result,meaning="The limiting clock is a test variable approached from positive widths. A pure cosmological constant has no material clock.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
