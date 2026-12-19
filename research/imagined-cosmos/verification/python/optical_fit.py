"""First horizon excursions and the correlated Pantheon binned release."""
from pathlib import Path
import json
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.integrate import solve_ivp
from scipy.optimize import differential_evolution, minimize_scalar
from scipy.stats import chi2
from local_horizon_pantheon import read_data
from optical_windows import gauss,all_bounds,common_slack,mp_window,synthetic

ROOT=Path(__file__).resolve().parents[1]
def run():
    d,cov=read_data()
    z,zh,mag=(d[k] for k in ('zcmb','zhel','mb'))
    a=1/(1+z);cut=chi2.ppf(.99,len(z))
    fac=cho_factor(cov);ones=np.ones(len(a));w=cho_solve(fac,ones);w/=w.sum()
    def score(X):
        diff=mag-5*np.log10((1+zh)*X);intercept=float(w@diff);res=diff-intercept
        return float(res@cho_solve(fac,res)),intercept
    nodes,weights=gauss(80);half=(1-a)/2;u=1-half[:,None]*(1+nodes)
    def ref(om):
        zz=z[:,None]*(1+nodes)/2
        return z/2*((1/np.sqrt(om*(1+zz)**3+1-om))@weights)
    om=minimize_scalar(lambda m:score(ref(m))[0],bounds=(.1,.7),method='bounded',
                       options={'xatol':1e-13}).x
    X=ref(om);sref,bref=score(X);assert sref<cut
    def distance(D,P,L):
        # Analytic limit at bounded D,P,L as gamma grows, checked by integrating the exact ODE.
        v2=1+(u-1)*(2*D+P*(u+1)-L*(u+1)*(u*u+1)/2)
        if np.min(v2)<=0:return None
        return half*((1/np.sqrt(v2))@weights)
    def objective(par):
        vals=distance(*par)
        return 1e10 if vals is None else score(vals)[0]
    ew=json.loads((ROOT/'results/constrained-ringing.json').read_text())['ew']
    gamma=ew['required_c']/3;A=gamma-2
    regions=[[(1e-6,2.),(1e-8,4.),(1e-8,5.)],[(.08,2.),(.01,4.),(.001,3.)]]
    trials=[]
    for bounds in regions:
        fit=differential_evolution(objective,bounds,seed=341,tol=1e-9,popsize=10,maxiter=170,polish=True)
        D,P,L=fit.x;v=distance(D,P,L)
        # Integrate the exact inverse system, a as independent variable and v=da/dx.
        def inverse(av,state):
            x,speed=state
            return [1/speed,(D+P*av/(1+x*np.sqrt(P/gamma))**2-L*av**3)/speed]
        profiles=[];speeds=[]
        for method in ('DOP853','Radau'):
            sol=solve_ivp(inverse,(1,a.min()),(0.,-1.),t_eval=a,method=method,atol=1e-14,rtol=3e-12)
            assert sol.success and np.max(sol.y[1])<0
            profiles.append(sol.y[0]);speeds.append(float(np.min(-sol.y[1])))
        err=float(np.max(abs(profiles[0]-profiles[1])))
        limiterr=float(np.max(abs(v-profiles[0])))
        scr,iz=score(profiles[0]);assert err<2e-10 and limiterr<3e-10 and abs(scr-fit.fun)<1e-6
        trials.append(dict(D=D,P=P,L=L,box=bounds,chi2=scr,common_intercept=iz,
            min_expanding_speed=min(speeds),integrators_max_distance_difference=err,
            limit_quadrature_max_difference=limiterr,shape=(5*np.log10((1+zh)*profiles[0])+iz).tolist(),
            H0_eV=float(np.sqrt(2*ew['negative_vacuum_abs_H2_eV2']/L))))
    alpha=1e-34;tau=1.;delta=.05
    b32=all_bounds(X,a,alpha,A,32);b64=all_bounds(X,a,alpha,A,64)
    approx=float(np.max(abs(b64-b32)/np.maximum(1,abs(b64))))
    s=-np.log1p(alpha*X)
    cross=max(mp_window(s[i:i+4][::-1],a[i:i+4][::-1],A,b64[i]) for i in (0,18,36))
    slack=common_slack(b64,tau,delta)
    assert slack>100 and approx<1e-8 and cross<2e-8
    anchors=json.loads((ROOT/'results/constrained-ringing.json').read_text())['observation']
    hbarc=1.973269804e-7
    scale=hbarc/np.sqrt(2*ew['negative_vacuum_abs_H2_eV2'])
    ranges=scale*np.sqrt((10/np.sqrt(3))*(a[:-3]-a[3:])/(.01*a[3:]**3))
    report=dict(pantheon_bins=40,z=z.tolist(),mag=mag.tolist(),sigma_diagonal=np.sqrt(np.diag(cov)).tolist(),
        confidence_ellipsoid_99=float(cut),lcdm_om=om,lcdm_chi2=sref,lcdm_dof=38,
        lcdm_p=float(chi2.sf(sref,38)),lcdm_intercept=bref,lcdm_X=X.tolist(),
        lcdm_shape=(5*np.log10((1+zh)*X)+bref).tolist(),exact_ode_trials=trials,
        model_parameters='D=B_m/(2 H0^2), P=gamma/(H0 R0)^2, L=2|b|/H0^2, plus one magnitude intercept. Box optima approach boundaries; no chi-square distribution of a constrained optimizer is assumed.',
        weak_witness=dict(alpha=alpha,tau=tau,delta=delta,shared_min_slack=slack,
          all_windows=b64.tolist(),gauss_relative_error=approx,mp_relative_error=cross,
          distance_scale_m=alpha*hbarc*np.sqrt(A/(2*ew['negative_vacuum_abs_H2_eV2'])),
          scope='Witness for the necessary relaxation only. Common magnitude may shift freely.'),
        synthetic=synthetic(),vacuum_length_m=float(scale),percent_window_width_m=ranges.tolist(),
        convex_limit=dict(previous_contrast=anchors['contrast_mag'],
          lower_simultaneous_99_mag=anchors['contrast_mag']-np.sqrt(cut)*anchors['sigma_mag']))
    target=ROOT/'results/optical-horizon.json'
    target.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('FIT',sref,om,cut,[(t['chi2'],t['D'],t['P'],t['L']) for t in trials])
    print('WEAK',slack,cross,'metres',report['weak_witness']['distance_scale_m'],'widths',min(ranges),max(ranges))
    print('SYNTHETIC',report['synthetic'])
if __name__=='__main__':run()
