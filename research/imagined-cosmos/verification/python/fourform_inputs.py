"""Extract the preregistered Pantheon+ subsample and independent megamaser directions."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import Request,urlopen
from tempfile import TemporaryDirectory
import gzip,json,sys,xml.etree.ElementTree as ET
import numpy as np

def derive(raw,meta):
    z=np.genfromtxt(raw/'sncat',dtype=None,encoding='utf8',names=True)
    n=len(z);C=np.loadtxt(raw/'sncov');assert C[0]==n and len(C)==n*n+1
    C=C[1:].reshape(n,n);assert np.max(abs(C-C.T))<2e-7
    seen=set();ids=[]
    for i,row in enumerate(z):
        cid=str(row['CID'])
        if .023<=row['zHD']<=.07 and not row['IS_CALIBRATOR'] and np.isfinite([row['RA'],row['DEC']]).all() and 0<=row['RA']<=360 and abs(row['DEC'])<=90 and cid not in seen:
            seen.add(cid);ids.append(i)
    rows=[]
    for j in ids:
        r=z[j];rows.append(dict(row=j,CID=str(r['CID']),survey=int(r['IDSURVEY']),z=float(r['zHD']),zh=float(r['zHEL']),m=float(r['m_b_corr']),ra=float(r['RA']),dec=float(r['DEC'])))
    clean=Path('inputs/fourform');meas=json.loads((clean/'parent-measurements.json').read_text())
    for g in meas['masers']:
        n=g['name'];key=n if n!='NGC 5765b' else 'NGC 5765B'
        pos=json.loads((raw/('ned-'+key)).read_text())['Preferred']['Position'];g.update(ra=pos['RA'],dec=pos['Dec'],astro_reference=pos['RefCode'])
        root=ET.fromstring((raw/('sesame-'+key)).read_text())
        a=root.find('.//jradeg');b=root.find('.//jdedeg');assert a is not None and b is not None,key
        sep=np.hypot((float(a.text)-pos['RA'])*np.cos(np.radians(pos['Dec'])),float(b.text)-pos['Dec'])
        assert sep<.015,(g,sep);g['resolver_difference_deg']=float(sep)
    cov=C[np.ix_(ids,ids)];np.linalg.cholesky(cov)
    return dict(masers=meas['masers'],supernovae=rows,release_size=len(z),covariance_dimension=len(rows)),cov

def convert(raw,clean):
    meta=json.loads((raw/'provenance.json').read_text())
    keep=('local','omnia','bubble','bp','optic','kepaper','maser','sncat','sncov','sim')
    use={k:v for k,v in meta.items() if k in keep or k.startswith(('ned-','sesame-'))}
    assert all('sha256' in x for x in use.values())
    d,c=derive(raw,use)
    import io
    o=io.BytesIO();np.save(o,c,allow_pickle=False)
    (clean/'sky-covariance.npy.gz').write_bytes(gzip.compress(o.getvalue(),mtime=0))
    (clean/'measurements.json').write_text(json.dumps(d,indent=2)+'\n')
    rev=meta['pplus_tree']['revision']
    (clean/'sources.json').write_text(json.dumps({'sources':use,'PantheonPlus_commit':rev,'catalogue':'Pantheon+ statistical and systematic covariance; first flow row per source, no Cepheid calibration.'},indent=2)+'\n')
    return len(d['supernovae'])
if __name__=='__main__':print(convert(Path(sys.argv[1]),Path('inputs/fourform')))
