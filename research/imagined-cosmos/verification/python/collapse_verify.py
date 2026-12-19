"""Recheck archived inputs, raw states, formal audit, independent coupled solvers and physical controls with stdlib."""
import hashlib,json,re,tarfile
from pathlib import Path
V=Path(__file__).resolve().parents[1]
def read(n):return json.loads((V/'results'/('collapse-'+n+'.json')).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    source=(V/'lean/CollapseChart.lean').read_text();audit=(V/'results/collapse-chart-lean-audit.txt').read_text()
    names=re.findall(r'^#print axioms (CollapseChart\.\w+)$',source,re.M)
    assert len(names)==len(set(names))>=40 and all("'"+n+"' " in audit for n in names)
    assert not re.search(r'\bsorry\b|\badmit\b|\baxiom\b(?! identifies)',source) and not re.search('sorryAx|warning:|error:|Lean.trustCompiler|ofReduceBool',audit)
    r=read('replay');assert r['accepted']>=100 and r['max_discrepancy']<1e-52
    for path,hash_ in r['inputs'].items():assert sha((V/path).read_bytes())==hash_
    ar=read('archive');raw=V/'inputs/collapse-spheres.tar.xz'
    assert sha(raw.read_bytes())==ar['archive_sha256']
    with tarfile.open(raw,'r|xz') as a:
        got={member.name:sha(a.extractfile(member).read()) for member in a}
    assert got==ar['members'] and len(got)==74
    hom=read('chart');assert len(hom['families'])==9 and all(x['redshifts']>40 and x['max_rel']<2e-5 for x in hom['controls'].values())
    for e in ('.002','2e-08'):
        key='0.002' if e=='.002' else e
        rows=[hom['families'][key+','+k] for k in ['-0.35','0','0.35']]
        assert max(row['maximum_constraint'] for row in rows)<2e-9
        assert max(row['events'][0]['a'] for row in rows)-min(row['events'][0]['a'] for row in rows)<1e-10
        assert rows[0]['events'][1]['a']<rows[1]['events'][1]['a']<rows[2]['events'][1]['a']
        assert abs(rows[1]['independent_delay']-(rows[1]['tau'][1]-rows[1]['tau'][0]))<2e-10
    env=read('environment')['models']
    cold_env=env['cold'][1]['scalar'];middle_env=env['bridge'][1]['scalar']
    assert 29<cold_env['isotropic_R_Mpc']<30 and .005<cold_env['ratios'][1]<.007 and middle_env['ratios'][1]>300
    assert all(all(x is None for x in a['full']['ratios']) for cases in env.values() for a in cases)
    assert len(r['inputs'])==3
    rt=read('return');os=read('onset');har=read('harmonics')['models'];sp=read('spheres')
    assert set(sp['runs'])=={f[:-5] for f in got}
    for key,w in rt['witnesses'].items():
        assert 0<w['gamma']<1 and w['at_x1']['Qs']>0>w['at_x1']['cs2'] and w['minimum_cs2']<-.60
        assert abs(rt['curvature_sweep'][key]['first_gradient_zero_gamma']-os[key]['gamma'])<1e-9
        assert abs(os[key]['gamma']-os[key]['grid_gamma'])<1e-9
    assert abs(os['2e-08']['cold_gamma_limit']-os['2e-08']['gamma'])<1e-7 and .00037<os['2e-08']['sigma3_if_measured_zero']<.00039
    for rows in har.values():
        assert len(rows)==3 and all(max(q['curvature_checks'])<3e-8 and max(q['cone_checks'])<1e-11 and max(q['normalized_solver_errors'])<1e-7 and max(q['normalized_start_change'])<.001 for q in rows)
    assert 4.20<har['2e-08'][-1]['end_ratios_to_flat'][0]<4.23 and 1.003<har['2e-08'][-1]['end_ratios_to_flat'][2]<1.004
    assert har['0.002'][0]['end_ratios_to_flat'][0]>1000 and 1.3<har['0.002'][0]['end_ratios_to_flat'][2]<1.4
    get=lambda n:sp['runs']['compact-k3-L0.05-w0.002-a0.035-b5-n'+n+'-ind']
    for x in ['256','512','1024']:
        row=get(x);assert row['h1']<row['turn_dust']<row['turn_scalar'] and row['min_Rp']>0
    row=get('1024');assert row['ham']<3e-6 and row['mom']<5e-4 and row['mass_error']<2e-6 and row['charge_error']<3e-6 and row['angular_defect']<8e-6
    assert all(x<0 for x in row['last']['fraction_charge_exported']) and get('256')['ham']>get('512')['ham']>row['ham']
    assert sp['exact_LTB']['compact-k3-L0.05-w0-a0.035-b5-n512']['max_rel_expansion']<2e-8
    assert .57<read('narrow-failure')['a']<.59
    for q in read('family').values():
        assert len(q['rows'])==6 and q['rows'][-1]['F']==-1 and all(u['G']>0 for u in q['rows']) and max(u['residual'] for u in q['rows'])<1e-50
    scale=read('scale');assert len(scale['grazing_trade'])==4 and len({q['Hstar'] for q in scale['grazing_trade']})==4
    print('Verified',len(names),'Lean declarations,',len(got),'full spherical runs, six closed harmonics, four general shapes and',r['accepted'],'high-precision states.')
if __name__=='__main__':main()
