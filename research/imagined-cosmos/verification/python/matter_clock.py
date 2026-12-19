"""Mass-calibrated phases and two canonical scalar cosmologies with exact matching moments."""
from fractions import Fraction
from math import comb
from pathlib import Path
import json

import numpy as np
import sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT/"inputs/matter-clock.json").read_text())
MODEL, OBS, UNITS = (CONFIG[k] for k in ("synthetic", "observed", "units"))
S = sp.Rational(MODEL["s"])
M = sp.Rational(MODEL["omega_m"])
s, om = float(S), float(M)
y = sp.Symbol("y")
r = 1+S*y
b = y**3*(1-y)**4
j = r**3*sp.diff(b,y)/6
kernel = sp.diff(j,y)
phase_primitive = (r*sp.diff(b,y)+2*S*b)/6


def history(epsilon):
    """Return the interval polynomials in y=z/s, using exact input coefficients."""
    u = sp.Poly(1-sp.Rational(MODEL["slope"])*S*y+epsilon*kernel,y)
    u_z = u.diff().mul_ground(1/S)
    a = sp.Poly(r,y)
    density = 1-M*a**3*u**2
    slope = -2*u_z-3*M*a**2*u**3
    potential = 6*u*density-a*slope
    return u, density, slope, potential


def bernstein(poly):
    """Exact power-to-Bernstein conversion on [0,1]; basis weights sum to one."""
    degree = poly.degree()
    return [sum(poly.nth(i)*sp.Rational(comb(k,i),comb(degree,i)) for i in range(k+1))
            for k in range(degree+1)]


def functions(epsilon):
    p = history(epsilon)[0]
    return [sp.lambdify(y,q.as_expr(),modules="numpy",cse=True)
            for q in (p,p.diff().mul_ground(1/S),p.diff((0,2)).mul_ground(1/S**2))]


def replay_background(epsilon):
    polynomials = history(epsilon)
    bounds = {}
    for name,polynomial in zip(("U","density_numerator","density_derivative_numerator","potential_numerator"),polynomials):
        coefficients=bernstein(polynomial)
        assert min(coefficients)>0, (name,min(coefficients),epsilon)
        bounds[name]=dict(degree=polynomial.degree(),lower=str(min(coefficients)),
                          lower_decimal=float(min(coefficients)),upper_decimal=float(max(coefficients)))
    u,du,ddu=functions(epsilon)
    def quantities(z):
        a=1+z
        v, v1, v2=u(z/s),du(z/s),ddu(z/s)
        den=v**-2-om*a**3
        der=-2*v1/v**3-3*om*a*a
        d2=6*v1*v1/v**4-2*v2/v**3-6*om*a
        phi_z=v*np.sqrt(der/a)
        potential=3*den-a*der/2
        dv_dphi=(2.5*der-a*d2/2)/phi_z
        return phi_z,potential,dv_dphi
    photon=quad(lambda z:u(z/s),0,s,epsabs=1e-14)[0]
    phase=quad(lambda z:u(z/s)/(1+z)**2,0,s,epsabs=1e-14)[0]
    shape = solve_ivp(lambda z,h:[quantities(z)[0]],(0,s),[0.],method="DOP853",
                      max_step=s/70,atol=3e-14,rtol=3e-13,dense_output=True)
    knots=np.linspace(0,s,1201)
    phi=shape.sol(knots)[0]
    _,v,dv=quantities(knots)
    assert np.all(np.diff(phi)>0)
    pot=CubicHermiteSpline(phi,v,dv)
    # Independent forward equations of flat GR in proper time. The solver receives a
    # canonical scalar potential V(phi), initial data, and dust. H(z) is never its input.
    def hubble(n,f,p):
        return np.sqrt(om*np.exp(-3*n)+(p*p/2+pot(f))/3)
    def rhs(t,state):
        n,f,p,light,phase_path=state
        h=hubble(n,f,p)
        return [h,p,-3*h*p-pot(f,1),-np.exp(-n),-np.exp(n)]
    def reach(t,state): return -state[0]-np.log1p(s)
    reach.terminal=True
    initial=[0.,0.,-np.sqrt(-2*du(0)-3*om),0.,0.]
    forward=solve_ivp(rhs,(0,-1),initial,events=reach,method="DOP853",
                      atol=2e-13,rtol=2e-12,max_step=.001,dense_output=True)
    assert forward.success and len(forward.t_events[0])==1
    end=forward.y_events[0][0]
    errors=[]
    for z in np.linspace(0,s,201):
        if z==0: t=0.
        elif z==s: t=forward.t[-1]
        else: t=brentq(lambda t:forward.sol(t)[0]+np.log1p(z),forward.t[-1],0,xtol=1e-14)
        n,f,p=forward.sol(t)[:3]
        errors.append(abs(hubble(n,f,p)-1/u(z/s)))
    # Compare the two exact path integrals independently of the KG replay using
    # high precision essentially at arbitrary numerical accuracy.
    analytic_photon=float(S-sp.Rational(MODEL["slope"])*S**2/2)
    a=sp.Rational(MODEL["slope"])
    analytic_phase=float((1+a)*S/(1+S)-a*sp.log(1+S))
    assert max(abs(photon-analytic_photon),abs(phase-analytic_phase))<1e-11
    assert max(errors)<1e-7 and max(abs(end[3]-photon),abs(end[4]-phase))<1e-9
    idx=OBS["chronometer"]
    h_cc=MODEL["H0_km_s_Mpc"]/u(idx["z"]/s)
    drift_z=float(sp.Rational(MODEL["drift_y"]))*s
    hubble_s=MODEL["H0_km_s_Mpc"]*1000/UNITS["mpc_m"]
    span_seconds=MODEL["drift_years"]*UNITS["julian_year_s"]
    dv=100*UNITS["c_m_s"]*hubble_s*span_seconds*(1-1/(u(drift_z/s)*(1+drift_z)))
    return dict(epsilon=str(epsilon),q_now=float(-1-du(0)),q_at_source=float(-1-(1+s)*du(1)/u(1)),
        u_at_source=float(u(1)),H0_times_photon_integral=photon,H0_times_phase_integral=phase,
        scalar_energy_certificates=bounds,canonical_replay=dict(max_hubble_error=max(errors),
        photon_error=abs(end[3]-photon),phase_error=abs(end[4]-phase)),
        z_chronometer=idx["z"],predicted_H_km_s_Mpc=h_cc,
        chronometer_residual_sigma={n:(h_cc-idx[n]["H"])/idx[n]["sigma"] for n in ("BC03","MaStro")},
        drift_z=drift_z,drift_cm_s_per_20_years=dv)


def neutrino(path):
    hubble_s=MODEL["H0_km_s_Mpc"]*1000/UNITS["mpc_m"]
    tev=OBS["icecube"]["energy_mode_TeV"]
    dm2=OBS["kamland"]["dm2_eV2"]
    phi=(dm2/(2*tev*1e12))*path/(hubble_s*UNITS["hbar_eV_s"])
    energies=OBS["icecube"]["energy_90_TeV"]
    return dict(phase_radians=phi,cycles=phi/(2*np.pi),fractional_energy_for_one_radian=1/phi,
        energy_for_one_radian_eV=tev*1e12/phi,
        phase_cycles_across_published_event_energy_interval=phi*tev*(1/energies[0]-1/energies[1])/(2*np.pi),
        splitting_for_one_radian_eV2=dm2/phi,
        laboratory_fractional_stat_plus_sys=np.hypot(OBS["kamland"]["upper_stat_eV2"],OBS["kamland"]["systematic_eV2"])/dm2)


if __name__=="__main__":
    assert sp.simplify(sp.diff(phase_primitive,y)-kernel/r**2)==0
    assert all(v.subs(y,i)==0 for v in (j,kernel,phase_primitive) for i in (0,1))
    assert sp.diff(kernel,y).subs(y,0)==1
    rows=[replay_background(sp.Rational(t)) for t in MODEL["epsilon"]]
    assert rows[0]["q_now"]<0<rows[1]["q_now"]
    assert abs(rows[0]["H0_times_phase_integral"]-rows[1]["H0_times_phase_integral"])<1e-13
    shift=abs(rows[0]["drift_cm_s_per_20_years"]-rows[1]["drift_cm_s_per_20_years"])
    print(json.dumps(dict(backgrounds=rows,neutrino=neutrino(rows[0]["H0_times_phase_integral"]),
        separation=dict(drift_cm_s_per_20_years=shift,ideal_three_sigma_error_cm_s=shift/3,
        ideal_chronometer_sigma_km_s_Mpc=abs(rows[0]["predicted_H_km_s_Mpc"]-rows[1]["predicted_H_km_s_Mpc"])/3)),
        indent=2,allow_nan=False))
