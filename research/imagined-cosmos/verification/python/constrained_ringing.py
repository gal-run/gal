"""Bounds on distance excursions during completed expanding oscillations of the screened branch."""
from pathlib import Path
import json
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from local_horizon_pantheon import read_data

ROOT = Path(__file__).resolve().parents[1]
def contrast():
    data, cov = read_data()
    z, hel, mag = (data[k] for k in ('zcmb','zhel','mb'))
    low=(.25<=z)&(z<=.5)
    high=(.75<=z)&(z<=1.7)
    weights=low/low.sum()-high/high.sum()
    assert abs(weights.sum())<1e-15
    shape=5*np.log10(z*(1+hel))
    difference=float(weights@(mag-shape))
    sigma=float(np.sqrt(weights@cov@weights))
    lower=difference-3*sigma
    assert lower>0
    # A second evaluation subtracts all low/high pairs, cancelling the common
    # intercept before summation, and builds the variance from Cholesky factors.
    residual=mag-shape
    alternate=(residual[low,None]-residual[None,high]).mean()
    chol=np.linalg.cholesky(cov)
    sd_alt=np.linalg.norm(chol.T@weights)
    assert abs(alternate-difference)<1e-13 and abs(sd_alt-sigma)<1e-14
    rng=np.random.default_rng(80943)
    sim=np.concatenate([rng.normal(size=(5000,len(z)))@(chol.T@weights) for _ in range(40)])
    assert abs(sim.std(ddof=1)/sigma-1)<.01
    # Common observer; the extremizing source radii are the upper/lower
    # endpoints by monotonicity of the logarithm of the positive distance.
    log_factor=5/np.log(10)
    def common(eps):
        return log_factor*(np.mean(np.log1p(eps*(1+2/z[low])))-np.log1p(-eps))
    def independent(eps):
        return log_factor*(np.mean(np.log1p(eps*(1+2/z[low])))-np.mean(np.log1p(-eps*(1+2/z[high]))))
    def numeric(eps):
        def maximized_sources(x):
            lo=1+eps+(eps-x)/z[low]
            hi=1-eps-(eps+x)/z[high]
            return log_factor*(np.log(lo).mean()-np.log(hi).mean())
        opt=minimize_scalar(lambda x:-maximized_sources(x),bounds=(-eps,eps),method='bounded',
                            options={'xatol':1e-13})
        return max(-opt.fun,maximized_sources(-eps),maximized_sources(eps))
    e0=brentq(lambda e:independent(e)-lower,0,.1,xtol=1e-15)
    e=brentq(lambda e:common(e)-lower,0,.1,xtol=1e-15)
    assert (1+z[low].max())*(1+e)<(1+z[high].min())*(1-e)
    assert abs(numeric(e)-lower)<1e-11 and abs(e-brentq(lambda x:numeric(x)-lower,0,.1))<2e-12
    return dict(z_low=z[low].tolist(),z_high=z[high].tolist(),bins=len(z),contrast_mag=difference,
                sigma_mag=sigma,zero_shape_sigma=difference/sigma,lower_3sigma_mag=lower,
                independent_endpoint_min_excursion=e0,common_observer_min_excursion=e,
                covariance_sigma_monte_carlo=float(sim.std(ddof=1)),draws=len(sim),
                independent_contrast_mag=float(alternate),common_optimized_contrast_at_root=numeric(e),
                row_weights=weights.tolist(),z_cmb=z.tolist(),shape_residual_mag=residual.tolist())
def upper_c(e,M):
    w=(2+e)*e
    h=(2-e)*e
    above=2/w**2+(6+M)/w+M/2
    below=2/h**2
    return float(3*(max(above,below)+2))
def epsilon_of_A(A,M):
    d=2*A-M
    assert d>0 and A>2
    p=12+2*M
    w=(p+np.sqrt(p*p+16*d))/(2*d)
    h=np.sqrt(2/A)
    return max(w/(1+np.sqrt(1+w)),h/(1+np.sqrt(1-h)))
def stroke(c, M, factor):
    A=c/3-2
    # Scale time by the linear frequency so high-c and low-c controls can use
    # identical resolution. Dust follows its conserved background exactly.
    freq=np.sqrt(2*A)
    def rhs(t,y):
        r,v,m=y
        return np.array([v,-3*v-A*r*(r*r-1)+m*r**3/2,-3*m*(1+v/r)])/freq
    y0=[1+factor/freq,0,M]
    def down(t,y):return y[0]-1
    down.direction=-1
    def turn(t,y):return y[1]
    turn.direction=1;turn.terminal=True
    opts=dict(rtol=3e-10,atol=2e-12,events=(down,turn),max_step=.035,dense_output=True)
    sol=solve_ivp(rhs,(0,20),y0,method='DOP853',**opts)
    confirm=solve_ivp(rhs,(0,20),y0,method='Radau',**opts)
    assert sol.success and confirm.success and all(len(x)==1 for x in sol.t_events)
    assert max(abs(sol.t_events[i][0]-confirm.t_events[i][0]) for i in [0,1])<2e-7
    tc,tn=(ev[0] for ev in sol.t_events)
    t=np.unique(np.r_[np.linspace(0,tn,401),tc])
    r,v,m=sol.sol(t)
    energy=v*v/2 + A*(r*r-1)**2/4
    barrier=energy-1.5*r*r-M*r**4/8
    expanding=bool(min(r+v)>0)
    if expanding:
        assert max(m)<=M+3e-12 and min(m)>=0
        assert min(np.diff(barrier[t<=tc]))>-3e-10
        assert max(np.diff(energy[t>=tc]))<3e-10
        w=y0[0]**2-1;h=1-r[-1]**2
        assert A*w*w/4 <= .5+1.5*w+M*(2*w+w*w)/8+1e-10 and A*h*h/4<=.5+1e-10
    return dict(c=c,initial_dust=M,factor=factor,expanding=expanding,
                min_r_plus_v=float(min(r+v)),peak_r=y0[0],trough_r=float(r[-1]),
                max_time_disagreement=float(max(abs(sol.t_events[i][0]-confirm.t_events[i][0]) for i in [0,1])))
def run():
    obs=contrast()
    e=obs['common_observer_min_excursion']
    ceilings={str(m):upper_c(e,m) for m in (0,1,10,100,1000)}
    ew=json.loads((ROOT/'results/local-horizon-shear.json').read_text())['electroweak']
    physical=json.loads((ROOT/'inputs/local-horizon-physical.json').read_text())
    c=ew['required_c']; A=c/3-2
    h=ew['target_H_eV'];b=ew['negative_vacuum_abs_H2_eV2'];hbar=physical['hbar_eV_s']
    f=np.sqrt(4*b-(9/4)*h*h)/(2*np.pi*hbar)
    assert np.isclose(2*A*h*h,4*b,rtol=1e-14)
    eps=epsilon_of_A(A,100);w=e*(2+e)
    min_dust=(A-2/w**2-6/w)/(1/w+.5)
    mp.mp.dps=80
    aa=mp.mpf(str(A));mm=mp.mpf(100)
    root=mp.findroot(lambda x:(2*aa-mm)*x*x-(12+2*mm)*x-4,mp.sqrt(2/aa),verify=True)
    hi=mp.sqrt(1+root)-1;lo=1-mp.sqrt(1-mp.sqrt(2/aa))
    assert abs(float(max(hi,lo))/eps-1)<1e-13
    for m,cmax in ceilings.items():
        assert abs(epsilon_of_A(cmax/3-2,float(m))/e-1)<1e-12
    strokes=[stroke(ci,d,factor) for ci in (60,600,6000,60000) for d in (0,.2) for factor in (.4,3.)]
    assert any(x['expanding'] for x in strokes) and any(not x['expanding'] for x in strokes)
    result=dict(scope='Flat FLRW, negative external vacuum, expanding completed descents crossing R*, dust bounded on the associated strokes. Incomplete transients and arbitrary dust histories lie outside the inequality. Pantheon previously used; contrast preregistered before calculation.',
              observation=obs,conditional_max_c=ceilings,ew=dict(required_c=c,negative_vacuum_abs_H2_eV2=b,
              supplied_Hstar_eV=h,damped_frequency_Hz=f,period_s=1/f,max_fractional_excursion_M100=eps,
              dust_over_Hstar_squared_required_for_benchmark=min_dust),strokes=strokes)
    (ROOT/'results/constrained-ringing.json').write_text(json.dumps(result,indent=2)+'\n')
    print('RING',json.dumps({k:v for k,v in obs.items() if k not in ('z_cmb','shape_residual_mag','row_weights')}))
    print('LIMIT',json.dumps(ceilings),json.dumps(result['ew']),len(strokes))
if __name__=='__main__':run()
