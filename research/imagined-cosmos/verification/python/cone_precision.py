"""Conditional measurement targets and the effect of released common calibration parameters."""
import json
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from cone_survey import V,Survey
from cone_sky import Observations
from cone_opt import aggregate
def read(n):return json.loads((V/'results'/n).read_text())
def norm(d,C):return float(np.sqrt(d@np.linalg.solve(C,d)))
def quasar(s,temp,g,gt):
    b,e=s.bias(temp);bg,eg=g.bias(gt)
    i=s.keys.index('qso1');iq=s.linear&(~s.auto)&(s.group==i);ia=s.linear&s.auto&(s.group==i)
    C=s.cov[np.ix_(iq,iq)];Ca=s.cov[np.ix_(ia,ia)]
    def derivative(t,b):
        a=t[ia];f=np.linalg.solve(Ca,a)
        return np.outer(t[iq],f/(2*b*(a@f)))
    J=derivative(temp,b[i])-derivative(gt,bg[i]);N=J@Ca@J.T
    sep=b[i]*temp[iq]-bg[i]*gt[iq]
    d=norm(sep,C+N)
    f=lambda scale:norm(sep,scale**2*C+N)-3
    reduction=None if f(1e-5)<=0 or d==0 else brentq(f,1e-5,1e3)
    return dict(difference=sep.tolist(),cross_cov=C.tolist(),shared_auto_cov=N.tolist(),distance=d,
        cross_error_multiplier_for_three=reduction,bias_pair=[float(b[i]),float(bg[i])])
def main():
    o=Observations();g=Survey('gr');gt=g.K[:,0].sum(1);out={}
    c=read('cone-sky-control.json');direct=read('cone-direct.json')
    def calibration(p):
        b=np.array(p['primary_bands'])
        def obj(x):
            r=o.white(o.y-b/x**2);return float(r@r+((x-1)/.0025)**2)
        z=minimize_scalar(obj,method='bounded',bounds=(.9,1.1),options={'xatol':1e-12})
        return dict(gain=float(z.x),chi2_plus_prior=float(z.fun),gain_prior_sigma=.0025)
    for name,r in direct.items():
        m,key=name.split('-',1);sky=read('cone-sky-'+m+'.json')[key];st=np.array(sky['state']);s=Survey(m)
        t=aggregate(s.K,s.k,len(st))@st.ravel();l=np.array(r['native']['lens_band_marg']);rec={}
        for other in ('gr','reference'):
            d=l-np.array(c[other]['native']['lens_band_marg']);C=o.z['lens_cov_marg'];a=norm(d,C)
            rec[other]=dict(distance=a,error_multiplier_for_three=a/3,band_difference=d.tolist(),optimal_weights=(np.linalg.solve(C,d)/a).tolist())
        out[name]=dict(quasar=quasar(s,t,g,gt),lensing_marginalized=rec,primary_calibration=calibration(r['native']))
        print('PRECISION',name,'qso',out[name]['quasar']['distance'],out[name]['quasar']['cross_error_multiplier_for_three'],
          'lens',rec['reference']['distance'],rec['reference']['error_multiplier_for_three'],'gain',out[name]['primary_calibration'],flush=True)
    out['reference_calibration']=calibration(c['reference']['native'])
    (V/'results/cone-precision.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
