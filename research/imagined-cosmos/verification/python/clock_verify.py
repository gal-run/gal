"""Validate the archived proof, solver signatures, measurements, numerical repeats and branch controls."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,re
V=Path(__file__).resolve().parents[1]
def read(s):return json.loads((V/'results'/('clock-'+s+'.json')).read_text())
def main():
    d=read('direct');a=read('acoustic');q=read('lapse')['models'];n=read('current');e=read('scattering');s=read('matched');p=read('replay')
    for nm in ['regular','bridge','cold']:
        assert a[nm]['match_error']<2e-8 and .00050<a[nm]['relative_diffusion']<.00053
        assert d[nm]['primary_band_distance']<.03 and len(d[nm]['primary_bands'])==273 and len(d[nm]['lens_band_marg'])==9
        assert e['models'][nm]['independent_Z_rel']<2e-6
        band=e['models'][nm]['k_bounds']['lensing'];assert 0<band[0]<band[1]<.2
        assert read('constraint')[nm]['eliminated_action_relative']<1e-9
        for res in ['usual','fine']:
            for start in ['adiabatic','smooth']:
                rows=q[nm][res+'-'+start];assert len(rows)==6 and all(len(v['TT_per_log'])==len(v['EE_per_log'])==len(v['absolute_TE_per_log'])==91 for v in rows)
        with ZipFile(V/'inputs/clock-windows'/(nm+'.npz')) as z:assert 'lens_kernel.npy' in z.namelist() and z.testzip() is None
    fine=q['cold']['fine-smooth']
    assert fine[0]['rms_over_radius']>2 and fine[-1]['rms_over_radius']<.003 and .30<fine[0]['one_sided_gaussian_probability']<.33
    assert fine[0]['hamiltonian_rms_error_over_radius']<5e-8
    assert max(s['models']['bridge']['rms'])<.22 and 1.9<s['models']['cold']['rms'][0]<2
    assert d['regular']['primary']>7000 and 245<d['bridge']['primary']<255 and 234<d['cold']['primary']<245
    assert 8<d['cold']['lens_marg']<10 and 8<d['bridge']['lens_marg']<11
    assert n['tensors']['max_abs_error']<1e-48 and n['patches']['exact_sheet_max_error']<1e-13
    assert .042<n['filters']['cold-smooth']['kcrit']<.044 and .08<n['turnaround']['Hstar_delta_proper_time']<.09
    assert p['refetched_files']==39 and max(p['native_errors'].values())==0 and abs(p['independent_lapse']['ratio_error'])<.001
    assert max(p['acoustic_replay'].values())<2e-8 and abs(p['refitted_chi2']-d['bridge']['primary'])<.02
    for r in e['absolute_scale']:
        assert r['Qs_over_M2']>0 and r['Fs_over_M2']>0 and abs(r['fixed_physical_vacuum']-1)<3e-15
    assert len(set(r['tide_over_baseline'] for r in e['absolute_scale']))==3
    for f,h in p['inputs'].items():assert sha256((V/f).read_bytes()).hexdigest()==h,f
    source=(V/'lean/ColdClock.lean').read_text();audit=(V/'results/clock-cutoff-lean-audit.txt').read_text()
    names=re.findall(r'^#print axioms ColdClock\.(\w+)$',source,re.M)
    assert len(set(names))==len(names)==36 and 'sorryAx' not in audit
    assert set(re.findall(r"^'ColdClock\.(\w+)'",audit,re.M))==set(names)
    assert not re.search(r'\b(sorry|admit|axiom|native_decide)\b',source)
    print('Verified 36 Lean declarations, two independently evolved sky columns per fit, three matched clocks, 39 refetched sources and two independent lapse projections.')
if __name__=='__main__':main()
