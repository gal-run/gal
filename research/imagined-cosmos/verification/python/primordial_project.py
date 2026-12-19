"""Full-sky finite-mode ISW and density projection with FFTLog radial transforms.

For each mode integrate -d(Phi+Psi)/dchi times the Thomson transmission
for temperature. Galaxy contrast is the comoving density of the conserved
material times the measured selection. C_l = 4 pi int P_R I_T I_g dln k.
"""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.fft import fht
from scipy.integrate import trapezoid
from scipy.interpolate import CubicSpline, PchipInterpolator
V=Path(__file__).resolve().parents[1]
def basis(M):
    # Normalize each physical Fourier solution before compressing the time dependence.
    scale=np.maximum(np.max(abs(M),axis=0),1e-35)
    Y=M/scale
    u,s,v=np.linalg.svd(Y,full_matrices=False)
    tail=np.r_[np.cumsum(s[::-1]**2)[::-1],0.]
    rank=int(np.flatnonzero(tail<=1.e-12*tail[0])[0])
    rec=(u[:,:rank]*s[:rank])@v[:rank]
    return u[:,:rank].T,(s[:rank,None]*v[:rank])*scale,np.max(abs(Y-rec))
def project(model,n):
    data=np.load(V/'inputs/primordial-grids'/(model+'.npz'));raw=np.load(V/'inputs/primordial-isw-native.npz')
    catalog=json.loads((V/'inputs/primordial-isw-bands.json').read_text())['bins']
    x=data['chi'];z=data['z'];k=data['k'];lo=np.log(.16);hi=np.log(120000.);logchi=np.linspace(lo,hi,n)
    chi=np.exp(logchi);dl=logchi[1]-logchi[0];wave=1/chi[::-1];keep=(wave>=k[0])&(wave<=k[-1])
    q=wave[keep];pR=2.1e-9*(q/.05)**(-.035);factor=np.sqrt(np.pi/2)*q**(-1.5)
    zfun=PchipInterpolator(x,z);zsample=zfun(np.minimum(chi,x[-1]));H=zfun.derivative()(np.minimum(chi,x[-1]))
    def basis_grid(A):
        modes,weights,err=basis(np.asarray(A,dtype='d'))
        rad=CubicSpline(x,modes,axis=1)(np.minimum(chi,x[-1]))/np.sqrt(chi)
        wk=CubicSpline(np.log(k),weights,axis=1)(np.log(q))
        return rad,wk,dict(rank=len(rad),max_column_scaled_error=float(err))
    temp,wt,et=basis_grid(-data['dweyl_dchi'].astype('d')*data['transmission'][:,None])
    dens,wd,ed=basis_grid(data['delta_m'])
    temp[:,chi>x[-1]]=0.
    # Fraction of a logarithmic cell inside the redshift slice. Retain the released window edges.
    left=chi*np.exp(-dl/2);right=chi*np.exp(dl/2)
    sources=[];names=list(catalog);mom={}
    for name in names:
        a=catalog[name];sample=raw[a['survey']+'_redshift'];curve=CubicSpline(sample[:,0],sample[:,1])
        zlo,zhi=a['zmin'],a['zmax'];xl,xh=np.interp([zlo,zhi],z,x)
        window=np.maximum(0,np.minimum(right,xh)-np.maximum(left,xl))/(right-left)
        inside=(window>0)
        norm=curve.integrate(zlo,zhi)
        profile=window*H*curve(np.clip(zsample,zlo,zhi))/norm
        assert .992<trapezoid(profile,chi)<1.008
        sources.append(dens*profile)
        mom[name]=float(trapezoid(chi*profile,chi))
    radial=np.concatenate([temp,*sources])
    spec={a:{'cross':[0.]*101,'auto':[0.]*101} for a in names}
    for ell in range(4,101):
        J=fht(radial,dl,ell+.5,bias=-1.25)[:,keep]*factor
        t=np.sum(J[:len(temp)]*wt,axis=0)
        G=np.sum(J[len(temp):].reshape(len(names),len(dens),-1)*wd[None,:,:],axis=1)
        for g,name in zip(G,names):
            spec[name]['cross'][ell]=float(4*np.pi*trapezoid(pR*t*g,np.log(q)))
            spec[name]['auto'][ell]=float(4*np.pi*trapezoid(pR*g*g,np.log(q)))
    return dict(model=model,N=n,fftlog_bias=-1.25,ranks={'temperature':et,'density':ed},k_interval=[float(q.min()),float(q.max())],
                mean_chi_mpc=mom,spectra=spec)
def main():
    p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('points',type=int);o=p.parse_args()
    result=project(o.model,o.points)
    out=V/'results'/('primordial-projection-'+o.model+'-'+str(o.points)+'.json')
    out.write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    print('PROJECTION',o.model,o.points,result['ranks'],result['spectra']['wisc1']['cross'][12],flush=True)
if __name__=='__main__':main()
