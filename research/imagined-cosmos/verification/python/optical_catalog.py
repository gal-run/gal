"""Re-evaluate the fixed redshift contrast on individual Pantheon SNe without bin centers."""
import gzip, hashlib, io, json, urllib.request
from pathlib import Path
import numpy as np
from scipy.stats import norm
from local_horizon_pantheon import read_data

ROOT=Path(__file__).resolve().parents[1]

def load():
    pin=json.loads((ROOT/'inputs/optical-catalog-sources.json').read_text())
    packed=ROOT/'inputs'/'optical-catalog';raw={}
    for n,row in pin['files'].items():
        p=packed/(n+'.gz')
        if p.is_file():blob=gzip.decompress(p.read_bytes())
        else:
            with urllib.request.urlopen(row['source'],timeout=35) as r:blob=r.read()
        assert len(blob)==row['bytes'] and hashlib.sha256(blob).hexdigest()==row['sha256']
        raw[n]=io.BytesIO(blob)
    d=np.genfromtxt(raw['lcparam_full_long.txt'],usecols=(1,2,4,5),names=('z','zh','m','sig'))
    mat=np.loadtxt(raw['sys_full_long.txt'])
    assert len(d)==1048 and len(mat)==1+1048**2 and mat[0]==1048
    C=mat[1:].reshape(1048,1048)+np.diag(d['sig']**2)
    mismatch=float(np.max(abs(C-C.T)))
    affected=int(np.count_nonzero(abs(C-C.T)>1e-11))
    # For any real contrast w, w^T C w equals w^T (C+C^T)/2 w exactly.
    # Three published transposed pairs differ at the last printed digits.
    symmetric=(C+C.T)/2
    np.linalg.cholesky(symmetric)
    return d,symmetric,C,mismatch,affected

def run():
    d,C,raw,skew,affected=load();z,zh,m=d['z'],d['zh'],d['m']
    lo=(.25<=z)&(z<=.50);hi=(.82<=z)&(z<=.96);out=(1.20<=z)&(z<=1.70)
    w=lo/lo.sum()-hi/hi.sum();values=m-5*np.log10((1+zh)*z)
    val=float(w@values);sd=float(np.sqrt(w@C@w))
    check=(values[lo,None]-values[None,hi]).mean()
    L=np.linalg.cholesky(C)
    assert abs(val-check)<1e-12 and abs(sd-np.linalg.norm(L.T@w))<1e-12
    wo=out/out.sum()-hi/hi.sum();gap=m-5*np.log10(1+zh)
    ref,Cr=read_data()
    b=(.25<=ref['zcmb'])&(ref['zcmb']<=.50);h=(.82<=ref['zcmb'])&(ref['zcmb']<=.96)
    wb=b/b.sum()-h/h.sum()
    bval=float(wb@(ref['mb']-5*np.log10((1+ref['zhel'])*ref['zcmb'])))
    tri=[]
    for mat in (np.tril(raw)+np.tril(raw,-1).T,np.triu(raw)+np.triu(raw,1).T):
        tri.append(float(np.sqrt(w@mat@w)))
    assert abs(float(w@raw@w)-float(w@C@w))<1e-14
    rep=dict(max_input_asymmetry=skew,affected_transposed_entries=affected,
        lower_upper_triangle_sigmas=tri,total=len(d),low=int(lo.sum()),high=int(hi.sum()),outer=int(out.sum()),
        low_z=[float(z[lo].min()),float(z[lo].max())],high_z=[float(z[hi].min()),float(z[hi].max())],
        contrast_mag=val,sigma_mag=sd,gaussian_z=val/sd,lower_single_two_sided_99_mag=val-norm.ppf(.995)*sd,
        binned_contrast_mag=bval,individual_minus_binned_mag=val-bval,
        outer_mean_gap_mag=float(wo@gap),outer_mean_gap_sigma_mag=float(np.sqrt(wo@C@wo)),
        shared_data=True,method='Equal object weights within each fixed group. Per-SN corrected apparent magnitudes and full public systematic covariance. This regrouping changes the weights: it is a robustness check within Pantheon, with one contrast and no separate discovery sample.')
    target=ROOT/'results/optical-catalog.json';target.write_text(json.dumps(rep,indent=2)+'\n')
    print('CATALOG',json.dumps(rep))
if __name__=='__main__':run()
