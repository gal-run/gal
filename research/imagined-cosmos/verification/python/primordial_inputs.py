"""Freeze the published tomographic ISW catalogues, native masks and covariance blocks."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import Request,urlopen
import json,os,re
import numpy as np
V=Path(__file__).resolve().parents[1]
SHA='5b365b093982099b926a0c0c169697c9dc6cbbc4'
BASE='https://raw.githubusercontent.com/brinckmann/montepython_public/'+SHA+'/data/ISW/'
def fetch(name):
    cache=os.getenv('COSMOS_ISW_CACHE')
    dest=Path(cache)/SHA/name if cache else None
    if dest is not None and dest.exists():return dest.read_bytes()
    with urlopen(Request(BASE+name,headers={'User-Agent':'Imagined-Cosmos'}),timeout=55) as f:body=f.read()
    if dest is not None:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
    return body
def main():
    sets=[(name,i) for name,N in [('mpz',3),('wisc',3),('sdss',5),('qso',3),('nvss',1)] for i in range(N)]
    paths=set()
    for n,i in sets:
        paths.update([n+'_bin_'+str(i)+'.data',n+'/dndz_'+n+'.txt'])
        for block in ('cross','auto'):
            paths.update(n+'/'+block+'/'+typ+str(i)+'.txt' for typ in ('cl','cov'))
    with ThreadPoolExecutor(max_workers=4) as pool:blobs=dict(zip(sorted(paths),pool.map(fetch,sorted(paths))))
    info={'doi':'10.1103/PhysRevD.97.063506','url':BASE,'revision':SHA,'input_sha256':{p:sha256(b).hexdigest() for p,b in blobs.items()},'bins':{}}
    retained={}
    for n,i in sets:
        ident=n+str(i);cfg=blobs[n+'_bin_'+str(i)+'.data'].decode()
        cnf={k:v.strip().strip("'\"") for k,v in re.findall(r'(?m)^\w+\.(\w+)\s*=\s*([^\n#]+)',cfg)}
        arr=lambda key:np.loadtxt(BytesIO(blobs[cnf[key]]),ndmin=2)
        lo=float(cnf['z_min']);hi=float(cnf['z_max']);dn=arr('dndz_file')[:,:2];retained[n+'_redshift']=dn
        rec=dict(survey=n,index=i,zmin=lo,zmax=hi,groups={})
        for s in ('cross','auto'):
            a=int(cnf['l_min_'+s]);b=int(cnf['l_max_'+s]);N=int(cnf['n_bins_'+s])
            raw=arr('cl_'+s+'_file')[a:b+1,:2]
            cov=arr('cov_'+s+'_file')[a:b+1,a:b+1]
            assert cov.shape==(len(raw),len(raw)) and np.allclose(cov,cov.T), (ident,s,raw.shape,cov.shape)
            ell,y=raw.T;bounds=np.ceil(np.logspace(np.log10(a),np.log10(b),N+1))
            W=[]
            for j in range(N):
                ix=(ell>=bounds[j])&((ell<=bounds[j+1]) if j==N-1 else (ell<bounds[j+1]))
                assert any(ix);W.append(ix.astype(float)/sum(ix))
            W=np.array(W);C=W@cov@W.T;np.linalg.cholesky(C)
            rec['groups'][s]=dict(ell=(W@ell).tolist(),data=(W@y).tolist(),covariance=C.tolist(),
                first=[int(ell[r>0].min()) for r in W],last=[int(ell[r>0].max()) for r in W])
            retained[ident+'_'+s+'_raw']=raw;retained[ident+'_'+s+'_cov']=cov
        info['bins'][ident]=rec
    (V/'inputs/primordial-isw-bands.json').write_text(json.dumps(info,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    np.savez_compressed(V/'inputs/primordial-isw-native.npz',**retained)
    for k,row in info['bins'].items():print(k,row['zmin'],row['zmax'],[(s,len(r['ell']),r['first'][0],r['last'][-1]) for s,r in row['groups'].items()])
    print('INPUTS',len(paths),len(retained),sum(len(a['groups']['cross']['ell']) for a in info['bins'].values()))
if __name__=='__main__':main()
