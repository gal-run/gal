"""Use each author's released covariance block. Report composite scores descriptively."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import minimize_scalar,brentq
V=Path(__file__).resolve().parents[1];OUT=V/'results'
NAMES=['gr','regular','cold','external','correlated','anticorrelated','bridge']
def read(p):return json.loads(Path(p).read_text())
def profile(row):
    g,t,da,dt,ia,it=row
    G=g@ia@g;Q=g@ia@da;U=t@it@dt;T=t@it@t
    b2=max(0,Q/G);ba=np.sqrt(b2);sb2=1/np.sqrt(G)
    def chi(b,A=1):
        aa=da-b*b*g;tt=dt-A*b*t
        return float(aa@ia@aa),float(tt@it@tt)
    def best(A):
        roots=np.roots([2*G,0,A*A*T-2*Q,-A*U])
        fits=[(sum(chi(b,A)),float(b)) for b in [0.]+[float(x.real) for x in roots if abs(x.imag)<1e-9 and x.real>0]]
        return min(fits)
    c,b=best(1);aa,tt=chi(ba)
    return dict(auto_bias=float(ba),auto_bias_68=list(map(float,np.sqrt(np.maximum(0,[b2-sb2,b2+sb2])))),
        bias_profiled=b,auto_chi2=aa,cross_chi2_at_auto_bias=tt,composite_profiled=c,
        cross_null=float(dt@it@dt),amplitude_at_auto_bias=float(U/(T*ba)),amplitude_error_at_auto_bias=float(1/(ba*np.sqrt(T)))),best
def bandmodel(spec,group):
    s=np.asarray(spec);return np.array([s[int(a):int(b)+1].mean() for a,b in zip(group['first'],group['last'])])
def process(labels,model,cut):
    fits={};funcs=[];data=[]
    for name,row in labels.items():
        ga,gt=row['groups']['auto'],row['groups']['cross']
        a=bandmodel(model['spectra'][name]['auto'],ga);t=bandmodel(model['spectra'][name]['cross'],gt)
        # The linear proxy is evaluated at the largest multipole of each band and the window's mean distance.
        inside=lambda g:(np.array(g['last'])+.5)/model['mean_chi_mpc'][name]<=.12*.7 if cut=='linear' else np.ones(len(g['last']),bool)
        ma,mt=inside(ga),inside(gt)
        if not any(ma) or not any(mt):continue
        ia=np.linalg.inv(np.array(ga['covariance'])[np.ix_(ma,ma)]);it=np.linalg.inv(np.array(gt['covariance'])[np.ix_(mt,mt)])
        m=(a[ma],t[mt],np.array(ga['data'])[ma],np.array(gt['data'])[mt],ia,it)
        f,fn=profile(m);data.append(m)
        f.update(auto_model=a.tolist(),cross_model=t.tolist(),n_auto=int(ma.sum()),n_cross=int(mt.sum()),
            kept_auto=ma.tolist(),kept_cross=mt.tolist())
        fits[name]=f;funcs.append(fn)
    def score(A):return sum(fn(A)[0] for fn in funcs)
    amp=minimize_scalar(score,bounds=(-10,10),method='bounded')
    return dict(bins=fits,cross_at_auto_bias=sum(v['cross_chi2_at_auto_bias'] for v in fits.values()),
        auto_only=sum(v['auto_chi2'] for v in fits.values()),cross_null=sum(v['cross_null'] for v in fits.values()),
        profiled_at_one=score(1.),amplitude_composite=float(amp.x),profiled_at_best_amplitude=float(amp.fun),
        cross_bands=sum(r['n_cross'] for r in fits.values()),auto_bands=sum(r['n_auto'] for r in fits.values()))
def interpolate(models,S):
    a=models['regular'];b=models['correlated'];c=models['anticorrelated'];sp={}
    for name,groups in a['spectra'].items():
        sp[name]={}
        for typ,r in groups.items():
            r,plus,minus=map(np.asarray,(r,b['spectra'][name][typ],c['spectra'][name][typ]))
            sp[name][typ]=r+S*(plus-minus)+2*S*S*(plus+minus-2*r)
    return dict(spectra=sp,mean_chi_mpc=a['mean_chi_mpc'])
def main():
    lab=read(V/'inputs/primordial-isw-bands.json')['bins'];models={m:read(OUT/('primordial-projection-'+m+'-4096.json')) for m in NAMES}
    res={m:{k:process(lab,s,k) for k in ['all','linear']} for m,s in models.items()}
    grid=np.linspace(-.5,.5,41)
    scan=[]
    for s in grid:
        m=interpolate(models,s);f=process(lab,m,'linear')
        scan.append([float(s),f['profiled_at_one'],f['cross_at_auto_bias']])
    accuracy={}
    for m,ref in models.items():
        small=read(OUT/('primordial-projection-'+m+'-2048.json'))
        accuracy[m]={}
        for typ in ['cross','auto']:
            changes=[];noise=[]
            for n,labn in lab.items():
                g=labn['groups'][typ];a,b=[bandmodel(q['spectra'][n][typ],g) for q in (ref,small)]
                bias=res[m]['all']['bins'][n]['auto_bias'];changes.extend(abs(a-b)/np.maximum(abs(a),1e-20))
                noise.extend(bias**(2 if typ=='auto' else 1)*abs(a-b)/np.sqrt(np.diag(g['covariance'])))
            accuracy[m][typ]=dict(worst_fraction=float(max(changes)),max_in_observed_sigma=float(max(noise)))
    for m,r in res.items():
        print(m,[(k,r[k]['cross_bands'],r[k]['auto_bands'],round(r[k]['cross_at_auto_bias'],3),round(r[k]['profiled_at_one'],3),round(r[k]['amplitude_composite'],3)) for k in r],flush=True)
    for name,r in res['regular']['linear']['bins'].items():
        g=res['gr']['linear']['bins'][name]
        print('SLICE',name,round(g['cross_chi2_at_auto_bias'],3),round(r['cross_chi2_at_auto_bias'],3),round(r['amplitude_at_auto_bias'],3),round(r['amplitude_error_at_auto_bias'],3))
    result=dict(models=res,mesh_convergence=accuracy,entropy_scan_linear=scan,
        scope='Released intra-bin covariance. Cross-survey, cross-redshift and cross-auto covariance absent. No joint significance assigned.')
    (OUT/'primordial-fit.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
