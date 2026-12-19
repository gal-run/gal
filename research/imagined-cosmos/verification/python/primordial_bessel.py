"""Independent line-of-sight quadrature. No FFTLog, low-rank approximation or native harmonic code."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import simpson
from scipy.special import spherical_jn
from scipy.interpolate import RectBivariateSpline,CubicSpline,PchipInterpolator
V=Path(__file__).resolve().parents[1]
def sample(model,precision,ells=(6,15,35)):
    archive=np.load(V/'inputs/primordial-grids'/(model+'.npz'));x=archive['chi'];z=archive['z'];k=archive['k']
    meta=json.loads((V/'inputs/primordial-isw-bands.json').read_text())['bins'];raw=np.load(V/'inputs/primordial-isw-native.npz')
    names=['wisc1','qso1','nvss0']
    # Evaluate galaxy limits explicitly. Native integrate the Weyl sum, then differentiate independently.
    W=RectBivariateSpline(x,np.log(k),archive['weyl'].astype('d'))
    D=RectBivariateSpline(x,np.log(k),archive['delta_m'].astype('d'))
    dx,dk,kmax=((6.,.00018,.24) if precision=='standard' else (3.,.00009,.34))
    xx=np.linspace(0,x[-1],int(np.ceil(x[-1]/dx))+1);q=np.r_[np.geomspace(k[0],.0012,45)[:-1],np.arange(.0012,kmax,dk)]
    atten=PchipInterpolator(x,archive['transmission'])(xx);zf=PchipInterpolator(x,z)
    windows=[]
    for n in names:
        row=meta[n];lo,hi=row['zmin'],row['zmax'];l,h=np.interp([lo,hi],z,x)
        chi=np.linspace(l,h,int(np.ceil((h-l)/dx))+1)
        src=raw[row['survey']+'_redshift'];f=CubicSpline(src[:,0],src[:,1])
        windows.append((chi,f(zf(chi))*zf.derivative()(chi)/f.integrate(lo,hi)))
    blocks={ell:[] for ell in ells}
    for group in np.array_split(q,(len(q)+47)//48):
        qlog=np.log(group);temperature=-W(xx,qlog,dx=1)*atten[:,None]
        gal=[D(xxg,qlog)*win[:,None] for xxg,win in windows]
        for ell in ells:
            t=simpson(temperature*spherical_jn(ell,xx[:,None]*group),x=xx,axis=0)
            g=np.array([simpson(Y*spherical_jn(ell,ch[:,None]*group),x=ch,axis=0) for Y,(ch,_) in zip(gal,windows)])
            blocks[ell].append(np.vstack((t*g,g*g)))
    result={}
    for ell,pieces in blocks.items():
        C=4*np.pi*simpson(np.concatenate(pieces,axis=1)*(2.1e-9*(q/.05)**(-.035)),x=np.log(q),axis=1)
        result[str(ell)]={name:{'cross':C[i],'auto':C[i+len(names)]} for i,name in enumerate(names)}
    return dict(samples=result,dx=dx,dk=dk,kmax=kmax)
def main():
    o=argparse.ArgumentParser();o.add_argument('model');o.add_argument('mesh');p=o.parse_args()
    out=sample(p.model,p.mesh)
    name='primordial-bessel-'+p.model+'-'+p.mesh+'.json'
    (V/'results'/name).write_text(json.dumps(out,allow_nan=False,separators=(',',':'))+'\n')
    print(name,out['samples']['15'],flush=True)
if __name__=='__main__':main()
