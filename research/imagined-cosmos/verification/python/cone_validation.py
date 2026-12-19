"""Compare initial surfaces, projection meshes and both native CMB lensing algorithms."""
import json
import numpy as np
from cone_windows import grid
from cone_sky import V,native,archive,Observations,OBS
from cone_survey import Survey
def main():
    a=grid('pure-early');b=grid('pure-earlier');g=grid('regular-early')
    k=a['k'];z=a['z'];ix=np.ix_((z>=.05)&(z<4),(k>=.001)&(k<.084));d={}
    for key in ('weyl','delta_m','dweyl_dchi'):
        x,y,r=[j[key].astype(float)[ix] for j in (a,b,g)]
        def rms(t):return float(np.sqrt(np.mean(t*t)))
        d[key]=dict(rms_norm_pure=rms(x-y)/rms(x),rms_norm_curvature=rms(x-y)/rms(r))
    ap=Survey('regular');fp=Survey('regular-fine',4096)
    comp={}
    for state in ([1,0,0],[0,0,1],[1,.25,.0625]):
        if state[0]==0:b,_=ap.bias(ap.K[:,0].sum(1))
        else:b,_=ap.bias(np.einsum('rtk,t->r',ap.K,state))
        q=np.einsum('rtk,t->r',ap.K,state)-np.einsum('rtk,t->r',fp.K,state)
        comp[str(state)]=float(max(abs((q*ap.factors(b))[ap.linear])/np.sqrt(np.diag(ap.cov))[ap.linear]))
    o=Observations();lim=np.load(V/'inputs/cone-cmb/limber-control.npz');lens={}
    for m in ('gr','regular','pure','quarter','bridge','bridgepure','cold','coldpure'):
        r=native(archive(m),'lensed')[:OBS+1]
        v=native({'lensed':lim[m+'_lensed']},'lensed')[:OBS+1];s=o.evaluate(r);t=o.evaluate(v)
        lens[m]=dict(primary_band_distance=float(np.linalg.norm(o.white(o.band(r-v)))),lensing_sigma_max=float(max(abs(np.array(s['lens_band'])-t['lens_band'])/np.sqrt(np.diag(o.z['lens_cov'])))))
    out=dict(start=d,window_refinement=comp,limber=lens)
    (V/'results/cone-validation.json').write_text(json.dumps(out,indent=2)+'\n')
    print('CONVERGENCE',d,comp,lens['regular'],flush=True)
if __name__=='__main__':main()
