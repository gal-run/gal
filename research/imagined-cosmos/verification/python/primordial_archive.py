"""Archive every native mode history used by the independent constraints, plus C_l controls."""
import argparse,io,json
from pathlib import Path
import numpy as np
V=Path(__file__).resolve().parents[1]
def pack(runs):
    out=V/'inputs/primordial-native';out.mkdir(exist_ok=True)
    for mode in ['regular','external','correlated','anticorrelated','zero','photon']:
        data={}
        for p in sorted((runs/'modes').glob(mode+'-*__perturbations_k*_s.dat')):
            lines=p.open();head=lines.readline()+lines.readline();lines.close()
            data[p.name]=np.loadtxt(p);data[p.name+'-header']=head
        assert len(data)==12
        if mode=='regular':
            p=runs/'modes/regular-1.0__background.dat'
            # The independent code consumes the z=0 row of this table.
            data['regular-1.0__background.dat']=np.loadtxt(p)[[-2,-1]]
        np.savez_compressed(out/(mode+'.npz'),**data)
    spectra={}
    for p in sorted((runs/'spectra').glob('*__cl.dat')):
        spectra[p.name]=np.loadtxt(p)
    assert len(spectra)>=5
    np.savez_compressed(out/'angular.npz',**spectra)
    for p in out.glob('*.npz'):print('ARCHIVE',p.name,p.stat().st_size)
def expand(to):
    out=V/'inputs/primordial-native';to.mkdir(parents=True,exist_ok=True)
    for f in ['regular','external','correlated','anticorrelated','zero','photon']:
        with np.load(out/(f+'.npz')) as data:
            for key in data:
                if key.endswith('-header'):continue
                with (to/key).open('w') as stream:
                    if key+'-header' in data:stream.write(str(data[key+'-header']))
                    np.savetxt(stream,data[key],fmt='%.17g')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['pack','expand']);p.add_argument('path',type=Path)
    o=p.parse_args();(pack if o.mode=='pack' else expand)(o.path)
