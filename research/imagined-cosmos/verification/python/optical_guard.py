"""Test every optical first excursion directly at individual observation redshifts."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2
from optical_catalog import load
ROOT=Path(__file__).resolve().parents[1]
def run():
    d,C,_,_,_=load();z,zh,m=d['z'],d['zh'],d['m']
    lo=(z>=.25)&(z<=.50);hi=(z>=.82)&(z<=.96)
    guard=(z>=.97)&(z<=1.10);outer=(z>=1.20)&(z<=1.70)
    assert z[lo].max()<z[hi].min()<z[hi].max()<z[guard].min()<z[guard].max()<z[outer].min()
    ws=np.stack([lo/lo.sum()-hi/hi.sum(),outer/outer.sum()-guard/guard.sum()])
    mag=m-5*np.log10(1+zh)
    v=np.array([ws[0]@(mag-5*np.log10(z)),ws[1]@mag])
    V=ws@C@ws.T;S=np.sqrt(chi2.ppf(.99,2))
    chol=(np.linalg.cholesky(C).T@ws.T).T
    assert np.allclose(V,chol@chol.T,atol=1e-16,rtol=1e-13)
    lower=v-S*np.sqrt(np.diag(V))
    ew=json.loads((ROOT/'results/constrained-ringing.json').read_text())['ew']
    K=2*ew['negative_vacuum_abs_H2_eV2'];hc=1.973269804e-7;W=1e8
    L=hc*np.sqrt(ew['required_c']/(3*K));ae=1/2.70;ah=1/(1+max(z[hi]));al=1/(1+max(z[lo]))
    eta=10/np.sqrt(3)*hc**2/(K*W**2*ae);lam=eta/ae**2
    floor=al**2-(ah**3+ah*eta)/al-eta
    assert floor>0
    tol=2*W+L*(eta+lam)/(2*floor**1.5);D=3.085677581491367e16
    def caps(D):
        return 5/np.log(10)*np.log1p(np.array([tol*z[hi].max()/z[lo].min(),W])/D)
    cap=caps(D);separation=(v-cap)/np.sqrt(np.diag(V))
    # The nearest point on either face under metric V^-1 is its Gaussian conditional mean.
    inv=np.linalg.inv(V);dist=[]
    for i in range(2):
        x=v+V[:,i]*(cap[i]-v[i])/V[i,i]
        dist.append(float((x-v)@inv@(x-v)))
        assert abs(x[i]-cap[i])<1e-13
    assert np.allclose(np.array(dist),separation**2,atol=1e-10)
    proof=all(lower>cap)
    threshold=float(np.exp(brentq(lambda l:np.min(lower-caps(np.exp(l))),np.log(W),np.log(D)))) if proof else None
    result=dict(groups=dict(low=int(lo.sum()),high=int(hi.sum()),guard=int(guard.sum()),outer=int(outer.sum())),
        global_coverage='A right W window fits completely below z=1.70 for every high source, or the ordered outer-minus-guard log-distance difference is bounded by its cap.',
        means_mag=v.tolist(),covariance_mag2=V.tolist(),sigma_mag=np.sqrt(np.diag(V)).tolist(),simultaneous_99_radius=S,
        lower_99_mag=lower.tolist(),caps_at_one_pc_mag=cap.tolist(),signed_standard_deviations=separation.tolist(),
        nearest_halfspace_d2=dist,critical_d2=chi2.ppf(.99,2),floor_m=D,minimum_sufficient_foreground_m=threshold,
        max_low_curve_error_m=tol,all_trajectories_excluded=bool(proof),kernel_width_m=W,
        scope='Two-dimensional Gaussian projection of the released individual Pantheon covariance. Follow-up selection was disclosed after prior use of Pantheon. Reuse precludes independent observational confirmation.')
    (ROOT/'results/optical-guard.json').write_text(json.dumps(result,indent=2)+'\n')
    print('INDIVIDUAL TEST',json.dumps(result))
if __name__=='__main__':run()
