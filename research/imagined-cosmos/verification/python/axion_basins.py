"""Search the connected condensate cover of Example 1 at its deposited saxions."""
from pathlib import Path
import json, sys
import numpy as np
from scipy.optimize import minimize
from axion_quotient import CACHE, divisor_charges
from string_vacua_source import read_examples
from string_vacuum_audit import functions
from toric_vacuum_geometry import Geometry

def model(row):
    geom=Geometry(row,'dS')
    q=divisor_charges(row); c=np.array(row['dual coxeter numbers'])
    pf=np.array(row['Pfaffians']); active=abs(pf)>0
    t=np.array(row['kahler dS']); origin=np.array(row['phi dS'])
    gs=row['gs']; w0=abs(row['W0']); ref=row['V dS']; mirror=row['volTilde']
    args=(np.array(row['rigid divisors']),c,w0,gs,pf)
    kw=dict(bfield=np.array(row['bfield']),GV=np.array(row['GVs dS']),vtilde=mirror,
            c_uplift=row['c uplift'],CSFterm=row['CSFterm'])
    f=functions(CACHE); internals={}
    def trace(frame,event,arg):
        if event=='return' and frame.f_code is f['potential_km'].__code__:
            internals.update(frame.f_locals)
        return trace
    sys.settrace(trace)
    try:
        f['potential_km'](geom,t,origin,*args,**kw,uplift=False)
    finally:
        sys.settrace(None)
    a=internals
    amp=np.r_[1.+0j,a['Wnp'][active]]
    charges=np.vstack((np.zeros(len(t)),2*np.pi*q[active]/c[active,None]))
    d=-charges.T*amp
    X=a['y']@d/2
    def outer(z,w):return np.outer(z.conj(),w)
    mat=-d.T.conj()@a['kappa_matrix']@d+a['eps']*(4*outer(X,X)-
        2*gs*(outer(X,amp)+outer(amp,X))+a['eta']*gs**2*outer(amp,amp))
    mat*=a['prefactor']*w0**2/(128*mirror*ref)
    mat=(mat+mat.T.conj())/2
    vol=a['cy_volume']; uplift=(row['c uplift']/vol**(4/3)+gs**3*row['CSFterm']/vol**2)/ref
    def evaluate(x,hess=False):
        phase=np.exp(-1j*(charges@x)); h=mat@phase; local=h.conj()*phase
        e=float(np.vdot(phase,h).real+uplift)
        g=2*charges.T@local.imag
        if not hess:return e,g
        phased=phase.conj()[:,None]*mat*phase
        H=2*charges.T@(phased.real-np.diag(local.real))@charges
        return e,g,(H+H.T)/2
    def deposited(x):
        grad,e=f['gradient_potential_km'](geom,t,origin+x,*args,**kw,uplift=True,return_potential=True)
        return float(e/ref),grad/ref
    return evaluate,deposited,len(t),q,c,active

def main():
    row=next(read_examples(CACHE)); ev,dep,n,q,c,act=model(row)
    rng=np.random.default_rng(61126); z=np.zeros(n)
    e,g,h=ev(z,True); eig,rot=np.linalg.eigh(h);assert eig.min()>0
    white=rot/np.sqrt(eig); invwhite=(rot*np.sqrt(eig)).T
    def loss(u):
        e,g=ev(white@u)
        return e,white.T@g
    errs=[]
    for s in (0.,.031,.77):
        x=rng.normal(0,s,n)
        e,g=ev(x); oe,og=dep(x)
        errs.append(max(abs(e-oe),float(np.max(abs(g-og[n:])))))
    assert max(errs)<1e-7
    axes=np.flatnonzero(np.any(q[act&(c==6)]%6!=0,axis=0))
    seeds=[('deposition',z)]
    for i in (0,1,2):
        x=z.copy();x[axes[i]]=1;seeds.append(('single_integer_'+str(i),x))
    for j in range(6):
        seeds.append(('random_cell_'+str(j),rng.uniform(-2.5,2.5,n)))
    out=[]
    for name,x in seeds:
        fit=minimize(loss,invwhite@x,jac=True,method='L-BFGS-B',
                     options=dict(maxiter=900,ftol=1e-15,gtol=1e-10,maxls=45,maxcor=24))
        p=white@fit.x; e,g,h=ev(p,True); oe,og=dep(p); vals=np.linalg.eigvalsh(h)
        assert abs(e-oe)<2e-8 and np.max(abs(g-og[n:]))<2e-7
        out.append(dict(seed=name,iterations=int(fit.nit),solver_success=bool(fit.success),energy_ratio=e,
                        max_axion_gradient=float(np.max(abs(g))),min_axion_hessian=float(vals[0]),
                        max_saxion_gradient=float(np.max(abs(og[:n]))),start_energy_ratio=ev(x)[0]))
    print(json.dumps(dict(example=row['paper name'],effective_model='saxions at deposited coordinates',
                          random_seed=61126,active_branch_components=1,number_starts=len(out),
                          independent_energy_gradient_errors=errs,search=out),indent=2))

if __name__=='__main__':
    main()
