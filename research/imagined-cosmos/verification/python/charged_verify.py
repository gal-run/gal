"""Offline integrity and scientific acceptance checks using Python's standard library."""
from pathlib import Path
from hashlib import sha256
import json,math,re
V=Path(__file__).resolve().parents[1]
def read(path):return json.loads((V/path).read_text())
def main():
    replay=read('results/charged-replay.json')
    for path,digest in (replay['inputs']|replay['outputs']).items():
        assert sha256((V/path).read_bytes()).hexdigest()==digest,path
    result=read('results/charged-dust.json');mix=read('results/charged-fraction.json');ind=read('results/charged-independent.json')
    audit=(V/'results/charged-dust-lean-audit.txt').read_text()
    code=(V/'lean/ChargedDust.lean').read_text()
    printed=re.findall(r"^'ChargedDust\.(\w+)' depends on axioms: \[([^\]]*)\]",audit,re.M)
    assert len(printed)==34 and [p[0] for p in printed]==re.findall(r'^#print axioms ChargedDust\.(\w+)$',code,re.M)
    assert all(set(s.split(', '))<={'propext','Classical.choice','Quot.sound'} for _,s in printed)
    assert not re.search(r'\bsorry\b|\badmit\b|^axiom ',code,re.M)
    assert len(result['curves'])==28 and len({(r['p'],r['scenario']) for r in result['curves']})==28
    assert all(not r['covers_grid'] for r in result['curves'] if r['p']<=.25)
    assert all(r['covers_grid'] and r['first_vacuum_window_failure']<2.334 for r in result['curves'] if r['p']>.25)
    assert all(v['above_onset_central_positive']==6 and v['above_onset_lower_2err_positive']==5 for v in result['lattice'].values())
    e=result['exact'];assert abs(e['global_supremum_h']**2-5)<1e-12 and abs(e['ap']-4.5173047956)<1e-9
    assert all(v['min_Q']>0 and v['min_F']>0 for v in mix['histories'].values())
    assert mix['negative_control'][-1]['Q']<0 and mix['negative_control'][0]['Q']>0
    assert abs(mix['max_downshift_healthy_vacuum']-.1408739718)<1e-9
    assert all(0.82<v['chi2']<.84 for v in mix['fits'].values())
    assert .00041<mix['covariance_error_multiplier_for_3sigma']<.00043
    assert ind['maximum_mixed_action_error']<1e-38 and len(ind['mixed_action_cases'])==21
    assert ind['powers']['samples']>=500 and ind['powers']['max_normalized_discrepancy']<4e-9
    assert ind['transfer_error']<1e-12
    print('Verified 34 Lean declarations, 28 finite histories, 21 independent action evaluations, three reproduced results and original input hashes.')
if __name__=='__main__':main()
