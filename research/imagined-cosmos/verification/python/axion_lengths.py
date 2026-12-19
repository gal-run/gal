"""Relate human logarithmic distance, the particle horizon, curvature, and the vacuum energy length in SI."""
import json, math
from scipy.integrate import quad
from axion_qcd import inputs

def main():
    p=inputs()
    c=299792458.;hbar=6.62607015e-34/(2*math.pi);G=6.67430e-11
    eV=1.602176634e-19;Mpc=3.085677581491367e22
    H=p['H0_km_s_Mpc']*1000/Mpc; om=p['omega_m'];r=p['omega_r_test'];ol=1-om-r
    # Flat radiation + dust + Lambda; fixed effective radiation omits massive-neutrino transitions.
    i,err=quad(lambda a:1/math.sqrt(r+om*a+ol*a**4),0,1,epsabs=1e-12)
    j,err2=quad(lambda y:math.exp(-y)/math.sqrt(r+om*math.exp(-y)+ol*math.exp(-4*y)),0,120,epsabs=1e-12)
    assert abs(i-j)<2e-12
    R=c/H*i;lp=math.sqrt(hbar*G/c**3);La=3*ol*(H/c)**2
    energy=La*c**4/(8*math.pi*G); reduced=(hbar*c/energy)**.25
    ds=math.sqrt(3/La); alt=(8*math.pi/3)**.25*math.sqrt(lp*ds)
    assert abs(alt/reduced-1)<1e-14
    rho_nat=energy/eV*(hbar*c/eV)**3
    assert abs(rho_nat/p['observed_density_eV4']-1)<.005
    print(json.dumps(dict(assumptions='one metre, flat FLRW benchmark, present comoving particle horizon, conventional Planck units',
                planck_m=lp,horizon_m=R,horizon_Glyr=R/(31557600*c*1e9),hubble_m=c/H,de_sitter_m=ds,
                decades_down=math.log10(1/lp),decades_up=math.log10(R),middle_m=math.sqrt(lp*R),
                vacuum_length_m=reduced,Lambda_m_minus2=La,Lambda_times_planck_length_squared=La*lp**2,
                cosmological_to_planck_energy_density=La*lp**2/(8*math.pi),density_J_per_m3=energy,
                density_eV4=rho_nat,relative_length_crosscheck=abs(alt/reduced-1),
                independent_horizon_integrals=[i,j],torsion_balance_minimum_separation_um=52,
                experimental_unit_strength_Yukawa_range_95pct_upper_um=38.6),indent=2))
if __name__=='__main__':main()
