"""Verify input and code provenance and experiment-specific invariants without SciPy."""
from pathlib import Path
import hashlib
import json
import math
import re

ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text())
def check():
    pins=read('results/constrained-provenance.json')
    for rel,want in pins['sha256'].items():
        assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==want,rel
    modules={'ConstraintVolume':'volume','GrowthInformation':'info','ScreenedRinging':'ringing','NullConeBenchmarks':'null'}
    audited=0
    for mod,tag in modules.items():
        source=(ROOT/'lean'/(mod+'.lean')).read_text()
        text=(ROOT/'results'/('constrained-'+tag+'-audit.txt')).read_text()
        names=re.findall(r'(?m)^#print axioms (\w+\.\w+)$',source)
        assert names and len(names)==len(set(names))==len(text.splitlines())
        assert all(any("'"+n+"' depends on axioms:" in line for line in text.splitlines()) for n in names)
        assert all(k not in text for k in ('sorryAx','trustCompiler','ofReduceBool','warning:','error:'))
        audited+=len(names)
    assert audited==42
    cat=read('inputs/constrained-boss-windows.json')['samples']
    counts=[r['used'] for pop in ['LOWZ','CMASS'] for r in cat[pop]['caps']]
    assert counts==[248237,113525,568776,208426] and sum(counts)==1138964
    obs=read('inputs/constrained-act-curves.json')['populations']
    for p in ['LOWZ','CMASS']:
        d=obs[p]['points']['simulation']
        area=sum((b-a)*(u+v)/2 for a,b,u,v in zip(d['E_G'],d['E_G'][1:],d['density'],d['density'][1:]))
        assert abs(area-1)<1e-12
    f=read('results/constrained-matter.json')
    assert abs(f['results'][0]['accuracy']-.9151284774)<1e-8
    assert .01814<f['largest_sigma_for_90percent_classification']<.01816
    lens=read('results/constrained-lensing.json')
    assert .77<lens['marginal_density_ratios']['LOWZ']['horizon']<.78
    assert 3.35<lens['marginal_density_ratios']['CMASS']['horizon']<3.37
    r=read('results/constrained-ringing.json')
    o=r['observation'];w=o['row_weights'];y=o['shape_residual_mag']
    assert len(w)==len(y)==40 and len(o['z_low'])==9 and len(o['z_high'])==4
    assert abs(sum(w))<1e-14 and abs(math.fsum(v*f for v,f in zip(w,y))-o['contrast_mag'])<1e-12
    assert .02148<o['common_observer_min_excursion']<.02150 and 10656<r['conditional_max_c']['100']<10657
    assert r['ew']['max_fractional_excursion_M100']<2.28e-28 and len(r['strokes'])==16
    assert len({s['expanding'] for s in r['strokes']})==2
    pair=read('results/constrained-null-check.json')
    assert all(row['direct_error']<=row['summation_by_parts_bound'] for row in pair['rows'])
    print('Verified',len(pins['sha256']),'pinned inputs, code and outputs,',audited,'kernel-audited declarations,',sum(counts),'selected galaxies and the common-observer contrast.')
if __name__=='__main__':check()
