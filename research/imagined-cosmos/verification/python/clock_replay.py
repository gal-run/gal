"""Replay the raw sky, a native scalar mode, a matched fit and the branch radius independently."""
from pathlib import Path
from hashlib import sha256
import json,argparse,tempfile
import numpy as np
from clock_lapse import V
from clock_native import generate,runstats
from cone_sky import operator,Observations,optimize
import cone_observations
def digest(f):return sha256(f.read_bytes()).hexdigest()
def independent_lapse():
    a,b=[np.load(V/'inputs/clock-grids'/(m+'-fine.npz')) for m in ('cold','coldpure')];z=a['z'];i=int(z.argmin());k=a['k']
    st=json.loads(str(a['stats']));h0=st['H0'];h=a['background'][i,0]/(h0*np.sqrt(st['L']))
    radiation=(a['background'][i,6]+a['background'][i,7])/(h0*h0*st['L'])
    t=(1+radiation/(st['j0']+2*st['eps']))/(1+h);radius=2*st['eps']*t*t/st['s']
    eta=np.geomspace(.001,.084,8193);lookup=lambda x:np.interp(np.log(eta),np.log(k),x)
    source=np.stack([lookup(q['fields'][i,1]+a['background'][i,0]*q['fields'][i,0]) for q in (a,b)],axis=1)
    fit=np.array(json.loads((V/'results/cone-sky-cold.json').read_text())['12-free-smooth']['state'])
    from cone_opt import nodes
    aa,ab,bb=[np.interp(np.log(eta),np.log(nodes(12)),f) for f in fit.T]
    matrices=np.stack([aa,ab,ab,bb],axis=-1).reshape(-1,2,2);eig,rotation=np.linalg.eigh(matrices)
    assert eig.min()>-1e-8
    amplitudes=np.einsum('ki,kij->kj',source,rotation)*np.sqrt(np.maximum(0,eig))
    value=np.sqrt(np.trapezoid(2.1e-9*(eta/.05)**-.035*(amplitudes**2).sum(axis=1),np.log(eta)))/radius
    ref=json.loads((V/'results/clock-lapse.json').read_text())['models']['cold']['fine-smooth'][0]['rms_over_radius']
    assert abs(value/ref-1)<.001
    return dict(RMS=float(value),ratio_error=float(value/ref-1),n=8193)
def main(vendor,mass):
    from importlib.metadata import version
    results={'independent_lapse':independent_lapse()}
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder);(root/'inputs').mkdir();(root/'results').mkdir()
        cone_observations.V=root;cone_observations.main()
        source=json.loads((root/'inputs/cone-planck-sources.json').read_text())
        assert source==json.loads((V/'inputs/cone-planck-sources.json').read_text())
        release=np.load(root/'inputs/cone-planck.npz');fixed=np.load(V/'inputs/cone-planck.npz')
        for s in release.files:np.testing.assert_array_equal(release[s],fixed[s])
        results['refetched_files']=len(source['sources']);results['reconstructed_planck_arrays']=len(release.files)
        generate(vendor,'coldpure','fine',destination=root)
        orig=np.load(V/'inputs/clock-grids/coldpure-fine.npz');rerun=np.load(root/'coldpure-fine.npz')
        errors={}
        for tag in ['k','z','fields','background']:
            errors[tag]=float(np.abs(rerun[tag]-orig[tag]).max());assert errors[tag]==0
        results['native_errors']=errors
        ac=json.loads((V/'results/clock-acoustic.json').read_text());q=runstats(mass,root,'bridge',ac['bridge']['params'])
        results['acoustic_replay']={k:abs(q[k]/ac['reference']['stats'][k]-1) for k in ('Rb','zeq','theta')}
        o=Observations();O=operator('bridge',12,lambda m:np.load(V/'inputs/clock-acoustic'/(m+'.npz')),-.0351)
        _,fit=optimize(o,O,12,False,3.);old=json.loads((V/'results/clock-sky.json').read_text())['bridge']['smooth']
        assert abs(fit['primary']-old['primary'])<1e-5
        results['refitted_chi2']=fit['primary'];results['lensing_marginalized']=fit['lens_marg']
    pins=['inputs/finite-solver.json','inputs/cone-planck.npz','inputs/cone-planck-sources.json']
    pins+=['results/cone-sky-'+s+'.json' for s in ('bridge','cold','regular')]
    pins+=['python/'+s+'.py' for s in ('cone_pipeline','cone_modes','cone_cmb','cone_sky','cone_direct','cone_opt','cone_survey','cone_observations','primordial_pipeline','primordial_runs','primordial_export','primordial_patch','primordial_grid','primordial_project','finite_hiclass','wave_boltzmann')]
    results['inputs']={s:digest(V/s) for s in pins}
    results['software']={s:version(s) for s in ('numpy','scipy','camb','clarabel','sympy','mpmath')}
    (V/'results/clock-replay.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n');print('REPLAY',results['native_errors'],results['independent_lapse'],results['refitted_chi2'],results['refetched_files'])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('standard',type=Path);a.add_argument('mass',type=Path);q=a.parse_args();main(q.standard,q.mass)
