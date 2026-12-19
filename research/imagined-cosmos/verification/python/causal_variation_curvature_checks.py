"""Independent check of causal_variation_curvature.py with mpmath at 30 digits. It imports nothing from the main script.

Usage: causal_variation_curvature_checks.py <result.json> <checks.json>
Variable u = a^(1/4) (the main run uses s = sqrt(a)); composite Gauss-Legendre with its own nodes, cumulative inner integrals.
"""
import json
import sys

import mpmath as mp

mp.mp.dps = 30
TOL = mp.mpf("1e-6")
WR = mp.mpf("4.184e-5")


def gauss_legendre(n):
    """Nodes and weights on [-1, 1] by Newton's method on the Legendre recurrence."""
    nodes, weights = [], []
    for i in range(1, n + 1):
        x = mp.cos(mp.pi * (i - mp.mpf("0.25")) / (n + mp.mpf("0.5")))
        for _ in range(100):
            p0, p1 = mp.mpf(1), x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            step = p1 / dp
            x -= step
            if abs(step) < mp.mpf(10) ** (-(mp.mp.dps - 2)):
                break
        nodes.append(x)
        weights.append(2 / ((1 - x * x) * dp * dp))
    return nodes, weights


NODES, WEIGHTS = gauss_legendre(30)


def panel(f, lo, hi):
    half, mid = (hi - lo) / 2, (hi + lo) / 2
    return half * sum(w * f(mid + half * x) for x, w in zip(NODES, WEIGHTS))


def ratio(orad, ok, ol, panels=12):
    om = 1 - ol - orad - ok
    g = lambda u: orad + om * u ** 4 + ok * u ** 8 + ol * u ** 16
    dtau = lambda u: 4 * u ** 3 / mp.sqrt(g(u))
    djay = lambda u: 4 * u ** 19 / g(u) ** mp.mpf("1.5")
    edges = [mp.mpf(i) / panels for i in range(panels + 1)]
    points = []                                   # (u, weight, tau, J) at every outer node
    tau_start = jay_start = mp.mpf(0)
    for lo, hi in zip(edges[:-1], edges[1:]):
        half, mid = (hi - lo) / 2, (hi + lo) / 2
        for x, w in zip(NODES, WEIGHTS):
            u = mid + half * x
            points.append((u, half * w, tau_start + panel(dtau, lo, u), jay_start + panel(djay, lo, u)))
        tau_start += panel(dtau, lo, hi)
        jay_start += panel(djay, lo, hi)
    tau0 = tau_start
    top = sum(w * (tau0 - t) ** 3 * j * 2 * u ** 3 for u, w, t, j in points)
    bottom = sum(w * 2 * u ** 7 * (tau0 - t) ** 2 * (4 * tau0 + 2 * t) * j for u, w, t, j in points)
    return top / bottom


def curvature(orad, ol, ob, zeta, panels=12):
    """Fixed-point iteration of Ok = -3 zeta Ob N/D(Ok); the map contracts strongly because N/D depends weakly on Ok."""
    ok = mp.mpf(0)
    for _ in range(40):
        new = -3 * zeta * ob * ratio(orad, ok, ol, panels)
        if abs(new - ok) < mp.mpf("1e-14"):
            return new
        ok = new
    raise RuntimeError("fixed point did not converge")


def main(result_path, out_path):
    r = json.load(open(result_path))
    rows = []

    def compare(name, mine, theirs, tol=TOL):
        d = abs(mine - mp.mpf(repr(theirs)))
        rows.append(dict(name=name, check=mp.nstr(mine, 18), main=repr(theirs), difference=mp.nstr(d, 5), tolerance=mp.nstr(tol, 3), agrees=bool(d <= tol)))

    pub = r["item_p"]["published"]
    scale = (mp.mpf(repr(pub["t_cmb"])) / mp.mpf("2.7255")) ** 4
    for label, case in r["item_p"]["cases"].items():
        orad = mp.mpf(0) if label == "without_radiation" else WR * scale / mp.mpf(label[2:]) ** 2
        compare("P " + label, curvature(orad, mp.mpf(repr(pub["omega_lambda"])), mp.mpf(repr(pub["omega_b"])), mp.mpf(repr(pub["zeta"]))), case["omega_k"])

    h = mp.mpf("0.6736")
    orad, ol, ob = WR / h ** 2, mp.mpf("0.6847"), mp.mpf("0.02237") / h ** 2
    one = r["item1_item2"]
    for zeta, row in one["by_zeta"].items():
        ok = curvature(orad, ol, ob, mp.mpf(zeta))
        compare("item 1 zeta=" + zeta, ok, row["omega_k"])
        compare("item 2 sigma (Planck+BAO) zeta=" + zeta, (ok - mp.mpf("0.0007")) / mp.mpf("0.0019"), row["sigma_planck_bao"], mp.mpf("1e-3"))
        compare("item 2 sigma (Planck) zeta=" + zeta, (ok - mp.mpf("-0.0106")) / mp.mpf("0.0065"), row["sigma_planck"], mp.mpf("1e-3"))
    zmax = mp.mpf(repr(one["largest_zeta_within_two_sigma_of_planck_bao"]))
    compare("item 2 curvature at the largest zeta equals the two-sigma floor", curvature(orad, ol, ob, zmax), one["two_sigma_floor"])

    for row in r["item4_table"]["rows"]:
        compare("item 4 OL=%.2f" % row["omega_lambda"], curvature(orad, mp.mpf(repr(round(row["omega_lambda"], 2))), ob, mp.mpf("0.5")), row["omega_k"])

    # item 3: the response formula against this script's own finite difference at a = 0.5
    ok = mp.mpf(repr(one["by_zeta"]["0.50"]["omega_k"]))
    om = 1 - ol - orad - ok
    eps = mp.mpf("1e-6")

    def tau_of(a, lam):
        return mp.quad(lambda x: 1 / mp.sqrt(orad + om * x + ok * x ** 2 + lam * x ** 4), [0, mp.mpf("1e-4"), mp.mpf("1e-2"), a])

    a = mp.mpf("0.5")
    target = tau_of(a, ol)
    ends = [mp.findroot(lambda y, lam=ol * (1 + sgn * eps): tau_of(y, lam) - target, a, tol=mp.mpf("1e-25")) for sgn in (1, -1)]
    finite = (mp.log(ends[0]) - mp.log(ends[1])) / (2 * eps * 3 * ol)
    e = lambda x: mp.sqrt(orad / x ** 4 + om / x ** 3 + ok / x ** 2 + ol)
    jay = mp.quad(lambda x: 1 / (x ** 2 * e(x) ** 3), [0, mp.mpf("1e-4"), mp.mpf("1e-2"), a])
    formula = a * e(a) * jay / 6
    main_row = [x for x in r["item3_response"]["rows"] if x["a"] == 0.5][0]
    compare("item 3 formula at a=0.5", formula, main_row["formula"], mp.mpf("1e-8"))
    compare("item 3 finite difference at a=0.5", finite, main_row["finite_difference"], mp.mpf("1e-7"))

    eds = ratio(mp.mpf(0), mp.mpf(0), mp.mpf(0))
    finer = ratio(orad, mp.mpf("-0.007"), ol, panels=18)
    coarse = ratio(orad, mp.mpf("-0.007"), ol, panels=12)
    own = [dict(name="matter-only ratio is 7/90", difference=mp.nstr(abs(eds - mp.mpf(7) / 90), 5)),
           dict(name="12 panels against 18 panels at the Planck inputs", difference=mp.nstr(abs(finer - coarse), 5))]
    ok_all = all(x["agrees"] for x in rows) and all(mp.mpf(o["difference"]) < mp.mpf("1e-12") for o in own)
    json.dump(dict(mpmath=mp.__version__, digits=mp.mp.dps, all_agree=bool(ok_all), failures=[x["name"] for x in rows if not x["agrees"]],
                   comparisons=len(rows), own_quadrature=own, rows=rows), open(out_path, "w"), indent=1)
    print("all agree:", ok_all, "| comparisons:", len(rows), "| failures:", [x["name"] for x in rows if not x["agrees"]], "| own:", own)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
