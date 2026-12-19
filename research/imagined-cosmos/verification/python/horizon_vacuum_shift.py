"""Apply the future null boundary to universes differing by a constant independent vacuum density."""
import json
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp,quad
from horizon_inventory import COEFF

def local_solution(C,v,initial,matter=0.,nmax=42):
    # Y=D/a. Integrate log Y to keep the differentiated local equation nonsingular.
    def reciprocal_H_scaled(n,logY):
        return 1/np.sqrt(C*C+(v*np.exp(2*n)+matter*np.exp(-n))*np.exp(2*logY))
    def rhs(n,z):return [-reciprocal_H_scaled(n,z[0])]
    sol=solve_ivp(rhs,(0,nmax),[np.log(initial)],rtol=2e-12,atol=2e-13,method='DOP853',dense_output=True)
    assert sol.success
    def kernel(n):
        y=sol.sol(n)[0];return np.exp(y)*reciprocal_H_scaled(n,y)
    integral,err=quad(kernel,0,nmax,epsabs=2e-13,epsrel=2e-13)
    boundary=np.exp(sol.y[0,-1]);tail=np.exp(-nmax)/np.sqrt(v)
    return dict(coefficient=C,v=v,D0_candidate=initial,matter0=matter,
          actual_null_integral_to_cut=integral,tail_upper=tail,quad_error=err,
          D_over_a_at_cut=boundary,lower_bound_on_wrong_boundary=initial-integral-tail,
          independent_integral_error=abs(initial-integral-boundary))
def run():
    mp.mp.dps=48
    failures=[local_solution(c,v,b,m) for c in (1.,COEFF) for v,b,m in ((1.,.45,0.),(.09,.8,.3),(1.,1.,.2),(4.,1.77,1.3))]
    worst=max(x['independent_integral_error'] for x in failures)
    nominal_illustration_floor=1e-4
    for x in failures:
        c,v,b=map(mp.mpf,[x['coefficient'],x['v'],x['D0_candidate']])
        xmin=mp.sqrt(v*b*b+c*c)
        integ=mp.quad(lambda u:u/((u*u-c*c)*(u-1)),[xmin,mp.inf])
        predicted=b*mp.exp(-integ)
        x['independent_dust_free_lower_bound']=float(predicted)
        x['exceeds_illustration_floor']=bool(x['lower_bound_on_wrong_boundary']>nominal_illustration_floor)
        assert predicted>0 and x['lower_bound_on_wrong_boundary']+1e-12>=float(predicted)
        if not x['matter0']:assert abs(x['lower_bound_on_wrong_boundary']-float(predicted))<1e-11
        assert x['lower_bound_on_wrong_boundary']>1000*(x['quad_error']+x['independent_integral_error']+x['tail_upper'])
    assert worst<4e-10
    small=[(x['coefficient'],x['v'],x['D0_candidate']) for x in failures if not x['exceeds_illustration_floor']]
    assert small==[(1.,.09,.8)]
    vac=[]
    for cc in ('0.35','0.83','0.98'):
        c=mp.mpf(cc);responses=[]
        for vv in ('.04','.11'):
            v=mp.mpf(vv);H=mp.sqrt(v/(1-c*c));D=mp.quad(lambda t:mp.exp(-H*t),[0,mp.inf])
            responses.append(dict(v=float(v),H=float(H),actual_future_radius=float(D),tidal_acceleration=float(H*H),
                    balance_residual=float(abs(H*H-v-c*c/D**2))))
        ratio=(responses[1]['tidal_acceleration']-responses[0]['tidal_acceleration'])/.07
        vac.append(dict(coefficient=float(c),vacua=responses,measured_response=ratio,analytic_response=float(1/(1-c*c))))
    pure=[]
    c=mp.sqrt(8*mp.pi/3);p=c/(c-1)
    for s in (mp.mpf('.17'),mp.mpf(1),mp.mpf(8)):
        D=mp.quad(lambda t:(1+t/s)**(-p),[0,1,mp.inf]);H=p/s
        pure.append(dict(clock_unit=float(s),H0=float(H),null_radius=float(D),tidal_acceleration=float(p*(p-1)/s**2),
             HD_minus_C=float(abs(H*D-c))))
    assert max(v['HD_minus_C'] for v in pure)<1e-22
    # Finite hierarchy bound H^2 >= v(1+C^2+...+C^(2n)).
    bounds={str(c):[float(sum(c**(2*j) for j in range(i+1))) for i in (0,1,2,5,10,20)] for c in (.35,.83,1.,COEFF)}
    return dict(illustration_floor=nominal_illustration_floor,examples_below_illustration_floor=small,true_DE_Sitter_solutions=vac,growing_local_branches=failures,positive_residual_lower_bounds=bounds,
        zero_residual_true_power_law=pure,max_quadrature_vs_ODE_residual=worst,
        assumptions='Flat expanding Einstein background, actual future event horizon, future-complete proper time, remaining total non-horizon density bounded below by v>0. Units c=1, v=rho/(3 Mbar_P^2). The falling observers compare their isotropic relative accelerations at fixed physical separation.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
