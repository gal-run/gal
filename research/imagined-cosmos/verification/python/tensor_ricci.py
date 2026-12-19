"""Exact static-patch trace experiment, checked against conservative radial field solves."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.special import eval_jacobi, roots_legendre
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve

def Z(x,K,g,spin2,scalar):
    return g-sum(2*K*w/(s-2*K) for s,w in spin2)+sum(6*(4*K-x)*w/(x+s) for s,w in scalar)

def exact():
    K=F(1);g=F(1)
    two=[(F(2000002),F(1000000)),(F(201,100),F(1,3000))]
    zero=[(F(3,2),F(1,13)),(F(28),F(1,9))]
    xs=[F(0),F(3,5),F(4),F(10),F(28),F(100000)]
    rows=[]
    for x,y in zip(xs,xs[1:]):
        diff=Z(x,K,g,two,zero)-Z(y,K,g,two,zero)
        expected=6*(y-x)*sum(w*(s+4*K)/((x+s)*(y+s)) for s,w in zero)
        assert diff==expected and diff>=0
        rows.append(dict(x=float(x),y=float(y),difference=float(diff)))
    return rows

def trace(r):
    # Static compact density and pressure obey p'=(rho+p)*r/(1-r²).
    # Choose p=-.01(1-r²/R²)^6; infer rho=A*p'/r-p exactly.
    R=.46
    a=np.maximum(1-(r/R)**2,0.)
    p=-.01*a**6
    rho=(1-r*r)*(.12/R**2)*a**5-p
    return -rho+3*p

def basis(nmax):
    # Source is piecewise polynomial in r. Split at its support and integrate
    # each polynomial against the actual radial measure, including the exterior.
    nodes,weights=roots_legendre(256)
    r=np.r_[.23*(nodes+1),.46+.27*(nodes+1)]
    v=np.r_[.23*weights,.27*weights]*r*r
    D=trace(r)
    n=np.arange(nmax+1)
    pol=np.array([eval_jacobi(i,.5,0,1-2*r*r) for i in n])
    norm=1/(4*n+3)
    proj=pol@(v*D)/norm
    coeff=proj**2*norm
    full=np.sum(v*D**2)
    residual=np.sum(v*(D-proj@pol)**2)/full
    assert residual<2e-13 and abs(1-sum(coeff)/full)<2e-13, (residual,1-sum(coeff)/full)
    ell=np.arange(nmax+1)*2
    return ell*(ell+3),coeff/full

def field(N,s):
    f=np.linspace(0,1,N+1);dx=1/N;r=(f[:-1]+f[1:])/2
    vol=np.diff(f**3)/3
    c=f[1:-1]**2*(1-f[1:-1]**2)/dx
    grad=diags([-c,np.r_[0,c]+np.r_[c,0],-c],[-1,0,1],format='csc')
    u=spsolve(grad+diags(s*vol,format='csc'),vol*trace(r))
    return np.dot(vol*trace(r),u)/np.dot(vol,trace(r)**2)

def run():
    xs,w=basis(95)
    tests=[]
    for s in (.5,4.,20.,90.):
        expected=float(w@(s/(xs+s)))
        sol=[s*field(N,s) for N in (512,1024,2048)]
        assert abs(sol[-1]-expected)<5e-6 and abs(sol[-1]-expected)<abs(sol[0]-expected)/12, (s,expected,sol)
        g=s/(s+4)
        assert max(abs(Z(x,1.,g,[],[(s,g/6)])-s/(x+s)) for x in xs)<5e-15
        tests.append(dict(scalar_mass_squared_over_K=s,action='R plus positive R squared',static_vacuum=1.,
                          normalized_trace_overlap=expected,radial_cell_solves=sol))
    two=[(2.08,.04),(3.,.03)]
    scalar=[(.5,.008),(20.,.04)]
    V=Z(0.,1.,1.,two,scalar)
    W=float(w@np.array([Z(x,1.,1.,two,scalar) for x in xs]))
    other=1.-sum(2*a/(s-2) for s,a in two)+sum(6*a*((s+4)*field(2048,s)-1) for s,a in scalar)
    assert W<V and abs(other-W)<3e-7
    return dict(rational=exact(),radial_controls=tests,mixed=dict(static_response=V,overlap=W,
                finite_volume_overlap=other,cell_count=2048,scalar_harmonics=96),
                normalized_thresholds=[dict(target_response=e,one_sided_95_sigma_max=(1-e)/1.6448536269514722)
                                        for e in (0.,.1,.9,.99)],
                observable='Weighted negative Ricci variation times the known conserved source trace, divided by integrated squared trace. Regular static-patch horizon and center, no flux boundary term; includes matter and its support stresses.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    text=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(text)
    else:print(text,end='')
