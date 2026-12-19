"""Check the formal audit, reproduction manifest, and the measured scientific artifacts."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
import json,re
V=Path(__file__).resolve().parents[1]
def verify():
    read=lambda f:json.loads((V/f).read_text())
    names=re.findall(r'^theorem (\w+)',(V/'lean/RollingRange.lean').read_text(),re.M)
    audit=(V/'results/rolling-range-lean-audit.txt').read_text()
    assert len(names)==13 and all("'RollingRange."+n+"' depends on axioms:" in audit for n in names)
    assert all(k not in audit for k in ('warning:','error:','sorryAx','ofReduceBool','trustCompiler'))
    r=read('results/rolling-range-replay.json')
    for name,h in {**r['inputs'],**r['outputs']}.items():assert sha256((V/name).read_bytes()).hexdigest()==h,name
    data=read('results/rolling-range.json');lo,hi=map(Fraction,data['rational_bracket'])
    assert Fraction('2.24087947045347')<lo<hi<Fraction('2.24087947045348') and hi-lo<Fraction(1,10**20)
    assert abs(data['direct_ivp_supremum']-float(lo))<2e-11 and abs(data['bessel_supremum']-float(hi))<4e-12
    assert all(p['minimum_gradient_numerator']>=p['analytic_floor']-2e-14 and p['reconstructed_action_error']<4e-6 for p in data['profiles'])
    gs=[c['min_gradient'] for c in data['constant_clock_controls'][:3]];assert gs[0]>0 and abs(gs[1])<1e-12 and gs[2]<0
    ap=read('results/rolling-ap.json');assert len(ap['contours'])==2 and all(r['minimum_grid_ratio']>3 for r in ap['contours'])
    assert 10.72<ap['contrast_in_local_errors']<10.74 and ap['global_tail_probability'] is None
    print('Verified 13 Lean declarations, 2 fresh numerical result hashes, the sharp bracket and both original SDSS distance grids.')
if __name__=="__main__":verify()
