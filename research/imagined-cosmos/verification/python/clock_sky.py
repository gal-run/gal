"""Fit the primary sky on an equal acoustic ruler and withhold Planck lensing for evaluation."""
import argparse,json
from pathlib import Path
import numpy as np
from cone_sky import V,L,OBS,operator,native,optimize,Observations,remap
from cone_direct import evolve_columns
from clock_lapse import PAIRS
def read(key):
    return json.loads((V/'results'/key).read_text())
def write(key,data):
    (V/'results'/key).write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
def run(vendor,direct=False):
    data=read('clock-acoustic.json');o=Observations();out={}
    loader=lambda m:np.load(V/'inputs/clock-acoustic'/(m+'.npz'))
    for m in PAIRS:
        O=operator(m,12,loader,tilt=data[m]['params']['n_s']-1)
        if direct:
            st=np.array(read('clock-sky.json')[m]['smooth']['state'])
            dest=V/'inputs/clock-direct';evolve_columns(vendor,m,st,dest,m,data[m]['params'])
            arr=np.load(dest/(m+'.npz'));direct_sky=native(arr,'lensed')[:OBS+1];ref=o.evaluate(direct_sky)
            ref['primary_band_distance']=float(np.linalg.norm(o.white(o.band(remap(O@st.ravel())-direct_sky))))
            ref['unlensed_projection_distance']=float(np.linalg.norm(o.white(o.band(O@st.ravel()-native(arr,'unlensed')[:L+1]))))
            out[m]=ref;print('MATCHED NATIVE',m,ref['primary'],ref['lens_marg'],ref['primary_band_distance'],flush=True)
        else:
            fixed=o.evaluate(native(loader(m),'lensed')[:OBS+1])
            _,smooth=optimize(o,O,12,False,3.);out[m]=dict(adiabatic=fixed,smooth=smooth)
            print('MATCHED SKY',m,fixed['primary'],smooth['primary'],smooth['lens_marg'],flush=True)
    write('clock-direct.json' if direct else 'clock-sky.json',out)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('vendor',type=Path);a.add_argument('--direct',action='store_true')
    q=a.parse_args();run(q.vendor,q.direct)
