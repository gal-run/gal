"""Repeat all six numerical experiments in an isolated directory with only their measured inputs."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,shutil,subprocess,sys

def replay(root):
    cases=[('horizon_inventory','fit'),('inventory_crosscheck','crosscheck'),
           ('inventory_prediction','prediction'),('horizon_vacuum_shift','vacuum-shift'),
           ('horizon_primordial','primordial'),('horizon_tensor_sky','tensor-sky')]
    with TemporaryDirectory() as temp:
        d=Path(temp);(d/'results').mkdir();(d/'python').mkdir();(d/'inputs').mkdir()
        for file in ['inventory-measurements.json','inventory-sources.json','inventory-fgas.zip']:
            shutil.copyfile(root/'inputs'/file,d/'inputs'/file)
        shutil.copytree(root/'inputs/rolling-pantheon',d/'inputs/rolling-pantheon')
        for prog,_ in cases:shutil.copyfile(root/'python'/(prog+'.py'),d/'python'/(prog+'.py'))
        rows=[]
        for prog,key in cases:
            name='inventory-'+key+'.json';target=d/'results'/name
            with target.open('wb') as output:
                subprocess.run([sys.executable,str(d/'python'/(prog+'.py'))],cwd=d,
                    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'},stdout=output,check=True)
            expected=(root/'results'/name).read_bytes();actual=target.read_bytes()
            assert actual==expected,key
            rows.append(dict(program=prog,result=name,sha256=sha256(actual).hexdigest(),identical_bytes=True))
    return dict(cases=rows,external_team_replication=False)
if __name__=='__main__':print(json.dumps(replay(Path.cwd()),indent=2))
