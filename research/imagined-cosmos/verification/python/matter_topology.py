"""Topological stress of one conformal scalar on a cubic spatial torus, with independent regulators."""
import json
from math import exp, log10, pi, sqrt
from pathlib import Path
import numpy as np
from scipy.constants import c,G,hbar,parsec
from scipy.integrate import quad

ROOT=Path(__file__).resolve().parents[1]
def ewald(twisted):
    h=.5 if twisted else 0.;ns=np.arange(-12,13,dtype=float)
    signs=np.where(ns.astype(int)%2,-1.,1.) if twisted else np.ones_like(ns)
    def hi(u):
        one=np.exp(-pi*u*ns**2)@signs
        return u*(one**3-1.)
    def dual(u):
        one=np.exp(-pi*u*(ns-h)**2).sum()
        return u**(-1.5)*(one**3-(not twisted))
    # Schwinger s=2 with t=pi*u. At zero twist the dual zero mode integrates to 2.
    z=pi**2*(quad(hi,1,25,epsabs=1e-14)[0]+quad(dual,1,110,epsabs=1e-14)[0]-.5+(0 if twisted else 2))
    return -z/(2*pi**2)
def modes(twisted):
    # Vacuum energy per unit volume computed directly in momentum space, subtracting infinite space.
    eps=np.array([.39,.43,.47,.51,.55,.59,.63,.67])
    out=[]
    for e in eps:
        n=int(np.ceil(44/e));q=np.arange(-n,n+1)+(.5 if twisted else 0.)
        yz=q[:,None]**2+q[None,:]**2
        val=np.longdouble(0.)
        for x in q:
            rad=np.sqrt(x*x+yz);val+=(rad*np.exp(-e*rad)).sum(dtype=np.longdouble)
        out.append(float(pi*(val-24*np.longdouble(pi)/np.longdouble(e)**4)))
    coeff=np.polynomial.polynomial.polyfit(eps**2,out,4)
    return float(coeff[0]),list(map(float,out))
def run():
    x=json.loads((ROOT/"inputs/matter-observations.json").read_text());p=x["planck"];H=p["H0"][0]*1000/(1e6*parsec)
    rho=3*p["OmegaLambda"][0]*H**2*c**2/(8*pi*G);chi=p["rstar_Mpc"][0]/(p["theta100"][0]/100)
    side=2*x["calibrations"]["torus_Ri_over_chirec"]*chi
    results=[]
    for tw in (False,True):
        C=ewald(tw);other,raw=modes(tw);assert abs(C-other)<2e-7,(C,other)
        L=(abs(C)*hbar*c/rho)**.25;rhomax=abs(C)*hbar*c/(side*1e6*parsec)**4
        results.append(dict(twist="antiperiodic along all axes" if tw else "periodic",rho_coefficient=C,independent_mode_limit=other,
                            mode_sequence=raw,absolute_density_matching_length_m=L,max_absolute_density_J_m3=rhomax,
                            max_fraction_of_benchmark=rhomax/rho,log10_fraction=log10(rhomax/rho),
                            pressure_over_density=1/3))
    return dict(assumptions="One real massless conformally coupled scalar in the conformal vacuum, fixed comoving cubic side, periodic zero mode defined by zero-mass ground-state limit. Common local curvature stress subtracted.",
                chi_rec_Mpc=chi,cubic_side_lower_Mpc=side,benchmark_density_J_m3=rho,results=results)
if __name__=="__main__":print(json.dumps(run(),indent=2))
