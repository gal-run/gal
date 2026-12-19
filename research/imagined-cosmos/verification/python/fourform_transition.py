"""Conserved finite transitions on an FLRW slab with physical boundary volume and time."""
from functools import partial
from math import cosh, exp, log10, sqrt, tanh
from pathlib import Path
import json
from scipy.integrate import quad,solve_ivp

def history(transition_time,shift):
    # Dimensionless stress and proper time. The additive shift has pressure -shift.
    gravity=1.3
    bare=.31-shift
    final=.2
    jump=.85
    duration=1.7
    width=.13
    def fields(t):
        u=(t-transition_time)/width
        rho=final+shift+jump*(1-tanh(u))/2
        dr=-jump/(2*width*cosh(u)**2)
        H=sqrt((bare+rho)/(3*gravity))
        dH=dr/(6*gravity*H)
        pressure=-rho-dr/(3*H)
        return rho,dr,H,dH,pressure
    def flow(t,y):
        rho,dr,H,dH,p=fields(t)
        volume=exp(3*y[0])
        return [H,volume,volume*6*(2*H**2+dH),volume*(-rho+3*p)]
    traj=solve_ivp(flow,[0,duration],[0,0,0,0],method='DOP853',rtol=3e-13,atol=5e-15)
    assert traj.success
    _,V,J,T=traj.y[:,-1]
    def volume(t):
        return exp(3*quad(lambda u:fields(u)[2],0,t,epsabs=2e-13,epsrel=2e-13)[0])
    def integrand(t,curvature):
        rho,dr,H,dH,p=fields(t)
        return volume(t)*((4*bare+rho-3*p)/gravity if curvature else 1)
    alt=[quad(partial(integrand,curvature=k),0,duration,epsabs=5e-13,epsrel=5e-13)[0] for k in (False,True)]
    error=max(abs(V-alt[0]),abs(J-alt[1]));assert error<3e-10
    assert abs(gravity*J/V-(4*bare-T/V))<2e-12
    tides=[]
    for t in [0.,transition_time,duration]:
        rho,dr,H,dH,p=fields(t)
        assert abs(dr+3*H*(rho+p))<6e-15
        tides.append(H**2+dH)
    return dict(volume=float(V),integrated_R=float(J),weighted_stress_trace=float(T/V),
                average_curvature=float(J/V),freely_falling_tides=tides,independent_quadrature_error=float(error))
def run():
    cases=[]
    for tc in (.35,.85,1.35):
        a=history(tc,0.);b=history(tc,.78)
        diff=max(abs(a['volume']-b['volume']),abs(a['integrated_R']-b['integrated_R']),*(abs(x-y) for x,y in zip(a['freely_falling_tides'],b['freely_falling_tides'])))
        assert diff<5e-11 and abs(a['weighted_stress_trace']-b['weighted_stress_trace']-4*.78)<2e-11
        cases.append(dict(transition_time=tc,original=a,shifted=b,largest_shift_change_in_geometry_or_integrals=diff))
    assert max(c['original']['average_curvature'] for c in cases)-min(c['original']['average_curvature'] for c in cases)>.2
    # Rounding of the particle horizon uses approximately 46 billion light-years.
    lp=1.616255e-35;R=4.4e26
    sky=json.loads(Path('inputs/fourform/parent-scales.json').read_text())
    return dict(cases=cases,fixed_affine_fluxes_per_pair=True,mean_curvature_depends_on_transition_time=True,
                human_scale_comparison=dict(reference_m=1.,Planck_length_m=lp,particle_horizon_m_approx=R,
                    smaller_decades=log10(1/lp),larger_decades=log10(R),logarithmic_midpoint_m=sqrt(lp*R),
                    Lambda_lP_squared=sky['Lambda_lP_squared']),
                physical_scope='Conserved phenomenological transition fluid on a finite slab. Boundary fluxes reconstructed once per reference trajectory. Comparing transition epochs changes those boundary fluxes. The continuous shift leaves each fixed-sector trajectory invariant in the affine theory.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
