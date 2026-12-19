"""Match regular interior and normalizable AdS3 exterior of the radial Euclidean solution."""
import json
import math
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from holonomy_circle import DATA, save
from holonomy_decay import Radion, SQ2
from holonomy_shoot import shoot, near_true


def near_false(rad, d):
    """Return V/|Vf|, its field derivative, and the vacuum-subtracted V. Use analytic Taylor data near the root."""
    if abs(d)<1e-5:
        a=rad.mf2/abs(rad.vf)
        g=3*SQ2
        c=rad.curve
        b=np.exp(g*rad.xf)*(g**3*c(rad.xf)+3*g*g*c(rad.xf,1)+3*g*c(rad.xf,2)+c(rad.xf,3))/abs(rad.vf)
        sub=d*d*(a/2+b*d/6)
        return -1+sub, d*(a+.5*b*d), sub
    v,dv=rad.pot(rad.xf+d)
    r=v/abs(rad.vf)
    return r, dv/abs(rad.vf), r+1


def exterior(rad, log_bm, dm, tol, end=2.2, dense=False):
    # s=log(b/ell_f), y=b*dx/dr. A linear fast falloff in exact Euclidean AdS3 seeds
    # the nonlinear equations. The match is inside the AdS radius; extrapolating
    # the asymptotic power law to the wall would select the wrong boundary condition.
    k=np.sqrt(-rad.vf); sm=log_bm+np.log(k); nu=rad.delta-1
    startA=dm*np.exp(sm+nu*np.arcsinh(np.exp(sm)))
    def ray(ratio, detail=False):
        z=np.exp(end); amp=startA*ratio*np.exp(-nu*np.arcsinh(z))/z
        state=[1.,-(nu*z+np.hypot(1,z))]
        def rhs(s,q):
            b=np.exp(s)
            v,dv,_=near_false(rad,amp*q[0])
            D=np.sqrt(1+.5*(amp*q[1])**2-b*b*v)
            return [q[1]/D,-q[1]+b*b*dv/(D*amp)]
        sol=solve_ivp(rhs,(end,sm),state,method="DOP853",rtol=tol,atol=tol*1e-3,max_step=.22,dense_output=detail)
        assert sol.success
        return sol.y[0,-1]*amp,sol.y[1,-1]*amp,amp,sol
    r=brentq(lambda z:ray(z)[0]/dm-1,.85,1.15,xtol=max(tol*.05,2e-14))
    dm2,ym,amp,solver=ray(r,dense)
    assert abs(dm2/dm-1)<max(2e-8,tol*5)
    return dict(y=ym,amplitude=startA*r,start=sm,end=end,delta_at_end=amp,solver=solver,scale=amp)


def match(rad, dm=.003, eps=1e-4, tol=1e-9, end=2.2, method="proper"):
    cache={}
    def mismatch(R,detail=False):
        if method=="areal":
            inner=areal_interior(rad,R,eps,dm,tol,detail)
            if inner["event"]!="crossed":return 1.
            lb=inner["log_b"];yin=inner["y"]
        else:
            inner=shoot(rad,R,eps,tol,target=rad.xf+dm,detail=detail)
            if detail:inner,prop=inner
            if inner["event"]!="crossed":return 1.
            lb=inner["log_b"];yin=np.exp(lb-inner["log_r"])*inner["p"]
        # A strong overshoot can pass the match with a huge velocity. Normalizable
        # trajectories for a small dm in a nearly flat region have |y| near dm.
        if lb+np.log(np.sqrt(-rad.vf)) > 0 or -yin > 20*dm:
            if not detail:return -min(20.,-yin/dm)
        ext=exterior(rad,lb,dm,min(1e-10,tol),end,detail)
        resid=(yin-ext["y"])/dm
        if detail:return inner,ext,resid
        return resid
    root=brentq(mismatch,12.,14.,xtol=1e-12)
    inner,ext,resid=mismatch(root,True)
    assert abs(resid)<2e-6,(root,resid)
    k=np.sqrt(-rad.vf);bm=np.exp(inner["log_b"]);sm=ext["start"]
    def outer_integrand(s):
        d,y=ext["solver"].sol(s)*ext["scale"]
        z=np.exp(s);v,_,sub=near_false(rad,d)
        D=np.sqrt(1+.5*y*y-z*z*v);Df=np.hypot(1,z)
        return z/k*(.5*y*y-z*z*sub)/(Df*D*(Df+D))
    outer=quad(outer_integrand,sm,end,epsabs=1e-8,epsrel=1e-8,limit=160)[0]
    if method=="proper":
        inner_excess=np.arcsinh(k*bm)/k-np.exp(inner["log_r"])
    else:
        inner_excess=inner["excess_radius"]
    coeff=inner_excess+outer
    assert coeff>0 and inner_excess>0 and outer>0
    B=4*np.pi*(DATA["reduced_planck_eV"]/rad.hb)**3*coeff
    return dict(method=method,matching_displacement=dm,central_linear_seed_eps=eps,rtol=tol,endpoint_log_b_ell=end,
          R_center=root,log10_center_displacement=near_true(rad,root,eps)[2],log_b_match=inner["log_b"],
          matching_residual=float(resid),exterior_amplitude=ext["amplitude"],delta_at_outer_boundary=ext["delta_at_end"],
          exterior_decay_dimension=rad.delta,interior_radius_excess=inner_excess,exterior_radius_excess=outer,
          dimensionless_action_length=coeff,action_B=B,log10_B=np.log10(B),barrier_inverse_length_eV=rad.hb)


def areal_interior(rad,R,eps,dm,tol,detail=False):
    # Independent areal-radius coordinate, no proper-time shooting variables.
    t,state,lc=near_true(rad,R,eps);x,p,z=state
    b0=np.exp(t+z);k=np.sqrt(-rad.vf);y0=np.exp(z)*p
    # Accumulate the difference of proper radii at equal areal radius. Use a
    # constant scale so the action and ODE state have commensurate tolerances.
    unit=1e10;baseline=(np.arcsinh(k*b0)/k-np.exp(t))/unit
    def rhs(l,state):
        x,y,J=state;b=np.exp(l);v,vp=rad.pot(x)
        D=np.sqrt(max(1e-40,1+y*y/2-b*b*v));Df=np.hypot(1,k*b)
        excess=b*(y*y/2-b*b*(v-rad.vf))/(D*Df*(D+Df))/unit
        return [y/D,-y+b*b*vp/D,excess]
    def crossed(l,q):return q[0]-rad.xf-dm
    def turned(l,q):return q[1]
    def folded(l,q):
        x,y,_=q
        return 1+y*y/2-np.exp(2*l)*rad.pot(x)[0]-1e-8
    for f in (crossed,turned,folded):f.terminal=True
    crossed.direction=-1;turned.direction=1;folded.direction=-1
    sol=solve_ivp(rhs,(np.log(b0),49),[x,y0,baseline],method="DOP853",rtol=tol,atol=[tol*.02,tol*.01,tol*1e-7],
                  events=(crossed,turned,folded),max_step=.13,dense_output=detail)
    event=next((v for v,a in zip(("crossed","turned","closed"),sol.t_events) if len(a)),"failed")
    return dict(event=event,log_b=float(sol.t[-1]),x=float(sol.y[0,-1]),y=float(sol.y[1,-1]),excess_radius=float(sol.y[2,-1]*unit))


def main():
    rows=[]
    for mesh,dm,eps,tol,end,method in [
        (680,.003,1e-4,2e-9,2.2,"proper"),(1100,.0015,5e-5,4e-10,2.8,"proper"),
        (950,.005,8e-5,4e-10,2.5,"areal")]:
        rad=Radion("one_keV",mesh)
        row=match(rad,dm,eps,tol,end,method);row["mesh"]=mesh
        rows.append(row)
        print("BOUNCE",json.dumps(row),flush=True)
    assert max(x["action_B"] for x in rows)/min(x["action_B"] for x in rows)-1<.002
    save("bounce",dict(cases=rows,interpretation="Regular radial Euclidean stationary trajectory on the fixed-symmetry plane of the one-loop effective model. The physical decay interpretation also requires the fluctuation spectrum and allowed boundary conditions.",
          action_convention="Equal areal boundary with Gibbons–Hawking subtraction. B=4 pi (M4/hb)^3 times the asymptotic proper radial excess. Dimensionless Euclidean action in units of hbar."))


if __name__=="__main__":
    main()
