"""Real-time shear perturbations of direction-dependent Klein–Gordon modes."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.special import hankel1,h1vp

def one(d,p,k,T,n):
    eig=np.array([1.,-1/3,-2/3]);norm=eig@eig
    n=np.array(n,dtype=float);n/=np.linalg.norm(n);direction=n**2@eig
    nu=np.sqrt(2.25-d);start=k*np.exp(T);eps=2e-5
    def history(t):
        a=np.exp(t);r=(1-np.cos(np.pi*(t+T)/T))/2
        return a**p*r,a**p*(p*r+np.pi*np.sin(np.pi*(t+T)/T)/(2*T))
    def chi(x):return np.sqrt(np.pi*x/2)*hankel1(nu,x)
    ic=(chi(start),chi(start)/(2*start)+np.sqrt(np.pi*start/2)*h1vp(nu,start))
    def solve(sign):
        def derivative(x,y):
            f,fp=history(np.log(k/x))
            # xi=-1; the shear correction to scalar curvature starts at quadratic order.
            freq=n**2@np.exp(-eig*sign*eps*f)+(d-2-norm*eps**2*fp**2/4)/x**2
            return (y[1],-freq*y[0])
        s=solve_ivp(derivative,(start,k),ic,method='DOP853',rtol=3e-12,atol=4e-14)
        assert s.success
        return abs(s.y[0,-1])**2/(2*k)
    nonlinear=(solve(1)-solve(-1))/(2*eps)
    def tangent(x,y):
        omega=1+(d-2)/x**2;f,_=history(np.log(k/x))
        return (y[1],-omega*y[0],y[3],-omega*y[2]+direction*f*y[0])
    st=solve_ivp(tangent,(start,k),(*ic,0j,0j),method='DOP853',rtol=3e-12,atol=4e-14)
    assert st.success
    tangent_value=np.real(st.y[0,-1].conjugate()*st.y[2,-1])/k
    def lifted_mode(t):return np.sqrt(np.pi)/2*np.exp(-3.5*t)*hankel1(nu,k*np.exp(-t))
    end=lifted_mode(0)
    def retarded(t):
        f,_=history(t)
        return -2*np.exp(7*t)*np.imag(end**2*lifted_mode(t).conjugate()**2)*f*np.exp(-2*t)
    disp=k*k*direction*quad(retarded,-T,0,epsabs=1e-12,epsrel=3e-12,limit=150)[0]
    error=max(abs(nonlinear-disp),abs(tangent_value-disp))/(1+abs(disp))
    assert error<3e-7
    return dict(d=d,p=p,k=k,history_efolds=T,directional_projection=direction,
                anisotropic_metric=nonlinear,tangent=tangent_value,eight_dimensional_retarded=disp,
                normalized_max_difference=error)

def run():
    rows=[one(d,p,k,T,n) for d in (.12,1.75) for p in (-1.,-.4,0.,.8)
          for k,T,n in ((.3,2.,[1,2,3]),(1.2,2.5,[3,-1,2]))]
    E=np.array([[2.,3.,-1.],[3.,-1.,4.],[-1.,4.,-1.]])
    u,w=np.polynomial.legendre.leggauss(6);angular=0.
    for z,g in zip(u,w):
        for theta in np.arange(16)*2*np.pi/16:
            n=np.array([np.sqrt(1-z*z)*np.cos(theta),np.sqrt(1-z*z)*np.sin(theta),z])
            angular+=g*(n@E@n)**2/32
    exact=2*np.trace(E@E)/15
    assert abs(angular-exact)<2e-13
    return dict(controls=rows,angular_integral=angular,exact_angular_average=exact,
                preparation='Smooth finite initial preparation in both integrations, before the contact terms are added.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();body=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(body)
    else:print(body,end='')
