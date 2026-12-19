"""Reproduce the likelihood and ODE in an isolated directory and rerun representative native spectra."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import argparse,gzip,json,platform,shutil,subprocess,sys
import numpy as np,scipy,mpmath
from wave_boltzmann import run
V=Path(__file__).resolve().parents[1]
def digest(p):return sha256(p.read_bytes()).hexdigest()
def main(vendor):
    inputs={};outputs={};native={};base=np.load(V/'results/finite-native.npz')
    meta=json.loads(str(base['metadata']))
    scripts=['finite_response','wave_likelihood','wave_independent','wave_boltzmann','extract_waves','wave_sources','wave_cold','finite_hiclass','acquire_cmb','acquire_waves','wave_precision']
    paths=[V/'python'/(s+'.py') for s in scripts]+[V/'inputs/finite-plik-tt.json',V/'inputs/finite-solver.json',*sorted((V/'inputs/finite-wigglez').glob('*'))]
    paths+= [V/'results'/f for f in ['finite-native.npz','finite-source-cl.npz','finite-cold-native.npz','rolling-range.json','charged-fraction.json']]
    for p in paths:inputs[str(p.relative_to(V))]=digest(p)
    with TemporaryDirectory() as t:
        root=Path(t);(root/'results').mkdir()
        for p in paths:
            dest=root/p.relative_to(V);dest.parent.mkdir(exist_ok=True,parents=True)
            dest.symlink_to(p.resolve()) if p.suffix=='.npz' else shutil.copyfile(p,dest)
        for script,out in [('finite_response','finite-response'),('wave_likelihood','finite-fit'),('wave_independent','finite-independent')]:
            subprocess.run([sys.executable,str(root/'python'/(script+'.py'))],cwd=root,stdout=subprocess.DEVNULL,check=True)
            name='results/'+out+'.json';assert (root/name).read_bytes()==(V/name).read_bytes(),name;outputs[name]=digest(root/name)
        shutil.copyfile(V/'results/finite-cold.json',root/'results/finite-cold.json')
        subprocess.run([sys.executable,str(root/'python/wave_precision.py')],cwd=root,stdout=subprocess.DEVNULL,check=True)
        name='results/finite-precision.json';assert (root/name).read_bytes()==(V/name).read_bytes();outputs[name]=digest(root/name)
        for mode in ('gr','zero'):
            with TemporaryDirectory(dir=t) as r:
                dest=Path(r);run(vendor,dest,mode)
                for f in sorted(dest.glob(mode+'__*.dat')):
                    if f.name not in meta['hashes']:continue
                    assert digest(f)==meta['hashes'][f.name],f.name
                    native[f.name]=digest(f)
    assert len(native)==74
    import wave_likelihood as like
    pl=json.loads((V/'inputs/finite-plik-tt.json').read_text())
    checks={}
    for sourcefile,product in [('finite-source-cl.npz','finite-sources.json'),('finite-cold-native.npz','finite-cold.json')]:
        arr=np.load(V/'results'/sourcefile);rows=json.loads((V/'results'/product).read_text())
        if 'samples' in rows:rows=rows['samples']|{'gr':rows['matched_gr']}
        for k,row in rows.items():
            if row.get('solver_ok') is False:continue
            score=like.cmb(arr,k,pl)['cl_lensed'].get('chi2')
            expected=row['planck'] if 'epsilon' in row else row['planck']['cl_lensed'].get('chi2')
            assert score==expected,(k,score,expected)
            if 'epsilon' in row:assert abs(like.galaxy(arr,meta,k,.1)['chi2']-row['wigglez'])<1e-9
            checks[k]=score
        outputs['results/'+product]=digest(V/'results'/product)
    out=dict(inputs=inputs,outputs=outputs,native_regenerations=native,sensitivity_scores=checks,python=platform.python_version(),
             numpy=np.__version__,scipy=scipy.__version__,mpmath=mpmath.__version__)
    (V/'results/finite-replay.json').write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('COLD REPLAY',len(native),'native solver files,',len(outputs),'products,',len(checks),'sensitivity models')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('vendor',type=Path);arg=ap.parse_args();main(arg.vendor.resolve())
