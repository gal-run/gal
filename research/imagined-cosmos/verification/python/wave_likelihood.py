"""Apply the published WiggleZ and Plik-lite windows to native, finite-mode spectra."""
from pathlib import Path
import gzip,json,re
import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import minimize_scalar
V=Path(__file__).resolve().parents[1]
def whiten(L,x):return solve_triangular(L,x,lower=True,check_finite=False)
def profile(d,t):
    a=max(0.,float(t@d/(t@t)))
    return {'chi2':float(np.sum((d-a*t)**2)),'amplitude':a,'bins':len(d)}
def extract_npz():
    q=np.load(V/'results/finite-native.npz',allow_pickle=False)
    return q,json.loads(str(q['metadata']))
def view(q,m,mode,z):
    ix=m['redshifts'].index(z);key=mode+'__'+str(ix)
    k,b,cdm,dm,phi,psi,hprime,etaprime,tb=q[key+'_tk'].T
    a=1/(1+z);h0=.7/2997.92458;kh=k*.7
    Hz,chi,rs=q[mode+'__bg'][ix,1:];calH=Hz*a
    omega=.30 if mode=='gr' else .21;fb=.05/omega
    theta_s=fb*tb
    theta_n=theta_s+(hprime+6*etaprime)/2
    vel=-theta_n/calH
    delta=fb*b+(1-fb)*cdm+3*calH*theta_s/kh**2
    eg=-a*kh**2*(phi+psi)/(3*h0**2*vel)
    pk=q[key+'_pk'];f=vel/delta
    return dict(k=k,eg=eg,f=f,delta=delta,dm=dm,vel=vel,phi=phi,psi=psi,pk=pk,
                dv=(chi**2*z/Hz)**(1/3),chi=chi,rs=rs,Hz=Hz)
def galaxy(q,m,mode,cut,curve=False):
    path=V/'inputs/finite-wigglez'
    def read(name):return np.loadtxt(path/(name+'.gz'))
    # The shared table extends to 1.495, while this likelihood ships 100 window columns.
    # CosmoMC's max_mpk_kbands_use = 100 selects their first 100 centers.
    kband=read('wigglez_nov11_kbands.txt')[:100]
    shared=[];regional=[];kaiser=[];n=0;examples=[];transfer_checks=[]
    for lab,z in zip('abcd',[.22,.41,.60,.78]):
        root='wigglez_nov11'+lab
        with gzip.open(path/(root+'.dataset.gz'),'rt') as stream:cfg=stream.read()
        fid=float(re.search(r'(?im)^\s*DV_fid\s*=\s*(\S+)',cfg).group(1))
        v=view(q,m,mode,z);ap=fid/(70*v['dv']);ks=kband*ap
        assert ks.min()>=v['pk'][0,0] and ks.max()<=v['pk'][-1,0]
        P=np.exp(np.interp(np.log(ks),np.log(v['pk'][:,0]),np.log(v['pk'][:,1])))/ap**3
        f=np.interp(np.log(ks),np.log(v['k']),v['f'])
        ks_check=v['k'][(v['k']>.02)&(v['k']<.12)]
        pk_native=np.exp(np.interp(np.log(ks_check),np.log(v['pk'][:,0]),np.log(v['pk'][:,1])))
        delta=np.interp(ks_check,v['k'],v['delta'])
        rec=2*np.pi**2/(ks_check**3)*2.1e-9*(.7*ks_check/.05)**(-.035)*delta**2
        transfer_checks.append(float(np.max(abs(rec/pk_native-1))))
        data=read(root+'_measurements.txt').reshape(7,50,6);cov=read(root+'_cov.txt').reshape(7,50,50)
        win=read(root+'_windows.txt').reshape(7,50,100);dall=[];tall=[];poly=[];regions=[]
        for ir,(rows,C,W) in enumerate(zip(data,cov,win)):
            use=(rows[:,0]>=.02)&(rows[:,0]<=cut)&(C.diagonal()>0)&(rows[:,3]!=-1.)
            if not any(use):continue
            L=np.linalg.cholesky(C[np.ix_(use,use)]);w=W[use]
            d=whiten(L,rows[use,3]);t=whiten(L,w@P)
            dall.append(d);tall.append(t);regions.append(profile(d,t));n+=len(d)
            poly.append(whiten(L,w@np.array([P,2*P*f/3,P*f*f/5]).T))
            if curve and ir==0:examples.append(dict(z=z,k=rows[use,0].tolist(),data=rows[use,3].tolist(),sigma=np.sqrt(C.diagonal()[use]).tolist(),shape=(w@P).tolist()))
        d=np.concatenate(dall);t=np.concatenate(tall);cols=np.vstack(poly)
        # Plane-parallel linear Kaiser monopole, positive bias and free overall normalization.
        def kmodel(b):return cols@np.array([b*b,b,1.])
        opt=minimize_scalar(lambda b:profile(d,kmodel(b))['chi2'],bounds=(.05,10.),method='bounded')
        r=profile(d,t);r.update(z=z,ap=ap);shared.append(r);regional.extend(regions)
        kaiser.append(dict(z=z,b=float(opt.x),**profile(d,kmodel(opt.x))))
    return dict(bins=n,redshift_fit=shared,region_fit_chi2=sum(g['chi2'] for g in regional),region_count=len(regional),
                chi2=sum(g['chi2'] for g in shared),kaiser_chi2=sum(g['chi2'] for g in kaiser),kaiser=kaiser,examples=examples,
                pk_transfer_max_rel=transfer_checks)
def cmb(q,mode,plik):
    low=np.array(plik['lower']);high=np.array(plik['upper']);weight=np.array(plik['weight'])
    ell=np.array(plik['ell_effective']);data=np.array(plik['cl_uK2']);L=np.linalg.cholesky(plik['covariance']);d=whiten(L,data)
    out={}
    for kind in ('cl','cl_lensed'):
        spec=q[mode+'__'+kind];ls=spec[:,0].astype(int)
        assert np.array_equal(ls[:791],np.arange(2,793))
        full=np.zeros(ls[-1]+1);full[ls]=spec[:,1]*(2.7255e6)**2*(2*np.pi)/(ls*(ls+1.))
        valid=bool(np.all(full[30:793]>0))
        def bins(tilt):
            return np.array([np.sum(full[l:h+1]*weight[l-30:h-29]*(np.arange(l,h+1)/300.)**tilt) for l,h in zip(low,high)])
        pred=bins(0.);t=whiten(L,pred)
        out[kind]=dict(positive_TT=valid,nonpositive_ell=int(np.sum(full[30:793]<=0)),bandpower=pred.tolist())
        if valid:
            row=profile(d,t);opt=minimize_scalar(lambda tilt:profile(d,whiten(L,bins(tilt)))['chi2'],bounds=(-.15,.15),method='bounded')
            row.update(tilt=float(opt.x),chi2_with_tilt=float(opt.fun))
            out[kind].update(row)
    return out
def main():
    q,m=extract_npz();plik=json.loads((V/'inputs/finite-plik-tt.json').read_text());out={}
    for mode in m['modes']:
        e={}
        for z in (.316,.555):
            v=view(q,m,mode,z);sel=(v['k']>=.02)&(v['k']<=.10);k=v['k'][sel]
            e[str(z)]=dict(k=k.tolist(),eg=v['eg'][sel].tolist(),median=float(np.median(v['eg'][sel])),
                eg_range=[float(np.min(v['eg'][sel])),float(np.max(v['eg'][sel]))],
                velocities=v['vel'][sel].tolist(),peak_rms_phi=float(np.max(np.abs(v['phi'][sel]))*np.sqrt(2.1e-9)))
        out[mode]=dict(wigglez={str(c):galaxy(q,m,mode,c,c==.10) for c in (.08,.10,.12)},planck=cmb(q,mode,plik),EG=e)
        fit=out[mode]['wigglez']['0.1'];tt=out[mode]['planck']['cl_lensed']
        print('WINDOWS',mode,fit['bins'],round(fit['chi2'],3),round(fit['region_fit_chi2'],3),round(fit['kaiser_chi2'],3),
            'TT',tt.get('chi2'),tt.get('chi2_with_tilt'),tt['nonpositive_ell'],'EG',e['0.555']['eg_range'],'PK',max(fit['pk_transfer_max_rel']),flush=True)
    result=dict(models=out,cmb_bins=len(plik['lower']),cmb_ell=[min(plik['lower']),max(plik['upper'])],
        EG_data={'0.316':[.40,.31,.51,.03],'0.555':[.36,.31,.42,.02]},
        EG_convention='central value, lower and upper 68.27 percent bounds, additional fractional systematic. Native k curves are unprojected.',
        wigglez_convention='Gaussian subcovariances of each published region/bin; effective redshifts, no cross-block covariances supplied; linear matter shape, per-redshift positive amplitude',
        cmb_convention='Plik-lite public Gaussian C_l TT subcovariance; independent positive power amplitude. Tilt sensitivity after multiplying C_l by (ell/300)^tilt; not a full cosmological refit.')
    (V/'results/finite-fit.json').write_text(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__': main()
