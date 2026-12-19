"""Verify the preserved results and their input hashes using the standard library."""
from hashlib import sha256
from pathlib import Path
import gzip,json,math

V=Path(__file__).resolve().parents[1]
def result(kind):
    return json.loads((V/'results'/('local-horizon-'+kind+'.json')).read_text())
def verify():
    for rel,digest in result('pins').items():
        assert sha256((V/rel).read_bytes()).hexdigest()==digest,rel
    meta=json.loads((V/'inputs/local-horizon-sources.json').read_text())
    assert meta['revision']=='7eb29dc87ba223b4ec8457cd3cccba1216c36fb7'
    for row in meta['files'].values():
        assert sha256(gzip.decompress((V/'inputs'/row['repository_input']).read_bytes())).hexdigest()==row['sha256']
    survey=result('pantheon');ref=survey['main']
    for key in ['horizon','lcdm']:
        m=ref[key]
        assert m['calibration_bins']==26 and m['validation_bins']==14
        assert len(m['bin_obs'])==len(m['bin_prediction'])==len(m['prediction_sd'])==14
        assert m['calibration_z_range'][1]<=.3<m['validation_z_range'][0]
        assert abs(m['evidence_ratio_check']-m['conditional_log_predictive'])<1e-9
    assert -.331<ref['horizon_minus_LCDM']<-.329
    assert survey['coarse_grid_score_error']<1e-7
    f=result('family')
    assert len(f['critical'])==5 and max(q['max_relative_Friedmann_mismatch'] for q in f['critical'])<1e-65
    assert max(q['max_relative_distance_error'] for q in f['independent_distances'])<1e-10
    assert all(all(0<x<=.8 for x in r['sound_speed_squared']) for r in f['critical'])
    assert .022<f['early']['one_sigma_relative_K_for_three_sigma_fixed_inputs']<.023
    assert 3.06e-6<f['early']['early_H'][0]['one_sigma_relative_H_for_three_sigma_fixed_inputs']<3.08e-6
    focus=result('focus')
    assert len(focus['cases'])==28 and focus['crossings']==80
    for r in focus['cases']:
        cross=r['crossings']
        if r['c']>75/8:assert len(cross)>=3
        assert all(q['stress']==q['beta_cs2'] for q in cross)
        assert all(q['beta_cs2']*u['beta_cs2']<0 for q,u in zip(cross,cross[1:]))
    sh=result('shear');ew=sh['electroweak']
    assert 2.90e55<ew['required_c']<2.92e55 and 8.77e-35<ew['one_sided_width_betac']<8.80e-35
    assert sh['volume_preserving_matrix_checks']==120 and sh['matrix_error']<1e-13
    for q in sh['tests']:
        assert abs(q['volume_tensor_mass_squared'])<1e-65 and q['kinetic']>0
        assert q['scalar_speed_squared']*q['velocity']>=0
    j=result('jeans');b=j['benchmarks']
    assert 13.85<b['full_Jeans_wavelength_cm']<13.87 and .2829<b['derivative_mass_eV_at_ten_percent']<.2831
    assert all(q['series_relative_error']<1e-11 and q['N_chart_max_error']<1e-9 for q in j['transfer'])
    q=result('force')
    assert 3.59e-26<q['absolute_response_bound_over_static_Newtonian']<3.62e-26
    assert -5.1e-28<q['signed_response_over_static_Newtonian']<-5.08e-28
    assert q['independent_normalized_real_space_error']<1e-10
    mt=result('matching')
    assert mt['finite_constant_unfixed'] and 105720<mt['finite_three_subtraction_residual_GeV4']<105735
    for h in mt['rows']:
        assert abs(h['mixed_clock_threshold_derivative']-h['portal']*h['third_derivative'])<1e-15
    names={'CovariantHorizon':'covariant','HorizonInitialData':'family','VacuumFocus':'focus','HorizonShear':'shear','HorizonJeans':'jeans','HorizonMatching':'matching'}
    total=0
    for mod,key in names.items():
        source=(V/'lean'/(mod+'.lean')).read_text()
        audit=(V/'results'/('local-horizon-'+key+'-audit.txt')).read_text()
        expected=[l.split()[-1] for l in source.splitlines() if l.startswith('#print axioms')]
        assert [l.split("'")[1] for l in audit.splitlines()]==expected and expected
        for line in audit.splitlines():
            assert line.endswith('[propext, Classical.choice, Quot.sound]') or line.endswith('does not depend on any axioms')
        total+=len(expected)
    print('Verified original measurements, independent numerical results and',total,'audited Lean declarations.')
if __name__=='__main__':
    verify()
