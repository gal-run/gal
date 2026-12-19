"""Conditional precision forecasts with the same measured band windows and covariance."""
from pathlib import Path
import gzip,json,re
import numpy as np
from scipy.linalg import solve_triangular
from wave_likelihood import extract_npz,profile,view
V=Path(__file__).resolve().parents[1]
def main():
    base,m=extract_npz();raw=np.load(V/'results/finite-cold-native.npz')
    cold=json.loads((V/'results/finite-cold.json').read_text());p=json.loads((V/'inputs/finite-plik-tt.json').read_text())
    l=np.linalg.cholesky(p['covariance']);white=lambda y:solve_triangular(l,np.asarray(y),lower=True)
    gr=white(cold['matched_gr']['cmb_shape'])
    fit=json.loads((V/'results/finite-fit.json').read_text())['models']['gr']['wigglez']['0.1']['redshift_fit']
    path=V/'inputs/finite-wigglez'
    def get(sf):return np.loadtxt(path/(sf+'.gz'))
    kb=get('wigglez_nov11_kbands.txt')[:100];out={}
    for case,row in cold['samples'].items():
        if not row['solver_ok']:continue
        cmb=profile(gr,white(row['cmb_shape']))['chi2'];gal=0.
        for j,(b,z) in enumerate(zip('abcd',(.22,.41,.60,.78))):
            n='wigglez_nov11'+b
            with gzip.open(path/(n+'.dataset.gz'),'rt') as f:fid=float(re.search(r'(?mi)^DV_fid\s*=\s*([\d.]+)',f.read()).group(1))
            ds=get(n+'_measurements.txt').reshape(7,50,6);cs=get(n+'_cov.txt').reshape(7,50,50);ws=get(n+'_windows.txt').reshape(7,50,100)
            Y=[]
            for kind in ['gr',case]:
                v=view(raw,m,kind,z);ap=fid/(70*v['dv']);pk=v['pk']
                spec=np.exp(np.interp(np.log(kb*ap),np.log(pk[:,0]),np.log(pk[:,1])))/ap**3
                sample=[]
                for d,c,w in zip(ds,cs,ws):
                    mask=(d[:,0]>=.02)&(d[:,0]<=.10)&(d[:,3]!=-1)&(c.diagonal()>0)
                    if np.any(mask):
                        sample.extend(solve_triangular(np.linalg.cholesky(c[np.ix_(mask,mask)]),w[mask]@spec,lower=True))
                Y.append(np.array(sample))
            gal+=profile(fit[j]['amplitude']*Y[0],Y[1])['chi2']
        out[case]=dict(epsilon=row['epsilon'],planck_shape_delta_chi2=cmb,wigglez_shape_delta_chi2=gal,
            planck_sigma_fraction_for_three=float(np.sqrt(cmb)/3),wigglez_sigma_fraction_for_three=float(np.sqrt(gal)/3))
    result=dict(design='Noiseless GR mean against the finite alternative. Independent normalization in the temperature spectrum and each galaxy redshift. GR galaxy bias normalization uses the observed best fit. Multiply all errors by the reported fraction holding covariance correlations fixed for expected squared separation nine. No cross-survey combination, precision floors, or nuisance refit beyond amplitudes. Spectral truncation can set a numerical floor.',models=out)
    (V/'results/finite-precision.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print('MEASUREMENT DESIGN',out['zero-eps-2e-08'],out['ext_field_attr-eps-2e-08'])
if __name__=='__main__':main()
