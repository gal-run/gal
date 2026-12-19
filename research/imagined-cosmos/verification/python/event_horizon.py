"""Future-event-horizon midpoint. Constant coefficient, separate conservation, flat dust background."""
from pathlib import Path
from math import pi,sqrt,exp
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import cho_factor,cho_solve
from scipy.optimize import minimize_scalar
from scipy.stats import norm
C_H=sqrt(8*pi/3)
def track(matter,x,kind,method='DOP853'):
    def ode(t,y):
        o,loge,chi=y;s=sqrt(max(o,0.))/C_H
        if kind=='event':growth=-(1+2*s)*o*(1-o);q=.5-.5*o-o*s
        else:growth=-3*o*(1-o);q=.5-1.5*o
        return [growth,1+q,exp(t-loge)]
    sol=solve_ivp(ode,(0,float(x[-1])),[1-matter,0.,0.],t_eval=x,rtol=2e-10,atol=1e-12,method=method)
    assert sol.success
    return sol.y
def run():
    p=Path('inputs/rolling-pantheon')
    z,zh,mb,dm=np.loadtxt(p/'lcparam_DS17f.txt.gz',usecols=(1,2,4,5)).T
    sys=np.loadtxt(p/'sys_DS17f.txt.gz')[1:].reshape(len(z),len(z))
    cov=sys+np.diag(dm**2);fac=cho_factor(cov)
    x=np.log1p(z);lo=(z>=.025)&(z<=.08);hi=(z>=.20)&(z<=.60);w=hi/sum(hi)-lo/sum(lo)
    # Constant-deceleration envelope q=-g. For q(z)>=-g the ratio to this
    # envelope is a running average of a nonincreasing function.
    g=1/C_H;ceiling=np.expm1(g*x)/g
    resid=mb-5*np.log10((1+zh)*ceiling)
    delta=float(w@resid);sigma=float(np.sqrt(w@cov@w));o1=np.ones_like(z);c1=cho_solve(fac,o1)
    def fit_at(m,kind):
        o,e,d=track(m,x,kind)
        f=mb-5*np.log10((1+zh)*d);intercept=(f@c1)/(o1@c1)
        k=f-intercept;return float(k@cho_solve(fac,k)),float(intercept)
    fits={}
    for kind in ('event','LCDM'):
        fit=minimize_scalar(lambda m:fit_at(m,kind)[0],method='bounded',bounds=(0,1),options={'xatol':1e-11})
        chi,m=min([(fit.fun,fit.x),(fit_at(0,kind)[0],0),(fit_at(1,kind)[0],1)])
        o,e,d=track(m,x,kind);others=track(m,x,kind,'Radau')
        assert max(abs(others[2]/d-1))<1e-8
        fits[kind]=dict(matter_fraction=m,chi2=chi,free_intercept=fit_at(m,kind)[1],
                chi2_at_matter_0=fit_at(0,kind)[0],chi2_at_matter_1=fit_at(1,kind)[0],
                independent_distance_relative_error=float(max(abs(others[2]/d-1))),
                nominal_data_minus_parameters=len(z)-2)
    family=[]
    for m in (.15,.3,.5):
        o,e,chi=track(m,np.array([-32.]),'event')
        # As Omega tends to one in the future, H ∝ a^{-(1-1/c_H)}.
        # Integrate the measured expansion to a large scale factor and analytically bound the tail.
        tail=C_H*exp(-32.-e[-1]);R=-chi[-1]+tail
        direct=C_H/sqrt(1-m)
        assert abs(R/direct-1)<1e-8
        family.append(dict(matter_fraction=m,initial_H_event_radius_over_c=direct,
                future_integral_with_asymptotic_tail=R,asymptotic_tail=tail,omega_at_log_a_32=o[-1],
                present_q=.5-.5*(1-m)-(1-m)**1.5/C_H))
    return dict(exact_equality_coefficient=C_H,global_minimum_q=-g,
          envelope=dict(delta_mag=delta,full_sigma_mag=sigma,significance_sigma=delta/sigma,
                 rejects_at_three_sigma=bool(delta>3*sigma),one_sided_gaussian_p=norm.sf(delta/sigma)),
          full_shape=fits,chi2_difference_event_minus_LCDM=fits['event']['chi2']-fits['LCDM']['chi2'],
          same_future_boundary_examples=family,
          limitations='Dust and homogeneous dark component, flat FLRW for the shape fits at SN redshifts. Positive radiation preserves the analytic lower q bound. One survey, common intercept, nestedness not assumed. Future condition is satisfied for a continuum of present fractions.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
