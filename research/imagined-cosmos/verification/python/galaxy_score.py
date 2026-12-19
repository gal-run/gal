"""Conditional line-of-sight predictions with distance quadrature and nested training folds."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from galaxy_profiles import V, store, RGRID
def load(tag):return json.loads((V/'results'/('flow-'+tag+'.json')).read_text())
def direction(ra,dec):
    a,d=np.deg2rad(ra),np.deg2rad(dec)
    return np.stack((np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)),axis=-1)
def data():
    return [r for r in json.loads((V/'inputs/core-local-catalog.json').read_text())['rows'] if r['VLG_km_s'] is not None]
def library():
    rows=load('gr')['rows']+[z for key in ('clock','fine') for z in load(key)['rows'] if z['status']=='regular']
    # Identical numerical profiles occur when curvature and kick vanish; retain one per model family.
    seen=set();keep=[]
    for s in rows:
        key=(s['family'],tuple(s['v']))
        if key not in seen:keep.append(s);seen.add(key)
    return keep
class Survey:
    def __init__(self,rows,fraction,nuisance,prior,order):
        self.rows=rows;self.order=order
        obs=data();col=lambda k:np.array([r[k] for r in obs])
        self.names=[r['name'] for r in obs];self.v=col('VLG_km_s');self.err=col('sigma_v_km_s')
        d=col('D_MW_Mpc');err_d=col('sigma_D_Mpc')
        self.sky=sky=direction(col('RA_deg'),col('Dec_deg'));n31=direction(10.6847,41.269);q=sky@n31;s=.77*fraction
        xx,ww=np.polynomial.hermite.hermgauss(order);xx=xx*np.sqrt(2);ww=ww/np.sqrt(np.pi)
        if prior=='modulus-volume':
            # Gaussian error in measured distance modulus. Integration in log d has a d^3 prior per log interval.
            D=d[:,None]*np.exp((err_d/d)[:,None]*xx);weight=ww*D**3
        else:
            D=d[:,None]+err_d[:,None]*xx
            weight=ww*np.maximum(D,0)**(2 if prior=='volume' else 0)*(D>0)
        D=np.maximum(D,1e-8);weight/=weight.sum(axis=1)[:,None]
        self.lw=np.log(np.maximum(weight,1e-300));R=np.sqrt(D*D+s*s-2*s*D*q[:,None])
        if np.max(R)>RGRID[-1]:raise ValueError('profile coverage')
        projection=(D-s*q[:,None])/R
        self.pred=np.stack([np.interp(R,RGRID,z['v'])*projection for z in rows])
        self.mu=(self.pred*weight).sum(axis=2);self.varD=((self.pred-self.mu[:,:,None])**2*weight).sum(axis=2)
        self.design=np.zeros((len(obs),order,0))
        if nuisance in ('dipole','dipole+tide'):
            self.design=np.broadcast_to(sky[:,None,:],(len(obs),order,3)).copy()
        if nuisance=='dipole+tide':
            axis=direction(283.754,15.7089);ax=sky@axis
            tide=(3*ax[:,None]*(D*ax[:,None]-s*(n31@axis))-(D-s*q[:,None]))/2
            self.design=np.concatenate((self.design,tide[:,:,None]),axis=-1)
        self.meanX=(self.design*weight[:,:,None]).sum(axis=1)
    def rank(self,idx,train):
        # A moment-matched approximation ranks candidates separately on every training fold.
        res=self.v[train]-self.mu[idx][:,train];X=self.meanX[train]
        var0=self.err[train]**2+self.varD[idx][:,train];sg=np.full(len(idx),32.)
        beta=np.zeros((len(idx),X.shape[1]))
        for _ in range(4):
            var=var0+sg[:,None]**2;w=1/var
            if X.shape[1]:
                A=np.einsum('it,tj,tk->ijk',w,X,X);b=np.einsum('it,it,tj->ij',w,res,X)
                beta=np.linalg.solve(A,b[:,:,None])[:,:,0]
            resid=res-beta@X.T
            sg=np.sqrt(np.clip((w**2*(resid**2-var0)).sum(axis=1)/(w*w).sum(axis=1),1,240**2))
        var=var0+sg[:,None]**2;rank=.5*np.sum(np.log(2*np.pi*var)+resid**2/var,axis=1)
        return rank,np.column_stack((np.log(sg),beta))
    def exact(self,k,train,initial):
        model=self.pred[k];v=self.v;err=self.err
        def points(x):
            s2=np.exp(2*x[0]);var=(err**2+s2)[:,None]
            diff=v[:,None]-model-self.design@x[1:]
            joint=self.lw-.5*(np.log(2*np.pi*var)+diff**2/var)
            point=logsumexp(joint,axis=1);weights=np.exp(joint-point[:,None])
            gs=(weights*s2*(diff**2/var**2-1/var)).sum(axis=1)
            gb=np.einsum('tq,tqj->tj',weights*diff/var,self.design)
            return point,np.column_stack((gs,gb))
        def objective(x):
            p,g=points(x);return -p[train].sum(),-g[train].sum(axis=0)
        res=minimize(objective,initial,jac=True,method='L-BFGS-B',
            bounds=[(0,np.log(240))]+[(-250,250)]*(len(initial)-1),options=dict(ftol=2e-13,gtol=2e-7,maxiter=180))
        if not res.success and np.max(abs(objective(res.x)[1]))>5e-4:raise RuntimeError(res.message)
        return float(res.fun),res.x,points(res.x)[0]
    def compare(self,folds,shortlist):
        inds={fam:np.array([i for i,z in enumerate(self.rows) if z['family']==fam]) for fam in ('GR','clock')}
        ans={fam:[] for fam in inds};n=len(self.v)
        for test in folds:
            train=np.ones(n,bool);train[test]=False
            for fam,idx in inds.items():
                rank,ini=self.rank(idx,train);order=np.argsort(rank)[:min(shortlist,len(idx))]
                best=None
                for i in order:
                    k=idx[i];nll,x,p=self.exact(k,train,ini[i])
                    if best is None or nll<best[0]:best=(nll,k,x,p,np.flatnonzero(order==i)[0])
                nll,k,x,p,rr=best;meta={key:val for key,val in self.rows[k].items() if key not in ('v','H_residual','initial_H','steps','tail','a','status')}
                ans[fam].append(dict(test=np.flatnonzero(~train).tolist(),score=p[test].tolist(),training_nll=nll,model=meta,rank=int(rr+1),sigma=float(np.exp(x[0])),nuis=x[1:].tolist(),point=p.tolist() if len(test)==0 else None))
        return ans
def stats(res):
    dif=np.array([sum(a['score'])-sum(b['score']) for a,b in zip(res['GR'],res['clock'])])
    return dict(GR_minus_clock=float(dif.sum()),paired_se=float(np.sqrt(len(dif))*np.std(dif,ddof=1)),folds=len(dif),max_selected_approximate_rank=max(y['rank'] for a in res.values() for y in a))
def main(stage):
    rows=library();options=[(.55,'dipole','flat'),(.50,'dipole','flat'),(.60,'dipole','flat'),(.55,'fixed','flat'),(.55,'dipole','volume'),(.55,'dipole+tide','flat'),(.55,'dipole','modulus-volume')]
    out=[]
    for i,(f,frame,prior) in enumerate(options):
        survey=Survey(rows,f,frame,prior,17)
        folds=[np.array([q]) for q in range(len(survey.v))]
        # Cut by signed dominant Cartesian coordinate. Empty blocks carry no information.
        sky=survey.sky;axis=np.argmax(abs(sky),axis=1);block=2*axis+(sky[np.arange(len(sky)),axis]>0);blocks=[np.flatnonzero(block==k) for k in np.unique(block)]
        leave=survey.compare(folds,5);multi=survey.compare(blocks,6)
        full=survey.compare([np.array([],int)],16)
        out.append(dict(fraction=f,frame=frame,prior=prior,summary=stats(leave),sky_summary=stats(multi),loo=leave,sky_blocks=multi,full=full))
        print('SCORE',i,stats(leave),stats(multi),[(k,z[0]['model'],z[0]['sigma']) for k,z in full.items()],flush=True)
        store(stage,dict(objects=survey.names,clock_size=sum(r['family']=='clock' for r in rows),GR_size=sum(r['family']=='GR' for r in rows),variants=out))
if __name__=='__main__':main('score')
