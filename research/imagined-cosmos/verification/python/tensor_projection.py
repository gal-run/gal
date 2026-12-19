"""Pauli–Villars comparison of two independently constructed retarded stress responses.

All squared masses are in units of H². The tensor side uses the dimension-eight
bubble. The trace side uses a four-dimensional bubble derivative and an independent
coincident Green function. No subtraction is matched at the exceptional point.
"""
from pathlib import Path
import argparse
import json
import mpmath as mp
import numpy as np

weights=(1,-3,3,-1)

def density(n,lam,nu):
    z=mp.mpf(n)/4+mp.j*lam/2
    logprod=2*mp.re(mp.loggamma(z+nu)+2*mp.loggamma(z)+mp.loggamma(z-nu))
    den=mp.log(32)+(mp.mpf(n)/2+3)*mp.log(mp.pi)+mp.loggamma(mp.mpf(n)/2)+2*mp.re(mp.loggamma(mp.mpf(n)/2+mp.j*lam))
    return mp.exp(mp.log(lam)+mp.log(mp.sinh(mp.pi*lam))+logprod-den)

def ratio(s,nu):
    return s*((s+4*nu**2)**2-36*nu**2)/(960*mp.pi**2*(s+4))

def atom(nu):
    dim=mp.mpf('1.5')-nu
    if mp.im(dim) or dim>=mp.mpf('.75'):return None
    s=2*dim*(3-2*dim)
    r=mp.gamma(mp.mpf('1.5')-dim)**2*mp.gamma(dim)**2/(4*mp.pi**(mp.mpf('2.5'))*mp.gamma(mp.mpf('1.5')-2*dim)*mp.gamma(2*dim))
    return s,r

def harmonic(d):
    nu=mp.sqrt(mp.mpf('2.25')-d)
    return (d-2)*mp.re(mp.digamma(mp.mpf('1.5')+nu)+mp.digamma(mp.mpf('1.5')-nu))/(16*mp.pi**2)

def pv(d0,spacing,order):
    masses=[d0+i*spacing for i in range(4)]
    assert all(abs(sum(w*d**a for w,d in zip(weights,masses)))<mp.mpf('1e-50') for a in (0,1,2))
    nus=[mp.sqrt(mp.mpf('2.25')-d) for d in masses]
    Q=sum(w*harmonic(d) for w,d in zip(weights,masses))
    atoms=mp.mpf(0)
    for w,d,nu in zip(weights,masses,nus):
        a=atom(nu)
        if a:atoms-=w*(d-2)**2*a[1]/(a[0]+4)**2
    x,g=np.polynomial.legendre.leggauss(order)
    vals=[mp.mpf(0),mp.mpf(0)]
    for lo,hi,tail in [(0,.25,False),(.25,1,False),(1,4,False),(4,12,False),(12,32,False),(0,1/32,True)]:
        for node,weight in zip(x,g):
            u=mp.mpf(lo)+(mp.mpf(hi)-lo)*(1+mp.mpf(float(node)))/2
            q=1/u if tail else u
            jac=(mp.mpf(hi)-lo)*mp.mpf(float(weight))/2*(1/u**2 if tail else 1)
            s=mp.mpf('2.25')+q*q
            r3=[density(3,q,nu) for nu in nus]
            r7=[density(7,q,nu) for nu in nus]
            vals[0]+=jac*2*sum(w*r for w,r in zip(weights,r7))*2/(s*(s-2))
            vals[1]-=jac*2*sum(w*(d-2)**2*r for w,d,r in zip(weights,masses,r3))/(s+4)**2
    tensor=24*mp.pi**2*vals[0];trace=Q/2+vals[1]+atoms
    return dict(masses=[float(d) for d in masses],Q=float(Q),tensor_24pi2_step=float(tensor),
                trace_half_tadpole_plus_bubble=float(trace),difference=float(abs(tensor-trace)),
                isolated_trace_contribution=float(atoms),quadrature_order=order)

def run():
    with mp.workdps(63):
        rows=[]
        for base,step in [('.12','.8'),('.47','1.4'),('1.90','1.1'),('3.2','2.5')]:
            a=pv(mp.mpf(base),mp.mpf(step),20);b=pv(mp.mpf(base),mp.mpf(step),32)
            b['quadrature_change']=abs(a['tensor_24pi2_step']-b['tensor_24pi2_step'])
            rows.append(b)
        comparisons=[]
        for d in ('.12','1.2','2','8'):
            nu=mp.sqrt(mp.mpf('2.25')-mp.mpf(d))
            for l in ('.1','1','9','64'):
                q=mp.mpf(l);s=q*q+mp.mpf('2.25')
                r=density(7,q,nu);ind=mp.re(density(3,q,nu)*ratio(s,nu))
                assert abs(r/ind-1)<mp.mpf('1e-52')
                comparisons.append(dict(delta=d,lambda_value=l,relative_error=mp.nstr(abs(r/ind-1),6)))
        ok=all(r['difference']<2e-10 and r['quadrature_change']<2e-9 for r in rows)
        return dict(pv_weights=list(weights),mass_sums_cancel_through_power=2,
                    independent_ward_comparisons=rows,density_recurrence=comparisons,
                    predeclared_ward_tolerance=2e-10,all_pass=ok)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(data)
    else:print(data,end='')
