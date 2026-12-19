"""Beck's electron formula for the vacuum density, two calibrations of the observed value, and a chance count.

Registered in ELECTRON-FORMULA-PROTOCOL.md. Standard library only. The density is computed twice: in SI units with
decimal arithmetic and in natural units with floats.
"""
import json
import math
from decimal import Decimal as D, getcontext
from itertools import combinations_with_replacement
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
getcontext().prec = 40
# CODATA 2022
G, G_REL = D("6.67430e-11"), 2.2e-5          # m^3 kg^-1 s^-2
HBAR, C, E = D("1.054571817e-34"), D("299792458"), D("1.602176634e-19")
M_E_KG, ALPHA = D("9.1093837139e-31"), D("7.2973525643e-3")
MASSES_MEV = dict(electron=0.51099895069, muon=105.6583755, pion=139.57039, proton=938.27208943)
MPC = D("3.0856775814913673e22")             # metres
PI = D("3.14159265358979323846264338327950288")
GEV = E*D("1e9")                             # joules


def beck_si():
    """Energy density in GeV per cubic metre: (1/8 pi) G (m_e/alpha)^6 c^4 / hbar^4."""
    joules = G*(M_E_KG/ALPHA)**6*C**4/HBAR**4/(8*PI)
    return joules/GEV


def planck_mass_mev():
    return float((HBAR*C/G).sqrt()*C**2/E/D("1e6"))   # sqrt(hbar c / G) c^2, unreduced


def mev4_to_gev_m3(x):
    hbar_c = float(HBAR*C/E/D("1e6"))                 # MeV metres
    return x/hbar_c**3/1e3


def beck_natural():
    m = MASSES_MEV["electron"]/float(ALPHA)
    return mev4_to_gev_m3(m**6/planck_mass_mev()**2/(8*math.pi))


def critical(h0_km_s_mpc):
    h = D(h0_km_s_mpc)*1000/MPC                       # 1/s
    return float(3*h*h/(8*PI*G)*C**2/GEV)             # GeV per cubic metre


def calibrations():
    rc = critical("67.36"); planck = 0.6847*rc
    planck_sigma = planck*(0.0073/0.6847 + 2*0.54/67.36)                 # linear sum: strongly correlated
    rc2 = critical("73.4"); ladder = (1-0.334)*rc2
    ladder_sigma = ladder*math.hypot(0.018/(1-0.334), 2*1.1/73.4)        # quadrature
    return dict(planck_2018=dict(density=planck, sigma=planck_sigma, source="arXiv:1807.06209, base LCDM TT,TE,EE+lowE+lensing"),
                pantheon_plus_sh0es=dict(density=ladder, sigma=ladder_sigma, source="arXiv:2202.04077, flat LCDM"))


PREFACTORS = {"1": 1.0, "2": 2.0, "1/2": 0.5, "pi": math.pi, "1/pi": 1/math.pi, "2pi": 2*math.pi, "1/(2pi)": 1/(2*math.pi),
              "4pi": 4*math.pi, "1/(4pi)": 1/(4*math.pi), "8pi": 8*math.pi, "1/(8pi)": 1/(8*math.pi)}


def language():
    """ln of the density (GeV/m^3) of every member, by log sums, with a label."""
    scale = math.log(mev4_to_gev_m3(1.0)) - 2*math.log(planck_mass_mev())
    names = list(MASSES_MEV)
    members = []
    for i, j in combinations_with_replacement(range(len(names)), 2):
        for a in range(6, -1, -1):
            b = 6-a
            if i == j and b:      # a single mass appears once, as m^6
                continue
            if i != j and (a == 0 or b == 0):
                continue          # those are the single-mass members
            masses = a*math.log(MASSES_MEV[names[i]]) + b*math.log(MASSES_MEV[names[j]])
            for k in range(-8, 9):
                for label, p in PREFACTORS.items():
                    members.append((scale + masses + k*math.log(float(ALPHA)) + math.log(p),
                                    dict(prefactor=label, alpha_power=k, masses={names[i]: a} if i == j else {names[i]: a, names[j]: b})))
    return members


def count(members, target, sigma, beck):
    """Members strictly closer to the target than Beck's (which is therefore not counted), and members inside two sigma."""
    distance = abs(math.log(beck/target))
    closer = sorted(((abs(v - math.log(target)), m) for v, m in members if abs(v - math.log(target)) < distance*(1 - 1e-8)), key=lambda t: t[0])
    band = [m for v, m in members if abs(math.exp(v) - target) <= 2*sigma]
    single = lambda rows: sum(len(m["masses"]) == 1 for m in rows)
    return dict(beck_distance_in_ln=distance, closer_than_beck=len(closer), closer_than_beck_single_mass=single([m for _, m in closer]),
                inside_two_sigma=len(band), inside_two_sigma_single_mass=single(band), beck_rank=1 + len(closer),
                closest_five=[dict(m, ln_distance=d) for d, m in closer[:5]])


def run():
    si, natural = float(beck_si()), beck_natural()
    assert abs(si/natural - 1) < 1e-9, (si, natural)
    members = language()
    beck_member = [v for v, m in members if m == dict(prefactor="1/(8pi)", alpha_power=-6, masses={"electron": 6})]
    assert len(beck_member) == 1 and abs(math.exp(beck_member[0])/si - 1) < 1e-9
    assert len({json.dumps(m, sort_keys=True) for _, m in members}) == len(members)
    obs = calibrations()
    out = dict(formula="rho = (1/8 pi) G (m_e/alpha)^6 c^4 / hbar^4", density_gev_per_m3=si, density_natural_units_route=natural,
               theory_sigma=si*G_REL, language_size=len(members), single_mass_members=sum(len(m["masses"]) == 1 for _, m in members), calibrations={})
    exceeded = 0
    for name, o in obs.items():
        sigma = math.hypot(o["sigma"], si*G_REL)
        z = (si - o["density"])/sigma
        exceeded += abs(z) > 5
        c = count(members, o["density"], o["sigma"], si)
        out["calibrations"][name] = dict(o, z=z, ratio=si/o["density"], chance_count=c)
    out["verdict"] = {2: "excluded", 1: "excluded on one calibration", 0: "not excluded"}[exceeded]
    out["registered_expectation_met"] = all(c["chance_count"]["closer_than_beck"] >= 4 for c in out["calibrations"].values())
    (ROOT/"results/electron-formula.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    run()
