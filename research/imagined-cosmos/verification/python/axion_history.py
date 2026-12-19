"""Propagate the ordinary strong-CP patch through specified expansion histories."""
from pathlib import Path
import json, math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from axion_qcd import inputs, ROOT

def log_sinh(x):
    return x+math.log1p(-math.exp(-2*x))-math.log(2) if x>.5 else math.log(math.sinh(x))

def dust_growth(m,om,ol):
    alpha=1.5*math.sqrt(ol)
    nu=math.hypot(m/alpha,1)
    x=math.asinh(math.sqrt(ol/om))
    return log_sinh(nu*x)-math.log(nu)-log_sinh(x)

def numerical_growth(m,om,ol,radiation):
    # Integrate log(angle) and its derivative; this stays conditioned under >1000 decades of growth.
    def eq(t,s):
        a=math.exp(t); E2=radiation/a**4+om/a**3+ol
        hprime=(-4*radiation/a**4-3*om/a**3)/(2*E2)
        return [s[1],m*m/E2-s[1]*(s[1]+3+hprime)]
    fit=solve_ivp(eq,(math.log(1e-8),0),(0.,0.),method='Radau',rtol=2e-9,atol=2e-12)
    assert fit.success
    return float(fit.y[0,-1])

def main():
    p=inputs(); obs=p['observed_density_eV4']; M=p['reduced_Planck_eV']
    table=json.loads((ROOT/'results/axion-qcd.json').read_text())
    lookup={s['N']:s for s in table['checks']}
    n=table['nearest_even_N']; even=lookup[n]; odd=lookup[table['nearest_odd_N']]
    ol=p['omega_DE']; om=p['omega_m']; r=p['omega_r_test']; delta=p['theta_patch_conservative']
    H=p['H0_km_s_Mpc']*1000/3.085677581491367e22*6.582119569e-16
    assert abs(3*M*M*H*H*ol/obs-1)<.004
    tiny=math.sqrt(math.pi**2*p['relativistic_degrees']/90)*(p['reheating_benchmark_MeV']*1e6)**2/M
    cases=[]
    for normalization,factor in [('published_chiral_benchmark',1.),('width_conditioned_to_observed',obs/even['peak_to_trough_eV4'])]:
        m0=math.sqrt(abs(even['curvature_at_zero_eV4'])*factor)/(H*M)
        def allowance(f):
            l=dust_growth(m0/f,om,ol)
            return math.log(delta)-l-math.log(tiny/(2*math.pi*f*M))
        crossing=brentq(allowance,.1,10.,xtol=1e-12)
        for f in (.1,1.,10.,float(n)):
            m=m0/f
            logG=dust_growth(m,om,ol)
            num=numerical_growth(m,om,ol,0.)
            logr=numerical_growth(m,om,ol-r,r)
            assert abs(logG-num)<max(2e-6,1e-8*logG)
            cases.append(dict(normalization=normalization,f_over_M=f,abs_mass_over_H=m,
                              log10_growth_dust=logG/math.log(10),log10_growth_with_radiation=logr/math.log(10),
                              log10_allowed_initial_angle=math.log10(delta)-logr/math.log(10),
                              exact_vs_ode_error_in_log_growth=abs(logG-num),
                              log10_minimum_reheating_fluctuation=math.log10(tiny/(2*math.pi*f*M)),
                              conditional_threshold_f_over_M_dust=crossing))
    fraction=delta**2/(6*ol)
    odd_patch=odd['curvature_at_zero_eV4']*.5*delta**2/obs
    assert abs(even['curvature_at_zero_eV4'])>obs and odd_patch<1e-12
    # In the asymmetric early-temperature limit a single hotter visible copy has reduced susceptibility.
    # Evaluate the known leading QCD shape in units of chi. The exponentially small replica corrugation
    # has the values already verified independently in axion_qcd.py.
    z=p['quark_ratio']
    def deficit(theta,s):
        return (1-s)*(1+z)/z*math.sqrt(1+2*z*math.cos(theta)+z*z)
    thermal=[dict(visible_strength=s,V_pi_minus_V_zero_units_chi=deficit(math.pi,s)-deficit(0,s)) for s in (0.,.5,.999,1.)]
    output=dict(assumptions="canonical scalar; homogeneous perturbation about visible theta=0; finite-temperature preparation is separate",
                H0_eV=H,min_reheating_H_eV=tiny,quasistatic_edm_central_angle=p['neutron_edm_upper_e_cm']/p['neutron_linear_central_e_cm'],
                conservative_angular_patch=delta,odd_N=odd['N'],even_N=n,odd_relative_excess_at_patch_edge=odd_patch,
                slow_patch_relative_excess_upper=fraction,necessary_patch_mass_over_H_at_f_M=math.sqrt(6*ol)/delta,
                early_visible_temperature_limit=thermal,pi_over_zero_pion_mass_squared=(1-z)/(1+z),
                even_linear_history=cases)
    print(json.dumps(output,indent=2))
if __name__=='__main__':
    main()
