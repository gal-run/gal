"""Reproduce both spherical discretizations, all parameter controls and the failed short-width refinement."""
import argparse, json
import numpy as np
from collapse_radial import run
from collapse_background import V,write

def main(only_missing=False):
    from collapse_radial import name
    from pathlib import Path
    def add(n,L,e,a0=.035,extent=5.,K=3.,profile='compact',end=.74,scheme='free'):
        stem=name(n,L,e,a0,extent,K,profile)+('-ind' if scheme=='constrained' else '')
        path=V/'inputs/collapse-radial'/(stem+'.json')
        dest=path if end==.74 else path.with_stem(stem+f'-stop{end:g}')
        if only_missing and dest.exists():
            record=json.loads(dest.read_bytes())
            if record['end']==end and 'angular_integrated_linf' in record['records'][0]:return
        run(n,L,e,a0,extent,K,profile,end,scheme=scheme)
        if dest!=path:path.rename(dest)
    for scheme in ('free','constrained'):
        for e in (0.,2e-8,.002):
            for n in (64,128,256,512):add(n,.05,e,scheme=scheme)
        for e in (.002,2e-8):
            if scheme=='free':
                for L in (.018,.1):
                    for n in (128,256):add(n,L,e)
                for start in (.02,.012):
                    for n in (128,256):add(n,.05,e,start)
                add(256,.05,e,extent=7.5)
            else:
                for L in (.018,.1):
                    for n in (256,512,1024):
                        if (L,n,e)!=(.018,1024,.002):add(n,L,e,scheme=scheme)
                for start in (.02,.012,.007):add(512,.05,e,start,scheme=scheme)
                add(768,.05,e,extent=7.5,scheme=scheme);add(1024,.05,e,scheme=scheme)
            add(128,.05,e,profile='homogeneous',scheme=scheme);add(128,.05,e,K=0.,scheme=scheme)
    failure=V/'results/collapse-narrow-failure.json'
    if not only_missing or not failure.exists():
        with np.errstate(invalid='ignore',over='ignore',divide='ignore'):
            try:run(1024,.018,.002,scheme='constrained')
            except ValueError as ex:
                if ex.args[0][0]!='nonfinite':raise
                write('narrow-failure',dict(message='Constrained solution first nonfinite at this resolution and step control',n=1024,e=.002,L=.018,a=float(ex.args[0][-1])))
            else:raise AssertionError('Expected reproduction of high-resolution failure')
    for end in (.48,.54,.56):add(1024,.018,.002,end=end,scheme='constrained')
if __name__=='__main__':
    args=argparse.ArgumentParser();args.add_argument('--only-missing',action='store_true')
    main(args.parse_args().only_missing)
