"""Two independent ODE charts, stress and light propagation on the critical branch."""
from pathlib import Path
import math,json
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp,quad
from scipy.optimize import brentq
from local_horizon import state,epoch,present,distances,hubble,RADIATION_TO_DUST

ROOT=Path(__file__).resolve().parents[1]
def scalar_checks(L):
    mp.mp.dps=85
    L=mp.mpf(str(L));r=mp.mpf(1)/3400;S=mp.sqrt(r);v=S*L**2;f=L**3/2
    # Evolve the original multiplier charge by quadrature in phi, independently
    # of the trace/Raychaudhuri equation. Divide lambda by six throughout.
    def a(u):
        return (v/3*(1-u**3)+f/9*(1-(1-3*mp.log(u))*u**3))/(L*u)
    def prime(u):
        return mp.diff(a,u)/L
    errors=[]; speeds=[]; early=[]
    for s in ['.000001','.0001','.003','.02','.1','.3','1','3','8','14']:
        u=mp.exp(-mp.mpf(s));A=a(u);R=A*L*u
        h=-prime(u)/A**2;X=2/R**2
        charge=-4/L**2*mp.quad(lambda t:a(t)**2/t**3,[u,mp.sqrt(u),1])
        Y=charge/A**4
        E=X+Y+1/A**3+r/A**4
        relative=abs(E/h**2-1);errors.append(float(relative))
        cs=4*(X+2*Y)/(5*X);speeds.append(float(cs))
        early.append(float((A**4*h*h-r-A)/(A**2)))
    assert max(errors)<1e-55 and all(0<x<=.8 for x in speeds)
    return dict(L=float(L),max_relative_Friedmann_mismatch=max(errors),sound_speed_squared=speeds,early_K_at_first_sample=early[0],analytic_K=float(2/L**2),late_H=float(1/(v/3+f/9)),radius_limit=float(v/3+f/9))

def independent_distances():
    from local_horizon_pantheon import read_data
    d,_=read_data();z=d['zcmb'];zh=d['zhel']
    checks=[]
    for om in [.10,.2084257586,.32,.55,.85]:
        L,s0=present(om,RADIATION_TO_DUST);sf=1-math.exp(-s0)
        # Independent dimensional conformal-time IVP for a and a', starting
        # exactly at the radiation bang. x=(L-phi)/L and derivative is da/dx.
        def rhs(x,z):
            return [z[1],L**2/2+2*z[0]/(1-x)**2]
        sol=solve_ivp(rhs,(0,min(.99999,sf+0.025)),[0,L*math.sqrt(RADIATION_TO_DUST)],dense_output=True,method='DOP853',rtol=2e-13,atol=1.2e-15,max_step=.015)
        assert sol.success
        root=lambda a:brentq(lambda x:sol.sol(x)[0]-a,0,sol.t[-1],xtol=1e-15)
        today=root(1);h0=sol.sol(today)[1]/L
        hist=np.array([root(1/(1+t)) for t in z])
        numerical=(1+zh)*h0*L*(today-hist)
        exact=distances('horizon',om,RADIATION_TO_DUST,z,zh)
        rel=float(np.max(abs(numerical/exact-1)))
        assert rel<2e-9
        checks.append(dict(omega=om,Hubble_normalization=h0,max_relative_distance_error=rel,bins=len(z)))
    return checks

def early_precision():
    # A benchmark in H100 units, not a fit, and not a measured asymptotic H.
    m=.143;r=4.18e-5;S=math.sqrt(r);target=.55
    def D(L):return S*L**2/3+m*L**3/18
    L=brentq(lambda l:target*D(l)-1,.1,30)
    K=2/L**2
    slope=(2*S*L**2/3+3*m*L**3/18)/(2*D(L))
    def distance_to_K(h):
        l=brentq(lambda t:h*D(t)-1,.1,30)
        return 2/l**2
    rows=[]
    for z in (1090,3400,1e5,1e8):
        a=1/(1+z)
        def h_at(l):
            mp.mp.dps=85
            ll=mp.mpf(str(l));mm=mp.mpf(str(m));rr=mp.mpf(str(r));aa=1/(1+mp.mpf(str(z)))
            V=mp.sqrt(rr)*ll**2;F=mm*ll**3/2
            def values(s):
                ee=mp.exp(-3*s)
                R=V*(-mp.expm1(-3*s))/3+F*(-mp.expm1(-3*s)-3*s*ee)/9
                return R*mp.exp(s)/ll,R,(V+F*s)*ee
            sf=mp.findroot(lambda s:values(s)[0]-aa,(0,aa/(ll*mp.sqrt(rr))))
            _,R,v=values(sf)
            return (R+v)/R**2
        ll=brentq(lambda t:1.10*target*D(t)-1,.1,30)
        h1,h2=h_at(L),h_at(ll)
        gap=float(abs(h2/h1-1))
        rows.append(dict(z=z,relative_H_change_for_ten_percent_late=gap,one_sigma_relative_H_for_three_sigma_fixed_inputs=gap/3))
    return dict(reference_H100_km_s_Mpc=100,benchmark_H_infinity_km_s_Mpc=55,radiation=r,matter=m,conformal_span_H100=L,K_H100_squared=K,elasticity_log_H_per_log_K=slope,K_change_for_ten_percent=distance_to_K(1.10*target)/K-1,one_sigma_relative_K_for_three_sigma_fixed_inputs=(distance_to_K(1.10*target)/K-1)/3,early_H=rows)

def main():
    cases=[scalar_checks(x) for x in [.7,1.5,3,8,20]]
    out=dict(critical=cases,independent_distances=independent_distances(),early=early_precision())
    (ROOT/'results/local-horizon-family.json').write_text(json.dumps(out,indent=2)+'\n')
    print('FAMILY',[(q['L'],q['late_H'],q['max_relative_Friedmann_mismatch']) for q in cases])
    print('DISTANCE',max(x['max_relative_distance_error'] for x in out['independent_distances']))
    print('EARLY',json.dumps(out['early']))
if __name__=='__main__':
    main()
