"""Absolute scale of a proposed entropy condition, including a large-central-charge thermal comparator."""
import json
import math
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from bounce_focusing import ROOT,read_inputs,units

def holographic(x):
    # Set L^3/G5=1; the scale cancels from the ratio.
    E=3*math.pi*(x*x+x**4+.25)/8
    S=math.pi**2*x**3/2
    theta=(2*x*x+1)/(2*math.pi*x)
    F=math.pi*(x*x-x**4+.75)/8
    assert abs((F+theta*S)/E-1)<2e-14
    return E,S,theta,F

def main():
    p=read_inputs();u=units(p);cal=json.loads((ROOT/'inputs/axion-calibration.json').read_text())
    g=p['G_SI'];c=p['c_m_s'];hbar=p['h_J_s']/(2*math.pi);k=p['k_J_K'];ev=p['eV_J']
    M=math.sqrt(hbar*c**5/(8*math.pi*g))/ev
    rows=[]
    for dof in [2.,3.36,106.75]:
        alpha=math.pi**2*dof/30
        T=math.sqrt(24/alpha);R=1/(4*T)
        rho=alpha*T**4
        def area_ratio(logT):
            t=math.exp(logT);r=math.sqrt(1.5/(alpha*t**4))
            return ((4/3)*alpha*t**3*math.pi**2*r**3)/(8*math.pi**2*r*r)
        root=math.exp(brentq(lambda v:area_ratio(v)-1,-8,8))
        assert abs(root/T-1)<1e-12 and abs(rho/(17280/(math.pi**2*dof))-1)<1e-14
        rows.append(dict(effective_dof=dof,T_over_M=T,R_times_M=R,rho_over_M4=rho,RT=R*T))
    candidates=[.2,.5,1.,math.sqrt(1.5),2.,4.,10.]
    holo=[]
    for x in candidates:
        E,S,t,F=holographic(x);h=1e-5*x
        a=holographic(x-h);b=holographic(x+h)
        deriv=-(b[3]-a[3])/(b[2]-a[2])
        assert abs(deriv/S-1)<3e-7
        holo.append(dict(horizon_over_AdS=x,stable_dominant_large_black_hole=x>=1,
                         hemisphere_ratio=3*S/(16*E),vacuum_subtracted_energy_ratio=3*S/(16*(E-3*math.pi/32)),
                         first_law_relative_error=abs(deriv/S-1)))
    result=minimize_scalar(lambda x:-3*holographic(x)[1]/(16*holographic(x)[0]),bounds=(1.,5),method='bounded')
    peak=3*math.pi*math.sqrt(6)/64
    assert abs(-result.fun-peak)<1e-11
    # Only the following inverse calculation inspects the observed density.
    obs=cal['observed_density_eV4'];y=obs/M**4;alpha=math.pi**2/15
    T=(obs/alpha)**.25;R=math.sqrt(1.5/y)/M;x=T*R
    xi=1/(4*x);entropy=(8/3)*math.pi**2*alpha*x**3
    hc=hbar*c/ev;eps=obs*ev/hc**3
    r_SI=math.sqrt(3*c**4/(16*math.pi*g*eps))
    t_SI=(eps/u['rad_J_m3_K4'])**.25
    vol=math.pi**2*r_SI**3
    s_half=4*eps*vol/(3*k*t_SI)
    area=4*math.pi*r_SI**2/(4*hbar*g/c**3)
    assert max(abs(r_SI/(R*hc)-1),abs(t_SI/(T*ev/k)-1),abs((s_half/area)/xi-1))<1e-12
    curve=[]
    for S in [1e6,1e30,1e60,1e80,entropy/2,entropy,2*entropy]:
        K=(8/3)*math.pi**2*alpha*(1.5/alpha)**1.5
        t=(K/S)**(1/3)
        curve.append(dict(total_entropy=S,rho_over_M4=alpha*t**4))
    assert abs(curve[-1]['rho_over_M4']/curve[-2]['rho_over_M4']-2**(-4/3))<2e-14
    print(json.dumps(dict(reduced_Planck_energy_eV=M,continuum=rows,entropy_family=curve,
        observed_comparison=dict(rho_eV4=obs,rho_over_M4=y,photon_seed_T_K=t_SI,photon_radius_Mpc=r_SI/u['Mpc_m'],
          RT=x,S_photon_full=entropy,S_area=area,required_thermal_area_fraction=xi,
          required_continuum_species_at_saturation=17280/(math.pi**2*y)),
        holographic=dict(black_holes=holo,max_fraction_including_Casimir=peak,peak_horizon=math.sqrt(1.5),
          optimized_horizon=result.x,max_fraction_subtracted=math.pi/8,formalism='global AdS5 Schwarzschild thermal states of a 4D CFT at large central charge')),indent=2))
if __name__=='__main__':main()
