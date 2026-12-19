"""Cutting planes for a data-space witness, followed by exact dyadic polar checks."""
import json,math
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
from cone_dual import design,exact_signs,quadratic
from cone_survey import V
def cut(A,v):
    c=v[:,0];s=v[:,1];F=A[:,0]*c[:,None]**2+A[:,1]*(c*s)[:,None]+A[:,2]*s[:,None]**2
    return F/np.maximum(np.linalg.norm(F,axis=1),1e-260)[:,None]
def lower(u,y):
    a=[Fraction(float(q)) for q in u];b=[Fraction(float(q)) for q in y]
    t=sum(x*z for x,z in zip(a,b));n=sum(x*x for x in a)
    z=Fraction(math.floor((float(t)/np.linalg.norm(u)-1e-10)*1e8),10**8)
    assert t>0 and z>=0 and t*t>=z*z*n
    return float(z)
def one(model,res):
    A,y,base=design(model,res);m=len(A)
    norm=np.max(abs(A),axis=(1,2));B=A/np.maximum(1e-260,norm)[:,None,None]
    # Start from physical unit vectors and the weak direction of the auto sum.
    ids=np.unique(np.linspace(0,m-1,90).astype(int));_,u=np.linalg.eigh(quadratic(B[ids]@base))
    rows=[cut(B[ids],u[:,:,0])]
    for phi in np.arange(8)*np.pi/8:
        rows.append(cut(B[ids],np.tile([np.cos(phi),np.sin(phi)],(len(ids),1))))
    history=[];best=0.;witness=None;ineq=0
    for iteration in range(42):
        F=np.vstack(rows);margin=3e-6
        z=linprog(-y,A_ub=F,b_ub=np.full(len(F),-margin),bounds=(-1.,1.),method='highs',
                  options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9,'time_limit':18})
        if not z.success:history.append([iteration,len(F),str(z.message)]);break
        v=z.x
        if v@y<=0:break
        _,U=np.linalg.eigh(quadratic(B@v));W=cut(B,U[:,:,1]);q=W@v
        nb=int(np.sum(q>0));history.append([iteration,len(F),float(v@y/np.linalg.norm(v)),nb,float(q.max())])
        if nb<3:
            misses=exact_signs(A,v)
            if misses==0:
                best=lower(v,y);witness=v.tolist();ineq=m;break
        # Independent wavenumbers in up to 75 intervals reduce redundant nearly parallel cuts.
        points=[part[int(np.argmax(q[part]))] for part in np.array_split(np.arange(m),75) if q[part].max()>-margin*.01]
        if not points:break
        rows.append(W[points])
    return dict(lower=best,dual=witness,exact_node_checks=ineq,quadrature=m,history=history)
def main():
    out={}
    for name,res in [('regular',2048),('bridge',2048),('regular-fine',4096)]:
        out[name]=one(name,res);r=out[name]
        print('SEPARATOR',name,r['lower'],r['exact_node_checks'],r['history'][-1:] if r['history'] else [],flush=True)
    (V/'results/cone-separate.json').write_text(json.dumps(out,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
