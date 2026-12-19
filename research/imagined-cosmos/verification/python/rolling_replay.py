"""Execute the full numerical entry points in a clean directory and compare their complete data."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json, os, shutil, subprocess, sys

def replay(verify):
    programs=[('observer_scales','scales'),('rolling_background','background'),('radion_radius','radius'),
              ('radion_checks','screen'),('radion_sum_rule','sumrule'),('horizon_supernova','supernova'),('event_horizon','event')]
    with TemporaryDirectory() as folder:
        d=Path(folder);shutil.copytree(verify/'inputs',d/'inputs')
        (d/'results').mkdir();(d/'python').mkdir()
        for prog,key in programs:shutil.copy2(verify/'python'/(prog+'.py'),d/'python')
        rows=[]
        for prog,key in programs:
            result=d/'results'/('rolling-'+key+'.json');expected=verify/'results'/result.name
            with result.open('wb') as fp:
                subprocess.run([sys.executable,str(d/'python'/(prog+'.py'))],cwd=d,stdout=fp,check=True,
                               env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
            assert json.loads(result.read_bytes())==json.loads(expected.read_bytes()),key
            rows.append(dict(program=prog,result=result.name,replay_sha256=sha256(result.read_bytes()).hexdigest(),
                        committed_sha256=sha256(expected.read_bytes()).hexdigest(),identical_bytes=result.read_bytes()==expected.read_bytes()))
        return dict(cases=rows,independent_physics_checks='current and metric constraint against reduced flow; high-precision polylog plus raw Bessel; direct finite-density response and charge; independent horizon quadrature',empirical_external_replication=False)
if __name__=='__main__':print(json.dumps(replay(Path.cwd()),indent=2))
