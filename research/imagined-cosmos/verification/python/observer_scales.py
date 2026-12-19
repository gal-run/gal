"""Dimensionless hierarchy, finite-age particle horizons and their evolving geometric midpoint."""
import json
from pathlib import Path
from math import sqrt,log10,pi
from scipy.integrate import quad
from scipy.optimize import brentq
import mpmath as mp

def compute(data):
    obs=data['planck'];cons=data['constants']
    c,lp,hc=cons['c_m_s'],cons['lP_m'],cons['hbar_c_eV_m']
    H=obs['H0_km_s_Mpc']*1e3/cons['Mpc_m'];DH=c/H;Om=obs['Omega_m'];Or=obs['Omega_r_approx'];Ov=1-Om-Or
    L=obs['Lambda_lP2']/lp**2
    fourth=(8*pi*lp**2/L)**.25
    def inverse(a):return 1/sqrt(Or+Om*a+Ov*a**4)
    def radius(a):return DH*a*quad(inverse,0.,a,epsabs=2e-13,epsrel=2e-13)[0]
    def record(a):
        r=radius(a);mid=sqrt(lp*r)
        return dict(a=a,particle_radius_Gly=r/(c*31557600*1e9),midpoint_um=mid*1e6,
                midpoint_over_density_length=mid/fourth)
    r=radius(1.);mid=sqrt(lp*r)
    mp.mp.dps=45
    direct=mp.quad(lambda x:1/mp.sqrt(Or+Om*x+Ov*x**4),[0,.001,.1,1])
    assert abs(float(direct)/(r/DH)-1)<1e-11
    de=DH*quad(lambda x:1/sqrt(Ov+Om*x**3+Or*x**4),0.,1.)[0]
    eq=brentq(lambda a:sqrt(lp*radius(a))-fourth,.5,2.,xtol=1e-14)
    times=[record(a) for a in (.01,.1,.5,1,eq,2,5)]
    obsr=[dict(m=m,decades_above_Planck=log10(m/lp),decades_below_horizon=log10(r/m)) for m in (1,1e-10,1e-4,mid)]
    samples={k:dict(radius_m=v,midpoint_um=sqrt(lp*v)*1e6) for k,v in
          {'particle_horizon':r,'Hubble_radius':DH,'future_event_horizon':de,'de_Sitter_curvature_radius':sqrt(3/L)}.items()}
    rho_eV4=(hc/fourth)**4
    assert abs((r*r*L/(8*pi))**.25-mid/fourth)<1e-12
    lab=data['lab']
    return dict(Lambda_lP_squared=obs['Lambda_lP2'],rho_over_planck_density=obs['Lambda_lP2']/(8*pi),
             L_mminus2=L,density_length_um=fourth*1e6,density_fourth_root_meV=hc/fourth*1000,
             rho_eV4=rho_eV4,rho_J_m3=rho_eV4*cons['eV_J']/hc**3,
             particle_radius_m=r,observer_lengths=obsr,horizon_definitions=samples,epochs=times,
             equality_scale_factor=eq,independent_horizon_relative_error=abs(float(direct)/(r/DH)-1),
             lab_observation=lab,
             note='Cosmological constant branch of flat LCDM, fixed 3-component background, approximate relativistic species. Time and observer changes are conditional thought experiments; absolute magnitudes on a linear ruler are a different comparison.')
if __name__=='__main__':print(json.dumps(compute(json.loads(Path('inputs/rolling-measurements.json').read_text())),indent=2))
