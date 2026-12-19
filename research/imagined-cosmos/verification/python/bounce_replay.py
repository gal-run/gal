"""Replay the scientific methods as separate processes and compare full outputs byte for byte."""
from hashlib import sha256
from pathlib import Path
import json, os, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
def main():
    cases=[]
    for script in ('focusing','critical','scale','maxwell','species','regional'):
        name='bounce_'+script+'.py'
        expected=ROOT/'results'/('bounce-thermal-'+script+'.json')
        b=subprocess.check_output([sys.executable,str(ROOT/'python'/name)],cwd=ROOT,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
        if b!=expected.read_bytes():raise ValueError('Replay differs from archived output: '+name)
        cases.append(dict(script=name,result=expected.name,bytes=len(b),sha256=sha256(b).hexdigest(),identical_bytes=True))
    print(json.dumps(dict(cases=cases),indent=2))
if __name__=='__main__':main()
