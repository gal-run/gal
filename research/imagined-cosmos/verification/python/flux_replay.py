"""Reproduce every calculation in isolation and check cardinal and window bounds with exact integers."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,shutil,subprocess,sys

def run(root):
    names={'flux_spectrum':'flux-spectrum','flux_dynamics':'flux-dynamics','flux_electroweak':'flux-electroweak','flux_rational':'flux-rational'}
    match=[]
    with TemporaryDirectory() as temp:
        d=Path(temp);(d/'inputs').mkdir();(d/'python').mkdir()
        for name in ['flux-anchors.json','flux-spectrum.json']:shutil.copy(root/'inputs'/name,d/'inputs')
        for py,name in names.items():
            program=py+'.py';shutil.copy(root/'python'/program,d/'python')
            got=subprocess.check_output([sys.executable,'python/'+program],cwd=d,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
            assert got==(root/'results'/(name+'.json')).read_bytes()
            match.append(dict(result=name+'.json',sha256=sha256(got).hexdigest(),identical_bytes=True))
    cfg=json.loads((root/'inputs/flux-spectrum.json').read_text());r=json.loads((root/'results/flux-spectrum.json').read_text())
    exact=[]
    for out in r['benchmarks']:
        p=cfg['inputs'][out['name']];eps=F(cfg['precision']);W=F(p['W']);K=int(out['capacity'])
        # Independent iteration counts extension of the allowed difference alphabet.
        modes=2*p['B']+1;k=1
        for _ in range(p['J']):k*=modes
        assert k==K
        n=0;reach=eps
        while reach<W:n+=1;reach*=modes
        assert n==out['necessary_pairs_tight'] and K*eps<W
        frac=K*eps/W
        assert abs(10**out['tight_interval']['log10_one_sided_coverage_bound']/float(frac)-1)<2e-14
        exact.append(dict(benchmark=out['name'],coverage_fraction=str(frac),needed=n))
    return dict(cases=match,exact_rational_crosscheck=exact,independent_team_replication=False)
if __name__=='__main__':print(json.dumps(run(Path.cwd()),indent=2))
