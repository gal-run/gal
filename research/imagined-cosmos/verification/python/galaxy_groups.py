"""Evaluate frozen local profiles on distinct tracers of other massive groups (published Tables 6 and 7)."""
import hashlib, io, json, re, tarfile, urllib.request
from pathlib import Path
import numpy as np
from galaxy_profiles import V,C,H,RGRID,clock,store
from galaxy_score import data,library,load
URL='https://arxiv.org/src/1709.09420'
DIGEST='49f7304f8612517424b6960b0f38a3db4d125fa1cdeee9a1f258894c2187b3dd'
def canon(s):
    s=re.sub(r'[^A-Z0-9]','',s.upper())
    s=s.replace('UA438','UGCA438');s=re.sub(r'^N(?=\d)','NGC',s)
    return re.sub(r'(?<=[A-Z])0+(?=\d)','',s)
def unpack():
    src=urllib.request.urlopen(URL,timeout=25).read()
    assert hashlib.sha256(src).hexdigest()==DIGEST
    a=tarfile.open(fileobj=io.BytesIO(src),mode='r:gz')
    tables={n:a.extractfile('table'+str(n)+'.tex').read() for n in [6,7]}
    hashes={str(k):hashlib.sha256(v).hexdigest() for k,v in tables.items()}
    def columns(line):return [z.strip().replace('$','').replace(':','').strip('\\').strip() for z in line.split('&')]
    groups={};rows=[]
    for l in tables[6].decode('latin1').splitlines():
        c=columns(l)
        if len(c)!=8:continue
        try:s1,s2,d,v,lum=map(float,c[1:6])
        except ValueError:continue
        if not c[-2] or '...' in c[-2]:continue
        try:mass=float(c[-2].strip('()'));n=int(c[-1])
        except ValueError:continue
        groups[canon(c[0])]=dict(name=c[0],D=d,logM=mass,n=n)
    for l in tables[7].decode('latin1').splitlines():
        c=columns(l)
        if len(c)!=8:continue
        try:R,minor,major,tidal=map(float,c[2:6]);angle=float(c[7])
        except ValueError:continue
        rows.append(dict(host=canon(c[0]),tracer=c[1],R=R,minor=minor,major=major,tidal=tidal,angle=angle))
    assert len(rows)==66 and len({canon(r['tracer']) for r in rows})==66
    result=dict(doi='10.1051/0004-6361/201731645',url=URL,sha256=DIGEST,table_sha256=hashes,groups=groups,rows=rows)
    path=V/'inputs/flow-nearby-groups.json';path.write_text(json.dumps(result,indent=2)+'\n');return result
def main():
    source=unpack(); groups=source['groups'];obs=data()
    latest=load('score')['variants'][0]['full'];models=library()
    def selected(f):
        meta=latest[f][0]['model']
        return next(r for r in models if all(r.get(k)==v for k,v in meta.items()))
    g=selected('GR');c=selected('clock');local_names={canon(r['name']) for r in obs}
    overlap=[r['tracer'] for r in source['rows'] if canon(r['tracer']) in local_names]
    # Operate on named disjoint distant systems, also clear in distance under the
    # published centres. Store which hosts make the independent orbital-mass cut.
    included=[];extra=[]
    for name,host in groups.items():
        rows=[r for r in source['rows'] if r['host']==name and canon(r['tracer']) not in local_names]
        if not rows or host['D']<=6 or host['n']<5:continue
        q=10**((host['logM']-groups['M31']['logM'])/3)
        trial=clock(c['radius']*q,c['curvature'],c['entropy'],c['initial_km_s'],c['edge'],192,dt=.007)
        meta=dict(host=name,D=host['D'],scale=q,n_sat=host['n'],clock_scaled_status=trial['status'])
        for z in rows:
            if host['D']-z['R']<=max(x['D_MW_Mpc'] for x in obs)+.35:continue
            R=z['R'];r=dict(**z,GR_fixed=float(np.interp(R,RGRID,g['v'])),clock_fixed=float(np.interp(R,RGRID,c['v'])),
                 GR_scaled=float(q*np.interp(R/q,RGRID,g['v'])),clock_scaled=float(np.interp(R,RGRID,trial['v'])) if trial['status']=='regular' else None)
            included.append(r)
        extra.append(meta)
    tested={}
    for conv in ('minor','major'):
        for opt in ('fixed','scaled'):
            rows=[r for r in included if r['clock_'+opt] is not None]
            stats={}
            for fam in ('GR','clock'):
                err=np.array([r[conv]-r[fam+'_'+opt] for r in rows])
                stats[fam]=dict(rmse=float(np.sqrt(np.mean(err**2))),median_absolute=float(np.median(abs(err))),mean=float(np.mean(err)))
            tested[conv+'_'+opt]=dict(n=len(rows),by_model=stats)
    assert len(included)>9 and overlap and len({r['host'] for r in included})>=2
    store('groups',dict(raw_rows=66,overlap=overlap,hosts=extra,external=included,comparisons=tested))
    print('GROUPS',overlap,extra,len(included),tested)
if __name__=='__main__':main()
