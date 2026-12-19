"""Retain lossless columns of native hi_class solutions used by the window likelihoods."""
from pathlib import Path
import argparse, hashlib, json, re
import numpy as np
from wave_boltzmann import REDS
V=Path(__file__).resolve().parents[1]
MODES=('gr','zero','zero-fine','ext_field_attr','ext_field_attr-fine','single_clock','single_clock-fine')
KCOL=('k','d_b','d_cdm','d_m','phi','psi','h_prime','eta_prime','t_b')
def main(folder,destination):
    data={};meta={'modes':MODES,'redshifts':REDS,'columns':KCOL,'hashes':{},'background':['z','H [1/Mpc]','comoving_distance [Mpc]','sound_horizon [Mpc]']}
    def raw(path):
        meta['hashes'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        return np.loadtxt(path,ndmin=2)
    def headers(path):
        with path.open() as stream:
            for line in stream:
                if not line.startswith('#'):break
                last=line
        return re.findall(r'\d+:(\S+)',last)
    for mode in MODES:
        prefix=mode+'__'
        cfg=(folder/(mode+'.ini')).read_text()
        meta[mode+'_ini']=re.sub(r'^root = .*$',r'root = <output>_',cfg,flags=re.M)
        for typ in ('cl_lensed','cl'):
            data[prefix+typ]=raw(folder/(prefix+typ+'.dat'))
        bg=raw(folder/(prefix+'background.dat'))[:,[0,3,4,7]][::-1]
        # Retain solver samples in the measured redshift bands and the sound horizon near decoupling.
        red=np.array(REDS+[1089.,1090.,1091.])
        interp=lambda col:np.interp(red,bg[:,0],bg[:,col])
        data[prefix+'bg']=np.column_stack([red,interp(1),interp(2),interp(3)])
        for path in sorted(folder.glob(prefix+'z*_tk.dat')):
            with path.open() as stream:z=float(stream.readline().split('z=')[-1])
            iz=REDS.index(z);cols=headers(path);key=prefix+str(iz)
            data[key+'_tk']=raw(path)[:,[cols.index(c) for c in KCOL]]
            data[key+'_pk']=raw(path.with_name(path.name.replace('_tk.dat','_pk.dat')))
        assert all(prefix+str(i)+'_tk' in data for i in range(len(REDS)))
    data['metadata']=np.array(json.dumps(meta,sort_keys=True))
    np.savez_compressed(destination,**data)
    print('NATIVE SPECTRA',destination.stat().st_size,len(meta['hashes']))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--output',type=Path,default=V/'results/finite-native.npz')
    arg=p.parse_args();main(arg.folder,arg.output)
