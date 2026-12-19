"""Necessary integral tests for a monotone negative-vacuum horizon trajectory."""
from functools import lru_cache
import numpy as np
from numpy.polynomial import Polynomial as Poly
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

K = Poly([0., 0., 1., -2., 1.])
@lru_cache(maxsize=16)
def gauss(order):
    return np.polynomial.legendre.leggauss(order)

def window(s, scale, A, order=32, history=None):
    """Bound the normalized flux plus tau times the cubic moment, using three subintervals.

    The returned bounds refer separately to each moment. Their sum is a valid outer
    relaxation. A shared history across all windows would impose additional constraints.
    """
    h=s[-1]-s[0]
    t=(s-s[0])/h
    assert np.all(np.diff(t)>0) and np.all(np.diff(scale)>0) and A>0
    # Keep curvature and restoring moments separate to avoid scaling-sensitive root finding.
    F=K.deriv(2)-3*h*K.deriv()
    # F(0)=F(1)=2 and F(1/2)=-1 for every positive h. The third
    # root of this cubic is exterior; a companion matrix is ill-conditioned as h -> 0.
    roots=[brentq(F,0.,.5,xtol=1e-15),brentq(F,.5,1.,xtol=1e-15)]
    cuts=sorted(set(t.tolist()+roots))
    mom=np.zeros(6); direct=np.zeros(2); nodes,weights=gauss(order)
    for lo,hi in zip(cuts,cuts[1:]):
        mid=(lo+hi)/2; half=(hi-lo)/2; u=mid+half*nodes
        i=np.searchsorted(t,mid)-1
        a,b=scale[i:i+2]; y=np.exp(-s[0]-h*u); w=weights*half
        k=K(u);f=F(u)
        yf=float(w@(y*f)); k1=float(w@(k*y));k3=float(w@(k*y**3))
        mn,mx=sorted([a*yf,b*yf])
        mom+=np.array([mn,mx,k1*b,k1*a,a**3*k3,b**3*k3])
        if history is not None:
            av=history(i,(u-t[i])/(t[i+1]-t[i]),s[0]+h*u)
            direct+=np.array([w@(f*y*av)/(A*h*h)-w@(k*y*av), w@(k*(y*av)**3)])
    denom=0.
    for j in range(3):
        lo,hi=t[j:j+2]; u=(lo+hi)/2+(hi-lo)*nodes/2
        denom+=(hi-lo)/2*(weights@(K(u)*np.exp(-3*(s[0]+h*u))))
    bounds=(np.array([mom[0]/(A*h*h)-mom[2],mom[1]/(A*h*h)-mom[3],mom[4],mom[5]])/denom)
    return bounds,direct/denom

def all_bounds(X, a, alpha, A, order):
    s=-np.log1p(alpha*X)
    return np.stack([window(s[i:i+4][::-1],a[i:i+4][::-1],A,order)[0] for i in range(len(a)-3)])

def common_slack(bounds, tau, delta):
    left=bounds[:,0]+tau*bounds[:,2]
    right=bounds[:,1]+tau*bounds[:,3]
    return float(min(np.min(delta-left),np.min(right-delta)))

def synthetic():
    D,P,L,gamma=.10,.80,.40,6.
    R0=np.sqrt(gamma/P); A=gamma-2; U=L*R0**2; delta=D*R0**2/A; tau=U/A
    def ode(x,y):return (y[1],D+P*y[0]/(1+x/R0)**2-L*y[0]**3)
    opt=solve_ivp(ode,(0,.7),(1.,-1.),method='DOP853',rtol=2e-13,atol=2e-15,dense_output=True)
    x=np.linspace(.015,.66,40); s=-np.log1p(x/R0); a=opt.sol(x)[0]
    def radial(u,y):return [y[1],-3*y[1]-U*y[0]**3+A*y[0]+D*R0**2*np.exp(-3*u)]
    rad=solve_ivp(radial,(0,s[-1]),(1.,R0-1),method='Radau',rtol=5e-12,atol=5e-14,dense_output=True)
    radial_err=float(np.max(abs(rad.sol(s)[0]*np.exp(s)-a)))
    assert opt.success and rad.success and radial_err<2e-10
    rng=np.random.default_rng(72944)
    worst=0.;fullslack=np.inf;advslack=np.inf; different=0.
    for i in range(37):
        st=s[i:i+4][::-1];av=a[i:i+4][::-1]
        b,exact=window(st,av,A,32,lambda j,t,u:opt.sol(R0*np.expm1(-u))[0])
        worst=max(worst,abs(exact[0]+tau*exact[1]-delta))
        fullslack=min(fullslack,common_slack(b[None,:],tau,delta))
        for powers in ([1.,1.,1.],[4.,.5,3.],rng.uniform(.4,4,3)):
            def stair(j,t,u):return av[j]+(av[j+1]-av[j])*t**powers[j]
            b,test=window(st,av,A,64,stair)
            value=test[0]+tau*test[1]
            advslack=min(advslack,common_slack(b[None,:],tau,value))
            different=max(different,abs(value-delta))
    assert worst<4e-7 and fullslack>0 and advslack>0 and different>1
    return dict(windows=37,radial_optical_max_error=radial_err,exact_max_weak_residual=worst,
                exact_min_enclosure_slack=float(fullslack),adversarial_histories=111,
                adversarial_min_slack=float(advslack),adversarial_max_ode_violation=float(different))

def mp_window(s_input,a_input,A,order_bounds):
    """Independently integrate all four extrema with adaptive 62-digit quadrature."""
    import mpmath as m
    with m.workdps(62):
        s=[m.mpf(str(v)) for v in s_input];a=[m.mpf(str(v)) for v in a_input]
        h=s[-1]-s[0];t=[(v-s[0])/h for v in s];A=m.mpf(str(A))
        k=lambda x:x**2*(1-x)**2
        F=lambda x:2-12*x+12*x**2-3*h*(2*x-6*x**2+4*x**3)
        roots=[m.findroot(F,v) for v in (m.mpf('.21'),m.mpf('.79'))]
        cuts=sorted(set(t+roots));lo=hi=cl=ch=den=m.mpf(0)
        for l,r in zip(cuts,cuts[1:]):
            mid=(l+r)/2;j=sum(q<mid for q in t)-1;v,w=a[j:j+2]
            Y=lambda x:m.exp(-s[0]-h*x)
            f=m.quad(lambda x:F(x)*Y(x),[l,r])/(A*h*h)
            g=m.quad(lambda x:k(x)*Y(x),[l,r]);g3=m.quad(lambda x:k(x)*Y(x)**3,[l,r])
            lo+=min(v*f,w*f)-w*g;hi+=max(v*f,w*f)-v*g
            cl+=v**3*g3;ch+=w**3*g3;den+=g3
        vals=np.array([float(z/den) for z in (lo,hi,cl,ch)])
        return float(np.max(abs(vals-order_bounds)/np.maximum(1,abs(vals))))
