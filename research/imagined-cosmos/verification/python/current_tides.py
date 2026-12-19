"""Reconstruct proper time from the actual charged Octic condensate and perturb the current."""
import json
from pathlib import Path
import numpy as np
from numpy.polynomial import Polynomial
from scipy.integrate import solve_ivp,quad
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parents[1]
def run():
    cfg=json.loads((ROOT/"inputs/current-cones.json").read_text())["gft"]
    U=Polynomial([cfg["vacuum_offset"],cfg["Ucoeff"][0],0,cfg["Ucoeff"][1],cfg["Ucoeff"][2]])
    U1,U2=U.deriv(),U.deriv(2);Q=np.sqrt(cfg["q2"]);E=Q*Q/2+U(1.)
    def f(t,y):
        q,v=y[:2],y[2:];return np.r_[v,-2*U1(q@q)*q]
    ode=solve_ivp(f,[0,.49],[1.,0.,0.,Q],rtol=2e-13,atol=1e-15,dense_output=True,method="DOP853",max_step=.01)
    def basic(t):
        t=float(t);y=ode.sol(t);q,v=y[:2],y[2:];s=q@q;sd=2*q@v;sdd=2*(v@v-2*U1(s)*s)
        p=E-2*U(s);p1=-2*U1(s)*sd;p2=-2*(U2(s)*sd*sd+U1(s)*sdd)
        return s,sd,sdd,p,p1,p2,v@v/2+U(s)
    star=cfg["test_volume"];t0=brentq(lambda t:basic(t)[0]-star,.01,.4)
    _,speed,_,P,p1,p2,_=basic(t0);width=.22
    left,right=[brentq(lambda t:basic(t)[0]-star-sign*width,.01,.4) for sign in (-1,1)]
    x=Polynomial([0,1]);shape=x**4*(1-x**2)**6
    shape1,shape2=shape.deriv(),shape.deriv(2)
    def improvement(t,b):
        s,d,dd,p,_,_,_=basic(t);y=(s-star)/width
        if abs(y)>=1:return 0.
        scale=b*(width/speed)**4/24
        return scale*(shape2(y)*(d/width)**2+shape1(y)*dd/width)
    def evaluate(J,b):
        ee=E+J
        def geometry(t):
            p=basic(t)[3]-J+improvement(t,b)
            return (ee*p)**.25,(p**3/ee)**.25
        def tau(t):return quad(lambda u:geometry(u)[1],t0,t,epsabs=1e-15)[0]
        def local(dt):
            if dt==0:return geometry(t0)[0]
            t=brentq(lambda u:tau(u)-dt,t0-.004,t0+.004,xtol=1e-15)
            return geometry(t)[0]
        h=2e-4;minus2,minus,zero,plus,plus2=[local(i*h) for i in (-2,-1,0,1,2)]
        fd1=(minus2-8*minus+8*plus-plus2)/(12*h)
        fd2=(-plus2+16*plus-30*zero+16*minus-minus2)/(12*h*h)
        a,N=geometry(t0);pp=P-J;H=p1/(4*pp*N);decel=6-4*pp*(p2+b)/p1**2
        want=-decel*H*H;measured=fd2/zero
        return dict(vacuum_J=J,F_fourth=b,E=ee,P=pp,a=a,lapse=N,H=H,q=decel,tidal=want,
            finite_difference_H=fd1/zero,finite_difference_tidal=measured,absolute_tidal_error=abs(measured-want))
    changed=[evaluate(J,0) for J in (0.,.25,.75,2.,4.)]
    twins=[]
    for target in (-1.,1.):
        b=(6-target)*p1*p1/(4*P)-p2
        row=evaluate(0,b)
        row["integrated_change"]=quad(lambda t:improvement(t,b),left,right,epsabs=2e-13)[0]
        row["first_moment"]=quad(lambda t:t*improvement(t,b),left,right,epsabs=2e-13)[0]
        row["minimum_P_on_support"]=min(basic(t)[3]+improvement(t,b) for t in np.linspace(left,right,401))
        twins.append(row)
    assert max(r["absolute_tidal_error"] for r in changed+twins)<8e-5
    assert min(t["minimum_P_on_support"] for t in twins)>0
    assert max(abs(t["integrated_change"])+abs(t["first_moment"]) for t in twins)<1e-10
    return dict(relational_time=t0,volume=star,unshifted_charge=E,constant_charge_drift=max(abs(basic(t)[-1]-E) for t in np.linspace(0,.4,110)),
        support=[left,right],coefficient_convention="dimensionless normalized relational units",vacuum_examples=changed,improved_twins=twins)
if __name__=="__main__":print(json.dumps(run(),indent=2))
