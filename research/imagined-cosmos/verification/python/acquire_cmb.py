"""Extract the marginalized TT covariance and band windows from the published Plik-lite release."""
from pathlib import Path
from urllib.request import urlopen
from io import BytesIO
from hashlib import sha256
import json,numpy as np
from scipy.io import FortranFile
V=Path(__file__).resolve().parents[1]
def main():
    base='https://raw.githubusercontent.com/heatherprince/planck-lite-py/2c0d0f67e59ce781654cf62dd7fb10757b0e60be/data/planck2018_plik_lite/'
    names=['cl_cmb_plik_v22.dat','blmin.dat','blmax.dat','bweight.dat','c_matrix_plik_v22.dat']
    blobs={n:urlopen(base+n,timeout=30).read() for n in names}
    data,lo,hi,w=[np.loadtxt(BytesIO(blobs[n])) for n in names[:4]]
    # The Fortran record stores the symmetric covariance in one triangle.
    rec=blobs[names[-1]];mark=int.from_bytes(rec[:4],'little');assert mark==len(rec)-8 and rec[:4]==rec[-4:]
    N=len(data);cov=np.frombuffer(rec[4:-4],dtype='<f8').reshape(N,N)
    cov=np.tril(cov)+np.tril(cov,-1).T;idx=np.flatnonzero(hi[:215]+30<=800)
    assert idx.size>=65 and np.allclose(np.sqrt(np.diag(cov))[idx],data[idx,2],rtol=.004)
    sub=cov[np.ix_(idx,idx)];np.linalg.cholesky(sub)
    ob=dict(doi='10.1051/0004-6361/201936386',distribution=base,input_sha256={k:sha256(v).hexdigest() for k,v in blobs.items()},
           ell_min=30,ell_max=800,lower=(lo[idx]+30).astype(int).tolist(),upper=(hi[idx]+30).astype(int).tolist(),
           ell_effective=data[idx,0].tolist(),cl_uK2=data[idx,1].tolist(),covariance=sub.tolist(),
           weight=w[:int(hi[idx].max())+1].tolist())
    (V/'inputs/finite-plik-tt.json').write_text(json.dumps(ob,sort_keys=True,separators=(',',':'))+'\n')
    print('PLIK',len(idx),ob['lower'][0],ob['upper'][-1],np.linalg.eigvalsh(sub).min())
if __name__=='__main__':main()
