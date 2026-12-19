"""Test of Stenflo's boundary condition for the constant term of the redshift-distance relation.

Registered in private record monorepo#5394 comment 7424154503 .
Usage: observer_boundary.py <result.json>

The papers: arXiv:1901.01317, 1909.01731, 2010.07743, 2302.13820, 2506.12279.
Distances follow E(z)^2 = Om (1+z)^3 + Or (1+z)^4 + OL; proper time follows the same without OL.
"""
import json
import math
import sys
import warnings

import numpy
import scipy
from scipy import integrate, optimize

C_KMS = 299792.458
HUBBLE_TIME_GYR = 977.7922216807891          # 1/(1 km/s/Mpc) in Gyr
OMEGA_R_H2 = 4.184e-5                        # photons and 3.046 neutrinos at 2.7255 K (registered)
OMEGA_GAMMA_H2 = 2.4728e-5                   # photons alone at 2.7255 K
PLANCK = dict(theta=1.04109e-2, theta_sigma=0.00030e-2, omega_b=0.02237, omega_m=0.1430, omega_m_sigma=0.0011,
              z_star=1089.92, r_star=144.43, h=0.6736, omega_lambda=0.6847)
LADDER = (73.2, 1.3)
PUBLISHED = dict(with_radiation=(0.672, 0.671), without_radiation=0.663, radiation_only=0.931, x_c=3.13,
                 age_2023=15.52, age_2025=15.4, ratio_2023=1.099, ratio_2025=1.093, age_2020=9.7)
RTOL = 1e-12
COUNT = dict(quadratures=0, largest_error_estimate=0.0)


def quad(f, a, b):
    value, error = integrate.quad(f, a, b, epsabs=0.0, epsrel=RTOL, limit=400)
    COUNT["quadratures"] += 1
    COUNT["largest_error_estimate"] = max(COUNT["largest_error_estimate"], abs(error / value))
    return value


def x_horizon(om, orad, ol):
    """Conformal age in Hubble times, the integral of dz/E from 0 to infinity, with a = s^2."""
    return quad(lambda s: 2.0 * s / math.sqrt(orad + om * s * s + ol * s ** 8), 0.0, 1.0)


def x_to(a_star, om, orad, ol):
    """The integral of dz/E from 0 to 1/a_star - 1."""
    s0 = math.sqrt(a_star)
    return quad(lambda s: 2.0 * s / math.sqrt(orad + om * s * s + ol * s ** 8), s0, 1.0)


def age_hubble_times(om, orad, ol):
    """Proper age in Hubble times: the integral of da / (a E)."""
    return quad(lambda s: 2.0 * s ** 3 / math.sqrt(orad + om * s * s + ol * s ** 8), 0.0, 1.0)


def fraction(n, orad=None, matter=True):
    """Root of OL = n^2 pi^2 / (6 x_c^2). matter=False is the universe of radiation and the constant alone."""
    def f(ol):
        if matter:
            om, o_r = 1.0 - orad - ol, orad
        else:
            om, o_r = 0.0, 1.0 - ol
        return ol - (n * math.pi) ** 2 / (6.0 * x_horizon(om, o_r, ol) ** 2)
    top = (1.0 - (orad or 0.0)) - 1e-9 if matter else 1.0 - 1e-12
    root = optimize.brentq(f, 1e-6, top, xtol=1e-15, rtol=1e-15)
    om, o_r = (1.0 - orad - root, orad) if matter else (0.0, 1.0 - root)
    return root, x_horizon(om, o_r, root)


def z_star_fit(omega_b, omega_m):
    """Hu and Sugiyama (1996), eq. E-1."""
    g1 = 0.0783 * omega_b ** -0.238 / (1.0 + 39.5 * omega_b ** 0.763)
    g2 = 0.560 / (1.0 + 21.1 * omega_b ** 1.81)
    return 1048.0 * (1.0 + 0.00124 * omega_b ** -0.738) * (1.0 + g1 * omega_m ** g2)


def sound_horizon(omega_m, omega_b, z_star):
    """r_* in Mpc: the integral of c_s d(eta) from a = 0 to a_*, matter and radiation only."""
    a_star = 1.0 / (1.0 + z_star)
    rb = 3.0 * omega_b / (4.0 * OMEGA_GAMMA_H2)
    f = lambda s: 2.0 * s / (math.sqrt(3.0 * (1.0 + rb * s * s)) * math.sqrt(OMEGA_R_H2 + omega_m * s * s))
    return (C_KMS / 100.0) * quad(f, 0.0, math.sqrt(a_star))


def distance_without_constant(omega_m, z_star):
    """D_* in Mpc, the papers' eq. 38 (2023) and eq. 29 (2025)."""
    s0 = math.sqrt(1.0 / (1.0 + z_star))
    return (C_KMS / 100.0) * quad(lambda s: 2.0 * s / math.sqrt(OMEGA_R_H2 + omega_m * s * s), s0, 1.0)


def item_p():
    out = dict(published=PUBLISHED, by_h={})
    for h in (0.674, 0.732):
        orad = OMEGA_R_H2 / h ** 2
        ol, xc = fraction(2, orad)
        row = dict(omega_r=orad, omega_lambda=ol, x_c=xc)
        for name, value in (("2023", 0.671), ("2025", 2.0 / 3.0)):
            om = 1.0 - orad - value
            a_star = 1.0 / (1.0 + PLANCK["z_star"])
            row["ratio_" + name] = x_to(a_star, om, orad, 0.0) / x_to(a_star, om, orad, value)
            row["age_" + name + "_gyr_at_73.2"] = age_hubble_times(om, orad, 0.0) * HUBBLE_TIME_GYR / 73.2
        row["age_2025_closed_form_gyr_at_73.2"] = 2.0 / math.sqrt(3.0) * HUBBLE_TIME_GYR / 73.2
        row["reproduced"] = bool(
            min(abs(ol - 0.672), abs(ol - 0.671)) <= 0.002
            and abs(row["age_2023_gyr_at_73.2"] - 15.52) <= 0.05 and abs(row["age_2025_gyr_at_73.2"] - 15.4) <= 0.05
            and abs(row["ratio_2023"] - 1.099) <= 0.003 and abs(row["ratio_2025"] - 1.093) <= 0.003)
        out["by_h"]["%.3f" % h] = row
    ol0, x0 = fraction(2, 0.0)
    olr, xr = fraction(2, None, matter=False)
    out["without_radiation"] = dict(omega_lambda=ol0, x_c=x0)
    out["radiation_only"] = dict(omega_lambda=olr, x_c=xr)
    side = abs(ol0 - 0.663) <= 0.002 and abs(olr - 0.931) <= 0.002
    out["side_fractions_reproduced"] = bool(side)
    out["holds"] = bool(side and any(r["reproduced"] for r in out["by_h"].values()))
    return out


def item_1():
    rows = []
    for n in (1, 2, 3, 4):
        row = dict(n=n)
        for h in (0.674, 0.732):
            ol, xc = fraction(n, OMEGA_R_H2 / h ** 2)
            row["h_%.3f" % h] = dict(omega_lambda=ol, x_c=xc)
        ol, xc = fraction(n, 0.0)
        row["without_radiation"] = dict(omega_lambda=ol, x_c=xc)
        rows.append(row)
    return dict(modes=rows)


def item_2():
    out = {}
    calibration = {}
    for mode in ("fit", "fixed"):
        zs = z_star_fit(PLANCK["omega_b"], PLANCK["omega_m"]) if mode == "fit" else PLANCK["z_star"]
        raw = sound_horizon(PLANCK["omega_m"], PLANCK["omega_b"], zs)
        calibration[mode] = dict(z_star=zs, r_star_integral=raw, factor=PLANCK["r_star"] / raw,
                                 within_tolerance=bool(abs(raw / PLANCK["r_star"] - 1.0) <= 0.003))
    out["calibration_at_planck_densities"] = calibration
    for name, constant in (("2025", 2.0 / 3.0), ("2023", 0.671)):
        omega_m_of = lambda h, c=constant: (1.0 - c) * h * h - OMEGA_R_H2
        block = {}
        for mode in ("fit", "fixed"):
            def theta(h):
                wm = omega_m_of(h)
                zs = z_star_fit(PLANCK["omega_b"], wm) if mode == "fit" else PLANCK["z_star"]
                rs = calibration[mode]["factor"] * sound_horizon(wm, PLANCK["omega_b"], zs)
                return rs / distance_without_constant(wm, zs), rs, zs
            h_a = optimize.brentq(lambda h: theta(h)[0] - PLANCK["theta"], 0.4, 1.4, xtol=1e-14, rtol=1e-15)
            _, rs, zs = theta(h_a)
            block[mode] = dict(h_A=h_a, omega_m=omega_m_of(h_a), r_star=rs, z_star=zs)
        h_b = math.sqrt((PLANCK["omega_m"] + OMEGA_R_H2) / (1.0 - constant))
        h_b_lo = math.sqrt((PLANCK["omega_m"] - PLANCK["omega_m_sigma"] + OMEGA_R_H2) / (1.0 - constant))
        h_b_hi = math.sqrt((PLANCK["omega_m"] + PLANCK["omega_m_sigma"] + OMEGA_R_H2) / (1.0 - constant))
        h_p = optimize.brentq(
            lambda h: distance_without_constant(omega_m_of(h), PLANCK["z_star"]) * PLANCK["theta"] - PLANCK["r_star"],
            0.4, 1.4, xtol=1e-14, rtol=1e-15)
        h_a = block["fit"]["h_A"]
        block.update(h_B=h_b, h_B_one_sigma=[h_b_lo, h_b_hi], h_P=h_p, omega_m_at_h_P=omega_m_of(h_p),
                     omega_m_at_ladder=omega_m_of(LADDER[0] / 100.0),
                     relative_difference_A_B=(h_a - h_b) / h_b,
                     h_A_near_ladder=bool(abs(100.0 * h_a - LADDER[0]) <= 2.0 * LADDER[1]),
                     h_B_near_ladder=bool(abs(100.0 * h_b - LADDER[0]) <= 2.0 * LADDER[1]),
                     age_gyr_at_h_A=age_hubble_times(1.0 - constant - OMEGA_R_H2 / h_a ** 2, OMEGA_R_H2 / h_a ** 2, 0.0)
                     * HUBBLE_TIME_GYR / (100.0 * h_a),
                     age_gyr_at_h_B=age_hubble_times(1.0 - constant - OMEGA_R_H2 / h_b ** 2, OMEGA_R_H2 / h_b ** 2, 0.0)
                     * HUBBLE_TIME_GYR / (100.0 * h_b))
        out[name] = block
    return out


def item_3c():
    h0, ol = 67.4, 0.685
    return dict(h0=h0, omega_lambda=ol, published_gyr=PUBLISHED["age_2020"],
                two_thirds_of_hubble_time_gyr=2.0 / 3.0 * HUBBLE_TIME_GYR / h0,
                with_eq_19_gyr=2.0 / (3.0 * math.sqrt(1.0 - ol)) * HUBBLE_TIME_GYR / h0)


def verdict(p, two):
    if not p["holds"]:
        return "not reproduced"
    b = two["2025"]
    d = abs(b["relative_difference_A_B"])
    if d > 0.05:
        return "the Hubble-constant agreement does not survive the theory's own matter density"
    if d <= 0.02 and b["h_A_near_ladder"] and b["h_B_near_ladder"]:
        return "the Hubble-constant agreement holds with the theory's own matter density"
    return "undecided"


def main(path):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        p, one, two, three = item_p(), item_1(), item_2(), item_3c()
        result = dict(
            unit="COSMOS-OBSERVER-BOUNDARY-20261204",
            versions=dict(python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__),
            inputs=dict(planck=PLANCK, ladder=LADDER, omega_r_h2=OMEGA_R_H2, omega_gamma_h2=OMEGA_GAMMA_H2),
            item_p=p, item1_modes=one, item2_hubble=two, item3c_age_2020=three,
            verdict=verdict(p, two),
            numerics=dict(rtol=RTOL, quadratures=COUNT["quadratures"],
                          largest_quadrature_error_estimate=COUNT["largest_error_estimate"],
                          warnings=[str(w.message) for w in caught]))
    with open(path, "w") as handle:
        json.dump(result, handle, indent=1)
        handle.write("\n")
    print("verdict:", result["verdict"])
    print("P holds:", p["holds"], "| quadratures:", COUNT["quadratures"], "| warnings:", len(result["numerics"]["warnings"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
