"""Mesh, harmonic-transfer, survey-covariance and primordial-charge controls."""
from pathlib import Path
import json, numpy as np
from scipy.optimize import brentq
from primordial_fit import V,OUT,read,bandmodel,process,interpolate
def proj(model):return read(OUT/('primordial-projection-'+model+'-4096.json'))
def main():
    lab=read(V/'inputs/primordial-isw-bands.json')['bins']
    native=np.load(V/'inputs/primordial-native/angular.npz')
    comparisons={}
    for tag in ('gr','regular','cold'):
        fft=proj(tag)
        for variant in ['std','fine']:
            path=tag+'-wisc-'+variant+'__cl.dat'
            if path not in native:continue
            tab=native[path];ell=tab[:,0].astype(int)
            diff={}
            for i in range(3):
                name='wisc'+str(i);diff[name]={}
                for mat,col in [('auto',2+i),('cross',5+i)]:
                    vals=np.zeros(101);ok=(ell>=2)&(ell<=100);ls=ell[ok]
                    vals[ls]=2*np.pi*tab[ok,col]/(ls*(ls+1));r=lab[name]['groups'][mat]
                    b=bandmodel(vals,r);ref=bandmodel(fft['spectra'][name][mat],r)
                    diff[name][mat]=dict(native=b.tolist(),fftlog=ref.tolist(),
                        max_fraction=float(np.max(abs(b-ref)/np.maximum(abs(ref),1e-25))))
            comparisons[path]=diff
    bessel={}
    for m in ['gr','regular-early']:
        fft=proj(m)
        for mesh in ['standard','fine']:
            comp={}
            for ell,vals in read(OUT/('primordial-bessel-'+m+'-'+mesh+'.json'))['samples'].items():
                comp[ell]={n:{t:float((val-fft['spectra'][n][t][int(ell)])/max(abs(val),1e-35)) for t,val in d.items()} for n,d in vals.items()}
            bessel[m+'-'+mesh]=comp
    cases=['gr','regular-early','cold-early','external-early','correlated-early','anticorrelated-early','bridge-early',
        'regular-earlier','correlated-earlier','anticorrelated-earlier','gr-fine','regular-early-fine','correlated-early-fine']
    scores={m:{cut:process(lab,proj(m),cut) for cut in ['all','linear']} for m in cases}
    gproj={k:proj(k+'-early') for k in ['regular','correlated','anticorrelated']}
    scans={}
    for cut in ('all','linear'):
        scans[cut]=[]
        for lam in np.linspace(-.5,.5,41):
            r=process(lab,interpolate(gproj,lam),cut)
            scans[cut].append([float(lam),r['cross_at_auto_bias'],r['profiled_at_one'],r['profiled_at_best_amplitude']])
    slicing={};rs=scores['regular-early']['linear']['bins'];gs=scores['gr']['linear']['bins']
    for name,rec in rs.items():
        row=lab[name]['groups'];ma=np.array(rec['kept_auto']);mt=np.array(rec['kept_cross'])
        Ca=np.array(row['auto']['covariance'])[np.ix_(ma,ma)];Ct=np.array(row['cross']['covariance'])[np.ix_(mt,mt)];ia=np.linalg.inv(Ca)
        def temp(r):
            t=np.array(r['cross_model'])[mt];g=np.array(r['auto_model'])[ma];b=r['auto_bias']
            return t*b,np.outer(t,g@ia/(2*b*(g@ia@g)))
        R,JR=temp(rec);G,JG=temp(gs[name]);delta=R-G;J=JR-JG;N=J@Ca@J.T
        def power(f):
            cov=f*f*Ct+N;u=np.linalg.solve(cov,delta);return np.sqrt(max(0,delta@u))
        factor=brentq(lambda f:power(f)-3,1e-5,20) if power(1.e-5)>3 else None
        _,kee=rs[name]['n_auto'],rs[name]['n_cross']
        slicing[name]=dict(signal_to_noise=float(power(1.)),cross_error_factor_for_3sigma=factor,kept_cross=kee,
            cross_delta=delta.tolist(),uncertainty_diagonal=np.sqrt(np.diag(Ct+N)).tolist(),
            shared_bias_covariance=N.tolist())
    # Check linear superposition directly on transferred physical fields, before any spectral square.
    grids=[np.load(V/'inputs/primordial-grids'/(m+'-early.npz')) for m in ['regular','correlated','anticorrelated']]
    linear={}
    for v in ['weyl','delta_m']:
        a,b,c=[d[v].astype('d') for d in grids]
        amp=np.maximum(np.max(abs(a),axis=0),1e-20)
        err=(.5*(b+c)-a)/amp
        linear[v]=dict(rms=float(np.sqrt(np.mean(err**2))),max=float(np.max(abs(err))))
    def compare(a,b):
        r1=scores[a]['linear'];r2=scores[b]['linear'];worst={}
        for typ in ['cross','auto']:
            errors=[]
            for name,row in r1['bins'].items():
                v1=np.array(row[typ+'_model']);v2=np.array(r2['bins'][name][typ+'_model'])
                keep=np.array(row['kept_'+typ]);sigma=np.sqrt(np.diag(lab[name]['groups'][typ]['covariance']))
                errors.extend((row['auto_bias']**(1 if typ=='cross' else 2)*abs(v1-v2)/sigma)[keep])
            worst[typ]=float(max(errors))
        return worst
    conv={a+'/'+b:compare(a,b) for a,b in [('regular-early','regular-earlier'),('correlated-early','correlated-earlier'),
        ('anticorrelated-early','anticorrelated-earlier'),('regular-early','regular-early-fine'),('gr','gr-fine'),('correlated-early','correlated-early-fine')]}
    out=dict(native=comparisons,bessel=bessel,physical_scores=scores,entropy_scans=scans,precision=slicing,
        transfer_linearity=linear,convergence_in_measurement_sigma=conv)
    (OUT/'primordial-controls.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
    for m,ss in scores.items():
        print('MEASURED',m,[(cut,round(f['cross_at_auto_bias'],3),round(f['profiled_at_one'],3),round(f['amplitude_composite'],3)) for cut,f in ss.items()])
    for k,v in scans.items():print('ENTROPY',k,min(v,key=lambda x:x[2]))
    for n,r in sorted(slicing.items(),key=lambda pair:-pair[1]['signal_to_noise'])[:5]:print('PRECISION',n,r)
    print('CONVERGENCE',conv,'LINEARITY',linear)
    print('BESSEL',{q:max(abs(y) for r in p.values() for n in r.values() for y in n.values()) for q,p in bessel.items()})
    print('NATIVE',{q:[max(r[i]['max_fraction'] for r in d.values()) for i in ('cross','auto')] for q,d in comparisons.items()})
if __name__=='__main__':main()
