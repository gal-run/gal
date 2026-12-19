"""Recover the true per-wavenumber support of every registered primary microwave band."""
from pathlib import Path
import argparse,tempfile,os
import numpy as np
from primordial_runs import run
from cone_modes import config
from cone_sky import integral_weights
from clock_native import V
def radial(vendor,tmp,name):
    root=tmp/name;c=config(root,name)
    c.update({'output':'tCl,pCl,lCl','lensing':'no','l_max_scalars':805,'l_linstep':2,'l_logstep':1.0001,
        'start_small_k_at_tau_c_over_tau_h':.000015,'start_large_k_at_tau_h_over_tau_k':.0007,'want_lcmb_full_limber':'no'})
    if name.startswith('cold'):c['evolver']=0
    f=tmp/(name+'.bin');os.environ['COSMOS_PRIMORDIAL_TRANSFER']=str(f)
    try:run(vendor,root,c)
    finally:os.environ.pop('COSMOS_PRIMORDIAL_TRANSFER')
    with f.open('rb') as g:
        nl,nk=np.fromfile(g,'=i4',2);ell=np.fromfile(g,'=i4',nl);k=np.fromfile(g,'=f8',nk);Y=np.fromfile(g,'=f8').reshape(nl,3,nk)
    return ell,k,Y,np.loadtxt(next(tmp.glob(name+'__cl.dat')))
def main(vendor):
    dest=V/'inputs/clock-windows';dest.mkdir(exist_ok=True);pl=np.load(V/'inputs/cone-planck.npz');W=pl['primary_cl_window']
    for m,mode in [('gr',None),('regular','pure'),('bridge','bridgepure'),('cold','coldpure')]:
        with tempfile.TemporaryDirectory(dir=dest) as root:
            tmp=Path(root);ell,k,R,native=radial(vendor,tmp,m)
            if mode:
                e,ks,S,_=radial(vendor,tmp,mode);np.testing.assert_array_equal(k,ks);np.testing.assert_array_equal(e,ell)
            else:S=np.zeros_like(R)
            lensW=pl['lens_window'];active=np.flatnonzero(np.any(lensW!=0,axis=0))
            assert active[0]>=2 and active[-1]<=ell[-1]
            selected=np.searchsorted(ell,active);np.testing.assert_array_equal(ell[selected],active)
            ell_factor=(active*(active+1))**2/(2*np.pi)
            lensweight=lensW[:,active]*ell_factor
            Pk,Qk=R[selected,2],S[selected,2]
            lenskernel=np.stack([lensweight@u for u in (Pk**2,2*Pk*Qk,Qk**2)],axis=1)
            im=np.searchsorted(ell,np.arange(30,793));np.testing.assert_array_equal(ell[im],np.arange(30,793));R,S=R[im],S[im]
            window=W[:,30:793];K=np.zeros((3,91,3,len(k)))
            for i,(a,b) in enumerate([(0,0),(1,1),(0,1)]):
                for j,v in enumerate((R[:,a]*R[:,b],R[:,a]*S[:,b]+S[:,a]*R[:,b],S[:,a]*S[:,b])):
                    K[i,:,j]=window@v
            weight=4*np.pi*2.1e-9*(k/.05)**-.035*integral_weights(k)/k
            exact=K[:,:,0]@weight
            E=native[:,0];C=native[:,[1,2,3]].T*2*np.pi/(E*(E+1));truth=(window@C[:,28:791].T).T
            err=np.max(abs(exact-truth),axis=1)/np.max(abs(truth),axis=1)
            assert max(err)<.00005,err
            lens_truth=lensW[:,active]@(native[active-2,5]*active*(active+1))
            lens_err=np.max(abs((lenskernel[:,0]@weight)/lens_truth-1))
            assert lens_err<2e-4,lens_err
            np.savez_compressed(dest/(m+'.npz'),k=k,kernel=K,lens_kernel=lenskernel,lens_error=lens_err,checks=err,ell=pl['primary_ell'],names=['TT','EE','TE'])
            print('WINDOW',m,len(k),len(im),err,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('vendor',type=Path);main(p.parse_args().vendor)
