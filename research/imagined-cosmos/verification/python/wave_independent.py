"""Replay constraints in raw variables, differentiate the action, and recompute native likelihoods independently."""
from pathlib import Path
import gzip,json,math,re
import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
V=Path(__file__).resolve().parents[1]
def read(path):return json.loads((V/path).read_bytes())
def coef(a):
    g=(3/7)/a**3;hh=math.sqrt(1+g);h=hh*math.sqrt(.7);eta=-1.5*g/hh**2;R=2.1*g/hh**2
    B=(.3*(hh+1)-.2/(hh+1))/hh
    K=7.5*B**2*g
    return h,eta,R,B,K
def constraints(a,y,k):
    H,eta,R,B,K=coef(a);q=(k/(a*H))**2;P,V,U,d=y;S=2*eta+R
    p,u=np.linalg.solve([[3*(2-B),-K-3*B],[2,-B]],
           [-R*d-(6-K-6*B+2*q)*P+(B*q-3*eta*B+3*S)*U,-R*V-(2-B)*P+S*U])
    return p,u
def vector(a,y,k):
    H,eta,R,B,K=coef(a);P,V,U,d=y;p,u=constraints(a,y,k)
    return np.array([p,eta*V-P,eta*U+u,(k/(a*H))**2*V+3*p])/a
def raw_replay():
    # Start far outside the horizon. Raw variables subtract O(1) terms to obtain Delta.
    # For accuracy initialize from a later matched state of the archived growing solution.
    result=read('results/finite-response.json')['observations'];tests=[]
    for k in [1.,30.,100.,300.]:
        series=result[str(k)];st=next(r for r in series if r['z']==100.)
        vv=st['matter_velocity'];ic=[st['phi'],vv,st['scalar_relative_velocity']+vv,st['matter_comoving']+3*vv]
        sol=solve_ivp(lambda a,y:vector(a,y,k),(1/101,1),ic,rtol=1e-10,atol=1e-12,method='DOP853',dense_output=True)
        assert sol.success
        err=[];press=[]
        for r in series:
            if r['z']>=100:continue
            a=1/(1+r['z']);P,v,U,d=sol.sol(a)
            actual=np.array([P,v,U-v,d-3*v]);original=np.array([r['phi'],r['matter_velocity'],r['scalar_relative_velocity'],r['matter_comoving']])
            err.append(float(np.max(abs(actual-original)/(1+abs(original)))))
            hh,eta,R,B,K=coef(a);S=2*eta+R;eps=1e-5
            def at(e):
                x=a*np.exp(e);return np.array(constraints(x,sol.sol(x),k))
            p,u=at(0);dp,du=(at(-2*eps)-8*at(-eps)+8*at(eps)-at(2*eps))/(12*eps)
            bp=(coef(a*np.exp(eps))[3]-coef(a*np.exp(-eps))[3])/(2*eps)
            terms=np.array([2*(dp+eta*p),-B*du,(8-B)*p,(3*(2-B)-bp-B*eta+4*eta-S)*P,-(S+bp+B*eta+3*B)*u])
            press.append(float(abs(sum(terms))/(1+sum(abs(terms)))))
        tests.append(dict(k=k,state_error=max(err),spatial_trace_residual=max(press)))
    return tests
def hessian():
    mp.mp.dps=50;half=mp.mpf('.5');M=mp.mpf('1.7');hs=mp.mpf('1.23');bag=[]
    for n in (2,3,5):
        initial=[hs]+[mp.mpf(i+2)/7 for i in range(n)]
        def L(*x):
            H=x[0];v=x[1:];ks=sum((j+1)*mp.exp(t)+t**4/7 for j,t in enumerate(v))
            return -3*M*H**2+ks-3*H*ks/(3*hs)
        D=mp.matrix(n+1,n+1)
        for i in range(n+1):
            for j in range(n+1):
                ix=[0]*(n+1);ix[i]+=1;ix[j]+=1
                D[i,j]=mp.diff(L,tuple(initial),tuple(ix))
        sc=D[1:,1:]-D[1:,:1]*D[:1,1:]/D[0,0]
        eig=mp.eigsy(sc,eigvals_only=True);err=max(abs(eig[j]) for j in range(n-1))
        bag.append(dict(clocks=n,eigenvalues=[float(t) for t in eig],other_abs_eigenvalues=float(err)))
    return bag
def corroborate():
    # Native blocks, direct inverse covariance, one-dimensional minimization and independent bin loops.
    q=np.load(V/'results/finite-native.npz',allow_pickle=False);meta=json.loads(str(q['metadata']))
    refs=read('results/finite-fit.json')['models'];pl=read('inputs/finite-plik-tt.json')
    folder=V/'inputs/finite-wigglez';kall=np.loadtxt(folder/'wigglez_nov11_kbands.txt.gz')[:100]
    cdata=np.asarray(pl['cl_uK2']);cweight=np.linalg.inv(pl['covariance']);results={}
    for model,row in refs.items():
        sums=[]
        for letter,z in zip('abcd',(.22,.41,.60,.78)):
            root='wigglez_nov11'+letter
            with gzip.open(folder/(root+'.dataset.gz'),'rt') as f:cfg=f.read()
            fid=float(re.search(r'(?mi)^DV_fid\s*=\s*([\d.]+)',cfg).group(1))
            samples=q[model+'__bg'];rr=next(r for r in samples if abs(r[0]-z)<1e-8)
            ap=fid/(70*(z*rr[2]**2/rr[1])**(1/3));power=q[model+'__'+str(meta['redshifts'].index(z))+'_pk']
            pred=np.exp(np.interp(np.log(kall*ap),np.log(power[:,0]),np.log(power[:,1])))/ap**3
            A,B,C=0.,0.,0.
            def load(sf):return np.loadtxt(folder/(root+sf+'.txt.gz'))
            for data,win,cov in zip(load('_measurements').reshape(7,50,6),load('_windows').reshape(7,50,100),load('_cov').reshape(7,50,50)):
                ids=[i for i,r in enumerate(data) if .02<=r[0]<=.10 and cov[i,i]>0 and r[3]!=-1.]
                if not ids:continue
                d=data[ids,3];t=np.array([sum(win[i]*pred) for i in ids])
                weight=np.linalg.inv(cov[np.ix_(ids,ids)]);A+=d@weight@d;B+=t@weight@d;C+=t@weight@t
            sums.append(A-max(B,0)**2/C)
        sky=q[model+'__cl_lensed'][:,1];cmbcheck=None
        if row['planck']['cl_lensed']['positive_TT']:
            theory=np.array([sum(sky[l-2]*(2.7255e6)**2*2*np.pi*pl['weight'][l-30]/(l*(l+1.)) for l in range(lo,hi+1)) for lo,hi in zip(pl['lower'],pl['upper'])])
            fn=lambda amp:float((cdata-amp*theory)@cweight@(cdata-amp*theory))
            opt=minimize_scalar(fn,bounds=(0,4),method='bounded',options={'xatol':1e-12})
            cmbcheck=abs(opt.fun-row['planck']['cl_lensed']['chi2'])
        results[model]=dict(wigglez_error=float(abs(sum(sums)-row['wigglez']['0.1']['chi2'])),cmb_error=cmbcheck)
    return results
def main():
    proof=raw_replay();rank=hessian();fit=corroborate()
    print('INDEPENDENT',proof,'RANK',rank,'LIKELIHOOD',fit,flush=True)
    assert max(a['state_error'] for a in proof)<2e-6
    assert max(a['spatial_trace_residual'] for a in proof)<2e-5
    assert all(a['other_abs_eigenvalues']<1e-40 and a['eigenvalues'][-1]>0 for a in rank)
    assert max(r['wigglez_error'] for r in fit.values())<1e-9
    assert max(r['cmb_error'] or 0 for r in fit.values())<1e-6
    ob=dict(raw_constraints=proof,action_hessian=rank,likelihood_replay=fit)
    (V/'results/finite-independent.json').write_text(json.dumps(ob,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
