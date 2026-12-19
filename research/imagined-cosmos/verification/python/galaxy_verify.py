"""Read-only release verification, also usable on an independently restored Git tree."""
from pathlib import Path
import hashlib,json,math,re,sys
V=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((V/'results'/('flow-'+name+'.json')).read_text())
def verify():
    pinned=read('inputs')
    for item,h in pinned.items():assert digest(V/item)==h,item
    a=read('score');ctrl=read('controls');groups=read('groups');t=read('invariants')
    assert len(a['objects'])==len(set(a['objects']))==30
    assert len(a['variants'])==7 and a['clock_size']==78 and a['GR_size']==1866
    totals={}
    for tag in ('clock','fine','stress-grid'):
        z=read(tag)['rows'];totals[tag]=(len(z),sum(r['status']=='regular' for r in z))
        assert all(('v' in r)==(r['status']=='regular') for r in z)
    assert list(totals.values())==[(98,16),(128,63),(256,105)]
    def summary(x):
        pairs=[sum(r['score'])-sum(s['score']) for r,s in zip(x['GR'],x['clock'])]
        from statistics import stdev
        return sum(pairs),stdev(pairs)*math.sqrt(len(pairs))
    for opt in a['variants']+ctrl['variants']:
        for key,result in [('loo','summary'),('sky_blocks','sky_summary')]:
            if key not in opt:continue
            z=opt[key];outs=sorted(i for r in z['GR'] for i in r['test']);assert outs==list(range(30))
            assert [r['test'] for r in z['GR']]==[r['test'] for r in z['clock']]
            diff,err=summary(z);assert abs(diff-opt[result]['GR_minus_clock'])<1e-10 and abs(err-opt[result]['paired_se'])<1e-10
    z=a['variants'][0]['summary'];assert 5.24<z['GR_minus_clock']<5.26 and z['GR_minus_clock']<2*z['paired_se']
    assert len(groups['external'])==14 and len(groups['overlap'])==10 and len(set(r['tracer'] for r in groups['external']))==14
    assert max(q['max_absolute'] for q in ctrl['independent_likelihood'])<.00031
    assert max(q['max_velocity_change'] for a in read('adverse')['clock'] for q in a['runs'])<.06
    assert t['curvature']['roots'][1]['mass2']<0<t['curvature']['roots'][2]['mass2']
    assert t['curvature']['stable_positive_roots']==28 and t['curvature']['required_max_series_coefficient']>1e152
    h=read('horizon');assert abs(h['finite_reach']-h['independent'])<6e-10 and h['finite_reach']<h['example_destination']
    hde=read('holography');assert len(hde['dust'])==5 and max(abs(q['relative_ray_error']) for q in hde['dust'])<1e-10
    assert all(0<x['actual_contact']<x['upper_bound'] for x in hde['positive_floor'])
    boundary=read('boundary')['rows'];assert len(boundary)==7 and all(v['fractional_defect']<v['upper_bound'] and abs(v['independent_direct_photon_defect']/v['fractional_defect']-1)<1e-12 for v in boundary)
    assert 6.47e-45<boundary[0]['fractional_defect']<6.48e-45
    counts={}
    for m in ['GalaxyTides','StableCurvature','LightReach','HorizonVacuum','HorizonMemory']:
        s=(V/'lean'/(m+'.lean')).read_text();log=(V/'results'/('flow-'+m+'-audit.txt')).read_text()
        names=re.findall(r'^#print axioms ([\w.]+)$',s,re.M);got=re.findall(r"^'([^']+)' ",log,re.M)
        assert names==got and len(names)==len(set(names)) and not set(('sorryAx','trustCompiler','warning:','error:')).intersection(log.split())
        assert not re.search('sorryAx|ofReduceBool|Lean.trustCompiler|declaration uses|warning:|error:',log)
        counts[m]=len(names)
    return dict(rows=totals,local_measured=len(a['objects']),primary_score=z,external=len(groups['external']),pinned=len(pinned),lean=counts)
if __name__=='__main__':print('VERIFIED',json.dumps(verify(),sort_keys=True))
