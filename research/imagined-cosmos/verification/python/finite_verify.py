"""Verify the archived experiment with the Python standard library."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import gzip,json,re
V=Path(__file__).resolve().parents[1]
def read(p):return json.loads((V/p).read_bytes())
def main():
    rep=read('results/finite-replay.json')
    for name,expected in (rep['inputs']|rep['outputs']).items():assert sha256((V/name).read_bytes()).hexdigest()==expected,name
    assert len(rep['native_regenerations'])==74
    audit=(V/'results/finite-waves-lean-audit.txt').read_text();src=(V/'lean/FiniteWaves.lean').read_text()
    terms=re.findall(r"^'FiniteWaves\.(\w+)' depends on axioms: \[([^\]]*)\]",audit,re.M)
    assert len(terms)==29 and [x for x,_ in terms]==re.findall(r'^#print axioms FiniteWaves\.(\w+)$',src,re.M)
    assert all(set(ax.split(', '))<={'propext','Classical.choice','Quot.sound'} for _,ax in terms)
    assert not re.search(r'\bsorry\b|\badmit\b|^axiom ',src,re.M)
    pins=read('inputs/finite-wigglez/provenance.json')
    assert len(pins['files'])==18
    for n,p in pins['files'].items():
        raw=gzip.decompress((V/'inputs/finite-wigglez'/(n+'.gz')).read_bytes())
        assert len(raw)==p['bytes'] and sha256(raw).hexdigest()==p['sha256']
    pl=read('inputs/finite-plik-tt.json');assert len(pl['lower'])==len(pl['covariance'])==91 and pl['upper'][-1]==792
    cens=read('results/finite-fit.json')['models'];r=read('results/finite-response.json')
    for model,target in [('gr',195.491),('zero',213.331),('ext_field_attr',217.38)]:
        fit=cens[model]['wigglez']['0.1'];assert fit['bins']==224 and abs(fit['chi2']-target)<.002
    assert all(cens[m]['planck']['cl_lensed']['nonpositive_ell']>=300 for m in ('single_clock','single_clock-fine'))
    assert .23<r['observations']['1000.0'][3]['mu']/r['observations']['1000.0'][3]['mu_qs']-1<.24
    extra=read('results/finite-sources.json')
    assert len(extra)==13 and 75<extra['gr-planck-reference']['planck']['cl_lensed']['chi2']<77
    for g in ('zero','ext_field_attr'):
        for suffix in ('refined','earlier-mesh','early-start'):
            assert extra[g+'-'+suffix]['planck']['cl_lensed']['chi2']>24000
        assert 175<extra[g+'-no-late-isw']['planck']['cl_lensed']['chi2']<210
    close=read('results/finite-cold.json');assert len(close['samples'])==10
    good=[v for v in close['samples'].values() if v['solver_ok']]
    assert len(good)==10 and close['matched_gr']['solver_ok']
    deep=close['samples']['zero-eps-2e-08']
    assert abs(deep['wigglez']-195.499)<.01 and abs(deep['planck']-197.873)<.02
    assert any(v['epsilon']==.002 and abs(v['planck']-207.77)<.1 for v in good if v.get('planck') is not None)
    assert all(v['solver_ok'] or ('returncode' in v and 'error' in v) for v in close['samples'].values())
    assert max(abs(x['velocity_frac']) for x in close['dust'] if x['epsilon']==2e-10)<1e-6
    ind=read('results/finite-independent.json')
    assert max(x['state_error'] for x in ind['raw_constraints'])<2e-8 and max(x['spatial_trace_residual'] for x in ind['raw_constraints'])<3e-9
    assert [j['clocks'] for j in ind['action_hessian']]==[2,3,5]
    for n in ('finite-native','finite-source-cl','finite-cold-native'):
        with ZipFile(V/'results'/(n+'.npz')) as f:assert f.testzip() is None and len(f.namelist())>9
    assert len(rep['outputs'])==6 and len(rep['sensitivity_scores'])==24
    print('Verified 29 audited Lean declarations, 18 WiggleZ files, 91 Planck bands, 74 regenerated native files and six replayed result files.')
if __name__=='__main__':main()
