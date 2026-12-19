"""Compare a homogeneous relational condensate, its tangent modes, and a nonlinear periodic field."""
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

def flow(s):return 1.5+4.5*s**2-.6*s**3
def dflow(s):return 9*s-1.8*s**2
def integrate(F,y,T,tol=3e-11):
    z=solve_ivp(F,[0,T],y,method="DOP853",dense_output=True,rtol=tol,atol=tol*.01)
    assert z.success,z.message
    return z.sol
def run():
    charge=np.sqrt(1.5)
    def radial(t,y):
        r,v=y
        return v,charge**2/r**3+flow(r*r)*r
    r=integrate(radial,[1.,0.],.5)
    end=brentq(lambda t:r(t)[0]**2-1.6,0.,.5)
    def homogeneous(t,y):return np.r_[y[2:],flow(y[:2]@y[:2])*y[:2]]
    base=integrate(homogeneous,[1,0,0,charge],end)
    times=np.linspace(0,end,29)
    radial_error=float(max(abs(r(times)[0]**2-(base(times)[:2]**2).sum(axis=0))))
    assert radial_error<1e-8
    rows=[]
    for k in [2,6]:
        for g in [.25,1.]:
            def var(t,y):
                v=base(t)[:2];s=v@v
                mat=(flow(s)-g*k*k)*np.eye(2)+2*dflow(s)*np.outer(v,v)
                return np.r_[y[2:],mat@y[:2]]
            target=integrate(var,[1,0,0,0],end)(times)[:2]
            checks=[]
            for N,eps in [(24,1e-4),(48,1e-4),(48,5e-5)]:
                modes=np.fft.rfftfreq(N,1/N)
                x=np.arange(N)*2*np.pi/N;wave=np.cos(k*x)
                def field(t,y):
                    v,vp=y.reshape(2,2,N)
                    grad=np.fft.irfft(-modes**2*np.fft.rfft(v,axis=1),n=N,axis=1)
                    return np.stack([vp,flow(np.sum(v*v,axis=0))*v+g*grad]).ravel()
                evolved=[]
                for sign in [-1.,1.]:
                    y=np.zeros((2,2,N));y[0,0]=1+sign*eps*wave;y[1,1]=charge
                    solution=integrate(field,y.ravel(),end,2e-12)(times).reshape(2,2,N,len(times))
                    evolved.append(2*np.einsum("axt,x->at",solution[0],wave)/N)
                fd=(evolved[1]-evolved[0])/(2*eps)
                checks.append(dict(grid=N,epsilon=eps,abs_error=float(np.max(abs(fd-target)))))
            assert max(v['abs_error'] for v in checks)<1e-5
            rows.append(dict(k=k,spatial_coefficient=g,tangent_cartesian=target[:,-1].tolist(),
                 volume_mode_today=float(2*base(end)[:2]@target[:,-1]),checks=checks))
    return dict(relational_end=end,volume_ratio=1.6,charge=charge,radial_cartesian_error=radial_error,
                background="r''=Q²/r³+1.5 r+4.5 r⁵-0.6 r⁷",
                coordinates="dimensionless relational rods; physical lengths and stress are uncalibrated",rows=rows)
if __name__=="__main__":print(json.dumps(run(),indent=2))
