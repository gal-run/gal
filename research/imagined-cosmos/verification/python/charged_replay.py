"""Rebuild the three independent experiment products from isolated file inputs."""
from pathlib import Path
from hashlib import sha256
import json,os,platform,subprocess,sys,tempfile
import numpy,scipy,mpmath
V=Path(__file__).resolve().parents[1]
sources=['charged_dust','mixed_dust','charged_independent']
products=['charged-dust','charged-fraction','charged-independent']
inputs=['rolling-ap-inputs.json','rolling-LYAUTO.txt.gz','rolling-LYxQSO.txt.gz',
        'charged-isospin-inputs.json','fig10_left_nI_24x32_MS_0.dat','fig10_left_nI_32x48_MS_0.dat','charged-wigglez.json']
def main():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);pins={};outs={}
        for d in ('python','inputs','results'):(root/d).mkdir()
        for p in ['python/'+x+'.py' for x in sources]+['inputs/'+x for x in inputs]:
            data=(V/p).read_bytes();(root/p).write_bytes(data);pins[p]=sha256(data).hexdigest()
        for x,y in zip(sources,products):
            subprocess.run([sys.executable,str(root/'python'/(x+'.py'))],check=True,stdout=subprocess.DEVNULL)
            p='results/'+y+'.json';blob=(root/p).read_bytes();assert blob==(V/p).read_bytes(),p
            outs[p]=sha256(blob).hexdigest()
    report=dict(inputs=pins,outputs=outs,python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__,mpmath=mpmath.__version__,baseline='independently executed implementations in one collaboration; external replication is open')
    (V/'results/charged-replay.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('Reproduced',len(outs),'products from',len(pins),'pinned source and data inputs.')
if __name__=='__main__':main()
