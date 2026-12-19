"""Subtracted spectral representation of the free-scalar bubble in four-dimensional de Sitter.

The normalization is for G(x,x')². The Wick-square connected correlator is 2G²;
the linear variation of the scalar mass term in the action contains a factor 1/2.
"""
import argparse
import json
from pathlib import Path
from functools import lru_cache

import mpmath as mp
import numpy as np
from scipy.integrate import quad
from scipy.special import loggamma

PI=np.pi
def principal_density(lam,delta_dim):
    """Density on the full real principal-series axis (lambda >= 0 here)."""
    if lam==0:return 0.
    nu=1.5-float(delta_dim)
    a=.5j*lam+.75
    num=2*np.real(loggamma(a+nu)+2*loggamma(a)+loggamma(a-nu))
    logsinh=PI*lam-np.log(2.)+np.log(-np.expm1(-2*PI*lam))
    den=np.log(32.)+4.5*np.log(PI)+np.real(loggamma(1.5))+2*np.real(loggamma(1.5+1j*lam))
    return float(np.exp(np.log(lam)+logsinh+num-den))

def discrete(delta_dim):
    D=mp.mpf(delta_dim)
    if D>=mp.mpf('.75'):return None
    s=2*D*(3-2*D)
    r=mp.gamma(mp.mpf('1.5')-D)**2*mp.gamma(D)**2/(4*mp.pi**mp.mpf('2.5')*mp.gamma(mp.mpf('1.5')-2*D)*mp.gamma(2*D))
    return s,r

def continuum(delta_dim,f,limit=8192):
    """One subtraction makes the tail integrable. Beyond limit use its flat-space leading density."""
    D=float(delta_dim)
    edges=[0,1,4,12,32,100,300,1000,3000,limit]
    edges=sorted(set(v for v in edges if v<=limit))
    def value(q):return 2*principal_density(q,D)*f(2.25+q*q)
    parts=[quad(value,l,r,epsabs=2e-15,epsrel=2e-11,limit=100)[0] for l,r in zip(edges,edges[1:])]
    def tail(v):
        if v==0:return 0.
        return float(f(2.25+1/v**2)/(8*PI**2*v**3))
    return float(sum(parts)+quad(tail,0,1/limit,epsabs=1e-25,epsrel=1e-10)[0])

def subtracted(L,D,cutoff=8192):
    L=mp.mpf(L);m=discrete(D)
    disc= -m[1]*L/(m[0]*(m[0]+L)) if m else 0
    lf=float(L);cont=continuum(D,lambda s:-lf/(s*(s+lf)),cutoff)
    return disc+mp.mpf(cont)

def euclidean(degree,D):
    """Independent coordinate-space integral on S^4. Harmonic of order l minus its constant mode."""
    D=mp.mpf(D);norm=mp.gamma(D)*mp.gamma(3-D)/(16*mp.pi**2)
    def harmonic(z):
        # Stable divided difference of a finite Gegenbauer polynomial at z=1.
        u=(1-z)/2
        return sum(mp.rf(-degree,k)*mp.rf(degree+3,k)/(mp.rf(2,k)*mp.factorial(k))*u**(k-1) for k in range(1,degree+1))
    def integrand(u):
        if u==0:return mp.mpf(-degree*(degree+3))/(32*mp.pi**2)
        if u==1:return 0
        # Euler's transformation represents the leading short-distance singularity explicitly.
        g_times_u=norm*mp.hyp2f1(2-D,D-1,2,1-u)
        return 16*mp.pi**2*(1-u)*g_times_u**2*harmonic(1-2*u)
    return mp.quad(integrand,[0,mp.mpf('.005'),mp.mpf('.1'),mp.mpf('.5'),1])

def controls():
    mp.mp.dps=43
    cases=[]
    for x in ('0.1','0.4','0.9','1'):
        D=mp.mpf(x);terms=discrete(D)
        for l in (1,2,3):
            L=l*(l+3);a=subtracted(L,D);b=euclidean(l,D);change=abs(a-subtracted(L,D,1024))
            assert abs(a-b)<mp.mpf('3e-11')*(1+abs(b)),(x,l,a,b)
            cases.append(dict(Delta=x,degree=l,L=L,spectral=float(a),sphere=float(b),
                              absolute_difference=float(abs(a-b)),cutoff_change=float(change),
                              complementary_mass_squared=None if terms is None else float(terms[0])))
    return dict(normalization='H=1; one local subtraction I(L)-I(0) for the kernel G²',cases=cases)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    body=json.dumps(controls(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(body)
    else:print(body,end='')
