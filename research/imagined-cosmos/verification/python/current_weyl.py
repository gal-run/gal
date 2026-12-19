"""Recover the electric Weyl curvature of a plane perturbation directly from the nonlinear metric."""
import json
import numpy as np
from itertools import product
def current_metric(t,z,k,eps,b,kind):
    eta=np.diag([-1.,1.,1.,1.]);eye=np.eye(4)
    mode=np.cosh(k*t)*np.cos(k*z)
    u=np.array([np.sqrt(2)+eps*k*np.sinh(k*t)*np.cos(k*z),0,0,-eps*k*np.cosh(k*t)*np.sin(k*z)])
    j=np.outer(u,u)-eye*(u@u)/2
    F=np.zeros((4,4));F[0,0]=eps*k*k*mode;F[3,3]=-F[0,0]
    F[0,3]=F[3,0]=-eps*k*k*np.sinh(k*t)*np.sin(k*z)
    base=eye if kind=="Euclidean" else eta
    j+=b*(base@F@base-base*np.trace(base@F))
    det=np.linalg.det(j);assert det<0
    return -np.sqrt(-det)*np.linalg.inv(j)
def weyl(k,eps,b,kind,h):
    def metric(i,j):return current_metric(i*h,j*h,k,eps,b,kind)
    g=metric(0,0);inv=np.linalg.inv(g);d=np.zeros((4,4,4));dd=np.zeros((4,4,4,4))
    weights={-2:1/12,-1:-2/3,1:2/3,2:-1/12}
    for i in (0,3):
        gg=lambda a:metric(a,0) if i==0 else metric(0,a)
        d[i]=sum(c*gg(a) for a,c in weights.items())/h
        dd[i,i]=(-gg(2)+16*gg(1)-30*g+16*gg(-1)-gg(-2))/(12*h*h)
    dd[0,3]=dd[3,0]=sum(c*e*metric(a,b_) for a,c in weights.items() for b_,e in weights.items())/h**2
    ch=np.empty((4,4,4))
    for a,i,j in product(range(4),repeat=3):
        ch[a,i,j]=sum(inv[a,m]*(d[i,m,j]+d[j,m,i]-d[m,i,j]) for m in range(4))/2
    R=np.empty((4,4,4,4))
    for a,b_,c,e in product(range(4),repeat=4):
        R[a,b_,c,e]=(dd[b_,c,a,e]+dd[a,e,b_,c]-dd[b_,e,a,c]-dd[a,c,b_,e])/2+ch[:,b_,c]@g@ch[:,a,e]-ch[:,b_,e]@g@ch[:,a,c]
    ric=np.einsum("ac,abcd->bd",inv,R);sc=np.einsum("ab,ab",inv,ric)
    return R[0,3,0,3]-(g[0,0]*ric[3,3]+g[3,3]*ric[0,0]-2*g[0,3]*ric[0,3])/2+sc*(g[0,0]*g[3,3]-g[0,3]**2)/6
def run():
    rows=[]
    for k in (1.,2.,3.):
        for kind in ("Euclidean","Lorentzian"):
            b=.4;expected=2*b*k**4/3 if kind=="Euclidean" else 0.
            tests=[]
            for h,eps in [(0.006,8e-5),(.003,8e-5),(.006,4e-5)]:
                def slope(v):return (weyl(k,eps,v,kind,h)-weyl(k,-eps,v,kind,h))/(2*eps)
                value=slope(b)-slope(0)
                tests.append(dict(step=h,seed=eps,delta_C0z0z_per_seed=value,absolute_error=abs(value-expected)))
            assert max(t["absolute_error"] for t in tests)<6e-5
            rows.append(dict(k=k,reference=kind,analytic=expected,runs=tests))
    # Transverse traceless projector for randomly oriented scalar wavevectors.
    rng=np.random.default_rng(173);err=0.
    for _ in range(200):
        n=rng.normal(size=3);n/=np.linalg.norm(n);P=np.eye(3)-np.outer(n,n)
        S=rng.normal()*np.eye(3)+rng.normal()*np.outer(n,n)
        tt=P@S@P-P*np.trace(P@S)/2
        err=max(err,float(np.max(abs(tt))))
    return dict(rows=rows,tt_scalar_projector_error=err,
       field="q=sqrt(2) t + epsilon cos(kz) cosh(kt); exact solution on the Euclidean reference background")
if __name__=="__main__":print(json.dumps(run(),indent=2))
