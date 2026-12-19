"""Sensitivity of primary-sky optimization to state resolution and short-scale freedom."""
from pathlib import Path
import json,numpy as np
from cone_sky import V,Observations,operator,optimize
from cone_survey import Survey
from cone_opt import aggregate
def main():
    o=Observations();out={}
    for name,cases in [('regular',[(48,65.),(96,65.),(160,65.),(96,257.)]),('bridge',[(48,65.)]),('cold',[(48,65.)])]:
        s=Survey(name);out[name]={}
        for n,cap in cases:
            O=operator(name,n);x,r=optimize(o,O,n,False,0.,steps=7,cap=cap)
            r['tomography']=s.assess(aggregate(s.K,s.k,n)@x)
            out[name][f'{n}-{cap:g}']=r
            print('FREEDOM',name,n,cap,r['primary'],r['lens'],r['lens_marg'],r['tomography']['quasar12'],flush=True)
    (V/'results/cone-freedom.json').write_text(json.dumps(out,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
