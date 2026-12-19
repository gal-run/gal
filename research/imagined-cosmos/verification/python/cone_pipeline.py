"""Rebuild the native solver and replay measured primordial-covariance experiments."""
from pathlib import Path
import argparse,os,subprocess,sys,tempfile
import numpy as np
import cone_cmb,cone_modes,cone_direct
from cone_sky import V
def call(name,*a):subprocess.run([sys.executable,str(V/'python'/(name+'.py')),*map(str,a)],check=True)
def build(src):
    from primordial_pipeline import build as prior
    prior(src);cone_modes.patch(src);cone_cmb.patch(src);cone_direct.patch(src)
    subprocess.run(['make','-j2','class','OPTFLAG=-O2'],cwd=src,check=True)
def run(src):
    call('cone_observations')
    seeds='pure-early pure-earlier bridgepure-early coldpure-early quarter-early bridgequarter-early coldquarter-early'.split()
    cone_modes.generate(src,seeds,False);cone_modes.generate(src,['pure-early'],True)
    call('cone_windows',2048,'gr','regular','bridge','cold');call('cone_windows',4096,'regular-fine')
    dest=V/'inputs/cone-cmb';dest.mkdir(exist_ok=True)
    names='gr regular pure quarter bridge bridgepure cold coldpure'.split()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for name in names:cone_cmb.generate(src,folder,name,full_limber=True)
        np.savez_compressed(dest/'limber-control.npz',**{p.stem+'_'+k:np.load(p)[k] for p in folder.glob('*.npz') for k in ['unlensed','lensed']})
    for name in [*names,'reference']:cone_cmb.generate(src,dest,name)
    for name in ['cone_scale','cone_survey','cone_identify','cone_mesh','cone_dual','cone_separate']:call(name)
    call('cone_sky','control');call('cone_sky','fit');call('cone_freedom');call('cone_validation')
    call('cone_direct','run',src,'regular:12-free-smooth','regular:24-free','bridge:12-free-smooth','cold:12-free-smooth','cold:24-free')
    call('cone_precision');call('cone_replay',src);call('cone_verify')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['build','run']);p.add_argument('solver',type=Path)
    a=p.parse_args()
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
    (build if a.action=='build' else run)(a.solver.resolve())
