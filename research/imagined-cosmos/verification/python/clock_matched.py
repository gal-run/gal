"""Post-fit branch-radius check on the equal-ruler massive-neutrino backgrounds."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.integrate import cumulative_trapezoid
from clock_native import generate,V
from clock_lapse import PAIRS,interp,power
from cone_opt import hats
from cone_sky import native,Observations,OBS
from cone_modes import config
import cone_cmb
def main(vendor):
    dest=V/'inputs/clock-matched-grids';ac=json.loads((V/'results/clock-acoustic.json').read_text());fit=json.loads((V/'results/clock-sky.json').read_text())
    # Shared exact helium, neutrinos and primordial inputs, including the reference.
    original=cone_cmb.config
    def ref(root,name):
        c=config(root,'gr');c.update(ac['reference']['params']);return c
    try:
        cone_cmb.config=ref;cone_cmb.generate(vendor,V/'inputs/clock-acoustic','reference')
    finally:cone_cmb.config=original
    reference=np.load(V/'inputs/clock-acoustic/reference.npz')
    out={'reference':Observations().evaluate(native(reference,'lensed')[:OBS+1]),'models':{}}
    for m,ch in PAIRS.items():
        for mode in (m,ch):generate(vendor,mode,'usual',ac[m]['params'],dest)
        g=np.load(dest/(m+'-usual.npz'));q=np.load(dest/(ch+'-usual.npz'));z=g['z'];k=g['k']
        np.testing.assert_array_equal(z,q['z']);np.testing.assert_array_equal(k,q['k']);st=json.loads(str(g['stats']))
        a=1/(1+z);H=g['background'][:,0];t=(H/(st['H0']*np.sqrt(st['L']))-1)/(st['j0']/a**3);radius=2*st['eps']*t*t/st['s']
        x=np.geomspace(.001,.084,1201);state=hats(x,12)@np.array(fit[m]['smooth']['state'])
        fn=lambda obj:interp(k,obj['fields'][:,1]+a[:,None]*H[:,None]*obj['fields'][:,0],x)
        R,S=fn(g),fn(q);primordial=2.1e-9*(x/.05)**(ac[m]['params']['n_s']-1)
        P=np.stack([primordial*power(rr,ss,state)/rad**2 for rr,ss,rad in zip(R,S,radius)])
        c=np.sqrt(cumulative_trapezoid(P,np.log(x),axis=-1,initial=0));inds=np.flatnonzero((c[:-1,-1]-1)*(c[1:,-1]-1)<0)
        out['models'][m]=dict(z=z.tolist(),rms=c[:,-1].tolist(),radius=radius.tolist(),
            kcrit_today=float(np.exp(np.interp(1,c[0],np.log(x)))) if c[0,-1]>1 else None,
            crossings=[float(z[i]+(1-c[i,-1])*(z[i+1]-z[i])/(c[i+1,-1]-c[i,-1])) for i in inds])
        print('MATCHED LAPSE',m,c[0,-1],out['models'][m]['kcrit_today'],out['models'][m]['crossings'],flush=True)
    (V/'results/clock-matched.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('vendor',type=Path);main(a.parse_args().vendor)
