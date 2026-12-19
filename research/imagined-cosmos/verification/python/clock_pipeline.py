"""Build the pinned gravity solvers and reproduce the clock, acoustic and nonlinear tests."""
import argparse,os
from pathlib import Path
import shutil,subprocess,sys
from clock_native import V,patch
from clock_lapse import PAIRS
from clock_acoustic import mass_patch
def call(name,*args):
    subprocess.run([sys.executable,str(V/'python'/(name+'.py')),*map(str,args)],check=True)
def build(root):
    from cone_pipeline import build as prior
    a=root/'class';b=root/'mass-class';prior(a);patch(a)
    compile=lambda x:subprocess.run(['make','-j2','class','OPTFLAG=-O2'],cwd=x,check=True)
    compile(a);shutil.copytree(a,b);mass_patch(b);compile(b)
def run(root):
    a=root/'class';b=root/'mass-class';names=[v for pair in PAIRS.items() for v in pair]
    call('clock_native','grid',a,'gr',*names);call('clock_native','grid',a,*names,'--mesh','fine')
    call('clock_windows',a);call('clock_lapse');call('clock_acoustic','match',b);call('clock_acoustic','transfer',b)
    call('clock_sky',b);call('clock_sky',b,'--direct');call('clock_matched',b);call('clock_background',a)
    for study in ['vertices','constraint','scattering','current']:call('clock_'+study)
    call('clock_replay',a,b);call('clock_verify')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action',choices=['build','run']);a.add_argument('root',type=Path);q=a.parse_args()
    os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='1'
    (build if q.action=='build' else run)(q.root.resolve())
