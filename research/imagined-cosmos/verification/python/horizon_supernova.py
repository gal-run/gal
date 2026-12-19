"""A fixed-sign distance test of the particle-horizon midpoint law."""
from hashlib import sha256
import gzip,json,math
from pathlib import Path
import numpy as np
from scipy.stats import norm

def measure(path,scales,expected_rows):
    source=json.loads((path/'provenance.json').read_text())['sources']
    for row in source.values():
        f=path/row['filename'];raw=f.read_bytes()
        if f.suffix=='.gz':raw=gzip.decompress(raw)
        assert sha256(raw).hexdigest()==row['sha256']
    table=np.loadtxt(path/source['distances']['filename'],usecols=(1,2,4,5))
    raw=np.loadtxt(path/source['systematic_covariance']['filename'])
    n=int(raw[0]);assert n==len(table)==expected_rows and len(raw)==1+n*n
    z,zh,mb,err=table.T
    rawsys=raw[1:].reshape(n,n)
    asym=float(np.max(abs(rawsys-rawsys.T)));sys=(rawsys+rawsys.T)/2
    cov=sys+np.diag(err**2);L=np.linalg.cholesky(cov)
    lo=(z>=.025)&(z<=.08);hi=(z>=.2)&(z<=.60)
    assert sum(lo)>0 and sum(hi)>0 and max(z[lo])<min(z[hi])
    w=hi/sum(hi)-lo/sum(lo);res=mb-5*np.log10((1+zh)*np.log1p(z))
    delta=float(w@res);stat=float(np.linalg.norm(w*err));sigma=float(np.linalg.norm(w@L))
    # Direct pair estimator; no shared calibration survives. Propagate the full block
    # covariance separately from the Cholesky/linear-weight calculation.
    i=np.flatnonzero(hi);j=np.flatnonzero(lo)
    pair=sum(float(res[x]-res[y]) for x in i for y in j)/(len(i)*len(j))
    def avg(A,B):return sum(float(cov[x,y]) for x in A for y in B)/(len(A)*len(B))
    direct=(avg(i,i)+avg(j,j)-2*avg(i,j))**.5
    raw_variance=float(w@rawsys@w)+stat**2
    assert abs(raw_variance-sigma**2)<1.e-16
    assert abs(pair-delta)<1.e-12 and abs(direct-sigma)<1.e-14
    h=scales['horizon_definitions']['Hubble_radius']['radius_m']
    dp=scales['particle_radius_m'];de=scales['horizon_definitions']['future_event_horizon']['radius_m']
    return dict(source_rows=n,maximum_covariance_asymmetry_mag2=asym,low_count=int(sum(lo)),high_count=int(sum(hi)),
           low_range=[float(min(z[lo])),float(max(z[lo]))],high_range=[float(min(z[hi])),float(max(z[hi]))],
           low_bins=z[lo].tolist() if n==40 else None,high_bins=z[hi].tolist() if n==40 else None,delta_mag=delta,
           full_sigma_mag=sigma,stat_only_sigma_mag=stat,systematic_sigma_mag=math.sqrt(sigma*sigma-stat*stat),
           significance_sigma=delta/sigma,one_sided_gaussian_p=float(norm.sf(delta/sigma)),
           relative_distance_ratio=10**(delta/5),sign_rejection_three_sigma=bool(delta>3*sigma),
           pair_recalculation_mag=pair,block_covariance_sigma=direct,
           particle_rule_w_on_reference_background=-1/3+2*h/(3*dp),
           event_rule_w_on_reference_background=-1/3-2*h/(3*de),
           null='flat FLRW, photon distance duality, redshift-independent calibrated SN luminosity and nonaccelerating expansion throughout the relevant interval; equal positive weights per datum and released covariance')
if __name__=='__main__':
    scales=json.loads(Path('results/rolling-scales.json').read_text())
    print(json.dumps({k:measure(Path('inputs')/f,scales,n) for k,f,n in [('compressed','rolling-pantheon',40),('individual','rolling-pantheon-full',1048)]},indent=2))
