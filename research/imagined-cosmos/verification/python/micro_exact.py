"""An all-amplitude light-cone family and its real Euclidean continuation."""
from math import pi,sqrt,sinh,cosh,tanh
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp
from scipy.special import eval_chebyu
from micro_thermal import save
mp.mp.dps=80


def potential(x,n):
    z=x/sqrt(2)
    return -1+(n*n-1)*np.sinh(z)**2,(n*n-1)*np.sinh(2*z)/sqrt(2)


def exact(t,eta,n):
    sn=np.sin(t);cs=np.cos(t);cn=cosh(eta);se=sinh(eta)
    X=cn*sn;Y=se*np.sin(n*t)/n
    xp=cn*cs;yp=se*np.cos(n*t)
    A=np.sqrt((X-Y)*(X+Y));ap=(X*xp-Y*yp)/A
    v=sqrt(2)*(X*yp-Y*xp)/(A*A)
    x=sqrt(2)*np.arctanh(Y/X)
    return np.array([A,ap,x,v])


def check(eta,n):
    t0=2e-5;tend=pi-.02
    x0=sqrt(2)*eta
    V,F=potential(x0,n)
    def rhs(t,q):
        a,ap,x,v=q;b,c=potential(x,n)
        return [ap,a*(b-v*v/2),v,-2*ap*v/a-c]
    initial=[t0+V*t0**3/6,1+V*t0*t0/2,x0-F*t0**2/6,-F*t0/3]
    sol=solve_ivp(rhs,(t0,tend),initial,dense_output=True,method="DOP853",rtol=2e-12,atol=1.5e-14,max_step=.009)
    tt=np.linspace(.01,tend,320)
    target=exact(tt,eta,n);r=sol.sol(tt);err=np.max(abs(target-r),axis=1)
    vv,_=potential(r[2],n);constraint=r[1]**2-1-r[0]**2*(r[3]**2/2+vv)
    assert max(err)<2e-7 and max(abs(constraint))<3e-9,(n,eta,err,max(abs(constraint)))
    ratio=eval_chebyu(n-1,np.cos(tt))/n
    assert max(abs(tanh(eta)*ratio))<1 and min(target[0]/np.sin(tt))>.999999
    # The even polynomial near u=0,pi directly supplies the finite extension.
    return dict(eta=eta,n=n,endpoint_field=sqrt(2)*((-1)**(n+1))*eta,initial_field=x0,
        covariant_error=err.tolist(),hamiltonian_max_error=max(abs(constraint)),
        sample=[[float(t),float(a),float(x),float(6*z-v*v)] for t,a,x,v,z in zip(tt[::5],target[0,::5],target[2,::5],target[3,::5],vv[::5])])


def euclid(n,eta):
    eta=mp.mpf(str(eta));r=abs(mp.tanh(eta))
    def ratio(u):return r*mp.sinh(n*u)/(n*mp.sinh(u))
    lo=mp.mpf("1e-15");hi=mp.mpf(1)
    while ratio(hi)<1:hi*=2
    for _ in range(235):
        t=(lo+hi)/2
        if ratio(t)>1:hi=t
        else:lo=t
    cap=(lo+hi)/2
    if n==5:
        v=(-20+mp.sqrt(80+320/r))/32
        assert abs(mp.asinh(mp.sqrt(v))-cap)<mp.mpf("1e-62")
    tests=[]
    for gap in ["0.05","0.01","0.001","1e-5","1e-9"]:
        du=mp.mpf(gap);u=cap-du;z=ratio(u)
        X=mp.cosh(eta)*mp.sinh(u);A=X*mp.sqrt(1-z*z)
        x=mp.sqrt(2)*mp.atanh(z);vel=mp.sqrt(2)*mp.diff(ratio,u)/(1-z*z)
        V=-1+(n*n-1)*mp.sinh(x/mp.sqrt(2))**2
        tests.append([float(du),float(A),float(x),float((vel**2+6*V)*du**2)])
    assert abs(tests[-1][-1]-.5)<1e-6
    return dict(n=n,eta=float(eta),cap_u=float(cap),sample=tests)


def main():
    cases=[check(e,n) for n,e in [(2,-.8),(3,.9),(4,.4),(5,.0001),(5,.18),(5,-.7),(7,.45),(9,.75)]]
    eu=[euclid(n,e) for n,e in [(2,-.8),(3,.9),(4,.4),(5,.18),(5,-.7),(5,1e-12),(5,1e-24),(9,.75)]]
    clocks=[dict(kappa=k,proper_duration=pi/k,ricci_at_centre=6*k*k*potential(.18*sqrt(2),5)[0]) for k in [.1,1.,3.5,100.]]
    save("exact",dict(lorentzian=cases,euclidean=eu,freely_falling=clocks,scope="Open two-spatial-dimensional Einstein–scalar FRW with canonical x, constant positive curvature scale parameter kappa, and V=kappa^2[-1+(n^2−1)sinh^2(x/√2)]. The exactly regular family demonstrates all-amplitude non-uniqueness of kappa. Its nontrivial real Euclidean data reach a finite cap with divergent field; a regular AdS parent is not obtained."))
    print("EXACT",max(max(r["covariant_error"]) for r in cases),[(r["n"],r["eta"],r["cap_u"]) for r in eu],flush=True)


if __name__=="__main__":main()
