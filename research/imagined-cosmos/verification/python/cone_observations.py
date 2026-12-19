"""Freeze the published Planck primary spectra and lensing windows, including fiducial response corrections."""
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from urllib.request import urlopen,Request
import json,numpy as np
V=Path(__file__).resolve().parents[1]
def main():
    urls={};blobs={}
    primary='https://raw.githubusercontent.com/heatherprince/planck-lite-py/2c0d0f67e59ce781654cf62dd7fb10757b0e60be/data/planck2018_plik_lite/'
    lens='https://raw.githubusercontent.com/CobayaSampler/planck_supp_data_and_covmats/621f4c5db33b08f4d28527e3459a922476f49618/lensing/2018/smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8'
    for n in ['cl_cmb_plik_v22.dat','blmin.dat','blmax.dat','bweight.dat','c_matrix_plik_v22.dat']:urls[n]=primary+n
    for s in ['.dataset','_bandpowers.dat','_cov.dat','_lensing_fiducial_correction.dat','_CMBmarged.dataset','_CMBmarged_cov.dat','_CMBmarged_lensing_fiducial_correction.dat']:
        urls[s]=lens+s
    for i in range(1,10):
        for s in ['_window','_lens_delta_window','_CMBmarged_lens_delta_window']:
            f=s+'/window'+str(i)+'.dat';urls[f]=lens+f
    def fetch(k):return urlopen(Request(urls[k],headers={'User-Agent':'Imagined-Cosmos research'}),timeout=60).read()
    with ThreadPoolExecutor(max_workers=4) as pool:blobs=dict(zip(urls,pool.map(fetch,urls)))
    load=lambda n:np.loadtxt(BytesIO(blobs[n]),ndmin=2)
    data=load('cl_cmb_plik_v22.dat');lo=load('blmin.dat').ravel().astype(int);hi=load('blmax.dat').ravel().astype(int)
    weights=load('bweight.dat').ravel();idx=np.flatnonzero(hi[:199]+30<=800)
    inds=np.concatenate((idx,215+idx,414+idx));assert len(data)==613 and len(inds)==273
    b=blobs['c_matrix_plik_v22.dat'];assert int.from_bytes(b[:4],'little')==len(b)-8 and b[:4]==b[-4:]
    cc=np.frombuffer(b[4:-4],dtype='<f8').reshape(613,613);cc=np.tril(cc)+np.tril(cc,-1).T;cov=cc[np.ix_(inds,inds)]
    np.linalg.cholesky(cov);assert np.allclose(np.sqrt(np.diag(cov)),data[inds,2],rtol=.004)
    weights_l=np.zeros((len(idx),int(hi[idx[-1]]+31)))
    for j,i in enumerate(idx):weights_l[j,30+lo[i]:31+hi[i]]=weights[lo[i]:hi[i]+1]
    bands=load('_bandpowers.dat');rect=np.zeros((9,2501));corr=np.zeros((9,4,2501));marg=np.zeros((9,2501))
    for j in range(9):
        lab='/window'+str(j+1)+'.dat';b=load('_window'+lab);rect[j,b[:,0].astype(int)]=b[:,1]
        b=load('_lens_delta_window'+lab);corr[j][:,b[:,0].astype(int)]=b[:,1:].T
        b=load('_CMBmarged_lens_delta_window'+lab);marg[j,b[:,0].astype(int)]=b[:,1]
    ca=load('_cov.dat');cm=load('_CMBmarged_cov.dat');np.linalg.cholesky(ca);np.linalg.cholesky(cm)
    assert np.allclose(np.sqrt(np.diag(ca)),bands[:,5],rtol=.001)
    np.savez_compressed(V/'inputs/cone-planck.npz',primary_data=data[inds,1],primary_cov=cov,primary_ell=data[idx,0],
        primary_cl_window=weights_l,primary_types=['TT','TE','EE'],lens_data=bands[:,4],lens_ell=bands[:,3],
        lens_cov=ca,lens_cov_marg=cm,lens_window=rect,lens_correction=corr,lens_fid=load('_lensing_fiducial_correction.dat')[:,1],
        lens_corr_marg=marg,lens_fid_marg=load('_CMBmarged_lensing_fiducial_correction.dat')[:,1])
    m=dict(primary='10.1051/0004-6361/201936386',lensing='10.1051/0004-6361/201833886',
        sources={n:{'url':urls[n],'sha256':sha256(b).hexdigest(),'bytes':len(b)} for n,b in blobs.items()})
    (V/'inputs/cone-planck-sources.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
    print('PLANCK',len(inds),len(bands),len(urls),weights_l.shape,ca.shape,np.linalg.eigvalsh(cov).min())
if __name__=='__main__':main()
