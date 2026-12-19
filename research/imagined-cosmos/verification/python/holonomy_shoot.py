"""Regular thin central departure and Friedmann-constrained O(3) radial shooting."""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from holonomy_decay import Radion, SQ2, save


def near_true(rad, R, eps):
    xt=brentq(lambda x:rad.pot(x)[1],rad.true-.001,rad.true+.001,xtol=5e-15)
    vt=rad.pot(xt)[0]; k=math.sqrt(-vt)
    nu=math.sqrt(1+rad.second(xt)/k**2)
    r=R/k
    p=-eps*R*(nu/np.tanh(nu*R)-1/np.tanh(R))
    z=np.log(np.sinh(R)/R)
    log_center=(math.log(eps*nu)+math.log(np.sinh(R))-(nu*R-np.log(2)+np.log1p(-np.exp(-2*nu*R))))/np.log(10)
    return np.log(r), [xt-eps,p,z], log_center


def shoot(rad, R, eps=1e-4, tol=3e-9, target=None, detail=False):
    t0, start, log_center=near_true(rad,R,eps)
    stop=rad.xf if target is None else target
    def rhs(t,y):
        x,p,z=y
        v,grad=rad.pot(x)
        r2=np.exp(2*t)
        disc=np.exp(-2*z)+p*p/2-r2*v
        u=np.sqrt(max(0.,disc))
        return [p,(1-2*u)*p+r2*grad,u-1]
    def reached(t,y):return y[0]-stop
    def turned(t,y):return y[1]
    def closed(t,y):
        x,p,z=y
        return np.exp(-2*z)+p*p/2-np.exp(2*t)*rad.pot(x)[0]
    for f in (reached,turned,closed):f.terminal=True
    reached.direction=-1;turned.direction=1;closed.direction=-1
    sol=solve_ivp(rhs,(t0,46.),start,method="DOP853",rtol=tol,atol=[tol*.03,tol*.01,tol*.03],
                  max_step=.15,events=(reached,turned,closed),dense_output=detail)
    event=next((v for v,a in zip(("crossed","turned","closed"),sol.t_events) if len(a)),"timeout" if sol.success else "failed")
    t=sol.t[-1];x,p,z=sol.y[:,-1];r=np.exp(t);v=rad.pot(x)[0]
    u=np.sqrt(max(0.,np.exp(-2*z)+p*p/2-r*r*v))
    out=dict(R=R,eps=eps,event=event,x=float(x),p=float(p),log_r=float(t),log_b=float(t+z),u=float(u),log10_center_displacement=log_center)
    return (out,sol) if detail else out


def main():
    rad=Radion("one_keV")
    for R in (5,8,10,12,14,16,18,20,22,24,26,30,35,40,50,65):
        q=shoot(rad,R)
        print("INTERIOR",R,q["event"],q["x"],q["log_r"],q["log_b"],q["log10_center_displacement"],flush=True)


if __name__=="__main__":
    main()
