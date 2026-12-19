"""Forward-model primordial covariance in temperature, E-mode polarization and lensing."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_banded, solve_triangular
from camb import correlations
from cone_opt import hats, aggregate, solve
from cone_survey import Survey
V=Path(__file__).resolve().parents[1]
TCMB=2.7255e6
L=2900
ELL=np.arange(L+1)
OBS=2500
def integral_weights(k):
    """Adjoint natural cubic integral. End effects are measured against native CLASS."""
    h=np.diff(k);w=np.r_[h[0],h[:-1]+h[1:],h[-1]]/2
    A=np.zeros((3,len(k)-2));A[1]=2*(h[:-1]+h[1:]);A[0,1:]=h[1:-1];A[2,:-1]=h[1:-1]
    z=6*solve_banded((1,1),A,-(h[:-1]**3+h[1:]**3)/24)
    w[:-2]+=z/h[:-1];w[1:-1]-=z*(1/h[:-1]+1/h[1:]);w[2:]+=z/h[1:]
    np.testing.assert_allclose(sum(w),k[-1]-k[0],rtol=1e-11)
    return w
def archive(name):return np.load(V/'inputs/cone-cmb'/(name+'.npz'))
def native(z,key):
    t=z[key];ell=t[:,0].astype(int);lm=int(ell[-1]);D=np.zeros((lm+1,4))
    D[ell,:3]=t[:,[1,2,3]]*TCMB**2;D[ell,3]=t[:,5]*ell*(ell+1)
    return D
def operator(name,n,loader=archive,tilt=-.035):
    r=loader(name);ell,k,Y=r['ell'],r['k'],r['transfer'].astype('d')
    other={'regular':'pure','bridge':'bridgepure','cold':'coldpure'}.get(name)
    if other:
        q=loader(other);np.testing.assert_array_equal(q['k'],k);S=q['transfer'].astype('d')
    else:S=np.zeros_like(Y)
    # The solver uses physical k in 1/Mpc, primordial power per d ln k.
    B=(4*np.pi*2.1e-9*(k/.05)**tilt*integral_weights(k)/k)[:,None]*hats(k,n)
    C=np.zeros((len(ell),4,n,3))
    for j,(u,v) in enumerate(((0,0),(1,1),(0,1),(2,2))):
        for m,M in enumerate((Y[:,u]*Y[:,v],Y[:,u]*S[:,v]+S[:,u]*Y[:,v],S[:,u]*S[:,v])):
            C[:,j,:,m]=M@B
    C=C.reshape(len(ell),4,n*3)
    D=np.zeros((L+1,4,3*n));D[2:]=CubicSpline(ell,C,axis=0)(ELL[2:])
    g=ELL*(ELL+1);D*=g[:,None,None]/(2*np.pi);D[:,:3]*=TCMB**2;D[:,3]*=g[:,None]
    return D
def remap(D):
    cls=np.ascontiguousarray(D[:,[0,1,1,2]]);cls[:,2]=0
    pp=D[:,3].copy()
    if pp.min() < -max(1e-18, pp.max()*2e-5):raise ValueError(('Negative interpolated phi power',pp.min(),pp.max()))
    out=correlations.lensed_cls(cls,np.maximum(pp,0.),lmax=L,lmax_lensed=OBS,sampling_factor=1.4)
    return np.column_stack((out[:,0],out[:,1],out[:,3],pp[:OBS+1]))
class Observations:
    def __init__(self):
        self.z=np.load(V/'inputs/cone-planck.npz')
        self.W=self.z['primary_cl_window'].copy()
        ell=np.arange(self.W.shape[1]);self.W[:,2:]*=2*np.pi/(ell[2:]*(ell[2:]+1))
        self.chol=np.linalg.cholesky(self.z['primary_cov'])
        self.y=self.z['primary_data']
    def band(self,D):
        return np.concatenate([self.W@D[:self.W.shape[1],i] for i in (0,2,1)])
    def white(self,y):return solve_triangular(self.chol,y,lower=True)
    def evaluate(self,D):
        y=self.band(D);u=self.white(self.y-y);z=self.z
        power=z['lens_window']@D[:OBS+1,3]
        full=power+np.einsum('ijk,kj->i',z['lens_correction'],D[:OBS+1])-z['lens_fid']
        marg=power+z['lens_corr_marg']@D[:OBS+1,3]-z['lens_fid_marg']
        def score(y,m,c):
            v=y-m;return float(v@np.linalg.solve(c,v))
        return dict(primary=float(u@u),primary_blocks_conditional=[float(i@i) for i in np.split(u,3)],
            lens=score(z['lens_data'],full,z['lens_cov']),lens_marg=score(z['lens_data'],marg,z['lens_cov_marg']),
            lens_band=full.tolist(),lens_band_marg=marg.tolist(),primary_bands=y.tolist())
def optimize(o,O,n,fixed,smooth,steps=5,cap=65.):
    F=o.band(O);E=o.white(F);x=np.tile([1.,0.,0.],n)
    def ev(x):
        raw=O@x;lens=remap(raw);ev=o.evaluate(lens)
        return lens,ev
    D,ev0=ev(x);hist=[ev0['primary']];cert=[]
    for it in range(steps):
        offset=o.band(D)-F@x
        v,c=solve(E,o.white(o.y-offset),fixed,cap,smooth)
        best=(x,D,ev0)
        for step in (1.,.5,.25,.125,.0625):
            t=x+step*(v-x)
            l,e=ev(t)
            if e['primary']<=best[2]['primary']+1e-8:
                best=(t,l,e);break
        x,D,ev0=best;hist.append(ev0['primary']);cert.append(c)
        if abs(hist[-2]-hist[-1])<1.e-5:break
    return x,dict(**ev0,history=hist,conditional=cert,state=x.reshape(n,3).tolist(),fixed_RR=fixed,smoothing=smooth)
def main(what):
    o=Observations();summary={}
    if what=='control':
        for nm in ('gr','reference','regular','pure','quarter','bridge','cold'):
            z=archive(nm);orig=native(z,'unlensed')[:L+1];lens=native(z,'lensed')[:OBS+1]
            rr=remap(orig);zfit=o.evaluate(lens);rem=o.evaluate(rr)
            row=dict(native=zfit,remap=rem,primary_remap_distance=float(np.linalg.norm(o.white(o.band(rr)-o.band(lens)))))
            if nm in ('gr','regular','bridge','cold'):
                calc=operator(nm,1)[:,:,0];zfit2=o.evaluate(remap(calc))
                row['operator_distance']=float(np.linalg.norm(o.white(o.band(calc)-o.band(orig))))
                row['pp_relative_rms']=float(np.sqrt(np.mean((calc[8:401,3]/orig[8:401,3]-1)**2)))
                row['operator']=zfit2
                if nm=='regular':
                    O=operator(nm,1)
                    for tag,vec in [('pure',[0,0,1]),('quarter',[1,.25,.0625])]:
                        nd=native(archive(tag),'unlensed')[:L+1];row[tag+'_closure']=float(np.linalg.norm(o.white(o.band(O@vec)-o.band(nd))))
            print('CONTROL',nm,{k:round(v,4) for k,v in zfit.items() if k in ('primary','lens','lens_marg')},'remap',row['primary_remap_distance'],'linear',row.get('operator_distance'),row.get('pp_relative_rms'),flush=True)
            summary[nm]=row
    else:
        for nm in ('regular','bridge','cold'):
            s=Survey(nm);summary[nm]={}
            for n in (1,4,12,24):
                O=operator(nm,n);sur=aggregate(s.K,s.k,n)
                for fixed,smooth in ((True,0.),(False,0.),*(([(False,3.)]) if n==12 else [])):
                    x,r=optimize(o,O,n,fixed,smooth)
                    r['tomography']=s.assess(sur@x)
                    key=f'{n}-'+('calibrated' if fixed else 'free')+('-smooth' if smooth else '')
                    summary[nm][key]=r
                    print('FIT',nm,key,round(r['primary'],3),round(r['lens'],3),round(r['lens_marg'],3),round(r['tomography']['quasar12'],3),flush=True)
            (V/'results'/('cone-sky-'+nm+'.json')).write_text(json.dumps(summary[nm],separators=(',',':'),allow_nan=False)+'\n')
    if what=='control':(V/'results/cone-sky-control.json').write_text(json.dumps(summary,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['control','fit']);main(p.parse_args().action)
