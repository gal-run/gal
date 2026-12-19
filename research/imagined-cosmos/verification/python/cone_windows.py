"""Build each measured angular band's three coefficients as functions of physical wavenumber."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.fft import fht
from scipy.integrate import trapezoid
from primordial_project import basis
V=Path(__file__).resolve().parents[1]
def grid(name):
    folder='cone-grids' if any(n in name for n in ['pure','quarter']) else 'primordial-grids'
    return np.load(V/'inputs'/folder/(name+'.npz'))
def radial(name,n,info,raw):
    g=grid(name);x,z,k=g['chi'],g['z'],g['k'];xx=np.geomspace(.16,120000.,n);dx=np.log(xx[1]/xx[0])
    ks=1/xx[::-1];keep=(ks>=k[0])&(ks<=k[-1]);q=ks[keep];qc=np.log(q)
    zfun=PchipInterpolator(x,z);clipped=np.minimum(xx,x[-1]);H=zfun.derivative()(clipped);zz=zfun(clipped)
    def compress(M):
        u,v,err=basis(M.astype('d'));return CubicSpline(x,u,axis=1)(clipped)/np.sqrt(xx),CubicSpline(np.log(k),v,axis=1)(qc)
    t,wt=compress(-g['dweyl_dchi'].astype('d')*g['transmission'][:,None]);d,wd=compress(g['delta_m'])
    t[:,xx>x[-1]]=0.;parts=[t];chi_mean=[];left=xx*np.exp(-dx/2);right=xx*np.exp(dx/2)
    for key,row in info.items():
        z0,z1=row['zmin'],row['zmax'];xl,xh=np.interp([z0,z1],z,x);sel=raw[row['survey']+'_redshift']
        dn=CubicSpline(sel[:,0],sel[:,1]);frac=np.maximum(0,np.minimum(right,xh)-np.maximum(left,xl))/(right-left)
        w=frac*H*dn(np.clip(zz,z0,z1))/dn.integrate(z0,z1);parts.append(w*d);chi_mean.append(trapezoid(xx*w,xx))
    src=np.concatenate(parts);factor=np.sqrt(np.pi/2)*q**-1.5
    def angular(ell):
        J=fht(src,dx,ell+.5,bias=-1.25)[:,keep]*factor
        return np.r_[np.sum(J[:len(t)]*wt,axis=0)[None,:],np.sum(J[len(t):].reshape(len(info),len(d),-1)*wd,axis=1)]
    return q,np.array(chi_mean),angular
def construct(name,n,alt=False):
    info=json.loads((V/'inputs/primordial-isw-bands.json').read_text())['bins'];raw=np.load(V/'inputs/primordial-isw-native.npz')
    spec={'gr':('gr',None),'regular':('regular-early','pure-early'),'bridge':('bridge-early','bridgepure-early'),
        'cold':('cold-early','coldpure-early'),'regular-fine':('regular-early-fine','pure-early-fine')}
    ar,ss=spec[name];q,chi,R=radial(ar,n,info,raw)
    if ss is not None:
        qq,cs,S=radial(ss,n,info,raw);np.testing.assert_array_equal(q,qq);np.testing.assert_allclose(cs,chi)
    bns=[];objects=[];blocks=[]
    for i,(key,r) in enumerate(info.items()):
        for typ in ['auto','cross']:
            g=r['groups'][typ];blocks.append((key,typ))
            for j,(l,h) in enumerate(zip(g['first'],g['last'])):
                bns.append(f'{key}:{typ}:{j}');objects.append((i,typ,l,h))
    K=np.zeros((len(bns),3,len(q)));weights=np.gradient(np.log(q));weights[[0,-1]]*=.5
    weights*=4*np.pi*2.1e-9*(q/.05)**-.035
    # Also preserve unintegrated qso and foreground transfer amplitudes at representative multipoles.
    diag={}
    for ell in range(4,101):
        a=R(ell);b=np.zeros_like(a) if ss is None else S(ell)
        if ell in (6,15,35,72):
            diag['maps'+str(ell)]=np.stack((a,b))
        for j,(i,typ,lo,hi) in enumerate(objects):
            if lo<=ell<=hi:
                h=i+1;l=h if typ=='auto' else 0
                K[j]+=np.array([a[l]*a[h],a[l]*b[h]+b[l]*a[h],b[l]*b[h]])*(weights/(hi-lo+1))
    dest=V/'inputs/cone-windows';dest.mkdir(exist_ok=True)
    np.savez_compressed(dest/(name+'-'+str(n)+'.npz'),q=q,chi=chi,names=np.array(bns),tracers=np.array(['T',*info]),
        coeff=K,**{i:j.astype('<f4') for i,j in diag.items()})
    print('WINDOW',name,K.shape,len(diag),np.max(abs(K)),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('n',type=int);p.add_argument('models',nargs='+');o=p.parse_args()
    for m in o.models:construct(m,o.n)
