"""Recompute the six numerical results in a fresh directory using archived input only."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,shutil,subprocess,sys

def replay(root):
    studies=('boundary','transition','topology','quantum','optics','sky')
    cases=[]
    with TemporaryDirectory() as directory:
        d=Path(directory);(d/'python').mkdir();(d/'results').mkdir()
        shutil.copytree(root/'inputs'/'fourform',d/'inputs'/'fourform')
        for key in studies:shutil.copy(root/'python'/('fourform_'+key+'.py'),d/'python')
        for key in studies:
            name='fourform-'+key+'.json'
            data=subprocess.check_output([sys.executable,'python/fourform_'+key+'.py'],cwd=d,
                  env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
            assert data==(root/'results'/name).read_bytes(),key
            cases.append(dict(result=name,sha256=sha256(data).hexdigest(),identical_bytes=True))
    return dict(cases=cases,external_team_replication=False)
if __name__=='__main__': print(json.dumps(replay(Path.cwd()),indent=2))
