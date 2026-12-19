"""Conservation, curvature and history for a clock made of diluting matter."""
import argparse
import json
from pathlib import Path

import numpy as np
import sympy as s
from scipy.integrate import solve_ivp
from scipy.linalg import expm


def run():
    t,r,K=s.symbols("t r K",positive=True)
    a=s.Function("a")(t);H=s.diff(a,t)/a
    rho=a**-3
    assert s.simplify(s.diff(rho,t,2)+3*H*s.diff(rho,t)+3*s.diff(H,t)*rho)==0
    # Calculate the Einstein tensor directly for a time-dependent lapse.
    # Its tt and tr perturbations in an orthonormal frame vanish. The spatial
    # eigenpressures below follow from G^r_r and G^theta_theta respectively.
    A=1-K*r**2;p=s.Function("p")(r);q=s.Function("q")(t)
    d=s.diff(p,r);dd=s.diff(p,r,2)
    ln0=s.diff(A,r)/(2*A)
    pressure_r=2*A*q*d/r
    pressure_T=q*(A*dd+(3*s.diff(A,r)/2+A/r)*d)
    trace=s.expand(pressure_r+2*pressure_T)
    targeted=2*q*(A*dd+(2/r-5*K*r)*d)
    assert s.simplify(trace-targeted)==0
    conservation=s.diff(pressure_r,r)+ln0*pressure_r+2*(pressure_r-pressure_T)/r
    assert s.simplify(conservation)==0
    rows=[]
    for mass in (.4,1.,2.25,4.,16.):
        for prepared in (False,True):
            init=[1.,-3.] if prepared else [0.,0.]
            ts=[.5,1.,2.,4.]
            fun=lambda t,v:[v[1],-3*v[1]-mass*v[0]+mass*np.exp(-3*t)]
            sol=solve_ivp(fun,[0,4],init,t_eval=ts,method="DOP853",atol=2e-14,rtol=5e-13)
            assert sol.success
            M=np.array([[0,1],[-mass,-3]])
            for time,val in zip(ts,sol.y[0]):
                target=np.exp(-3*time)
                rival=target+(expm(M*time)@np.array([init[0]-1,init[1]+3]))[0]
                assert abs(val-rival)<3e-12
                rows.append(dict(mass2_over_H2=mass,prepared=prepared,Ht=time,
                                 density=target,scalar_response=val,relative_response=val/target))
    return dict(source_ode="D rho = -3 dot(H) rho for conserved pressureless test matter in a Friedmann background",
                stationary_result="Homogeneous dust and a constant share D-eigenvalue zero on de Sitter. Equal prepared transfer at this eigenvalue does not imply equal finite-history responses.",
                conserved_trace="2 q [(1-Kr^2) p''+(2/r-5Kr)p']; no time-derivatives of the chosen ramp enter the external trace.",
                preparation="Zero-initial-state transfer is an initial-value Green-function control. A bare sudden creation of dust would require compensation by another stress.",
                tests=rows)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);a=p.parse_args()
    a.out.write_text(json.dumps(run(),indent=2)+"\n")
