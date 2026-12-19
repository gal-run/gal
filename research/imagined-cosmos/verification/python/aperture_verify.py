"""Verify the numerical evidence, source provenance and Lean kernel audit as restored."""
import json
from pathlib import Path
import re

def verify(v):
    def get(k):return json.loads((v/'results'/('aperture-'+k+'.json')).read_text())
    lean=(v/'lean/RicciAperture.lean').read_text()
    audit=(v/'results/aperture-lean-audit.txt').read_text()
    declared=set(re.findall(r'^theorem (\w+)',lean,re.M))
    audited=set(re.findall(r"^'RicciAperture\.(\w+)' (?:depends on axioms|does not depend on any axioms)",audit,re.M))
    assert declared==audited and declared==set(re.findall(r'^#print axioms RicciAperture\.(\w+)',lean,re.M))
    forbidden=('sorryAx','uses.sorry','error:','warning:','native_decide','Lean.trustCompiler','ofReduceBool')
    assert not any(f in audit for f in forbidden)
    assert not re.search(r'\b(sorry|admit|axiom)\b',lean)
    assert all(a in {'propext','Classical.choice','Quot.sound'} for group in re.findall(r'axioms: \[([^\]]*)\]',audit) for a in group.split(', '))
    assert len(declared)>=35 and 'circular_lens_distance_cancellation' in declared
    d=json.loads((v/'inputs/aperture-e325.json').read_text());assert len(d['rows'])==140 and d['ring_kpc']==1.96 and d['ring_arcsec']==2.85 and not d['central_comparison']['within_one_km_s']
    assert len(get('sources')['papers'])==7
    assert len(get('causal')['cases'])==18 and max(r['discrepancy'] for r in get('causal')['cases'])<1e-10
    assert get('projection')['exact_projection_identities']==12 and get('projection')['increasing_source_counterexample']['detector_minus_resolvent']<0
    j=get('jeans');assert j['number_of_points']==140 and j['local_chi2']>300 and j['broad_halos'][-1]['matched_pair_delta_vector_sigma']<1
    assert get('map')['held_out_pixels']==25 and get('map')['held_out_mean_absolute_difference_km_s']<2
    e=get('escape');assert e['ensemble_size']==120 and len(e['gaussian_tests'])==20
    assert 890<e['ring_only_certificate']['threshold_using_97p5_lower_ring_mass_km_s']<910
    assert len(get('dust')['tests'])==40
    h=get('horizon');assert h['eternal']['dimensionless_future_reach']==2 and h['transition']['dimensionless_future_reach']=='unbounded'
    assert h['eternal']['common_history']==h['transition']['common_history']
    assert len(get('replay')['cases'])==6 and all(r['identical_bytes'] for r in get('replay')['cases'])
    return len(declared)

if __name__=='__main__':
    print('Verified',verify(Path(__file__).resolve().parents[1]),'Lean statements and associated experiments.')
