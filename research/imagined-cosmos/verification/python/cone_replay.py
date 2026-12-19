"""Regenerate a native mode, independently fit both surveys and audit released inputs."""
from hashlib import sha256
from pathlib import Path
import argparse,json,tempfile
import numpy as np
from cone_sky import V,Observations,operator,optimize
from cone_survey import Survey
from cone_opt import aggregate
import cone_cmb,cone_observations,cone_scale
def digest(p):return sha256(p.read_bytes()).hexdigest()
def main(src):
    from importlib.metadata import version
    gr=Survey('gr');s=Survey('regular');o=Observations()
    prev=json.loads((V/'results/cone-survey.json').read_text())['regular']['gr-80-free']
    repeat=s.fit(80,'gr',gr,False,65.,1)
    state_error=float(np.max(abs(np.array(prev['state'])-repeat['state'])))
    assert state_error<1e-3 and abs(prev['conditional'][0]['upper']-repeat['conditional'][0]['upper'])<1e-7
    orig=json.loads((V/'results/cone-sky-bridge.json').read_text())['12-free-smooth']
    x,r=optimize(o,operator('bridge',12),12,False,3.)
    assert np.max(abs(np.array(orig['history'])-r['history']))<1e-4
    t=Survey('bridge');tom=t.assess(aggregate(t.K,t.k,12)@x)
    assert abs(tom['quasar12']-orig['tomography']['quasar12'])<1e-5
    with tempfile.TemporaryDirectory() as d:
        w=Path(d);(w/'inputs').mkdir();(w/'results').mkdir()
        cone_observations.V=w;cone_observations.main()
        source=json.loads((w/'inputs/cone-planck-sources.json').read_text())
        assert len(source['sources'])==39 and source==json.loads((V/'inputs/cone-planck-sources.json').read_text())
        new=np.load(w/'inputs/cone-planck.npz');frozen=np.load(V/'inputs/cone-planck.npz')
        for n in new.files:np.testing.assert_array_equal(new[n],frozen[n])
        cone_scale.V=w;cone_scale.main()
        assert digest(w/'results/cone-scale.json')==digest(V/'results/cone-scale.json')
        cone_cmb.generate(src,w,'pure')
        native=np.load(w/'pure.npz');orig_native=np.load(V/'inputs/cone-cmb/pure.npz');err={}
        for key in ('ell','k','transfer','lensed','unlensed'):
            err[key]=float(np.max(abs(native[key]-orig_native[key])))
        assert max(err.values())==0,err
    rel=['inputs/finite-solver.json','inputs/primordial-isw-bands.json','inputs/primordial-isw-native.npz',
         'python/primordial_pipeline.py','python/primordial_project.py','python/primordial_grid.py','python/primordial_runs.py',
         'python/finite_hiclass.py','python/primordial_patch.py','python/primordial_export.py','python/wave_boltzmann.py']
    rel+=['inputs/primordial-grids/'+m+'.npz' for m in ('gr','regular-early','regular-early-fine','bridge-early','cold-early')]
    rel+=['inputs/cone-planck.npz','inputs/cone-planck-sources.json']
    rel+=sorted(str(p.relative_to(V)) for name in ['cone-grids','cone-windows','cone-cmb','cone-direct'] for p in (V/'inputs'/name).glob('*.npz'))
    q=dict(inputs={f:digest(V/f) for f in rel},native_exact_errors=err,source_files_refetched=39,planck_arrays=len(new.files),
        repeated_tomography_state_max=state_error,refitted_primary_chi2=r['primary'],held_quasar=tom['quasar12'],
        scipy=version('scipy'),numpy=version('numpy'),clarabel=version('clarabel'),camb=version('camb'))
    (V/'results/cone-replay.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
    print('REPLAY',len(rel),q['source_files_refetched'],q['planck_arrays'],q['refitted_primary_chi2'],err,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('solver',type=Path);main(p.parse_args().solver.resolve())
