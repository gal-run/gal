"""Cold-check the published archive with Python's standard library."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json,re
V=Path(__file__).resolve().parents[1]
def read(p):return json.loads((V/p).read_text())
def result(n):return read('results/cone-'+n+'.json')
def main():
    r=result('replay')
    for rel,expected in r['inputs'].items():
        assert sha256((V/rel).read_bytes()).hexdigest()==expected,rel
    assert len(r['inputs'])==49 and r['source_files_refetched']==39 and r['planck_arrays']==14
    assert set(r['native_exact_errors'])=={'ell','k','transfer','lensed','unlensed'} and not any(r['native_exact_errors'].values())
    proof=(V/'lean/TransferCone.lean').read_text();decls=re.findall(r'^#print axioms TransferCone\.(\w+)$',proof,re.M)
    audit=(V/'results/transfer-cone-lean-audit.txt').read_text().splitlines();assert len(decls)==len(set(decls))==len(audit)==24
    for n in decls:assert "'TransferCone."+n+"' depends on axioms: [propext, Classical.choice, Quot.sound]" in audit
    assert not re.search(r'\b(sorry|admit|axiom|native_decide)\b',proof)
    data=read('inputs/primordial-isw-bands.json')['bins'];sources=read('inputs/cone-planck-sources.json')['sources']
    assert len(data)==15 and len(sources)==39 and all(len(row['sha256'])==64 for row in sources.values())
    assert [sum(len(x['groups'][key]['data']) for x in data.values()) for key in ('cross','auto')]==[60,70]
    mesh=result('mesh');s=result('survey');i=result('identify');o=result('sky-control')
    assert all(0<=v['lower']<=v['direct_witness']+1e-8 and v['nodes']==1761 for v in mesh.values())
    assert 2.00<mesh['regular']['lower']<2.03 and mesh['regular']['upper']<2.05 and mesh['cold']['direct_witness']<.0022
    assert i['models']['regular']['angular']['15']['integrated_corr_eigenvalues'][0]>.65
    assert .109<i['models']['regular']['ideal']['1.5'][4]['normalized_rival_null']<.112
    for models in s.values():
        for fit in models.values():
            for a,b,c in fit['state']:assert min(a,c)>-1e-8 and b*b<=a*c+1e-8*max(1,a*c)
            for x in fit['conditional']:assert 0<=x['lower']<=x['upper']+2e-6
    assert 247<o['reference']['native']['primary']<249 and o['regular']['operator_distance']<1e-4
    assert len(o['reference']['native']['primary_bands'])==273 and len(o['reference']['native']['lens_band'])==9
    for m in ['regular','bridge','cold']:
        co=result('sky-'+m);assert len(co)==9
        for z in co.values():
            assert all(a>=b-1e-6 for a,b in zip(z['history'],z['history'][1:]));assert len(z['lens_band_marg'])==9
    direct=result('direct');assert len(direct)==5
    for v in direct.values():assert v['worst_primary_band_sigma']<.04 and v['lens_relative_max']<.003
    assert 258<direct['cold-12-free-smooth']['native']['primary']<260
    assert result('freedom')['regular']['160-65']['primary']>5900
    assert .80<result('precision')['bridge-12-free-smooth']['lensing_marginalized']['reference']['error_multiplier_for_three']<.82
    for r0 in result('separate').values():assert r0['lower']==0 or r0['exact_node_checks']==r0['quadrature']
    for r0 in result('dual').values():assert r0['lower']==0 or r0['checked_signs']==r0['all_nodes']
    a=result('scale');assert a['cases']['free_SM_UV']['a']=='1991/720' and 1e61<a['cases']['free_SM_UV']['H_over_target']<1.2e61
    assert a['cases']['free_SM_UV']['branches']['negative_one']['low_de_Sitter'] is False
    assert result('validation')['window_refinement'];assert result('replay')['refitted_primary_chi2']>260
    with ZipFile(V/'inputs/cone-planck.npz') as z:assert z.testzip() is None and len(z.namelist())==14
    print('Verified 24 Lean proofs, 49 pinned inputs and dependencies, 39 refetched Planck files, 273 primary and nine lens bands, 130 galaxy bands and five native fitted states.')
if __name__=='__main__':main()
