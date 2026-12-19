"""Fit the registered closed cycle and flat comparator to original Pantheon with its full covariance."""
import gzip,hashlib,io,json
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import cholesky,solve_triangular,cho_solve
from scipy.optimize import differential_evolution,minimize,minimize_scalar
from numpy.polynomial.legendre import leggauss
from chiral_harmonics import ROOT

def read_sample():
    root=ROOT/'inputs/rolling-pantheon-full'; prov=json.loads((root/'provenance.json').read_text())
    blobs=[]
    for v in prov['sources'].values():
        b=gzip.decompress((root/v['filename']).read_bytes())
        assert hashlib.sha256(b).hexdigest()==v['sha256']
        blobs.append(b)
    names=blobs[0].splitlines()[0].decode().lstrip('#').split()
    fields=('zcmb','zhel','mb','dmb')
    values=np.loadtxt(io.BytesIO(blobs[0]),usecols=[names.index(k) for k in fields])
    table=dict(zip(fields,values.T))
    sys=np.fromstring(blobs[1].decode(),sep=' ');n=len(values)
    assert n==int(sys[0])==1048
    C=sys[1:].reshape(n,n)+np.diag(table['dmb']**2)
    return table['zcmb'],table['zhel'],table['mb'],C,prov['doi']

def closed(z,zh,e,u):
    if not (2/3<=e<=1 and -1<u<1):return None
    past=((1+e*u)/(1+z)-1)/e
    if np.min(past)<=-1 or np.max(past)>=1:return None
    te=np.sqrt((1-past)/(1+past)); t0=np.sqrt((1-u)/(1+u))
    b=(1-e)/(1+e)
    x=(te-t0)/(1+b*t0*te)
    phase=np.sqrt(2)*e/(1+e)*x
    if b>0:
        y=np.sqrt(b)*x
        phase=phase*np.arctan(y)/y
    if np.any(phase<=0) or np.max(phase)>=np.pi:return None
    return (1+zh)*np.sqrt(2*(1-u*u))*np.sin(phase)

nodes,weights=leggauss(28)
def flat(z,zh,m):
    return (1+zh)*z/2*(1/np.sqrt(m*((z[:,None]*(nodes+1)/2+1)**3-1)+1)@weights)

class Fit:
    def __init__(self,z,zh,observed,C):
        self.z=z;self.zh=zh;self.y=observed
        self.L=cholesky(C,lower=True,check_finite=False)
        self.ones=self.white(np.ones(len(z)))
    def white(self,x):return solve_triangular(self.L,x,lower=True,check_finite=False)
    def profile(self,model,param):
        dl=closed(self.z,self.zh,*param) if model=='cycle' else flat(self.z,self.zh,param[0])
        if dl is None:return 1e10,0.
        d=self.white(self.y-5*np.log10(dl))
        a=(self.ones@d)/(self.ones@self.ones)
        return float((d-a*self.ones)@(d-a*self.ones)),float(a)
    def solve(self,model,checks=True):
        fun=lambda p:self.profile(model,p)[0]
        if model=='flat':
            f=minimize_scalar(lambda m:fun([m]),bounds=(0.,1.),method='bounded',options={'xatol':1e-12})
            pars=[float(f.x)]; value,offset=self.profile(model,pars)
            return dict(parameters=pars,chi2=value,intercept=offset)
        limits=[(2/3,1),(-1+1e-9,1-1e-9)]
        de=differential_evolution(fun,limits,seed=9112,popsize=18,tol=1e-11,polish=False,maxiter=210)
        records=[(float(de.fun),list(de.x))]
        # Inspect the endpoints in e independently, including the smooth e=1 limiting shape.
        for e in (2/3,1.):
            us=np.linspace(-.9999,.9999,301);c=np.array([fun([e,u]) for u in us]);j=int(np.argmin(c))
            if c[j]<1e9:
                f=minimize_scalar(lambda u:fun([e,u]),bounds=(us[max(0,j-2)],us[min(len(us)-1,j+2)]),
                                  method='bounded',options={'xatol':1e-12})
                records.append((float(f.fun),[e,float(f.x)]))
        if checks:
            grid=[(fun([e,u]),[e,u]) for e in np.linspace(2/3,1,32) for u in np.linspace(-.975,.975,50)]
            for _,v in sorted(grid,key=lambda v:v[0])[:6]:
                f=minimize(fun,v,method='Nelder-Mead',bounds=limits,options={'xatol':1e-10,'fatol':1e-9,'maxiter':600})
                records.append((float(f.fun),list(f.x)))
        value,pars=min(records,key=lambda row:row[0])
        value,offset=self.profile(model,pars)
        assert abs(value-de.fun)<2e-5
        return dict(parameters=list(map(float,pars)),chi2=value,intercept=offset,DE_chi2=float(de.fun),
                    extrema_checks=[x[0] for x in records])
def main():
    z,zh,y,C,doi=read_sample(); full=Fit(z,zh,y,C);lo=z<.6;hi=~lo
    low=Fit(z[lo],zh[lo],y[lo],C[np.ix_(lo,lo)])
    cross=C[np.ix_(hi,lo)];cl=C[np.ix_(hi,hi)]-cross@cho_solve((low.L,True),cross.T)
    L=cholesky(cl,lower=True); out={}
    for name in ('cycle','flat'):
        allfit=full.solve(name); train=low.solve(name);par=train['parameters']
        curve=closed(z,zh,*par) if name=='cycle' else flat(z,zh,par[0])
        if curve is None:
            predictive=dict(domain_failure=True)
        else:
            raw=y-train['intercept']-5*np.log10(curve)
            cond=raw[hi]-cross@cho_solve((low.L,True),raw[lo])
            w=solve_triangular(L,cond,lower=True)
            predictive=dict(domain_failure=False,conditional_chi2=float(w@w))
        out[name]=dict(full=allfit,train=train,high_redshift_at_training_fit=predictive)
    e,u=out['cycle']['full']['parameters']; ztest=np.linspace(.005,max(z),17)
    # Independent numerical photon propagation in the metric, including the closed-space sine.
    tau0=-np.arccos(u); errors=[]
    for rz in ztest:
        ue=((1+e*u)/(1+rz)-1)/e
        chi=e/np.sqrt(2)*quad(lambda t:1/(1+e*np.cos(t)),-np.arccos(ue),tau0,epsabs=1e-13)[0]
        dl=(1+rz)*np.sqrt(2*(1-u*u))*np.sin(chi)
        errors.append(abs(closed(np.array([rz]),np.array([rz]),e,u)[0]/dl-1))
    assert max(errors)<5e-12
    print(json.dumps(dict(survey='Original Pantheon',doi=doi,N=len(z),N_train=int(sum(lo)),N_high=int(sum(hi)),
                          redshift_min=float(z.min()),redshift_max=float(z.max()),model_fits=out,
                          delta_chi2_full=out['cycle']['full']['chi2']-out['flat']['full']['chi2'],
                          max_relative_optics_error=max(errors),first_image=True),indent=2))
if __name__=='__main__':main()
