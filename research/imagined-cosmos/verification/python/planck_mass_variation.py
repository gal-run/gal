#!/usr/bin/env python3
"""Does a variation of the Planck mass give Omega_Lambda = 0.704? (Lombriser, arXiv:1901.08588)

Registered in PLANCK-MASS-VARIATION-PROTOCOL.md. Everything here uses the letter's own sign, tau = +rho_m, except
the block "what the action gives". Units: sqrt(Lambda/3) = 1, and a = 1 where matter and the cosmological constant
have equal density. Then

    background:  a^3 = sinh^2(3t/2),  Omega_Lambda = tanh^2(3t/2),  rho_m = M^2 Lambda / a^3,
    cell:        (db/dt)^2 = 1/b - kappa + b^2,  density M^2 Lambda / b^3,  y = b/a,

and the mean density of a cell over its life, in units of M^2 Lambda, is
    ratio = t_turn / integral_0^t_turn b^3 dt.
The letter's rule gives a leftover ratio/2 times the assumed Lambda, the precursor's rule ratio/4.

Usage: python3 planck_mass_variation.py <result.json>
"""
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import scipy
from scipy import integrate, optimize

B_S = 0.5 ** (1.0 / 3.0)                # static radius of the critical cell, b^3 = 1/2
KAPPA_C = 3.0 * B_S ** 2                # its curvature
PLANCK_OL, PLANCK_SIGMA = 0.6847, 0.0073            # Planck 2018, TT,TE,EE+lowE+lensing
RTOL = 8.881784197001252e-16
QUAD = dict(calls=0, warnings=0, largest_relative_error_estimate=0.0)


def quad(f, lo, hi):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        value, err = integrate.quad(f, lo, hi, epsabs=0.0, epsrel=1e-13, limit=400)
    QUAD["calls"] += 1
    QUAD["warnings"] += len(caught)
    if value != 0.0:
        QUAD["largest_relative_error_estimate"] = max(QUAD["largest_relative_error_estimate"], abs(err / value))
    return value


def root(f, lo, hi):
    return optimize.brentq(f, lo, hi, xtol=1e-300, rtol=RTOL, maxiter=500)


# ---------------------------------------------------------------- item 1: the homogeneous background

def background(omega_m, rule):
    """Collapse of the homogeneous background at phase x = 3t/2. Its mean density up to x is
    4x/(sinh 2x - 2x) in units of M^2 Lambda; the leftover is that over `rule` (2: letter, 4: precursor)."""
    def leftover(x):
        return 4.0 * x / (math.sinh(2.0 * x) - 2.0 * x) / rule
    x0 = math.asinh(math.sqrt((1.0 - omega_m) / omega_m))                    # today
    by_quadrature = x0 / quad(lambda s: math.sinh(s) ** 2, 0.0, x0) / rule
    xc = root(lambda x: leftover(x) - 1.0, 1e-3, 20.0)
    return dict(omega_m=omega_m, rule="<rho>/(%d M^2)" % rule,
                leftover_for_collapse_today_percent=100.0 * leftover(x0),
                the_same_by_quadrature_percent=100.0 * by_quadrature,
                collapse_phase_for_full_leftover=xc,
                sinh_2x_over_x=math.sinh(2.0 * xc) / xc,
                scale_factor_then=(omega_m / (1.0 - omega_m)) ** (1.0 / 3.0) * math.sinh(xc) ** (2.0 / 3.0),
                age_then_in_hubble_times=2.0 / 3.0 * xc / math.sqrt(1.0 - omega_m))


# ---------------------------------------------------------------- cells

def cell_roots(dk):
    """Roots b_t < B_S < b_2 of 1 - kappa b + b^3 for kappa = KAPPA_C + dk, found as distances from B_S, where
    (kappa - KAPPA_C) b = (b - B_S)^2 (b + 2 B_S) has no cancellation. Returns b_t, b_2, b_2 - b_t."""
    d_t = root(lambda d: d * d * (3.0 * B_S - d) - dk * (B_S - d), 0.0, B_S)
    d_2 = root(lambda d: d * d * (3.0 * B_S + d) - dk * (B_S + d), 0.0, 2.0 * math.sqrt(dk) + 1.0)
    return B_S - d_t, B_S + d_2, d_t + d_2


def cell_integrals(bt, b2, gap, b_upper=None):
    """integral of dt and of b^3 dt from b = 0 to b_upper (default: the turn) on the expanding branch, with
    1 - kappa b + b^3 = (b_t - b)(b_2 - b)(b + b_t + b_2) and b = b_t cos^2(psi). Near the turn, where the two
    roots almost meet, sin(psi) = sqrt(gap/b_t) sinh(w) removes the near-singularity."""
    psi_low = 0.0 if b_upper is None else math.acos(math.sqrt(b_upper / bt))
    quarter = math.pi / 4.0

    def plain(psi, power):
        c2 = math.cos(psi) ** 2
        return 2.0 * bt ** (power + 1) * c2 ** (power + 1) / math.sqrt(
            (gap + bt * math.sin(psi) ** 2) * (bt * c2 + bt + b2))

    def stretched(w, power):
        c2 = 1.0 - gap / bt * math.sinh(w) ** 2
        return 2.0 * math.sqrt(bt) * bt ** power * c2 ** (power + 0.5) / math.sqrt(bt * c2 + bt + b2)

    out = []
    for power in (0, 3):
        if psi_low >= quarter:
            value = quad(lambda p: plain(p, power), psi_low, math.pi / 2.0)
        else:
            scale = math.sqrt(bt / gap)
            value = (quad(lambda w: stretched(w, power), math.asinh(scale * math.sin(psi_low)),
                          math.asinh(scale * math.sin(quarter)))
                     + quad(lambda p: plain(p, power), quarter, math.pi / 2.0))
        out.append(value)
    return out[0], out[1]


def cell(dk):
    bt, b2, gap = cell_roots(dk)
    t_turn, cube = cell_integrals(bt, b2, gap)
    return dict(dk=dk, bt=bt, b2=b2, gap=gap, t_turn=t_turn, cube=cube, ratio=t_turn / cube,
                deficit=t_turn / 2.0 - cube)


def t_critical(z):
    """Time at which the critical cell has radius z B_S: integral_0^z sqrt(s) ds / ((1 - s) sqrt(s + 2))."""
    return 2.0 / math.sqrt(3.0) * math.atanh(math.sqrt(3.0 * z / (z + 2.0))) - 2.0 * math.asinh(math.sqrt(z / 2.0))


def t_critical_by_quadrature(z):
    return quad(lambda r: 2.0 * r * r / ((1.0 - r * r) * math.sqrt(r * r + 2.0)), 0.0, math.sqrt(z))


def y_critical(z):
    return B_S * z / math.sinh(1.5 * t_critical(z)) ** (2.0 / 3.0)


def critical_at_y(y):
    """The critical cell where its radius is y times the background's: z, t, Omega_Lambda."""
    z = root(lambda s: y_critical(s) - y, 1e-9, 1.0 - 1e-15)
    t = t_critical(z)
    return z, t, math.tanh(1.5 * t) ** 2


def critical_at_omega(omega):
    """The critical cell when the background has Omega_Lambda = omega: y."""
    t = 2.0 / 3.0 * math.atanh(math.sqrt(omega))
    z = root(lambda s: t_critical(s) - t, 1e-12, 1.0 - 1e-15)
    return B_S * z / math.sinh(1.5 * t) ** (2.0 / 3.0)


# ---------------------------------------------------------------- what the action gives: dust with Lambda < 0

def dust_universe(k, L, C=1.0):
    """Dust with Lambda = -L < 0 and curvature k: (da/dt)^2 = C/a - k - L a^2/3 = (a_t - a) Q(a) / a,
    Q = (L/3)(a^2 + a_t a + a_t^2) + k. Whole history from a = 0 to a = 0, with a = a_t sin^2(phi)."""
    def numerator(a):
        return C - k * a - L / 3.0 * a ** 3
    hi = 1.0
    while numerator(hi) > 0.0:
        hi *= 2.0
    at = root(numerator, 0.0, hi)

    def moment(power):
        def f(phi):
            a = at * math.sin(phi) ** 2
            return 2.0 * at * math.sin(phi) ** 2 * a ** power / math.sqrt(L / 3.0 * (a * a + at * a + at * at) + k)
        return 2.0 * quad(f, 0.0, math.pi / 2.0)
    lifetime, first, third = moment(0), moment(1), moment(3)
    trace_form = -2.0 * L * third + 3.0 * C * lifetime                       # integral of (2 Lambda a^3 + 3C) dt
    return dict(k=k, Lambda=-L, C=C, turning_radius=at, lifetime=lifetime,
                constraint_integral_over_3C_lifetime=trace_form / (3.0 * C * lifetime),
                four_k_integral_of_a_over_3C_lifetime=4.0 * k * first / (3.0 * C * lifetime),
                difference=(trace_form - 4.0 * k * first) / (3.0 * C * lifetime),
                mean_density_over_M2_abs_Lambda=3.0 * C * lifetime / third / L,
                leftover_from_the_action_over_Lambda=(-3.0 * C * lifetime / third / 2.0) / (-L))


# ---------------------------------------------------------------- run

def run(out_path):
    result = dict(unit="COSMOS-PLANCK-MASS-VARIATION-20261201",
                  versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__),
                  constants=dict(static_radius=B_S, critical_curvature=KAPPA_C,
                                 planck_2018_omega_lambda=PLANCK_OL, planck_2018_sigma=PLANCK_SIGMA))

    def save():
        result["quadrature"] = dict(QUAD)
        Path(out_path).write_text(json.dumps(result, indent=1) + "\n")

    # Item 1. The side numbers of the two papers for the homogeneous background.
    letter = [background(om, 2) for om in (0.315, 0.3111, 0.3153)]
    precursor = [background(om, 4) for om in (0.308, 0.3089)]
    judged_l, judged_p = letter[0], precursor[0]
    item1 = dict(
        letter=letter, precursor=precursor,
        letter_claims=dict(percent=81.0, scale_factor=0.926, age=0.88),
        precursor_claims=dict(percent=40.0, scale_factor=0.712, age=0.65),
        tolerances=dict(percent=1.0, scale_factor=0.002, age=0.005),
        letter_within_tolerance=bool(
            abs(judged_l["leftover_for_collapse_today_percent"] - 81.0) <= 1.0
            and abs(judged_l["scale_factor_then"] - 0.926) <= 0.002
            and abs(judged_l["age_then_in_hubble_times"] - 0.88) <= 0.005),
        precursor_within_tolerance=bool(
            abs(judged_p["leftover_for_collapse_today_percent"] - 40.0) <= 1.0
            and abs(judged_p["scale_factor_then"] - 0.712) <= 0.002
            and abs(judged_p["age_then_in_hubble_times"] - 0.65) <= 0.005))
    result["item1_background"] = item1
    save()

    # Item 2. Cells approaching the critical one.
    limit = 4.0 * quad(lambda r: (1.0 + r * r + r ** 4) * r * r / math.sqrt(r * r + 2.0), 0.0, 1.0)
    rows = []
    for exponent in (2, 4, 6, 8, 10, 12):
        c = cell(10.0 ** -exponent)
        rows.append(dict(kappa_minus_critical=c["dk"], turning_radius_cubed=c["bt"] ** 3, t_turn=c["t_turn"],
                         ratio=c["ratio"], ratio_minus_2=2.0 * c["deficit"] / c["cube"],
                         ratio_minus_2_times_t_turn=2.0 * c["deficit"] / c["cube"] * c["t_turn"],
                         four_times_deficit=4.0 * c["deficit"],
                         leftover_letters_sign=c["ratio"] / 2.0, leftover_from_the_action=-c["ratio"] / 2.0))
    result["item2_cells"] = dict(rows=rows, limit_of_ratio_minus_2_times_t_turn=limit,
                                 all_ratios_exceed_2=bool(all(r["ratio"] > 2.0 for r in rows)))
    save()

    # Item 3. The letter: the critical cell at y = 1/2.
    z0, t0, omega = critical_at_y(0.5)
    a0 = math.sinh(1.5 * t0) ** (2.0 / 3.0)
    closed_form_check = max(abs(t_critical(z) / t_critical_by_quadrature(z) - 1.0)
                            for z in (0.01, 0.1, 0.3, 0.5, 0.7, z0, 0.9, 0.99, 0.999))
    letter3 = dict(z=z0, time=t0, scale_factor_in_units_of_equality=a0, omega_lambda=omega,
                   age_in_hubble_times=t0 / math.sqrt(omega), claim=0.704, tolerance=0.002,
                   within_tolerance=bool(abs(omega - 0.704) <= 0.002),
                   closed_form_against_quadrature_largest_relative_difference=closed_form_check)

    # The precursor: the cell whose mean density is 4 M^2 Lambda, at y = 1/2.
    dk4 = math.exp(root(lambda s: cell(math.exp(s))["ratio"] - 4.0, math.log(1e-8), math.log(10.0)))
    c4 = cell(dk4)

    def time_at(b):
        return cell_integrals(c4["bt"], c4["b2"], c4["gap"], b)[0]

    def y_at(b):
        return b / math.sinh(1.5 * time_at(b)) ** (2.0 / 3.0)
    y_turn = c4["bt"] / math.sinh(1.5 * c4["t_turn"]) ** (2.0 / 3.0)
    if y_turn < 0.5:                                # y = 1/2 is reached while the cell still expands
        b0 = root(lambda b: y_at(b) - 0.5, 1e-9, c4["bt"] * (1.0 - 1e-14))
        t0p, branch = time_at(b0), "expanding"
    else:                                           # or on the way down
        def y_down(b):
            return b / math.sinh(1.5 * (2.0 * c4["t_turn"] - time_at(b))) ** (2.0 / 3.0)
        b0 = root(lambda b: y_down(b) - 0.5, 1e-9, c4["bt"] * (1.0 - 1e-14))
        t0p, branch = 2.0 * c4["t_turn"] - time_at(b0), "collapsing"
    omega_p = math.tanh(1.5 * t0p) ** 2
    precursor3 = dict(kappa_minus_critical=dk4, ratio=c4["ratio"], t_turn=c4["t_turn"], y_at_the_turn=y_turn,
                      branch=branch, time=t0p, omega_lambda=omega_p, t_max_over_t0=2.0 * c4["t_turn"] / t0p,
                      claim=0.697, tolerance=0.002, claim_t_max_over_t0=4.0, tolerance_t_max_over_t0=0.05,
                      within_tolerance=bool(abs(omega_p - 0.697) <= 0.002
                                            and abs(2.0 * c4["t_turn"] / t0p - 4.0) <= 0.05))
    result["item3_omega_lambda"] = dict(letter=letter3, precursor=precursor3)
    result["items_1_and_3_within_tolerance"] = bool(
        item1["letter_within_tolerance"] and item1["precursor_within_tolerance"]
        and letter3["within_tolerance"] and precursor3["within_tolerance"])
    save()

    # What the action gives, with the sign of statement (b): Lambda = -<rho_m>/(2 M^2).
    result["what_the_action_gives"] = dict(
        critical_cell_leftover_over_assumed_lambda_exact_limit=-1.0,
        near_critical_cells=[dict(kappa_minus_critical=r["kappa_minus_critical"],
                                  leftover_over_assumed_lambda=r["leftover_from_the_action"]) for r in rows],
        flat_dust=[dust_universe(0.0, L) for L in (0.3, 3.0, 30.0)],
        closed_dust=dust_universe(1.0, 3.0), open_dust=dust_universe(-1.0, 3.0))
    save()

    # How sharp the prediction is, granting the letter's sign: a uniform prior on y, on the critical cell.
    # Omega_Lambda falls as y rises, so its q-quantile sits at y = 1 - q.
    quantiles = {str(q): critical_at_y(1.0 - q)[2] for q in (0.025, 0.16, 0.5, 0.84, 0.975)}
    means = []
    for n in (64, 128):
        nodes, weights = np.polynomial.legendre.leggauss(n)
        means.append(float(sum(w / 2.0 * critical_at_y((x + 1.0) / 2.0)[2] for x, w in zip(nodes, weights))))
    within = {}
    for n_sigma in (1, 2, 3):
        lo, hi = PLANCK_OL - n_sigma * PLANCK_SIGMA, PLANCK_OL + n_sigma * PLANCK_SIGMA
        within[str(n_sigma)] = critical_at_omega(lo) - critical_at_omega(hi)
    step = 1e-4
    density = (critical_at_omega(PLANCK_OL - step) - critical_at_omega(PLANCK_OL + step)) / (2.0 * step)
    result["sharpness"] = dict(
        quantiles_of_omega_lambda=quantiles, mean_64_nodes=means[0], mean_128_nodes=means[1],
        prior_probability_within_n_sigma_of_planck=within,
        probability_density_at_the_planck_value=density,
        probability_below_the_planck_value=1.0 - critical_at_omega(PLANCK_OL),
        y_at_the_planck_value=critical_at_omega(PLANCK_OL),
        letter_value_minus_planck_in_sigma=(omega - PLANCK_OL) / PLANCK_SIGMA,
        width_of_the_68_percent_range=quantiles["0.84"] - quantiles["0.16"])
    save()

    for row in letter + precursor:
        print("background  Omega_m %.4f  %s  today %.2f%%  full at a = %.4f, age %.4f/H0  (sinh 2x = %.6f x)" % (
            row["omega_m"], row["rule"], row["leftover_for_collapse_today_percent"], row["scale_factor_then"],
            row["age_then_in_hubble_times"], row["sinh_2x_over_x"]))
    for r in rows:
        print("cell  kappa - kappa_c = %.0e  t_turn %.6f  ratio %.9f  (ratio - 2) t_turn %.6f" % (
            r["kappa_minus_critical"], r["t_turn"], r["ratio"], r["ratio_minus_2_times_t_turn"]))
    print("limit of (ratio - 2) t_turn: %.9f" % limit)
    print("letter:    Omega_Lambda at y = 1/2 on the critical cell = %.6f  (a = %.6f, t = %.6f)" % (omega, a0, t0))
    print("precursor: Omega_Lambda = %.6f, t_max/t0 = %.5f  (kappa - kappa_c = %.6g, %s branch)" % (
        omega_p, precursor3["t_max_over_t0"], dk4, branch))
    print("items 1 and 3 within tolerance:", result["items_1_and_3_within_tolerance"])
    print("uniform prior on y: Omega_Lambda quantiles", {k: round(v, 4) for k, v in quantiles.items()},
          "mean %.5f" % means[1], "P(within 3 sigma of Planck) %.4f" % within["3"])
    print("quadrature: %d calls, %d warnings, largest relative error estimate %.2g" % (
        QUAD["calls"], QUAD["warnings"], QUAD["largest_relative_error_estimate"]))


if __name__ == "__main__":
    run(sys.argv[1])
