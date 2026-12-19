"""Verify the conditional theorems, 108 full histories, calibration hashes and measured predictions using stdlib."""
from pathlib import Path
import hashlib,json,re,tarfile
V=Path(__file__).resolve().parents[1]
def read(k):return json.loads((V/'results'/('core-'+k+'.json')).read_bytes())
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    count=0
    for mod,key in [('MaterialCone','material'),('CosmicReach','reach'),('Turnaround','turn'),('MaterialFrame','frame')]:
        source=(V/'lean'/(mod+'.lean')).read_text();audit=(V/'results'/('core-'+key+'-lean-audit.txt')).read_text()
        names=re.findall(r'^#print axioms (\w+\.\w+)$',source,re.M);count+=len(names)
        assert len(set(names))==len(names) and len(audit.strip().splitlines())==len(names)
        assert not re.search(r'\b(?:sorry|admit|axiom|native_decide)\b',source)
        assert 'sorryAx' not in audit and 'warning:' not in audit and 'error:' not in audit
        for n in names:
            line=next(l for l in audit.splitlines() if l.startswith("'"+n+"' "))
            assert not set(re.findall(r'[\w.]+',line.split('[',1)[-1].rstrip(']')))-{'propext','Classical.choice','Quot.sound'},line
    assert count==50,count
    p=read('replay');assert p['cases']==240 and p['positive']+p['negative']==240 and p['negative']==80 and p['certified']>100 and max(p['absolute_errors'])<1e-50
    for path,h in p['inputs'].items():assert sha((V/path).read_bytes())==h,path
    raw=V/'inputs/core-spheres.tar.xz';manifest=read('archive');assert sha(raw.read_bytes())==manifest['archive_sha256']
    runs=read('simulations');got={}
    with tarfile.open(raw,'r|xz') as tar:
        for f in tar:
            b=tar.extractfile(f).read();got[f.name]=sha(b);s=json.loads(b);assert s['last']==runs[f.name[:-5]]['last']
    assert len(got)==108 and got==manifest['members']
    check=read('sample-replay');assert set(check['cases'])=={'pilot-2e-08-core','fine-0.002-1-free','past-2e-08-1-80'} and all(got[key+'.json']==h for key,h in check['cases'].items())
    for e in ['2e-08','0.002']:
        for sz in (.5,1.,2.,4.):
            x,y=[runs[f'fine-{e}-{sz:g}-{scheme}'] for scheme in ('free','constrained')]
            assert all(q['status']=='angular' and q['last']['t']>0 and q['last']['rad']>0 and q['last']['min_Rp']>0 for q in (x,y))
            assert abs(x['last']['a']/y['last']['a']-1)<.001
        st=runs['fine-'+e+'-1-constrained']['last']['worst_angular_state']
        assert st['density_over_floor']>4 and st['lower_angular_margin']<0 and max(st['angular_factor_error'],st['radial_factor_error'])<1e-13
    assert len(read('threshold-base'))==12 and len(read('threshold-shape'))==4
    dust=read('dust');assert abs(dust['independent_K']-dust['K'])<2e-9 and all(q['relative_difference']<4e-6 for q in dust['finite_phase'].values())
    for q in read('threshold-recheck'):
        if q['width']==2e-8:assert q['interval'][0]<dust['multiple']<q['interval'][1] and q['first_obstructed']['status']=='sheet'
    shape=read('statistics')['rows'];assert len(shape)==28
    for q in shape:
        assert q['independent_mean_error']<2e-7*max(q['zeta0'],1e-8)
        for c in q['cases'].values():
            if c['log10_quadrature'] is not None:assert c['log10_quadrature']<c['log10_analytic_upper']+.004
    cold=next(q for q in shape if q['tag']=='reference' and q['model']=='cold' and q['size']==q['gaussian_sigma_over_R']==1)
    assert -8.3<cold['cases']['0.2-joint']['log10_quadrature']<-8.2
    sky=read('sky')['rows'];assert len(sky)==48 and all(q['coarse_current_fractional_change']<.001 for q in sky)
    turn=read('turnaround');assert turn['measurement']==json.loads((V/'inputs/core-local-group.json').read_bytes()) and len(turn['momentum'])==4 and max(q['max_integrated_momentum_error'] for q in turn['momentum'])<1e-5
    assert 56.1<turn['rows'][1]['minimum_supremum_km_s']<56.3 and 18.5<turn['rows'][1]['independent_combined_velocity_sigma_km_s']<18.8
    halo=read('halo');assert len(halo['rows'])==84 and 62.7<halo['minimum_sampled_at_measured_radius']['velocity_km_s'][1]<63.
    for n in (128,256,512):
        rows=[q for q in halo['rows'] if q['n']==n];assert sum(q['status']=='end' for q in rows)==11 and sum(q['status']=='angular' for q in rows)==17
    rays=read('lightcone')['rows'];assert len(rays)==15 and all(max(map(abs,q['fractional']))<6e-10 for q in rays if q['flat'])
    po=read('optics')['rows'];assert len(po)==4 and all(.00057<q['conditional_sigma_mag']<.00064 for q in po if q['model']=='bridge')
    control=read('null-control')['rows'];assert len(control)==4 and all(max(map(abs,q['zero_width_gravity_residual']))<max(map(abs,q['width_minus_zero_control'])) for q in control)
    frame=read('frame');assert frame['cases']==220 and frame['max_error']<1e-52 and frame['two_timelike_candidates']>50
    assert all(row['sigma_normalized_pressure_difference']<6e-9 for row in frame['precision'])
    cat=read('catalog-check');catalog=(V/'inputs/core-local-catalog.json').read_bytes();assert sha(catalog)==cat['input_sha256'] and len(json.loads(catalog)['rows'])==31 and cat['measured_velocities']==30 and len(cat['controls'])==6
    h=read('reach');assert all(a==b for _,a,b in h['past']) and h['constant_vacuum_horizon_Hstar']<1<h['future'][-1]['dustlike']
    print(f'Verified {count} formal declarations, {p["cases"]} covariant tensor states, {len(got)} archived runs, 84 nearby-halo runs, 15 optical evolutions, and {len(p["inputs"])} pinned physics inputs.')
if __name__=='__main__':main()
