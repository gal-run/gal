"""Begin at the actual regular center, carrying a ~10^-23 field displacement by logarithm."""
import json
import math
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from holonomy_circle import V, DATA, save
from holonomy_decay import Radion, SQ2
from holonomy_match import exterior, near_false


def center(rad, logd, eps, tol, direct=False):
    xt=brentq(lambda x:rad.pot(x)[1],rad.true-.001,rad.true+.001,xtol=5e-15)
    k=math.sqrt(-rad.pot(xt)[0]);g=3*SQ2
    # Use the polynomial segment on the actual side of departure.
    xleft=xt-1e-9;c=rad.curve
    m2=rad.second(xleft)/k**2
    v3=np.exp(g*xleft)*(g**3*c(xleft)+3*g*g*c(xleft,1)+3*g*c(xleft,2)+c(xleft,3))/k**2
    s0=math.log(10)*logd
    u0=1e-6
    def rhs(u,q):
        logd,du,logB=q;d=np.exp(logd);x=xt-d
        v,dv=rad.pot(x)
        a=m2-.5*v3*d if d<1e-5 else -dv/(d*k*k)
        H=np.sqrt(np.exp(-2*logB)+(du*d)**2/2-v/k**2)
        return [du,a-2*H*du-du**2,H]
    def done(u,q):return q[0]-np.log(eps)
    done.direction=1;done.terminal=True
    sol=solve_ivp(rhs,(u0,40),[s0+m2*u0*u0/6,m2*u0/3,np.log(u0)+u0*u0/6],
        method="DOP853",events=done,rtol=tol,atol=tol*1e-3,max_step=.12)
    assert len(sol.t_events[0])==1
    u=sol.t[-1]; d=np.exp(sol.y[0,-1]);b=np.exp(sol.y[2,-1])/k;y=-b*k*d*sol.y[1,-1]
    return xt-d,b,y,u/k


def interior(rad,logd,dm,eps,tol,profile=False):
    x,b,y,r=center(rad,logd,eps,tol)
    k=np.sqrt(-rad.vf);unit=1e10
    J0=(np.arcsinh(k*b)/k-r)/unit
    def rhs(l,q):
        x,y,J=q;b=np.exp(l);v,vp=rad.pot(x)
        D=np.sqrt(max(1e-40,1+y*y/2-b*b*v));Df=np.hypot(1,k*b)
        return [y/D,-y+b*b*vp/D,b*(y*y/2-b*b*(v-rad.vf))/(D*Df*(Df+D))/unit]
    def crossed(l,q):return q[0]-rad.xf-dm
    def turned(l,q):return q[1]
    def closed(l,q):return 1+q[1]**2/2-np.exp(2*l)*rad.pot(q[0])[0]-1e-7
    for f in (crossed,turned,closed):f.terminal=True
    crossed.direction=-1;turned.direction=1;closed.direction=-1
    s=solve_ivp(rhs,(np.log(b),49.),[x,y,J0],method="DOP853",rtol=tol,atol=[tol*.01,tol*.01,tol*1e-7],
                max_step=.12,events=(crossed,turned,closed),dense_output=profile)
    event=next((v for v,a in zip(("crossed","turned","closed"),s.t_events) if len(a)),"failed")
    return event,s


def run(mesh,eps,dm,tol):
    rad=Radion("one_keV",mesh);k=np.sqrt(-rad.vf)
    def mismatch(logd,detail=False):
        event,s=interior(rad,logd,dm,eps,tol,detail)
        if event!="crossed":return 1.
        lb=s.t[-1];yin=s.y[1,-1]
        if not detail and (-yin>20*dm or lb+np.log(k)>0):
            return -min(20.,-yin/dm)
        outer=exterior(rad,lb,dm,min(tol,1e-10),2.8,detail)
        f=(yin-outer["y"])/dm
        return (s,outer,f) if detail else f
    lo,hi=-25.5,-21.5
    ends=[mismatch(lo),mismatch(hi)]
    assert ends[0]<0<ends[1]
    root=brentq(mismatch,lo,hi,xtol=6e-13)
    s,ext,res=mismatch(root,True)
    def inc(l):
        d,y=ext["solver"].sol(l)*ext["scale"];z=np.exp(l)
        v,_,sub=near_false(rad,d);D=np.sqrt(1+y*y/2-z*z*v);Df=np.hypot(1,z)
        return (z/k)*(y*y/2-z*z*sub)/(D*Df*(Df+D))
    outer=quad(inc,ext["start"],ext["end"],epsrel=2e-9)[0]
    action_length=s.y[2,-1]*1e10+outer
    B=4*np.pi*(DATA["reduced_planck_eV"]/rad.hb)**3*action_length
    checks=json.loads((V/"results/holonomy-bounce.json").read_text())["cases"]
    assert abs(res)<2e-6 and all(abs(B/r["action_B"]-1)<2e-5 for r in checks)
    profile=[]
    for l,x in zip(np.linspace(s.t[0],s.t[-1],200),s.sol(np.linspace(s.t[0],s.t[-1],200))[0]):
        b=np.exp(l);v=rad.pot(x)[0]
        profile.append([float(l),float(rad.hb*np.exp(x/SQ2)/1e6),float(1-b*b*v)])
    return dict(mesh=mesh,switch_displacement=eps,match_displacement=dm,extremal_center_log10_displacement=root,
        displacement=np.power(10.,root),boundary_match_residual=float(res),slow_mode_amplitude_condition="zero; standard normalizable AdS exterior",
        exterior_amplitude=ext["amplitude"],separate_center_excess_integral=action_length,action_B=B,trajectory=profile,
        bracket_log10_displacement=[lo,hi],bracket_signed_mismatch=ends)


def main():
    rows=[run(850,.0007,.003,6e-10),run(1200,.0003,.004,4e-10)]
    for r in rows:print("CENTER",json.dumps({k:v for k,v in r.items() if k!="trajectory"}),flush=True)
    save("center",dict(cases=rows,interpretation="An independently integrated regular origin is continuously matched to the no-source AdS exterior. This is a numerical boundary-value result in the specified low-energy theory."))


if __name__=="__main__":main()
