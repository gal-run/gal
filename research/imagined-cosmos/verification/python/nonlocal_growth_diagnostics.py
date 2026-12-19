"""Diagnostics D1 and D2 of Amendment 2 to COSMOS-NONLOCAL-GROWTH-20261205.

Usage: nonlocal_growth_diagnostics.py <diagnostics.json>
Uses the background solver of nonlocal_growth.py unchanged; D2 replaces one term of the V equation by the form printed
in eq. 3.9 of arXiv:1908.11223.
"""
import json
import math
import sys

import numpy

import nonlocal_growth as ng


def log_fits(bg, sign):
    """Least-squares line of ln(sign f) against Y in the three registered windows."""
    out = {}
    for z_max in ng.WINDOWS:
        ns = numpy.linspace(-math.log(1.0 + z_max), 0.0, 200)
        pts = [(v["Y"], math.log(sign * v["f"])) for v in (bg.values(n) for n in ns) if sign * v["f"] > 0.0]
        if len(pts) < 20:
            out["z<=%g" % z_max] = dict(points=len(pts))
            continue
        slope, intercept = numpy.polyfit([p[0] for p in pts], [p[1] for p in pts], 1)
        out["z<=%g" % z_max] = dict(points=len(pts), slope=float(slope), offset=float(-intercept / slope))
    return out


def near(fits, ref):
    return bool(any("slope" in w and abs(w["slope"] - ref["slope"]) <= 0.1 and abs(w["offset"] - ref["offset"]) <= 0.2 for w in fits.values()))


class PrintedSource(ng.Background):
    """Zero-data branch with the source of eq. 3.9 of arXiv:1908.11223: -6 (2 + xi) F'/X' instead of -6 (2 + xi) F'/Y'."""

    def __init__(self, cos, n_i):
        self.cos, self.kind, self.n_i, self.n_on = cos, "Z", n_i, n_i
        base0 = [-1.5, 0.75, -1.2, -0.2, -1.5, 0.375]
        first = ng.solve(lambda n, s: ng.base_rhs(cos, n, s), (ng.N_START, n_i), base0)
        start = list(first.y[:, -1]) + [0.0, 0.0, float(first.y[3, -1])]

        def rhs(n, s):
            x1, y1, q1, f1cap = s[:4]
            v, u, f1 = s[6:9]
            p = q1 - 2.0 * f1cap
            a_ = cos.big_a(n)
            return ng.base_rhs(cos, n, s) + [u - 3.0 * v, -(6.0 + cos.xi(n)) * u - 12.0 * a_ * (x1 / y1) * v - 6.0 * a_ * cos.y(n) * p / x1,
                                             -4.0 * f1 + p + 2.0 * x1 * v]
        self.sol = ng.solve(rhs, (n_i, 0.0), start)


def main(out_path):
    dw, dd = ng.PUBLISHED["deser_woodard"], ng.PUBLISHED["ding_deng"]
    cos = ng.Cosmos(dw["om"], dw["om"] / dw["ratio"])
    a = ng.Background(cos, "A")
    fits = log_fits(a, -1.0)
    matter = []
    for z in (30.0, 10.0, 3.0):
        v = a.values(-math.log(1.0 + z))
        eps = cos.ol / cos.om / (1.0 + z) ** 3
        matter.append(dict(z=z, V_over_eps=v["V"] / eps, f_over_eps=v["f"] / eps, dY_dN=v["dY"], dX_dN=v["dX"]))
    today = a.values(0.0)
    d1 = dict(inputs=dw, fits_of_ln_minus_f=fits, magnitude_reproduced=near(fits, dw), f_today=today["f"], Y_today=today["Y"],
              published_fit_at_Y_today=math.exp(dw["slope"] * (today["Y"] - dw["offset"])),
              sign_change_of_f=a.zeros(lambda v: v["f"], z_max=1.0e6), matter_era=matter, matter_era_expected=dict(V_over_eps=0.1, f_over_eps=-0.4, slope=9.0 / 8.0))
    cos2 = ng.Cosmos(dd["om"], dd["orad"])
    b = PrintedSource(cos2, -16.0)
    poles = b.zeros(lambda v: v["F"] + 6.0 * v["V"])
    fits_plus, fits_minus = log_fits(b, 1.0), log_fits(b, -1.0)
    t2 = b.values(0.0)
    d2 = dict(inputs=dd, today={k: t2[k] for k in ("X", "Y", "F", "V", "f", "U")}, zeros_of_F_plus_6V=poles,
              pole_reproduced=bool(any(abs(p["n"] - dd["pole_n"]) <= 0.01 for p in poles)),
              fits_of_ln_f=fits_plus, fits_of_ln_minus_f=fits_minus, fit_reproduced=bool(near(fits_plus, dd) or near(fits_minus, dd)),
              V_profile=[dict(z=z, V=b.values(-math.log(1.0 + z))["V"], F=b.values(-math.log(1.0 + z))["F"]) for z in (5.0, 2.0, 1.0, 0.5, 0.39, 0.2, 0.0)])
    with open(out_path, "w") as handle:
        json.dump(dict(unit="COSMOS-NONLOCAL-GROWTH-20261205", amendment=2, d1=d1, d2=d2), handle, indent=1)
        handle.write("\n")
    print("D1 magnitude reproduced:", d1["magnitude_reproduced"], "| fits:", fits)
    print("D1 f today:", d1["f_today"], "| published fit at today's Y:", d1["published_fit_at_Y_today"], "| sign change:", d1["sign_change_of_f"])
    print("D1 matter era:", matter)
    print("D2 pole reproduced:", d2["pole_reproduced"], "| zeros:", poles, "| today:", d2["today"])
    print("D2 fits ln f:", fits_plus, "| ln(-f):", fits_minus, "| fit reproduced:", d2["fit_reproduced"])
    print("D2 profile:", d2["V_profile"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
