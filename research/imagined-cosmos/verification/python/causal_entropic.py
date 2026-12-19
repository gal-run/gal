"""COSMOS-CAUSAL-ENTROPIC-20261211: the Causal Entropic Principle distribution of rho_Lambda.

Follows Bousso, Harnik, Kribs and Perez, Phys. Rev. D 76, 043513 (2007), arXiv:hep-th/0702115:
dP/dlog rho_Lambda ~ rho_Lambda * DeltaS(rho_Lambda), with DeltaS = int dt V_c(t) dS/(dV_c dt) (eq. 3.24).
Precondition P reproduces their two published distributions; Item 1 recomputes with the Madau-Dickinson 2014
star formation history and Planck 2018; Item 2 is the registered sensitivity set.

Geometry. With a(t) = t_L^(2/3) sinh^(2/3)(u), u = 3t / (2 t_L), the conformal time from the big bang is
eta = (2/3) t_L^(1/3) J(u), J(u) = int_0^u sinh^(-2/3) = I * betainc(1/3, 1/3, 1 - e^(-2u)), I = 2^(-1/3) B(1/3, 1/3).
The diamond's comoving radius is (2/3) t_L^(1/3) min(J, I - J), so V_c = (4 pi / 3)(2/3)^3 t_L g(u) with
g = min(J, I - J)^3; its edge is J = I/2, i.e. u = ln(2)/2. Constant factors drop out of the normalised distribution.

Usage: python3 causal_entropic.py OUT.json
"""
import json
import math
import sys
import warnings

import numpy
import scipy
from scipy import integrate, interpolate, optimize, special

# ---------------------------------------------------------------- constants and registered inputs
T_PLANCK_S = 5.391247e-44          # s (CODATA 2018)
GYR_S = 3.15576e16                 # s (Julian gigayear)
MPC_M = 3.0856775814913673e22      # m
PLANCK2018 = {"h0": 67.36, "om": 0.3153, "ol": 0.6847}   # A&A 641, A6, TT,TE,EE+lowE+lensing
PAPER_COSMO = {"h0": 70.0, "om": 0.3, "ol": 0.7}         # registration: time conversion for N and H
RHO_OBS_PAPER = 1.25e-123                                # hep-th/0702115 eq. (1.1)
PUBLISHED = {"N": {"median": 5.6e-123, "lo": 4.2e-124, "hi": 5.8e-122},
             "H": {"median": 2.1e-123, "lo": 2.4e-124, "hi": 1.4e-122}}
TOL_MEDIAN, TOL_EDGE = 1.5, 2.0
REG_LO, REG_HI = -128.0, -118.0                          # registered range of log10 rho_Lambda
LOG_RHO = numpy.round(numpy.arange(-131.0, -115.0 + 1e-9, 0.025), 6)   # wide grid; diagnostics outside REG
CHECK_LOG_RHO = [-126.0, -125.0, -124.0, -123.0, -122.0, -121.0, -120.0, -119.0, -118.0]
P16, P50, P84 = 0.16, 0.5, 0.84                         # registered percentiles

M_MIN, M_CAP, M_BREAK = 0.08, 100.0, 0.5                 # Msun (eqs. 3.17-3.20)
DT_CAP = 1e-4                       # Gyr: t - t' < 1e5 yr gives M_max = 100 Msun (eq. 3.20)
DT_BREAK = 10.0 / M_BREAK ** 2.5    # Gyr: M_max = 0.5 Msun
DT_END = 10.0 / M_MIN ** 2.5        # Gyr: M_max = 0.08 Msun, every star has died
T_LO, T_HI = 1e-6, DT_END + 900.0   # Gyr: range carrying the entropy rate
T_SPLIT = 1e-3                      # Gyr: formation times below this are integrated linearly
N_T = 16001                         # nodes of the entropy-rate table in log t
EPS_RATE, EPS_W = 1e-9, 1e-9

A3 = 1.0 / 3.0
I_TOTAL = 2.0 ** (-A3) * special.beta(A3, A3)
U_EDGE = 0.5 * math.log(2.0)


def h0_per_gyr(cosmo):
    return cosmo["h0"] * 1e3 / MPC_M * GYR_S


def rho_from_cosmo(cosmo):
    """rho_Lambda = 3 Omega_L H0^2 / (8 pi) in Planck units."""
    h = cosmo["h0"] * 1e3 / MPC_M
    return 3.0 * cosmo["ol"] * (h * T_PLANCK_S) ** 2 / (8.0 * math.pi)


RHO_OBS = rho_from_cosmo(PLANCK2018)


def t_lambda_gyr(rho):
    """t_L = (3 / 8 pi rho_Lambda)^(1/2) (eq. 3.2), converted from Planck times to Gyr."""
    return math.sqrt(3.0 / (8.0 * math.pi * rho)) * T_PLANCK_S / GYR_S


def g_of_u(u):
    """min(J, I - J)^3, J(u) = int_0^u sinh^(-2/3)(v) dv, in the incomplete-beta form."""
    if u <= U_EDGE:
        x = I_TOTAL * special.betainc(A3, A3, -math.expm1(-2.0 * u))
    else:
        x = I_TOTAL * special.betainc(A3, A3, math.exp(-2.0 * u))
    return x ** 3


# ---------------------------------------------------------------- star formation rates (arbitrary units)
def a_of_t(t, cosmo):
    """Flat matter + Lambda scale factor, a = 1 today, at cosmic time t in Gyr."""
    h = h0_per_gyr(cosmo)
    return (cosmo["om"] / cosmo["ol"]) ** A3 * math.sinh(1.5 * math.sqrt(cosmo["ol"]) * h * t) ** (2.0 / 3.0)


def age_gyr(cosmo):
    h = h0_per_gyr(cosmo)
    return 2.0 / (3.0 * h * math.sqrt(cosmo["ol"])) * math.asinh(math.sqrt(cosmo["ol"] / cosmo["om"]))


def sfr_md14(t):
    """Madau and Dickinson 2014 eq. 15 in 1 + z = 1/a (Planck 2018); continued smoothly to a > 1."""
    zp = 1.0 / a_of_t(t, PLANCK2018)
    return 0.015 * zp ** 2.7 / (1.0 + (zp / 2.9) ** 5.6)


def sfr_mf17(t):
    """Madau and Fragos 2017 eq. 1 in 1 + z = 1/a (Planck 2018); continued smoothly to a > 1."""
    zp = 1.0 / a_of_t(t, PLANCK2018)
    return 0.01 * zp ** 2.6 / (1.0 + (zp / 3.2) ** 6.2)


def sfr_h(t):
    """Hopkins and Beacom 2006 (Cole et al. form, h = 0.7); for z < 0, |z/c|^d and a floor at zero."""
    z = 1.0 / a_of_t(t, PAPER_COSMO) - 1.0
    return max(0.0, (0.0170 + 0.13 * z) * 0.7 / (1.0 + abs(z / 3.3) ** 5.3))


def t_of_a(a, cosmo):
    h = h0_per_gyr(cosmo)
    return math.asinh((a * (cosmo["ol"] / cosmo["om"]) ** A3) ** 1.5) / (1.5 * math.sqrt(cosmo["ol"]) * h)


T0_PAPER = age_gyr(PAPER_COSMO)
T_FLOOR_H = t_of_a(1.0 / (1.0 - 0.0170 / 0.13), PAPER_COSMO)   # Gyr: H reaches zero at z = -0.0170/0.13
T_END_H = T_FLOOR_H + DT_END                                    # Gyr: the last star formed under H dies


def _unit_delayed_exp(tau):
    """int_0^t0 (t / tau) e^(-t / tau) dt."""
    return tau * (1.0 - (1.0 + T0_PAPER / tau) * math.exp(-T0_PAPER / tau))


N_SPHEROID, N_DISK = _unit_delayed_exp(1.5), _unit_delayed_exp(4.5)


def sfr_n(t):
    """Nagamine et al. 2006 Fossil model: spheroid (tau = 1.5 Gyr, 57%) plus disk (tau = 4.5 Gyr, 43%)."""
    return 0.57 * (t / 1.5) * math.exp(-t / 1.5) / N_SPHEROID + 0.43 * (t / 4.5) * math.exp(-t / 4.5) / N_DISK


# ---------------------------------------------------------------- stellar entropy kernel and rate
IMFS = {"salpeter_mod": (2.35, 1.5), "kroupa": (2.3, 1.3)}  # (slope above 0.5 Msun, slope below)


def kernel(dt, imf):
    """d2S/(dM* dt) at age dt, up to a constant: int_0.08^M_max(dt) xi(M) M^3.5 dM, xi continuous at 0.5 Msun."""
    hi, lo = IMFS[imf]
    m = M_CAP if dt <= DT_CAP else (10.0 / dt) ** 0.4
    if m <= M_MIN:
        return 0.0
    p_lo, p_hi = 4.5 - lo, 4.5 - hi
    x = min(m, M_BREAK)
    val = M_BREAK ** (lo - hi) * (x ** p_lo - M_MIN ** p_lo) / p_lo
    if m > M_BREAK:
        val += (m ** p_hi - M_BREAK ** p_hi) / p_hi
    return val


def entropy_rate(t, sfr, imf, breaks=()):
    """dS/(dV_c dt)(t) = int_0^t K(t - t') sfr(t') dt' (eq. 3.22), up to a constant.
    Ages dt = t - t' up to t/2 are integrated in dt (linear below DT_CAP, then log dt); older stars in t'
    (linear below T_SPLIT, then log t'). Pieces are split where K changes regime and at the SFR's kinks (breaks).
    A first pass at relative accuracy 1e-4 sets the scale; the second pass asks each piece for EPS_RATE relative
    accuracy or 1e-2 EPS_RATE of that scale, so a negligible piece is not refined into round-off."""
    young = lambda x: math.exp(x) * kernel(math.exp(x), imf) * sfr(t - math.exp(x))       # x = log dt
    old = lambda y: math.exp(y) * kernel(t - math.exp(y), imf) * sfr(math.exp(y))         # y = log t'
    half = 0.5 * t
    ages = [t - b for b in breaks if t - b > 0.0]
    lo = max(t - DT_END, 0.0)
    times = [c for c in (t - DT_CAP, t - DT_BREAK, *breaks) if c > 0.0]
    pieces = [(lambda d: kernel(d, imf) * sfr(t - d), 0.0, min(DT_CAP, half), ages),
              (lambda tp: kernel(t - tp, imf) * sfr(tp), lo, min(T_SPLIT, half), times)]
    if half > DT_CAP:
        pieces.append((young, math.log(DT_CAP), math.log(min(half, DT_END)), [math.log(c) for c in (DT_BREAK, *ages)]))
    if half > T_SPLIT:
        pieces.append((old, math.log(max(lo, T_SPLIT)), math.log(half), [math.log(c) for c in times]))
    pieces = [(f, a, b, sorted(c for c in cuts if a < c < b) or None) for f, a, b, cuts in pieces if b > a]
    scale = sum(abs(integrate.quad(f, a, b, epsabs=0.0, epsrel=1e-4, limit=400, points=c)[0]) for f, a, b, c in pieces)
    return sum(integrate.quad(f, a, b, epsabs=1e-2 * EPS_RATE * scale, epsrel=EPS_RATE, limit=400, points=c)[0]
               for f, a, b, c in pieces)


def build_rate(sfr, imf, breaks=(), t_end=None):
    """Tables of the entropy rate in log t, one cubic spline per interval. Intervals end at the SFR's kinks (R'' jumps there),
    at DT_BREAK and at DT_END (the oldest stars cross 0.5 Msun and die). Splines hold log R, except on [DT_END, t_end] when
    the SFR stops at a kink: R then falls to zero like (t_end - t)^3 at t_end = kink + DT_END, and the spline holds R^(1/3)."""
    top = t_end if t_end else T_HI
    edges = sorted({math.log(T_LO), math.log(top)} | {math.log(c) for c in (*breaks, DT_BREAK, DT_END) if T_LO < c < top})
    span = math.log(T_HI) - math.log(T_LO)
    pieces = []
    for a, b in zip(edges[:-1], edges[1:]):
        logt = numpy.linspace(a, b, max(9, int(round(N_T * (b - a) / span))))
        r = numpy.array([entropy_rate(math.exp(x), sfr, imf, breaks) for x in logt])
        if t_end and a >= math.log(DT_END) - 1e-12:
            pieces.append((a, b, "cbrt", interpolate.CubicSpline(logt, numpy.cbrt(r))))
        else:
            pieces.append((a, b, "log", interpolate.CubicSpline(logt, numpy.log(r))))
    rate = {"pieces": pieces, "tmax": top}
    peak = optimize.minimize_scalar(lambda x: -math.log(rate_interp(rate, math.exp(x))), bounds=(math.log(0.3), math.log(60.0)),
                                    method="bounded", options={"xatol": 1e-10})
    rate["peak_gyr"] = float(math.exp(peak.x))
    return rate


def rate_interp(rate, t):
    x = math.log(t) if t > 0.0 else -math.inf
    for a, b, kind, spl in rate["pieces"]:
        if a <= x <= b:
            v = float(spl(x))
            return math.exp(v) if kind == "log" else max(v, 0.0) ** 3
    return 0.0


# ---------------------------------------------------------------- weights and distribution
def weight(rho, rfun, breaks=()):
    """rho * DeltaS(rho) up to a constant = t_L^-1 int g(3t / 2t_L) R(t) dt, split at the diamond's edge, at the SFR's kinks
    and where the rate table has edges (DT_BREAK, DT_END)."""
    tl = t_lambda_gyr(rho)
    t_edge = 2.0 * tl * U_EDGE / 3.0
    f = lambda x: math.exp(x) * g_of_u(1.5 * math.exp(x) / tl) * rfun(math.exp(x))
    cuts = sorted({math.log(T_LO), math.log(T_HI)} | {math.log(c) for c in (t_edge, *breaks, DT_BREAK, DT_END) if T_LO < c < T_HI})
    spans = list(zip(cuts[:-1], cuts[1:]))
    scale = sum(abs(integrate.quad(f, a, b, epsabs=0.0, epsrel=1e-4, limit=400)[0]) for a, b in spans)
    total = sum(integrate.quad(f, a, b, epsabs=1e-2 * EPS_W * scale, epsrel=EPS_W, limit=400)[0] for a, b in spans)
    return total / tl


def distribution(rfun, breaks=()):
    w = numpy.array([weight(10.0 ** x, rfun, breaks) for x in LOG_RHO])
    reg = (LOG_RHO >= REG_LO - 1e-9) & (LOG_RHO <= REG_HI + 1e-9)
    x, wr = LOG_RHO[reg], w[reg]
    cdf = numpy.concatenate([[0.0], numpy.cumsum(0.5 * (wr[1:] + wr[:-1]) * numpy.diff(x))])
    total_reg = cdf[-1]
    cdf = cdf / total_reg
    total_wide = float(numpy.sum(0.5 * (w[1:] + w[:-1]) * numpy.diff(LOG_RHO)))
    inv = lambda p: float(numpy.interp(p, cdf, x))
    q_of = lambda rho: float(numpy.interp(math.log10(rho), x, cdf))
    return {"median": 10.0 ** inv(P50), "lo": 10.0 ** inv(P16), "hi": 10.0 ** inv(P84),
            "q_planck2018": q_of(RHO_OBS), "q_paper": q_of(RHO_OBS_PAPER),
            "mass_outside_registered_range_of_wide_grid": 1.0 - float(total_reg) / total_wide,
            "peak_log_rho": float(LOG_RHO[int(numpy.argmax(w))]), "weights": [float(v) for v in w]}


def label_q(q):
    if 0.16 <= q <= 0.84:
        return "the observed value is typical under the Causal Entropic Principle (central 68%)"
    if 0.025 <= q <= 0.975:
        return "within the central 95%, outside the central 68%"
    return "the observed value is atypical under the Causal Entropic Principle"


def main(out_path):
    cases = {"N": (sfr_n, "salpeter_mod", ()), "H": (sfr_h, "salpeter_mod", (T_FLOOR_H,)),
             "MD14": (sfr_md14, "salpeter_mod", ()), "MF17": (sfr_mf17, "salpeter_mod", ()),
             "MD14_kroupa": (sfr_md14, "kroupa", ())}
    ends = {"H": T_END_H}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        rates = {k: build_rate(*v, t_end=ends.get(k)) for k, v in cases.items()}
        dists = {k: distribution(lambda t, r=rates[k]: rate_interp(r, t), cases[k][2]) for k in cases}
        table_check = {}
        for k in ("MD14", "H"):
            sfr, imf, br = cases[k]
            tmax = rates[k]["tmax"]
            table_check[k] = {str(x): {"table": weight(10.0 ** x, lambda t, r=rates[k]: rate_interp(r, t), br),
                                       "direct": weight(10.0 ** x, lambda t: entropy_rate(t, sfr, imf, br) if T_LO <= t <= tmax else 0.0, br)}
                              for x in CHECK_LOG_RHO}
        rate_samples = {k: {str(t): entropy_rate(t, *cases[k]) for t in (0.5, 1.0, 2.0, 3.0, 5.0, 13.8, 50.0, 1000.0)}
                        for k in cases}
    p = {}
    for k in ("N", "H"):
        d, pub = dists[k], PUBLISHED[k]
        ratios = {e: d[e] / pub[e] for e in ("median", "lo", "hi")}
        ok = (max(ratios["median"], 1.0 / ratios["median"]) <= TOL_MEDIAN
              and all(max(ratios[e], 1.0 / ratios[e]) <= TOL_EDGE for e in ("lo", "hi")))
        p[k] = {"median": d["median"], "lo": d["lo"], "hi": d["hi"], "published": pub, "ratios": ratios, "within_tolerance": ok}
    p_ok = all(v["within_tolerance"] for v in p.values())
    d1 = dists["MD14"]
    tl_obs = t_lambda_gyr(RHO_OBS)
    item1 = {"median": d1["median"], "lo": d1["lo"], "hi": d1["hi"], "rho_obs": RHO_OBS, "q": d1["q_planck2018"],
             "peak_entropy_gyr": rates["MD14"]["peak_gyr"], "t_lambda_gyr": tl_obs,
             "t_lambda_over_peak": tl_obs / rates["MD14"]["peak_gyr"], "label": label_q(d1["q_planck2018"])}
    item2 = {k: {"median": dists[k]["median"], "lo": dists[k]["lo"], "hi": dists[k]["hi"], "q": dists[k]["q_planck2018"],
                 "peak_entropy_gyr": rates[k]["peak_gyr"]} for k in ("MF17", "MD14_kroupa")}
    item2["MD14_paper_rho"] = {"rho": RHO_OBS_PAPER, "q": d1["q_paper"]}
    verdict = item1["label"] if p_ok else "the published distribution is not reproduced; " + item1["label"]
    worst = max(abs(v["table"] / v["direct"] - 1.0) for k in table_check for v in table_check[k].values() if v["direct"] > 0)
    result = {
        "unit": "COSMOS-CAUSAL-ENTROPIC-20261211",
        "versions": {"python": sys.version.split()[0], "numpy": numpy.__version__, "scipy": scipy.__version__},
        "inputs": {"planck2018": PLANCK2018, "paper_cosmology": PAPER_COSMO, "rho_obs_planck2018": RHO_OBS,
                   "rho_obs_paper": RHO_OBS_PAPER, "imfs": IMFS, "m_min": M_MIN, "m_cap": M_CAP, "m_break": M_BREAK,
                   "dt_cap_gyr": DT_CAP, "dt_end_gyr": DT_END, "t_range_gyr": [T_LO, T_HI], "n_t": N_T,
                   "registered_log_rho_range": [REG_LO, REG_HI], "wide_log_rho_grid": [float(LOG_RHO[0]), float(LOG_RHO[-1]), 0.025],
                   "published": PUBLISHED, "tolerance": {"median": TOL_MEDIAN, "edge": TOL_EDGE},
                   "t0_paper_gyr": T0_PAPER, "t_floor_h_gyr": T_FLOOR_H, "t0_planck2018_gyr": age_gyr(PLANCK2018)},
        "geometry": {"I_total": I_TOTAL, "conformal_lifetime_coeff": 2.0 * I_TOTAL / 3.0, "u_edge": U_EDGE,
                     "t_edge_over_t_lambda": 2.0 * U_EDGE / 3.0},
        "p": p, "p_ok": p_ok, "item1": item1, "item2": item2,
        "peaks_gyr": {k: rates[k]["peak_gyr"] for k in rates},
        "distributions": {k: {e: v for e, v in dists[k].items() if e != "weights"} for k in dists},
        "weights": {k: dists[k]["weights"] for k in dists},
        "table_check": table_check, "table_check_worst_relative": worst, "rate_samples": rate_samples,
        "verdict": verdict, "numerics": {"warnings": [str(x.message)[:200] for x in caught], "epsrel": [EPS_RATE, EPS_W]},
    }
    with open(out_path, "w") as handle:
        json.dump(result, handle, indent=1)
    print("P:", {k: ({e: round(r, 3) for e, r in v["ratios"].items()}, v["within_tolerance"]) for k, v in p.items()})
    print("item 1: median %.4g band %.4g to %.4g q %.4f peak %.3f Gyr t_L/peak %.3f" % (
        item1["median"], item1["lo"], item1["hi"], item1["q"], item1["peak_entropy_gyr"], item1["t_lambda_over_peak"]))
    print("item 2:", {k: ("q %.4f" % v["q"], "median %.4g" % v["median"]) for k, v in item2.items() if "median" in v},
          "q at the paper's rho %.4f" % item2["MD14_paper_rho"]["q"])
    print("table check worst %.2e; warnings %d" % (worst, len(caught)))
    print("verdict:", verdict)


if __name__ == "__main__":
    main(sys.argv[1])
