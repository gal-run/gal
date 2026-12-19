"""Predict high-z binned Pantheon using only z<=0.30 for parameter calibration."""
from pathlib import Path
import json,hashlib,math,gzip,io
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.special import logsumexp
from scipy.optimize import minimize_scalar
from local_horizon import distances, RADIATION_TO_DUST, OMEGA_RANGE, present

VERIFY=Path(__file__).resolve().parents[1]
def read_data():
    src=VERIFY/'inputs'
    p=json.loads((src/'local-horizon-sources.json').read_text())
    raw={}
    for name,row in p['files'].items():
        data=gzip.decompress((src/row['repository_input']).read_bytes())
        assert hashlib.sha256(data).hexdigest()==row['sha256']
        raw[name]=io.BytesIO(data)
    d=np.genfromtxt(raw['local-horizon-pantheon-lcparam_DS17f.txt'],names=('zcmb','zhel','mb','dmb'),usecols=(1,2,4,5))
    cov=np.loadtxt(raw['local-horizon-pantheon-sys_DS17f.txt'])
    n=len(d)
    assert cov.size==1+n*n and cov[0]==n
    c=cov[1:].reshape(n,n)+np.diag(d['dmb']**2)
    assert np.allclose(c,c.T,rtol=0,atol=2e-12)
    np.linalg.cholesky(c)
    return d,c

def solve(model,radiation,grid_points=701):
    d,c=read_data()
    ix=d['zcmb']<=.30
    z,zh,y=d['zcmb'],d['zhel'],d['mb']
    grid=np.linspace(*OMEGA_RANGE,grid_points)
    shape=np.array([5*np.log10(distances(model,x,radiation,z,zh)) for x in grid])
    cl=c[np.ix_(ix,ix)]
    xl=cho_factor(cl)
    cross=c[np.ix_(~ix,ix)]
    K=cho_solve(xl,cross.T).T
    cond=c[np.ix_(~ix,~ix)]-K@cross.T
    t=np.ones(ix.sum())
    w=cho_solve(xl,t)
    variance=1/(t@w)
    ldiff=y[ix]-shape[:,ix]
    intercept=variance*(ldiff@w)
    r=ldiff-intercept[:,None]
    logtrain=-.5*np.einsum('ij,ji->i',r,cho_solve(xl,r.T))
    v=np.ones((~ix).sum())-K@t
    pred=shape[:,~ix]+ldiff@K.T+intercept[:,None]*v
    cp=cond+variance*np.outer(v,v)
    xp=cho_factor(cp)
    delta=y[~ix]-pred
    def gaussian(res,chol,n):
        return -.5*(n*np.log(2*np.pi)+2*np.log(np.diag(chol[0])).sum()+
                    np.einsum('ij,ji->i',res,cho_solve(chol,res.T)))
    logpredict=gaussian(delta,xp,len(v))
    measure=np.ones(grid_points);measure[[0,-1]]=.5
    weights=logtrain+np.log(measure)
    weights-=logsumexp(weights)
    score=logsumexp(weights+logpredict)
    mean=np.exp(weights)@pred
    sd=np.sqrt(np.diag(cp)+np.exp(weights)@((pred-mean)**2))
    def quantile(x):
        cumulative=np.cumsum(np.exp(weights))
        return float(np.interp(x,cumulative,grid))
    def profile(x):
        shape=5*np.log10(distances(model,x,radiation,z[ix],zh[ix]))
        resid=y[ix]-shape
        offset=variance*w@resid;resid-=offset
        return float(resid@cho_solve(xl,resid))
    op=minimize_scalar(profile,bounds=OMEGA_RANGE,method='bounded',options={'xatol':1e-10})
    assert op.success
    # The evidence ratio with one flat shared intercept reproduces the direct
    # conditional posterior mixture, including all training–test correlations.
    def log_evidence(yvec,sh,cov):
        fac=cho_factor(cov);u=np.ones(len(yvec));w=cho_solve(fac,u);var=1/(w@u)
        diff=yvec-sh;res=diff-(diff@w*var)[:,None]
        loglik=gaussian(res,fac,len(u))+.5*np.log(2*np.pi*var)
        return float(logsumexp(loglik+np.log(measure))-np.log(measure.sum()))
    crosscheck=log_evidence(y,shape,c)-log_evidence(y[ix],shape[:,ix],cl)
    assert abs(crosscheck-score)<1e-8
    result=dict(calibration_bins=int(ix.sum()),validation_bins=int((~ix).sum()),omega_MAP=float(op.x),calibration_chi2=float(op.fun),calibration_omega_q16_50_84=[quantile(q) for q in [.16,.5,.84]],boundary_probability=float(np.exp(weights[(grid<.035)|(grid>.935)]).sum()),magnitude_offset_mean=float(np.exp(weights)@intercept),conditional_log_predictive=float(score),evidence_ratio_check=crosscheck,bin_z=z[~ix].tolist(),bin_obs=y[~ix].tolist(),bin_prediction=mean.tolist(),prediction_sd=sd.tolist(),calibration_z_range=[float(min(z[ix])),float(max(z[ix]))],validation_z_range=[float(min(z[~ix])),float(max(z[~ix]))],shared_radiation_to_dust=radiation)
    if model=='horizon':
        length,s=present(float(op.x),radiation)
        result['calibration_best_conformal_span_in_matter_time_units']=length
    return result

def run():
    output={}
    for rad in [RADIATION_TO_DUST,RADIATION_TO_DUST/2,2*RADIATION_TO_DUST]:
        results={k:solve(k,rad) for k in ['horizon','lcdm']}
        results['horizon_minus_LCDM']=results['horizon']['conditional_log_predictive']-results['lcdm']['conditional_log_predictive']
        output[str(rad)]=results
    rad=RADIATION_TO_DUST; coarse={k:solve(k,rad,351)['conditional_log_predictive'] for k in ['horizon','lcdm']}
    ref=output[str(rad)]
    err=max(abs(v-ref[k]['conditional_log_predictive']) for k,v in coarse.items())
    assert err<.002
    out=dict(protocol='Low-z training, conditional high-z predictions, flat common prior in Omega_m0 and common flat magnitude intercept. Same public sample used elsewhere in the project.',main=ref,radiation_variations=output,coarse_grid_score_error=err,omega_prior=list(OMEGA_RANGE),grid_points=701)
    (VERIFY/'results/local-horizon-pantheon.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PANTHEON',json.dumps({k:{j:v for j,v in a.items() if j in ('calibration_bins','validation_bins','omega_MAP','calibration_chi2','calibration_omega_q16_50_84','conditional_log_predictive','boundary_probability')} for k,a in ref.items() if isinstance(a,dict)}))
    print('DELTA',ref['horizon_minus_LCDM'],'RADIATION',[a['horizon_minus_LCDM'] for a in output.values()],'GRID',err)

if __name__=='__main__':
    run()
