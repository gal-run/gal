#!/usr/bin/env python3
"""The diffusion estimate of Perez and Sudarsky (arXiv:1711.05183), evaluated step by step.

Registered in DIFFUSION-ESTIMATE-PROTOCOL.md. Units: GeV with hbar = c = 1; Lambda in GeV^2, for alpha = 1.

    Lambda = (16 N / m_p^5) * integral dT  T^4 Delta(T) F(T) / (3 c_s^2 sqrt(8 pi eps / 3)),
    F(T) = sum_i |s_i| g_i m_i(T)^2 I_flux(m_i/T),   Delta = (e - 3p)/T^4,   eps = e/T^4.

Usage: python3 diffusion_estimate.py <standardmodel.dat> <result.json>
"""
import hashlib
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import scipy
from scipy import integrate

TABLE_SHA256 = "457f9beba66f4e4442d012e37eb30506ed018cfada609017e101d691243e64e3"
M_P = 1.220890e19                                   # Planck mass, GeV
HBARC, MPC, C_LIGHT = 1.973269804e-16, 3.0856775814913673e22, 299792458.0     # GeV m, m, m/s
OMEGA_L, H0 = 0.6847, 67.36                         # Planck 2018
LAMBDA_OBS_M2 = 3 * OMEGA_L * (H0 * 1e3 / MPC / C_LIGHT) ** 2                 # 1/m^2
LAMBDA_OBS = LAMBDA_OBS_M2 * HBARC ** 2                                       # GeV^2
# name: (mass in GeV, states, spin in units of hbar, +1 Fermi-Dirac or -1 Bose-Einstein)
SPECIES = {"t": (172.57, 12, 0.5, 1), "b": (4.18, 12, 0.5, 1), "c": (1.27, 12, 0.5, 1), "tau": (1.777, 4, 0.5, 1),
           "W": (80.369, 6, 1.0, -1), "Z": (91.188, 3, 1.0, -1), "H": (125.20, 1, 0.0, -1)}
FRICTION_ALL = ("t", "b", "c", "tau", "W", "Z")
TRACE_ALL = FRICTION_ALL + ("H",)
T_LOW = 1.0                                         # GeV, lower end of every integral
T_CROSSOVER = 159.5                                 # GeV, lattice
QUAD = {"pieces": 0, "warnings": 0, "messages": [], "largest_relative_error_estimate": 0.0}


def _panel(a, b, n=128):
    x, w = np.polynomial.legendre.leggauss(n)
    return 0.5 * (b - a) * x + 0.5 * (b + a), 0.5 * (b - a) * w


_W, _WT = (np.concatenate(pair) for pair in zip(_panel(0.0, 1.0), _panel(1.0, 8.0)))


def thermal(y, sign):
    """I_trace = int x^2 dx / (E (e^E + sign)) and I_flux = int x^3 dx / (E (e^E + sign)), E = sqrt(x^2 + y^2).

    With E = y + w^2 both integrands are smooth; the factor e^(-y) is taken out of the sum."""
    w2 = _W * _W
    den = np.exp(w2) + math.exp(-y) if sign > 0 else np.expm1(w2) - math.expm1(-y)
    trace = math.exp(-y) * float(np.sum(_WT * 2.0 * w2 * np.sqrt(w2 + 2.0 * y) / den))
    flux = math.exp(-y) * float(np.sum(_WT * 2.0 * _W * w2 * (w2 + 2.0 * y) / den))
    return trace, flux


class Ideal:
    """Radiation with a constant number of states: e/T^4 = pi^2 g/30, c_s^2 = 1/3, and no trace of its own."""

    def __init__(self, g):
        self.eps = math.pi ** 2 * g / 30.0

    def at(self, T):
        return None, self.eps, 1.0 / 3.0


class Table:
    """The tabulated equation of state: columns T/MeV, p/T^4, e/T^4, s/T^3, c/T^3, w, c_s^2, ... Linear in T."""

    def __init__(self, text, held=False):
        rows = np.array([[float(v) for v in line.split()] for line in text.splitlines()
                         if line.strip() and not line.startswith("#")])
        self.T = rows[:, 0] / 1000.0
        self.delta, self.eps, self.cs2 = rows[:, 2] - 3.0 * rows[:, 1], rows[:, 2], rows[:, 6]
        # The registered split point "125.7 GeV" is the table row at 125.667 GeV (amendment 1).
        self.T_split = float(self.T[np.argmin(np.abs(self.T - 125.7))])
        assert abs(self.T_split - 125.66667) < 1e-4
        self.gaps = [(float(a), float(b)) for a, b in zip(self.T[:-1], self.T[1:]) if 100.0 < a < 300.0 and b - a > 10.0]
        self.held = held

    def at(self, T):
        delta = float(np.interp(max(T, self.T_split) if self.held else T, self.T, self.delta))
        return delta, float(np.interp(T, self.T, self.eps)), float(np.interp(T, self.T, self.cs2))


def integrand(T, Tc, q, masses, trace_species, friction_species, eos, norm, letter=False):
    """d Lambda / dT for alpha = 1, in GeV. `letter` switches to the letter's massless factors (its eqs. 8 and 12)."""
    f2 = (1.0 - (T / Tc) ** 2) ** q if T < Tc else 0.0
    gas, friction = 0.0, 0.0
    for name in dict.fromkeys(trace_species + friction_species):
        _, g, spin, sign = SPECIES[name]
        m2 = masses[name] ** 2 * f2
        y = math.sqrt(m2) / T
        trace, flux = (math.pi ** 2 / 12.0, math.pi ** 2 / 6.0) if letter else thermal(y, sign)
        if name in trace_species:
            gas += g * y * y * trace / (2.0 * math.pi ** 2)
        if name in friction_species:
            friction += spin * g * m2 * flux
    tabulated, eps, cs2 = eos.at(T)
    delta = gas if tabulated is None else tabulated
    return 16.0 * norm / M_P ** 5 * T ** 4 * delta * friction / (3.0 * cs2 * math.sqrt(8.0 * math.pi * eps / 3.0))


def pieces(lo, hi, nodes, **kw):
    """Integral of the integrand from lo to hi as a list of (start, end, value, error estimate). The pieces end at
    the rows of the table, where the interpolated functions have kinks, and at every 2 GeV."""
    cuts = sorted({float(lo), float(hi), *(float(t) for t in nodes if lo < t < hi),
                   *(float(t) for t in np.arange(math.ceil(lo), hi, 2.0) if lo < t < hi)})
    out = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            value, error = integrate.quad(integrand, a, b, args=tuple(kw.values()), epsabs=0.0, epsrel=1e-10, limit=200)
        QUAD["pieces"] += 1
        QUAD["warnings"] += len(caught)
        QUAD["messages"] = sorted(set(QUAD["messages"]) | {str(w.message)[:120] for w in caught})[:10]
        out.append((a, b, value, error))
    return out


def total(lo, hi, nodes, **kw):
    parts = pieces(lo, hi, nodes, **kw)
    value = math.fsum(p[2] for p in parts)
    QUAD["largest_relative_error_estimate"] = max(QUAD["largest_relative_error_estimate"],
                                                  math.fsum(p[3] for p in parts) / abs(value))
    return value


def wording(alpha_fit):
    if 0.1 <= alpha_fit <= 10.0:
        return "the estimate holds"
    if 0.01 <= alpha_fit < 0.1 or 10.0 < alpha_fit <= 100.0:
        return "strained"
    return "the coincidence is lost"


def letter_cut(mt, Tew):
    """x_end = T_end/T_ew of the letter's cut 2 m_t(T_end) = T_end, and its epsilon."""
    x = math.sqrt(4.0 * mt ** 2 / (Tew ** 2 + 4.0 * mt ** 2))
    return x, 8.0 / 35.0 - x ** 3 + 1.2 * x ** 5 - 3.0 / 7.0 * x ** 7


def run(table_path, out_path):
    raw = Path(table_path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == TABLE_SHA256, "equation-of-state table differs from the registered file"
    text = raw.decode("ascii")
    table, table_held = Table(text), Table(text, held=True)
    nodes = table.T
    pdg = {name: values[0] for name, values in SPECIES.items()}
    letter_masses = dict(pdg, t=173.0)
    result = dict(
        table_sha256=TABLE_SHA256, table_rows=int(nodes.size), table_gaps=table.gaps, table_split=table.T_split,
        lambda_obs_per_m2=LAMBDA_OBS_M2, lambda_obs_gev2=LAMBDA_OBS, planck_mass_gev=M_P,
        versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__),
        species={k: dict(mass=v[0], states=v[1], spin=v[2], statistics="Fermi-Dirac" if v[3] > 0 else "Bose-Einstein")
                 for k, v in SPECIES.items()})

    def save():                                     # after every number, so a later fault loses nothing
        result["quadrature"] = dict(QUAD)
        Path(out_path).write_text(json.dumps(result, indent=1) + "\n")

    def args(Tc, q, masses, trace_species, friction_species, eos, norm, letter=False):   # order of integrand()
        return dict(Tc=Tc, q=q, masses=masses, trace_species=trace_species, friction_species=friction_species,
                    eos=eos, norm=norm, letter=letter)

    steps = result["steps"] = []

    def add(number, label, value, **extra):
        ratio = value / LAMBDA_OBS
        row = dict(step=number, label=label, lambda_gev2=value, lambda_over_alpha_lambda_obs=ratio, alpha_fit=1.0 / ratio,
                   wording=wording(1.0 / ratio), **extra)
        if steps:
            row["factor_over_previous_step"] = ratio / steps[-1]["lambda_over_alpha_lambda_obs"]
        steps.append(row)
        save()

    # Step 0: the letter's closed form, and the same number from the integrator given the letter's approximations.
    x_end, eps_cut = letter_cut(173.0, 100.0)
    closed = 16.0 * math.sqrt(5.0 * math.pi ** 3 / 100.0) * 173.0 ** 4 * 100.0 ** 3 / M_P ** 5 * eps_cut
    by_integrator = total(x_end * 100.0, 100.0, (), **args(100.0, 1.0, letter_masses, ("t",), ("t",), Ideal(100.0),
                                                           4.0 * math.pi, letter=True))
    add(0, "the letter's closed form with its cut, times 1.07 for the gauge bosons", 1.07 * closed,
        top_only_over_lambda_obs=closed / LAMBDA_OBS, x_end=x_end, epsilon=eps_cut,
        integrator_over_closed_form=by_integrator / closed,
        reproduced=bool(4.0 / 1.5 <= 1.07 * closed / LAMBDA_OBS <= 4.0 * 1.5))
    # Step 1: no cut, exact Fermi-Dirac factors, the letter's other inputs; the top quark alone.
    add(1, "no cut, exact thermal factors, T_ew = 100 GeV",
        total(T_LOW, 100.0, (), **args(100.0, 1.0, letter_masses, ("t",), ("t",), Ideal(100.0), 4.0 * math.pi)),
        factor_over_step_0_top_only=None)
    steps[1]["factor_over_step_0_top_only"] = (steps[1]["lambda_over_alpha_lambda_obs"]
                                               / steps[0]["top_only_over_lambda_obs"])
    # Step 2: the measured crossover temperature.
    add(2, "T_ew = 159.5 GeV",
        total(T_LOW, T_CROSSOVER, (), **args(T_CROSSOVER, 1.0, pdg, ("t",), ("t",), Ideal(106.75), 4.0 * math.pi)))
    # Step 3: all massive standard-model particles as an ideal gas.
    add(3, "all massive standard-model particles",
        total(T_LOW, T_CROSSOVER, (), **args(T_CROSSOVER, 1.0, pdg, TRACE_ALL, FRICTION_ALL, Ideal(106.75),
                                             4.0 * math.pi)))
    # Step 4: curvature and expansion from the tabulated equation of state.
    central = args(T_CROSSOVER, 1.0, pdg, (), FRICTION_ALL, table, 4.0 * math.pi)
    add(4, "tabulated equation of state", total(T_LOW, T_CROSSOVER, nodes, **central))
    # Step 5: normalized spin average.
    central["norm"] = 1.0
    parts = pieces(T_LOW, T_CROSSOVER, nodes, **central)
    add(5, "normalized spin average: the complete evaluation", math.fsum(p[2] for p in parts))

    # Uncertainty of step 5.
    grid = result["grid"] = []
    for Tc in (159.5, 158.0, 161.0):
        for q in (1.0, 0.8, 1.2):
            for held in (False, True):
                for mt in (172.57, 162.5):
                    value = total(T_LOW, Tc, nodes, **args(Tc, q, dict(pdg, t=mt), (), FRICTION_ALL,
                                                           table_held if held else table, 1.0))
                    grid.append(dict(T_c=Tc, q=q, delta_held_below_split=held, m_t=mt,
                                     lambda_over_alpha_lambda_obs=value / LAMBDA_OBS, alpha_fit=LAMBDA_OBS / value))
                    save()
    fits = [row["alpha_fit"] for row in grid]
    assert abs(grid[0]["alpha_fit"] / steps[5]["alpha_fit"] - 1.0) < 1e-12
    result.update(alpha_fit_central=steps[5]["alpha_fit"], alpha_fit_min=min(fits), alpha_fit_max=max(fits),
                  wordings_over_the_grid=sorted({wording(a) for a in fits}),
                  verdict=steps[5]["wording"], verdict_with_the_letters_normalization=steps[4]["wording"])
    save()

    # Where the integral of step 5 comes from.
    whole = steps[5]["lambda_gev2"]
    T_end = letter_cut(pdg["t"], T_CROSSOVER)[0] * T_CROSSOVER
    result["shares"] = dict(T_end=T_end, T_split=table.T_split,
                            above_the_letters_cut=total(T_end, T_CROSSOVER, nodes, **central) / whole,
                            between_cut_and_split=total(table.T_split, T_end, nodes, **central) / whole,
                            below_split=total(T_LOW, table.T_split, nodes, **central) / whole)
    running, quantiles = 0.0, {}
    for a, b, v, _ in reversed(parts):              # from the crossover downwards
        for level in (0.1, 0.5, 0.9):
            if level not in quantiles and running + v >= level * whole:
                quantiles[level] = b - (b - a) * (level * whole - running) / v
        running += v
    result["temperature_above_which_the_share_is"] = {str(k): v for k, v in quantiles.items()}
    result["share_by_species"] = {
        name: total(T_LOW, T_CROSSOVER, nodes, **dict(central, friction_species=(name,))) / whole
        for name in FRICTION_ALL}
    result["table_at"] = [dict(T=T, delta=table.at(T)[0], eps=table.at(T)[1], cs2=table.at(T)[2])
                          for T in (60.0, 80.0, 100.0, 110.0, 120.0, 125.7, 140.0, 150.0, 155.0, 159.5)]
    save()
    for row in steps:
        print("step %d  Lambda/(alpha Lambda_obs) = %.6g   alpha_fit = %.4g   %s" % (
            row["step"], row["lambda_over_alpha_lambda_obs"], row["alpha_fit"], row["wording"]))
    print("grid: alpha_fit from %.4g to %.4g; verdict: %s" % (min(fits), max(fits), result["verdict"]))
    print("quadrature: %d pieces, %d warnings, largest relative error estimate %.2g" % (
        QUAD["pieces"], QUAD["warnings"], QUAD["largest_relative_error_estimate"]))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
