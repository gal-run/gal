"""Recompute three full old- and new-schema sphere outputs and compare every byte with the archive."""
from hashlib import sha256
import tempfile
from pathlib import Path
import core_sphere,core_pipeline
from core_initial import read,write
def main():
    known=read('core-archive.json')['members'];cases={}
    with tempfile.TemporaryDirectory() as path:
        p=Path(path);(p/'inputs').mkdir();core_sphere.V=p;core_pipeline.V=p
        for case,args,opt in [('pilot-2e-08-core',(2e-8,1.,96),dict(profile='core',legacy=True)),('fine-0.002-1-free',(.002,1.,1024),dict(scheme='free',dt=.002)),('past-2e-08-1-80',(2e-8,1.,192),dict(gamma_scale=80.,end=1.,dt=.004))]:
            core_pipeline.archived(case,*args,**opt);digest=sha256((p/'inputs/core-runs'/(case+'.json')).read_bytes()).hexdigest()
            assert digest==known[case+'.json'],(case,digest,known[case+'.json']);cases[case]=digest
    write('sample-replay',dict(cases=cases));print('RAW REPLAY',len(cases))
if __name__=='__main__':main()
