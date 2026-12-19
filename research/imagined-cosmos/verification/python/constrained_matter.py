"""Discrimination available from one independent Gaussian measurement of Omega_m."""
from pathlib import Path
import json
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
from scipy.special import rel_entr
from local_horizon import distances, OMEGA_RANGE, RADIATION_TO_DUST
from local_horizon_pantheon import read_data

V = Path(__file__).resolve().parents[1]
MODELS = ('horizon', 'lcdm')


def calibration(n=1401):
    data, cov = read_data()
    use = data['zcmb'] <= .30
    assert use.sum() == 26
    z, zh, y = (data[k][use] for k in ('zcmb','zhel','mb'))
    grid = np.linspace(*OMEGA_RANGE, n)
    c = cov[np.ix_(use,use)]
    chol = cho_factor(c)
    w = cho_solve(chol,np.ones(len(y)))
    # An independent marginalization eliminates the common intercept by differencing
    # against the first bin. It must give the same normalized parameter density.
    difference = np.eye(len(y))[1:]-np.eye(len(y))[0]
    dc = cho_factor(difference@c@difference.T)
    densities = []
    checks = []
    for model in MODELS:
        residual = np.array([y-5*np.log10(distances(model,x,RADIATION_TO_DUST,z,zh)) for x in grid])
        centered = residual-((residual@w)/w.sum())[:,None]
        ll = -.5*np.einsum('ij,ji->i',centered,cho_solve(chol,centered.T))
        dif = residual@difference.T
        independent = -.5*np.einsum('ij,ji->i',dif,cho_solve(dc,dif.T))
        error = np.max(abs((ll-ll.max())-(independent-independent.max())))
        assert error < 5e-10
        mass = np.exp(ll-ll.max())
        mass[[0,-1]] *= .5
        densities.append(mass/mass.sum())
        checks.append(float(error))
    return grid,np.array(densities),checks


def on_grid(x,w,sigma):
    dx = x[1]-x[0]
    pad = max(2,int(np.ceil(9*sigma/dx)))
    y = x[0]+dx*np.arange(-pad,len(x)+pad)
    arr = np.pad(w,((0,0),(pad,pad)))
    if sigma:
        arr = gaussian_filter1d(arr,sigma/dx,axis=1,mode='constant',truncate=9)
    arr /= arr.sum(axis=1)[:,None]
    return y,arr


def metrics(x,w,sigma):
    y,(p,q) = on_grid(x,w,sigma)
    odds = np.zeros_like(y)
    nonzero = (p>0)&(q>0)
    odds[nonzero] = np.log(p[nonzero])-np.log(q[nonzero])
    def quant(values,weights):
        order=np.argsort(values)
        return float(np.interp(.5,np.cumsum(weights[order]),values[order]))
    return dict(sigma=float(sigma),accuracy=float(.5*np.maximum(p,q).sum()),
                accuracy_given_truth=[float(p[p>=q].sum()),float(q[p<q].sum())],
                expected_log_odds=[float(rel_entr(a[nonzero],b[nonzero]).sum()) for a,b in [(p,q),(q,p)]],
                at_least_ten_to_one=[float(p[odds>=np.log(10)].sum()),float(q[odds<=-np.log(10)].sum())],
                median_log_odds=[quant(odds,p),quant(-odds,q)])


def run():
    x,w,checks=calibration()
    sigmas=[0,.005,.01,.02,.03,.04,.05,.06,.08,.10,.15]
    rows=[metrics(x,w,s) for s in sigmas]
    assert np.all(np.diff([r['accuracy'] for r in rows])<=0)
    def largest(target):
        if target(0)<0:return None
        return float(brentq(target,0,.25,xtol=1e-6))
    accuracy=largest(lambda s:metrics(x,w,s)['accuracy']-.90)
    median=largest(lambda s:min(metrics(x,w,s)['median_log_odds'])-np.log(10))
    xc,wc,_=calibration(701)
    err=max(abs(metrics(xc,wc,s)['accuracy']-r['accuracy']) for s,r in zip(sigmas,rows))
    assert err<3e-5
    # Independent sampling of the convolved experiment, keeping both tails.
    rng=np.random.default_rng(90817)
    s=.03;y,(p,q)=on_grid(x,w,s);recovery=[]
    for j,sign in [(0,1),(1,-1)]:
        trials=rng.choice(x,240000,p=w[j])+rng.normal(0,s,240000)
        diff=np.interp(trials,y,p-q)
        recovery.append(float(np.mean(sign*diff>0)))
    assert max(abs(a-b) for a,b in zip(recovery,rows[4]['accuracy_given_truth']))<.003
    out=dict(models=list(MODELS),grid=[float(x[0]),float(x[-1]),len(x)],calibration_bins=26,
             conditional_model_medians=[float(np.interp(.5,np.cumsum(a),x)) for a in w],
             intercept_elimination_error=checks,grid_accuracy_error=err,monte_carlo_sigma=s,
             monte_carlo_accuracy_given_truth=recovery,results=rows,
             largest_sigma_for_90percent_classification=accuracy,largest_sigma_for_both_medians_ten_to_one=median,
             assumption='Unbiased independent Gaussian measurement of total Omega_m, shared uniform Omega_m prior, equal model odds; ignores the error in obtaining Omega_m from a real survey.')
    (V/'results/constrained-matter.json').write_text(json.dumps(out,indent=2)+'\n')
    print('MATTER',json.dumps(dict(perfect=rows[0],threshold90=accuracy,thresholdBF=median,check=err)))


if __name__=='__main__':
    run()
