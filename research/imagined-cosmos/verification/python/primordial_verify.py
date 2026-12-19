"""Cold verification of the observational scope, proof declarations, forecasts and input identities."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,re
V=Path(__file__).resolve().parents[1]
def read(n):return json.loads((V/n).read_text())
def main():
    rep=read('results/primordial-replay.json')
    assert len(rep['inputs'])==31 and len(rep['replayed'])==6 and rep['mode_histories']==36
    assert all(e==0 for e in rep['exact_native_grid_errors'].values()) and len(rep['exact_native_grid_errors'])==7
    for n,h in rep['inputs'].items():assert sha256((V/n).read_bytes()).hexdigest()==h,n
    for n,h in rep['replayed'].items():assert sha256((V/'results'/n).read_bytes()).hexdigest()==h,n
    proof=(V/'lean/PrimordialCurrent.lean').read_text();audit=(V/'results/primordial-current-lean-audit.txt').read_text()
    lines=re.findall(r'^#print axioms PrimordialCurrent\.(\w+)$',proof,re.M)
    assert len(lines)==24 and len(set(lines))==24 and len(audit.splitlines())==24
    for n in lines:assert "'PrimordialCurrent."+n+"' depends on axioms: [propext, Classical.choice, Quot.sound]" in audit
    assert not re.search(r'\b(sorry|admit|axiom|native_decide)\b',proof)
    data=read('inputs/primordial-isw-bands.json');assert len(data['input_sha256'])==80 and len(data['bins'])==15
    assert [sum(len(r['groups'][t]['ell']) for r in data['bins'].values()) for t in ('cross','auto')]==[60,70]
    with ZipFile(V/'inputs/primordial-native/angular.npz') as z:assert len(z.namelist())==9
    for t in ['zero','photon','regular','correlated','anticorrelated','external']:
        with ZipFile(V/'inputs/primordial-native'/(t+'.npz')) as z:assert len([n for n in z.namelist() if n.endswith('_s.dat.npy')])==6
    cur=read('results/primordial-current.json');assert len(cur['matched'])==18
    rr=cur['matched']['regular@0.007']['0.025'];assert rr['p']['error_l2']<.0001 and rr['delta_cdm']['error_l2']<.0001
    assert rr['constraints']['(0.0, 15.0)']['hamiltonian']<.00001
    assert min(rr['constraints']['velocity_conventions'],key=rr['constraints']['velocity_conventions'].get)=='(1, -1)'
    assert abs(cur['matched']['photon@0.007']['0.025']['S']['native'][0])>500
    micro=read('results/primordial-micro.json');assert float(micro['control_max'])<1e-60 and float(micro['relabel_error'])<1e-60
    assert micro['horizon_example']['dust_arrival_over_emission']==5.359375 and 1.62<micro['crossing_scale_factor']<1.63
    c=read('results/primordial-controls.json');q=c['physical_scores']
    for m,target in [('gr',45.019),('regular-early',59.712),('cold-early',45.023),('bridge-early',82.851)]:
        row=q[m]['linear'];assert (row['auto_bands'],row['cross_bands'])==(66,53) and abs(row['cross_at_auto_bias']-target)<.002
    for m,target in [('gr',1.549),('regular-early',11.045)]:
        assert abs(q[m]['linear']['bins']['qso1']['cross_chi2_at_auto_bias']-target)<.003
    assert .94<c['precision']['qso1']['cross_error_factor_for_3sigma']<.942
    assert max(abs(x) for r in c['bessel']['regular-early-fine'].values() for v in r.values() for x in v.values())<.01
    native=read('results/primordial-native-check.json');assert len(native)==9
    assert max(max(r['cross']['residual_over_observed_error']) for r in native['regular-early-qso-matched'].values())<.008
    print('VERIFIED 24 formal declarations, 36 native histories, 60 cross and 70 auto bands, six numerical replays, one regenerated Boltzmann grid and 31 pinned inputs.')
if __name__=='__main__':main()
