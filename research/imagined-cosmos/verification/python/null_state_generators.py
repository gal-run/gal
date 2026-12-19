"""Solve the normalized generator, change its rate, and evaluate the joined action."""

import json
from math import comb, cos, cosh, exp, log, sin, sinh, sqrt, tan, tanh
from pathlib import Path
import sys

from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
import sympy as sp


def spatial(q, K):
    if K == 0:
        return q, 1.0, q, 1.0
    d=sqrt(abs(K))
    if K>0:
        S=sin(d*q)/d
        D=cos(d*q)
        f=2*tan(d*q/2)/d
    else:
        S=sinh(d*q)/d
        D=cosh(d*q)
        f=2*tanh(d*q/2)/d
    return S, D, f, 1+K*f*f/4


def integral(fun, lo, hi, peak=None):
    points=[peak] if peak is not None and lo<peak<hi else None
    return quad(fun,lo,hi,points=points,epsabs=3e-13,epsrel=1e-11,limit=220)[0]


def family(name, t, K):
    if name=="fixed_radiation":
        return t,1.
    if name=="fixed_dust":
        return t*t,2*t
    if name=="deformed":
        return t+.2*t**5,1+t**4
    S,C,_,_=spatial(t,K)
    if name=="fixed_early_radiation":
        return S,C
    if name=="fixed_early_dust":
        return 4*spatial(t/2,K)[0]**2,2*S
    raise ValueError(name)


def cone(name, K, T, edges, boost, length=1):
    def geom(t):
        a,ad=family(name,t,K)
        S,D,_,_=spatial(T-t,K)
        q=2*t-T
        _,_,fq,fpq=spatial(q,K)
        # n^eta is derived from n=-exp(sigma) grad u, with u=f(eta+chi).
        speed=sqrt(spatial(T,K)[3]/fpq)/a
        A=(a*S)**2
        Ap=2*a*S*(ad*S-a*D)
        log_affine_density_rate=ad/a-K*fq/2
        beta,db=boost(t,K,T)
        return A,Ap,speed,a,log_affine_density_rate,beta,db
    peak=brentq(lambda t:geom(t)[1],1e-12,T-1e-12)
    lo,hi=edges
    def null(t):
        A,Ap,_,_,der,_,db=geom(t)
        return -Ap-A*(der+db)
    def ct(t):
        A,Ap,speed,_,_,beta,_=geom(t)
        if Ap==0:
            return 0.
        return -Ap*(log(length*abs(speed*Ap/A))+beta)
    def joint(t):
        if t==0 or t==T:
            return 0.
        A,_,speed,a,_,beta,_=geom(t)
        return A*(log(a*speed)+beta)
    face=integral(null,lo,hi,peak)
    counterterm=integral(ct,lo,hi,peak)
    joints=joint(hi)-joint(lo)
    return dict(face=face,joints=joints,counterterm=counterterm,total=face+joints+counterterm)


def photon_clock(name):
    def boost(t,k,T):
        a, ad = family(name,t,k)
        aT = family(name,T,k)[0]
        q = 2*t-T
        _, _, fq, fpq = spatial(q,k)
        return (log(aT/a) - .5*log(spatial(T,k)[3]/fpq),
                -ad/a+k*fq/2)
    return boost


def rest(t,k,T):
    return 0.,0.


def mimic(t,k,T):
    # Normalize at the tip; the logarithmic generator change has constant rate.
    return k*T*(T-t)/2,-k*T/2


def wave(t,k,T):
    return .17*cos(3*t/T)+.13*t/T,(-.51*sin(3*t/T)+.13)/T


def constant(t,k,T):
    return .23,0.


def volume_area(name,k,T,edges):
    return integral(lambda t:(family(name,t,k)[0]*spatial(T-t,k)[0])**2,*edges)


def symbolic_radiation_counterterm():
    # Analytic log moments on [0,1]. The expansion zero lies at one half.
    u=sp.symbols("u")
    A=u**2*(1-u)**2
    A1=-A*(1-u)**2/3
    def logtheta(poly):
        value=0
        for (n,),c in sp.Poly(poly,u).terms():
            norm=sp.Rational(1,n+1)
            U=-norm**2
            R=-sp.harmonic(n+1)*norm
            midpoint=-sum(sp.Rational(comb(n,j),2**n*(j+1)**2) for j in range(0,n+1,2))
            value+=c*(norm*sp.log(2)+midpoint-2*U-R)
        return sp.simplify(value)
    base=-logtheta(sp.diff(A,u))
    derivative=-logtheta(sp.diff(A1,u))-sp.integrate(
        sp.diff(A,u)*(u*(1-u)/2+(1-u)**2/3),(u,0,1))
    # At fixed early radiation density a = t + L t^5/10 at first order.
    AL=A*u**4/5
    vacuum=-logtheta(sp.diff(AL,u))+sp.Rational(3,10)*sp.integrate(sp.diff(A,u)*u**4,(u,0,1))
    # Fixed early radiation at nonzero curvature has a=S_K(t)=t-K t^3/6.
    extra=-A*u**2/3
    curvature_with_fixed_radiation=derivative-logtheta(sp.diff(extra,u))-sp.integrate(sp.diff(A,u)*u**2/2,(u,0,1))
    return base,derivative,vacuum,curvature_with_fixed_radiation


def main(dest):
    charts=[]
    for k in (-.04,.04):
        T=1.
        # Solve the area gauge without using f''/f'. Start at small r with
        # the regular unit normalization, and vary a constant chart scaling.
        eps=1e-5
        for scale in (.6,1.,1.7):
            sol=solve_ivp(lambda r,y:y/spatial(r,k)[0],(eps,1.4),
                [scale*(eps+k*eps**3/12)],method="DOP853",rtol=3e-13,atol=1e-15,
                max_step=.03,dense_output=True)
            assert sol.success
            err=max(abs(sol.sol(q)[0]/(scale*spatial(q,k)[2])-1) for q in (.1,.4,.9,1.3))
            assert err<3e-10
            charts.append(dict(K=k,scale=scale,max_relative_area_ODE_error=err))
        for q in (.25,.6,.9):
            def warped(x):
                return integral(lambda y:spatial(y,k)[3]*exp(k*T*y/2),0,x)
            value=warped(q)
            area_ratio=spatial(q,k)[0]*spatial(q,k)[3]*exp(k*T*q/2)/value
            defect=area_ratio-1
            odd_defect=value+warped(-q)
            assert abs(defect-k*T*q/4)<.013*abs(k*T*q/4)
            assert abs(odd_defect)>1e-4
            charts.append(dict(K=k,q=q,single_cone_T=T,relative_initial_radius_defect=defect,
                               first_order_radius_defect=k*T*q/4,oddness_defect=odd_defect))
    reparams=[]
    for name in ("fixed_radiation","fixed_dust","deformed"):
        for k in (-.04,0,.04):
            for lo,hi in ((0.,1.),(.11,.81)):
                base=cone(name,k,1.,(lo,hi),rest)
                shifted={}
                for tag,b in (("single_cone",mimic),("smooth_wave",wave),("constant",constant),
                              ("affine_photon",photon_clock(name))):
                    var=cone(name,k,1.,(lo,hi),b)
                    diff={j:var[j]-base[j] for j in base}
                    assert abs(diff["total"])<8e-11,(name,k,tag,diff)
                    if tag=="single_cone":
                        target=k*volume_area(name,k,1.,(lo,hi))/2
                        assert abs(diff["face"]-target)<2e-12
                    if tag=="affine_photon":
                        area_change=(family(name,lo,k)[0]*spatial(1-lo,k)[0])**2-(family(name,hi,k)[0]*spatial(1-hi,k)[0])**2
                        assert abs(var["face"]-area_change)<2e-12
                        for sample in (.18,.57,.91):
                            a=family(name,sample,k)[0]
                            b=photon_clock(name)(sample,k,1.)[0]
                            speed=sqrt(spatial(1.,k)[3]/spatial(2*sample-1.,k)[3])/a
                            assert abs(a*speed*exp(b)-family(name,1.,k)[0]/a)<1e-12
                    shifted[tag]=diff
                scaled=cone(name,k,1.,(lo,hi),rest,7.0)
                deltaA=(family(name,hi,k)[0]*spatial(1-hi,k)[0])**2-(family(name,lo,k)[0]*spatial(1-lo,k)[0])**2
                assert abs((scaled["counterterm"]-base["counterterm"])+log(7)*deltaA)<8e-11
                reparams.append(dict(history=name,K=k,cut=[lo,hi],boosts=shifted,
                    changed_length_total=scaled["total"]-base["total"]))
    q=.2
    requirements=[dict(observer_T=T,shared_q=q,eta=(q+T)/2,
                       required_log_derivative_per_K=T/2) for T in (1.,1.6)]
    base_ex,ct_ex,vacuum_ex,early_ex=symbolic_radiation_counterterm()
    alternatives=[]
    for name,bare in (("fixed_radiation",1/90),("fixed_dust",1/280),
                      ("fixed_early_radiation",1/90),("fixed_early_dust",1/280)):
        root=cone(name,0.,1.,(0.,1.),rest)["counterterm"]
        series=[]
        for step in (.02,.002,.0002):
            terms=[cone(name,sign*step,1.,(0.,1.),rest)["counterterm"] for sign in (-1,1)]
            series.append((terms[1]-terms[0])/(2*step))
        assert abs(series[-1]-series[-2])<1e-7
        alternatives.append(dict(history=name,flat_counterterm=root,
            counterterm_slopes=series,completed_slope=bare+series[-1]))
        if name=="fixed_radiation":
            assert abs(float(base_ex)-root)<2e-12
            assert abs(float(ct_ex)-series[-1])<2e-8
    if name=="fixed_early_radiation":
            assert abs(float(early_ex)-series[-1])<2e-8
    vacuum_slopes=[]
    for h in (.02,.002,.0002):
        vals=[]
        for L in (-h,h):
            sol=solve_ivp(lambda t,y:(y[1],2*L*y[0]**3),(0,1),(0,1),method="DOP853",
                rtol=2e-13,atol=2e-15,max_step=.05,dense_output=True)
            assert sol.success
            def parts(t):
                a,ad=sol.sol(t)
                A=(a*(1-t))**2
                Ap=2*a*(1-t)*(ad*(1-t)-a)
                return a,A,Ap
            peak=brentq(lambda t:parts(t)[2],1e-12,1-1e-12)
            def integrand(t):
                a,A,Ap=parts(t)
                return -Ap*log(abs(Ap/(a*A))) if Ap else 0.
            vals.append(integral(integrand,0,1,peak))
        vacuum_slopes.append((vals[1]-vals[0])/(2*h))
    assert abs(vacuum_slopes[-1]-float(vacuum_ex))<2e-9
    dest.write_text(json.dumps(dict(chart_solutions=charts,boost_and_joint_checks=reparams,
        universal_generator_test=requirements,alternative_action=alternatives,
        closed_radiation_fixed_profile_exact=dict(flat_counterterm=str(base_ex),
            counterterm_slope=str(ct_ex),completed_slope=str(ct_ex+sp.Rational(1,90))),
        held_early_radiation_exact=dict(counterterm_curvature_slope=str(early_ex),
            completed_curvature_slope=str(early_ex+sp.Rational(1,90)),
            flat_completed_vacuum_slope=str(vacuum_ex),flat_bare_vacuum_slope="0",
            independent_vacuum_slopes=vacuum_slopes),
        convention="Future-directed generators, action orientation of the direct face. The signed expansion-log counterterm is -integral(log(ell |Theta|) dA). Joints use [A log |U.n|]."),
        indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
