"""Test of Barrow and Shaw's curvature prediction from a causally restricted variation of Lambda.

Registered in private record monorepo#5404 comment 7424581864 .
Usage: causal_variation_curvature.py <result.json>

Eq. 3 of arXiv:1105.3105 in units of H0, with s = sqrt(a), g = s^8 E^2 = Or + Om s^2 + Ok s^4 + OL s^8,
tau(s) = int 2 s/sqrt(g), J(s) = int dtau/H^2 = int 2 s^9/g^(3/2), A = a E J/6:
    -Ok = 3 zeta Ob  int (tau0-tau)^3 J s ds / int s^3 (tau0-tau)^2 (4 tau0 + 2 tau) J ds .
"""
import json
import math
import sys
import warnings

import numpy
import scipy
from scipy import integrate, optimize

OMEGA_R_H2 = 4.184e-5
PUBLISHED = dict(omega_lambda=0.73, omega_b=0.0423, t_cmb=2.725, zeta=0.5, h=0.704, omega_k=(-0.0055, -0.0056))
PLANCK = dict(omega_lambda=0.6847, h=0.6736, omega_b_h2=0.02237)
MEASURED = dict(planck_bao=(0.0007, 0.0019), planck=(-0.0106, 0.0065))
COUNT = dict(quadratures=0, largest_error_estimate=0.0)


def quad(f, a, b, rtol):
    value, error = integrate.quad(f, a, b, epsabs=0.0, epsrel=rtol, limit=300)
    COUNT["quadratures"] += 1
    if value != 0.0:
        COUNT["largest_error_estimate"] = max(COUNT["largest_error_estimate"], abs(error / value))
    return value


def background(orad, om, ok, ol):
    g = lambda s: orad + om * s * s + ok * s ** 4 + ol * s ** 8
    tau = lambda s: quad(lambda x: 2.0 * x / math.sqrt(g(x)), 0.0, s, 1e-12)
    jay = lambda s: quad(lambda x: 2.0 * x ** 9 / g(x) ** 1.5, 0.0, s, 1e-12)
    return g, tau, jay


def ratio(orad, ok, ol):
    """N/D of the equation above for a background with curvature ok."""
    om = 1.0 - ol - orad - ok
    _, tau, jay = background(orad, om, ok, ol)
    tau0 = tau(1.0)
    top = quad(lambda s: (tau0 - tau(s)) ** 3 * jay(s) * s, 0.0, 1.0, 1e-10)
    bottom = quad(lambda s: s ** 3 * (tau0 - tau(s)) ** 2 * (4.0 * tau0 + 2.0 * tau(s)) * jay(s), 0.0, 1.0, 1e-10)
    return top / bottom


def curvature(orad, ol, ob, zeta):
    """Self-consistent Ok: the root of Ok + 3 zeta Ob N/D(Ok)."""
    f = lambda ok: ok + 3.0 * zeta * ob * ratio(orad, ok, ol)
    return optimize.brentq(f, -0.1, 0.0, xtol=1e-13, rtol=1e-12)


def sigma(value, measured):
    return (value - measured[0]) / measured[1]


def item_p():
    scale = (PUBLISHED["t_cmb"] / 2.7255) ** 4
    rows = {}
    for label, h in (("h_0.704", 0.704), ("h_0.680", 0.68), ("h_0.720", 0.72), ("without_radiation", None)):
        orad = 0.0 if h is None else OMEGA_R_H2 * scale / h ** 2
        rows[label] = dict(omega_r=orad, omega_k=curvature(orad, PUBLISHED["omega_lambda"], PUBLISHED["omega_b"], PUBLISHED["zeta"]))
    ok = rows["h_0.704"]["omega_k"]
    holds = min(abs(ok - v) for v in PUBLISHED["omega_k"]) <= 0.0003
    return dict(published=PUBLISHED, cases=rows, holds=bool(holds))


def planck_inputs():
    h = PLANCK["h"]
    return OMEGA_R_H2 / h ** 2, PLANCK["omega_lambda"], PLANCK["omega_b_h2"] / h ** 2


def item_1_2():
    orad, ol, ob = planck_inputs()
    rows = {}
    for zeta in (0.35, 0.5, 0.65):
        ok = curvature(orad, ol, ob, zeta)
        rows["%.2f" % zeta] = dict(omega_k=ok, sigma_planck_bao=sigma(ok, MEASURED["planck_bao"]), sigma_planck=sigma(ok, MEASURED["planck"]))
    floor = MEASURED["planck_bao"][0] - 2.0 * MEASURED["planck_bao"][1]
    zeta_max = optimize.brentq(lambda z: curvature(orad, ol, ob, z) - floor, 0.01, 1.0, xtol=1e-10, rtol=1e-10)
    return dict(inputs=dict(omega_r=orad, omega_lambda=ol, omega_b=ob), measured=MEASURED, by_zeta=rows,
                two_sigma_floor=floor, largest_zeta_within_two_sigma_of_planck_bao=zeta_max)


def item_3(ok):
    """A = d ln a / d Lambda at fixed conformal time against a finite difference, at the Planck inputs. Lambda = 3 OL in these units."""
    orad, ol, _ = planck_inputs()
    om = 1.0 - ol - orad - ok
    eps = 1e-4
    g, tau, jay = background(orad, om, ok, ol)
    rows = []
    for a in (0.1, 0.3, 0.5, 0.8, 1.0):
        s = math.sqrt(a)
        target = quad(lambda x: 2.0 * x / math.sqrt(g(x)), 0.0, s, 1e-13)
        formula = (math.sqrt(g(s)) / s ** 2) * jay(s) / 6.0          # a E J / 6 = d ln a / d Lambda
        ends = []
        for sign in (1.0, -1.0):
            g2 = lambda x, lam=ol * (1.0 + sign * eps): orad + om * x * x + ok * x ** 4 + lam * x ** 8
            miss = lambda y: quad(lambda x: 2.0 * x / math.sqrt(g2(x)), 0.0, y, 1e-13) - target
            ends.append(optimize.brentq(miss, 0.5 * s, 1.5 * s, xtol=1e-15, rtol=1e-14))
        finite = (2.0 * math.log(ends[0]) - 2.0 * math.log(ends[1])) / (2.0 * eps * 3.0 * ol)
        rows.append(dict(a=a, formula=formula, finite_difference=finite, relative_difference=abs(formula / finite - 1.0)))
    return dict(relative_step=eps, rows=rows, agrees=bool(max(r["relative_difference"] for r in rows) <= 1e-5))


def item_4():
    orad, _, ob = planck_inputs()
    rows = []
    for i in range(9):
        ol = 0.5 + 0.05 * i
        ok = curvature(orad, ol, ob, 0.5)
        rows.append(dict(omega_lambda=ol, omega_k=ok, minus_two_omega_k_over_zeta_omega_b=-2.0 * ok / (0.5 * ob)))
    return dict(zeta=0.5, omega_b=ob, rows=rows)


def verdict(p, one):
    if not p["holds"]:
        return "not reproduced"
    s = {z: abs(r["sigma_planck_bao"]) for z, r in one["by_zeta"].items()}
    if s["0.50"] > 3.0 and all(v > 2.0 for v in s.values()) and one["largest_zeta_within_two_sigma_of_planck_bao"] < 0.35:
        return "disfavoured by the measured curvature over the authors' range of zeta_b"
    if s["0.50"] <= 2.0:
        return "consistent with the measured curvature"
    return "undecided"


def main(path):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        p = item_p()
        one = item_1_2()
        three = item_3(one["by_zeta"]["0.50"]["omega_k"])
        four = item_4()
        eds = ratio(0.0, 0.0, 0.0)
        result = dict(
            unit="COSMOS-CAUSAL-VARIATION-CURVATURE-20261204",
            versions=dict(python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__),
            item_p=p, item1_item2=one, item3_response=three, item4_table=four,
            matter_only_ratio=dict(value=eds, exact="7/90", difference=abs(eds - 7.0 / 90.0)),
            verdict=verdict(p, one),
            numerics=dict(quadratures=COUNT["quadratures"], largest_quadrature_error_estimate=COUNT["largest_error_estimate"],
                          warnings=[str(w.message) for w in caught]))
    with open(path, "w") as handle:
        json.dump(result, handle, indent=1)
        handle.write("\n")
    print("verdict:", result["verdict"])
    print("P holds:", p["holds"], "| item 3 agrees:", three["agrees"], "| quadratures:", COUNT["quadratures"], "| warnings:", len(caught))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
