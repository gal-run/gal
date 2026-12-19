"""Independent check of observer_boundary.py with mpmath at 30 digits. It imports nothing from the main script.

Usage: observer_boundary_checks.py <result.json> <checks.json>
Integrals are taken in the scale factor a (the main run uses s = sqrt(a)), split at fixed break points.
"""
import json
import sys

import mpmath as mp

mp.mp.dps = 30
TOL = mp.mpf("1e-7")
C = mp.mpf("299792.458")
GYR = mp.mpf("977.7922216807891")
WR = mp.mpf("4.184e-5")
WG = mp.mpf("2.4728e-5")
WB = mp.mpf("0.02237")
WM = mp.mpf("0.1430")
THETA = mp.mpf("1.04109e-2")
ZS = mp.mpf("1089.92")
RS = mp.mpf("144.43")
BREAKS = [mp.mpf(10) ** k for k in (-8, -6, -5, -4, -3, -2, -1)]


def integral(f, lo, hi):
    pts = [lo] + [b for b in BREAKS if lo < b < hi] + [hi]
    return mp.quad(f, pts)


def conformal(om, orad, ol, lo=mp.mpf(0)):
    return integral(lambda a: 1 / mp.sqrt(orad + om * a + ol * a ** 4), lo, mp.mpf(1))


def age(om, orad):
    return integral(lambda a: a / mp.sqrt(orad + om * a), mp.mpf(0), mp.mpf(1))


def mode(n, orad, matter=True):
    def f(ol):
        om, o_r = (1 - orad - ol, orad) if matter else (mp.mpf(0), 1 - ol)
        return ol - (n * mp.pi) ** 2 / (6 * conformal(om, o_r, ol) ** 2)
    hi = (1 - orad - mp.mpf("1e-9")) if matter else 1 - mp.mpf("1e-12")
    return mp.findroot(f, (mp.mpf("1e-6"), hi), solver="anderson", tol=mp.mpf("1e-22"))


def zfit(wb, wm):
    g1 = mp.mpf("0.0783") * wb ** mp.mpf("-0.238") / (1 + mp.mpf("39.5") * wb ** mp.mpf("0.763"))
    g2 = mp.mpf("0.560") / (1 + mp.mpf("21.1") * wb ** mp.mpf("1.81"))
    return 1048 * (1 + mp.mpf("0.00124") * wb ** mp.mpf("-0.738")) * (1 + g1 * wm ** g2)


def rsound(wm, zs):
    rb = 3 * WB / (4 * WG)
    return C / 100 * integral(lambda a: 1 / (mp.sqrt(3 * (1 + rb * a)) * mp.sqrt(WR + wm * a)), mp.mpf(0), 1 / (1 + zs))


def dstar(wm, zs):
    return C / 100 * integral(lambda a: 1 / mp.sqrt(WR + wm * a), 1 / (1 + zs), mp.mpf(1))


def main(result_path, out_path):
    main_run = json.load(open(result_path))
    rows = []

    def compare(name, mine, theirs, tol=TOL):
        d = abs(mine - mp.mpf(repr(theirs)))
        rows.append(dict(name=name, check=mp.nstr(mine, 20), main=repr(theirs), difference=mp.nstr(d, 5),
                         tolerance=mp.nstr(tol, 3), agrees=bool(d <= tol)))

    p = main_run["item_p"]
    for key, row in p["by_h"].items():
        h = mp.mpf(key)
        orad = WR / h ** 2
        ol = mode(2, orad)
        compare("P fraction at h=" + key, ol, row["omega_lambda"])
        compare("P x_c at h=" + key, conformal(1 - orad - ol, orad, ol), row["x_c"])
        for name, value in (("2023", mp.mpf("0.671")), ("2025", mp.mpf(2) / 3)):
            om = 1 - orad - value
            lo = 1 / (1 + ZS)
            compare("P ratio %s at h=%s" % (name, key), conformal(om, orad, 0, lo) / conformal(om, orad, value, lo),
                    row["ratio_" + name])
            compare("P age %s at h=%s" % (name, key), age(om, orad) * GYR / mp.mpf("73.2"), row["age_%s_gyr_at_73.2" % name])
    compare("P fraction without radiation", mode(2, mp.mpf(0)), p["without_radiation"]["omega_lambda"])
    compare("P fraction radiation only", mode(2, None, matter=False), p["radiation_only"]["omega_lambda"])

    for row in main_run["item1_modes"]["modes"]:
        n = row["n"]
        for key in ("h_0.674", "h_0.732"):
            compare("mode %d at %s" % (n, key), mode(n, WR / mp.mpf(key[2:]) ** 2), row[key]["omega_lambda"])
        compare("mode %d without radiation" % n, mode(n, mp.mpf(0)), row["without_radiation"]["omega_lambda"])

    two = main_run["item2_hubble"]
    factor = {}
    for m in ("fit", "fixed"):
        zs = zfit(WB, WM) if m == "fit" else ZS
        raw = rsound(WM, zs)
        factor[m] = RS / raw
        compare("calibration integral, " + m, raw, two["calibration_at_planck_densities"][m]["r_star_integral"])
    for name, constant in (("2025", mp.mpf(2) / 3), ("2023", mp.mpf("0.671"))):
        wm_of = lambda h, c=constant: (1 - c) * h * h - WR
        for m in ("fit", "fixed"):
            def miss(h):
                wm = wm_of(h)
                zs = zfit(WB, wm) if m == "fit" else ZS
                return factor[m] * rsound(wm, zs) / dstar(wm, zs) - THETA
            h_a = mp.findroot(miss, (mp.mpf("0.4"), mp.mpf("1.4")), solver="anderson", tol=mp.mpf("1e-22"))
            compare("h_A %s, %s" % (name, m), h_a, two[name][m]["h_A"])
        compare("h_B " + name, mp.sqrt((WM + WR) / (1 - constant)), two[name]["h_B"])
        h_p = mp.findroot(lambda h: dstar(wm_of(h), ZS) * THETA - RS, (mp.mpf("0.4"), mp.mpf("1.4")),
                          solver="anderson", tol=mp.mpf("1e-22"))
        compare("h_P " + name, h_p, two[name]["h_P"])

    three = main_run["item3c_age_2020"]
    compare("2020 age, two thirds of the Hubble time", mp.mpf(2) / 3 * GYR / mp.mpf("67.4"), three["two_thirds_of_hubble_time_gyr"])
    compare("2020 age with eq. 19", 2 / (3 * mp.sqrt(1 - mp.mpf("0.685"))) * GYR / mp.mpf("67.4"), three["with_eq_19_gyr"])

    # closed forms as tests of this script's own quadrature
    own = [dict(name="conformal age of the matter universe is 2", difference=mp.nstr(abs(conformal(mp.mpf(1), mp.mpf(0), mp.mpf(0)) - 2), 5)),
           dict(name="age of the matter universe is 2/3", difference=mp.nstr(abs(age(mp.mpf(1), mp.mpf(0)) - mp.mpf(2) / 3), 5))]
    ok = all(r["agrees"] for r in rows) and all(mp.mpf(o["difference"]) < mp.mpf("1e-20") for o in own)
    json.dump(dict(mpmath=mp.__version__, digits=mp.mp.dps, all_agree=bool(ok), failures=[r["name"] for r in rows if not r["agrees"]],
                   comparisons=len(rows), own_quadrature=own, rows=rows), open(out_path, "w"), indent=1)
    print("all agree:", ok, "| comparisons:", len(rows), "| failures:", [r["name"] for r in rows if not r["agrees"]])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
