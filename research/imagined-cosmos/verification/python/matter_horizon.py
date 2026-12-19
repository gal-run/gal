"""Isolate vacuum Ricci tides near a black hole and calculate the sensitivity of the observed S2 precession."""
from itertools import combinations, product
from math import pi, sqrt
from pathlib import Path
import json
import numpy as np
from scipy.constants import c, parsec, astronomical_unit
from scipy.integrate import solve_ivp
import sympy as sp

ROOT=Path(__file__).resolve().parents[1]
GM_SUN=1.3271244e20  # IAU nominal solar mass parameter in SI units

def derive():
    t,r,q,h=coords=sp.symbols("t r theta phi",real=True)
    mu,la=sp.symbols("mu Lambda",real=True)
    f=1-2*mu/r-la*r**2/3
    g=[-f,1/f,r*r,r*r*sp.sin(q)**2]
    z=sp.Integer(0)
    def metric(a,b):return g[a] if a==b else z
    gamma={}
    for k,i,j in product(range(4),repeat=3):
        gamma[k,i,j]=(sp.diff(metric(k,j),coords[i])+sp.diff(metric(k,i),coords[j])-sp.diff(metric(i,j),coords[k]))/(2*g[k])
    def comp(k,l,i,j):
        return sp.factor(sp.diff(gamma[k,j,l],coords[i])-sp.diff(gamma[k,i,l],coords[j])
                   +sum(gamma[k,i,s]*gamma[s,j,l]-gamma[k,j,s]*gamma[s,i,l] for s in range(4)))
    tides=[sp.factor(-comp(i,0,i,0)/f) for i in (1,2,3)]
    expected=[2*mu/r**3+la/3,-mu/r**3+la/3,-mu/r**3+la/3]
    assert all(sp.simplify(x-y)==0 for x,y in zip(tides,expected))
    ricci=[sp.simplify(sum(comp(i,j,i,j) for i in range(4))/g[j]) for j in range(4)]
    assert ricci==[la]*4
    curvature=sp.simplify(4*sum((comp(i,j,i,j)/g[j])**2 for i,j in combinations(range(4),2)))
    assert sp.simplify(curvature-48*mu**2/r**6-8*la**2/3)==0
    return dict(tidal_eigenvalues=[str(s) for s in expected],R=str(sum(ricci)),
                trace=str(sp.simplify(sum(tides))),Kretschmann=str(curvature),Weyl_squared=str(48*mu**2/r**6))
def peri_shift(eta,eccentricity):
    e=eccentricity
    def rate(phi,v): return [v[1],1-v[0]-eta*(1-e**2)**3/v[0]**3]
    def peri(phi,v):return v[1]
    peri.direction=-1
    sol=solve_ivp(rate,[0,7],[1+e,0.],method='DOP853',rtol=1e-13,atol=2e-15,events=peri,max_step=.09)
    assert sol.success and len(sol.t_events[0])==2
    return sol.t_events[0][-1]-2*pi
def run():
    raw=json.loads((ROOT/"inputs/matter-observations.json").read_text());p=raw["planck"];s=raw["s2"]
    H=p["H0"][0]*1000/(1e6*parsec);B=p["OmegaLambda"][0]*H**2
    masses=[("Sgr A*",s["mass_million"][0]*1e6),("M87*",raw["calibrations"]["M87_mass_billion_solar"][0]*1e9)]
    holes=[]
    for name,m in masses:
        gm=GM_SUN*m;rg=gm/c**2;data=[]
        for k in (2.01,3.,6.,10.,1000.):
            K=gm/(k*rg)**3
            data.append(dict(r_over_rg=k,mass_tide_s_minus2=K,vacuum_to_mass_tide=B/K,
                             epsilon_each_eigenvalue_for_3sigma=B/(sqrt(6)*K),
                             log10_Weyl_to_vacuum_Kretschmann=np.log10(48*(rg/(k*rg)**3)**2/(8*(3*B/c**2)**2/3))))
        holes.append(dict(name=name,mass_solar=m,r_g_m=rg,balance_radius_pc=(gm/B)**(1/3)/parsec,estimates=data))
    gm=masses[0][1]*GM_SUN;e=s["e"][0];a=s["R0_pc"][0]*s["a_mas"][0]/1000*astronomical_unit
    n2=gm/a**3;period=2*pi/sqrt(n2);arc=180/pi*3600
    schwarzschild=6*pi*gm/(a*c**2*(1-e**2));deriv=3*pi*sqrt(1-e**2)
    independent=[]
    for step in (1e-5,3e-6):
        coarse=(peri_shift(step,e)-peri_shift(-step,e))/(2*step)
        fine=(peri_shift(step/2,e)-peri_shift(-step/2,e))/step
        slope=(4*fine-coarse)/3
        assert abs(slope/deriv-1)<2e-8
        independent.append(slope)
    vac=deriv*B/n2
    sig=s["f_SP"][1]*schwarzschild
    sigma_Lambda=3*n2*sig/(c**2*deriv)
    return dict(symbolic_metric=derive(),cosmological_B_per_s2=B,cosmological_lambda_per_m2=3*B/c**2,
                tidal_trace_s_minus2=3*B,
                max_equal_axis_absolute_sigma_for_3sigma_s_minus2=B/sqrt(3),holes=holes,
                s2=dict(a_AU=a/astronomical_unit,e=e,period_year=period/(365.25*86400),
                        GR_precession_arcmin=schwarzschild*arc/60,cosmological_precession_arcsec=vac*arc,
                        reported_precession_scale=s["f_SP"],approx_observed_sigma_arcsec=sig*arc,
                        cosmological_signal_over_observed_sigma=vac/sig,conditional_sigma_Lambda_per_m2=sigma_Lambda,
                        scalar_equivalent_lambda_central_per_m2=(s["f_SP"][0]-1)*sigma_Lambda/s["f_SP"][1],
                        analytic_derivative=deriv,independent_orbital_derivatives=independent),
                caveats="At momentary rest outside the static horizon or for radial boosts, these vacuum tidal eigenvalues have the given form. For any freely falling timelike observer the Ricci trace is unchanged. Imaging calibrates mass only. S2 is a published 14-parameter relativistic precession fit; an actual Lambda posterior requires joint orbital, extended-mass and reference-frame modelling.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
