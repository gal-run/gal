"""Repeat each calculation in a new Python process and byte-compare both products."""
from hashlib import sha256
from pathlib import Path
import argparse,json,os,re,subprocess,sys,tempfile

def run():
    v=Path(__file__).resolve().parents[1];results=v/'results';rows=[]
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        for key in ('geometry','modes','spectrum','projection','response','enclosure','exchange','ricci'):
            file='tensor-'+key+'.json'
            script=v/'python'/('tensor_'+key+'.py')
            path=root/file
            subprocess.run([sys.executable,str(script),str(path)],check=True,
                           env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
            blob=path.read_bytes()
            assert blob==(results/file).read_bytes(),key
            rows.append(dict(script=script.name,result=file,identical_bytes=True,sha256=sha256(blob).hexdigest(),bytes=len(blob)))
    return dict(cases=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();s=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(s)
    else:print(s,end='')
