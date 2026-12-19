"""Compare a source-disjoint DES sample using the likelihood of the pinned release."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.stats import chi2

from curved_optics import analyze, source_groups, envelope, FOREGROUND
from curved_sources import check, DATA, BINS

ROOT = Path(__file__).resolve().parents[1]


def run(weighted=False):
    manifest,membership=check()
    saved=json.loads((ROOT/"results/curved-survey-identity.json").read_text())
    assert saved==manifest
    indices=np.array([i for i,_,_ in membership],dtype=int)
    with (DATA/"DES-SN5YR_HD.csv").open() as f:
        rows=list(csv.DictReader(f))
    assert all(rows[i]['CID'].strip()==n and int(rows[i]['IDSURVEY'])==10 for i,n,_ in membership)
    col=lambda n:np.array([float(v[n]) for v in rows])
    z,zh,mu,err=[col(n) for n in ['zHD','zHEL','MU','MUERR_FINAL']]
    with gzip.open(DATA/"STAT+SYS.txt.gz","rt") as f:
        N=int(f.readline());systematic=np.loadtxt(f).reshape(N,N)
    assert N==len(rows)==1829 and np.all(np.isfinite(systematic)) and np.all(err>0)
    asym=float(np.max(abs(systematic-systematic.T)))
    cov=(systematic+systematic.T)/2+np.diag(err**2)
    factor=np.linalg.cholesky(cov)
    cfg=source_groups(z[indices],zh[indices],mu[indices],cov[np.ix_(indices,indices)],BINS,
                      precision=1/err[indices]**2 if weighted else None)
    assert cfg['counts']==manifest['group_counts']
    # Reconstruct the projected covariance directly in the full published row order,
    # with an explicit statistical diagonal and no inverse-covariance slicing.
    retained=np.zeros(N,dtype=bool);retained[indices]=True
    groups=[retained&(lo<=z)&(z<=hi) for lo,hi in BINS]
    precision=1/err**2 if weighted else np.ones_like(err)
    group_weights=[t*precision/precision[t].sum() for t in groups]
    wl,wh,wg,wo=group_weights
    V=np.stack([wl-wh,wo-wg])
    sys2=V@systematic@V.T
    statistical=(V*err**2)@V.T
    direct=(sys2+sys2.T)/2+statistical
    chol=(V@factor)@(V@factor).T
    assert np.allclose(cfg['cov'],direct,rtol=2e-13,atol=6e-16)
    assert np.allclose(cfg['cov'],chol,rtol=2e-13,atol=6e-16)
    magnitude=mu-5*np.log10(1+zh)
    A=magnitude-5*np.log10(z)
    pair_mean=lambda x, left, right: np.average(
        x[groups[left]][:,None]-x[groups[right]][None,:],
        weights=precision[groups[left]][:,None]*precision[groups[right]][None,:])
    repeated=np.array([pair_mean(A,0,1),pair_mean(magnitude,3,2)])
    assert np.max(abs(repeated-cfg['means']))<2e-13
    b=json.loads((ROOT/"results/constrained-ringing.json").read_text())['ew']['negative_vacuum_abs_H2_eV2']
    result=analyze(cfg,b)
    widths=[]
    for width in (1e8,FOREGROUND/1000):
        both=[envelope(b,width,.1,sign,cfg)['caps_mag'] for sign in ('open','closed')]
        upper=np.max(both,axis=0)
        widths.append(dict(width_m=width,largest_allowed_sigma_at_observed_means_mag=((cfg['means']-upper)/np.sqrt(chi2.ppf(.99,2))).tolist(),
                           observed_sigma_mag=np.sqrt(np.diag(cfg['cov'])).tolist(),
                           worst_sign_error_inflation=float(min((cfg['means']-upper)/np.sqrt(chi2.ppf(.99,2)*np.diag(cfg['cov'])))),
                           worst_sign_mean_shift_mag=(cfg['lower']-upper).tolist()))
    records=[]
    for keep,weight in zip(groups,group_weights):
        records.append(dict(n=int(sum(keep)),errors_above_100_mag=int(sum(err[keep]>100)),
                            max_published_error_mag=float(max(err[keep])),median_error_mag=float(np.median(err[keep])),
                            effective_count=float(1/np.sum(weight**2)),max_weight=float(max(weight))))
    result.update(weighting="positive inverse released statistical variance" if weighted else "equal weights per source",
                  group_diagnostics=records,release="DES-SN5YR v1.2",source_identity=manifest['selected_ids_sha256'],
                  published_systematic_max_asymmetry_mag2=asym,projected_statistical_mag2=statistical.tolist(),
                  projected_systematic_mag2=((sys2+sys2.T)/2).tolist(),precision_at_delta_point_one=widths,
                  shared_evidence=manifest['dependence'])
    outname="curved-des-weighted.json" if weighted else "curved-des.json"
    (ROOT/"results"/outname).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print('DES',result['counts'],result['means_mag'],np.sqrt(np.diag(cfg['cov'])),result['lower_supports_99_mag'],
          result['both_signs_delta_supremum'],result['both_signs_sufficient_abs_b_at_delta_point_one_eV2'])
    print('COVARIANCE',direct.tolist(),'PRECISION',widths)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--weighted',action='store_true',help='Run the separately registered inverse-variance follow-up')
    run(parser.parse_args().weighted)
