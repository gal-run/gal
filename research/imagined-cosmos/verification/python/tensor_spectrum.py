"""Absolute normalization checks in position space on S8 and in flat two-body phase space."""
import argparse
import json
import math
from pathlib import Path
import mpmath as mp
import numpy as np
from scipy.special import loggamma

def density7(l,nu):
    a=1.75+.5j*l
    num=2*np.real(loggamma(a+nu)+2*loggamma(a)+loggamma(a-nu))
    sl=np.pi*l-np.log(2)+np.log(-np.expm1(-2*np.pi*l))
    den=np.log(32)+6.5*np.log(np.pi)+loggamma(3.5)+2*np.real(loggamma(3.5+1j*l))
    return np.exp(np.log(l)+sl+num-den)

def quadrature(nu,order=48):
    nodes,weights=np.polynomial.legendre.leggauss(order);s=[];w=[]
    for lo,hi,tail in [(0,1,False),(1,4,False),(4,12,False),(12,40,False),(0,1/40,True)]:
        x=(lo+hi)/2+(hi-lo)*nodes/2
        lam=1/x if tail else x
        j=1/x**2 if tail else 1
        s.extend(2.25+lam**2);w.extend((hi-lo)*weights*j*density7(lam,nu))
    return np.array(s),np.array(w)

def sphere(nus,degrees):
    nu=mp.mpc(nus);xs=[mp.mpf(l*(l+7)+10) for l in degrees]
    coeff=[1/mp.fprod(x-z for z in xs if z!=x) for x in xs]
    poly=[]
    for j in range(max(degrees)+1):
        poly.append(sum(w*mp.rf(-l,j)*mp.rf(l+7,j)/(mp.rf(4,j)*mp.factorial(j)) for l,w in zip(degrees,coeff)))
    assert max(map(abs,poly[:3]))<mp.mpf('1e-47')
    norm=mp.gamma(mp.mpf('3.5')+nu)*mp.gamma(mp.mpf('3.5')-nu)/((4*mp.pi)**4*6)
    def integrand(u):
        hyp=mp.hyp2f1(mp.mpf('.5')+nu,mp.mpf('.5')-nu,4,1-u)
        return (1-u)**3*hyp**2*sum(a*u**j for j,a in enumerate(poly[3:]))
    val=128*mp.pi**4/3*norm**2*mp.quad(integrand,[0,mp.mpf('.05'),mp.mpf('.5'),1])
    return float(mp.re(val))

def run():
    mp.mp.dps=52;rows=[]
    for d in (0.,.12,1.75,4.):
        nu=complex(np.sqrt(complex(2.25-d)));s,w=quadrature(nu)
        for ns in ([0,1,2,3],[0,2,4,6]):
            aa=[n*(n+7)+10 for n in ns]
            raw=-sum(w/np.prod([s+x for x in aa],axis=0))
            other=sphere(nu,ns)
            relative=abs(raw/other-1)
            assert relative<8e-9
            rows.append(dict(d=d,degrees=ns,sphere=other,principal_spectrum=float(raw),relative_error=float(relative)))
    flat=[]
    for mass,ss in ((0.,3.),(.4,.8),(1.,10.),(2.,19.)):
        r4=math.sqrt(1-4*mass**2/ss)/(16*math.pi**2)
        # Phase-space measure: S_(d-1)/(2π)^d * k^(d-2)/(8*E); normalized to d=3.
        momentum=math.sqrt(ss/4-mass**2)
        A=lambda d:2**(1-d)*math.pi**(-d/2)/math.gamma(d/2)
        from_lift=16*math.pi**2*r4*A(7)/A(3)*momentum**4
        published=math.sqrt(1-4*mass**2/ss)*(ss/4-mass**2)**2/(60*math.pi**2)
        assert abs(from_lift/published-1)<2e-14
        flat.append(dict(mass=mass,s=ss,lifted_density=from_lift,published_spin_two=published))
    return dict(sphere_tests=rows,flat_spin_two=flat,support='s >= 9/4; the limiting d=0 is a check of the differentiated tensor kernel only.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();body=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(body)
    else:print(body,end='')
