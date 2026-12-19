"""Replay all nine calculations from the archived numerical inputs in a fresh directory."""
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
import json
import os
import shutil
import subprocess
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CASES=['junction','scalar','clocks','population','horizons','extrema','bifurcation','response','transition']
WITH_OBS={'scalar','clocks','population'}

def compare(x,y,path='result'):
    if isinstance(y,dict):
        assert x.keys()==y.keys(),path
        for k,v in y.items():compare(x[k],v,path+'/'+k)
    elif isinstance(y,list):
        assert len(x)==len(y),path
        for j,(i,k) in enumerate(zip(x,y)):compare(i,k,path+'/'+str(j))
    elif isinstance(y,float):
        if abs(y)<2e-15 and any(s in path.lower() for s in ('error','residual','ratio-1')):
            assert abs(x-y)<3e-12,path
        elif y==0:assert abs(x)<1e-15,path
        else:np.testing.assert_allclose(x,y,rtol=4e-7,atol=0,err_msg=path)
    else:assert x==y,path

def run():
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    with TemporaryDirectory() as tmp:
        p=Path(tmp)
        obs=ROOT/'inputs/hole-observations.json'
        with ZipFile(ROOT/'inputs/hole-observations.zip') as archive:
            assert archive.testzip() is None and len(archive.namelist())==5
            assert json.loads(archive.read('source-hashes.json'))==json.loads(obs.read_text())['sources']
        shutil.copyfile(obs,p/obs.name)
        for c in CASES:
            shutil.copyfile(ROOT/'python'/('exchange_'+c+'.py'),p/('exchange_'+c+'.py'))
        for c in CASES:
            args=[sys.executable,str(p/('exchange_'+c+'.py'))]
            if c in WITH_OBS:args.append(str(p/obs.name))
            result=json.loads(subprocess.check_output(args,cwd=p,env=env))
            compare(result,json.loads((ROOT/'results'/('hole-'+c+'.json')).read_text()),c)
        return dict(cases=CASES,observations_sha256=sha256(obs.read_bytes()).hexdigest(),
                    raw_table_count=4,source_archive_sha256=sha256((ROOT/'inputs/hole-observations.zip').read_bytes()).hexdigest(),
                    absolute_tolerance_for_nonzero_signals=0,network_used=False,
                    packages={q:version(q) for q in ['numpy','scipy','sympy','mpmath']})
if __name__=='__main__':print(json.dumps(run(),indent=2))
