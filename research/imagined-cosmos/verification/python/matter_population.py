"""Integrate one scalar's universal exterior Weyl trace over a population of isolated holes."""
from math import pi,sqrt
from pathlib import Path
import json
import numpy as np
from scipy.constants import c,G,hbar,parsec
from scipy.integrate import quad
from matter_horizon import GM_SUN

ROOT=Path(__file__).resolve().parents[1]
def run():
    obs=json.loads((ROOT/"inputs/matter-observations.json").read_text())
    p=obs["planck"];omega=p["OmegaLambda"][0];budget=1-omega
    H=p["H0"][0]*1000/(1e6*parsec);LP2=hbar*G/c**3;L=3*omega*H**2/c**2
    matter=3*H*H/(8*pi*G)*budget
    crossover=(LP2*48/(3**6*360*pi*4*L))**.25
    masses=[("one Planck radius (outside controlled regime)",sqrt(LP2)),
            ("local crossover",crossover),("Sgr A*",obs["s2"]["mass_million"][0]*1e6*GM_SUN/c**2),
            ("M87*",obs["calibrations"]["M87_mass_billion_solar"][0]*1e9*GM_SUN/c**2)]
    rows=[]
    for name,g in masses:
        mass=c*c*g/G;number=matter/mass
        vacuole=(3*mass/(4*pi*matter))**(1/3);cut=2*g
        exact=8*LP2/(45*8*g)
        # Integrate in units of r_cut, retaining the physical Jacobian and local curvature.
        curve=lambda u:4*pi*cut**3*u**2*(LP2/(360*pi)*48*g**2/(cut*u)**6)
        integral=quad(lambda v:curve(1/v)/(v*v)/exact,0,1,epsabs=1e-13)[0]*exact
        assert abs(integral/exact-1)<3e-14
        ratio=number*integral/(4*L)
        independent=budget/omega/(1440*pi)*LP2/g**2
        assert abs(ratio/independent-1)<1e-13
        rows.append(dict(name=name,mass_kg=mass,rg_m=g,vacuole_m=vacuole,physical_number_density_per_m3=number,
             integral_length_m=exact,external_finite_cell_fraction=1-(cut/vacuole)**3,
             missing_outer_fraction=(cut/vacuole)**3,magnitude_over_cosmic_Ricci=ratio))
    # Independently aggregate a mass-fraction mixture and compare with its analytic minimum-radius bound.
    primes=np.array([2,3,5,7,11],float);f=primes/primes.sum()
    ratios=[]
    for spread in (1.,3.,9.):
        radii=crossover*np.geomspace(1,10**spread,len(f))
        raw=sum(fi*matter/(c**2*g/G)*LP2/(45*g) for fi,g in zip(f,radii))/(4*L)
        bound=budget/omega/(1440*pi)*LP2/min(radii)**2
        assert raw<=bound*(1+1e-14)
        ratios.append(dict(decades=spread,direct=raw,upper=bound))
    return dict(exterior_trace_sign="negative Ricci correction for one real conformal scalar",
       volume="Invariant four-volume per unit static-coordinate time in isolated Schwarzschild exteriors; it also agrees with proper volume on the standard flat Painleve-Gullstrand slice. The flat FLRW matter density fixes the population budget.",
       omega_budget=budget,omega_reference=omega,inner_cutoff_over_rg=2,
       required_minimum_rg_over_Planck_length_for_unit_upper_bound=sqrt(budget/(1440*pi*omega)),
       rows=rows,mass_mixtures=ratios,comoving_number_redshift_power=3,
       caveat="A conditional bound on an exterior trace contribution. Interior stress, other fields, evaporation, cosmological junction dynamics and the full nonlinear averaged expansion have not been calculated here.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
