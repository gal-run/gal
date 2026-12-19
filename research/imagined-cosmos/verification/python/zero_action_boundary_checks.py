#!/usr/bin/env python3
"""Independent check of the zero-action-boundary unit (ZERO-ACTION-BOUNDARY-PROTOCOL.md): mpmath at 30 digits.

Nothing is imported from zero_action_boundary.py. Without radiation the conformal time is closed,
    eta = sqrt(a_L/Om) h(a/a_L),   a_L^3 = Om/OL,   h(x) = 2 sqrt(x) 2F1(1/6, 1/2; 7/6; -x^3),
and every entry point is a pure number x = a_entry/a_L, found from integrals in u = sqrt(x). With radiation
everything is integrated by composite Gauss-Legendre quadrature in v = sqrt(Or + Om a),
    d eta = (2/Om) dv / sqrt(1 + OL a^4/v^2),   a = (v^2 - Or)/Om,
on panels that double from v = sqrt(Or) and then keep a fixed width; eta at a node comes from a second rule on
[panel start, node]. The main run integrates differential equations in sqrt(a) instead.

Usage: python3 zero_action_boundary_checks.py <main result.json> <checks.json>
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 30
ZERO, ONE = mp.mpf(0), mp.mpf(1)
OMEGA_R = mp.mpf("4.2e-5")
A_STAR = mp.mpf("9.2e-4")
NODES = 24
TOL_ENTRY = 1e-7          # registered: a_entry and chi_entry under (A), (B), (C)
TOL_ANGLE = 1e-5          # degrees; what 1e-7 in chi_entry and chi_CMB allows
TOL_G21 = 1e-5            # registered: (A') and (A'')
A_CUT = mp.mpf("3e-5")    # (A'): below this the oscillating factor is replaced by its mean, 1
MEASURES = "ABC"
COMPANION = "H"           # item 6 (Amendment 4): the form of arXiv:1911.13199 eq. 25, weight eta^2 a^3 (a^2 E^2 eta^2 - 1)


def gauss_legendre(n):
    """Nodes and weights on [-1, 1] by Newton's iteration on the Legendre polynomial."""
    rule = []
    with mp.workdps(mp.mp.dps + 10):
        for k in range(1, n + 1):
            x = mp.cos(mp.pi * (k - ONE / 4) / (n + ONE / 2))
            for sweep in range(9):
                p0, p1 = ONE, x
                for j in range(2, n + 1):
                    p0, p1 = p1, ((2 * j - 1) * x * p1 - (j - 1) * p0) / j
                slope = n * (x * p1 - p0) / (x * x - 1)
                if sweep < 8:
                    x -= p1 / slope
            rule.append((x, 2 / ((1 - x * x) * slope * slope)))
    return [(+x, +w) for x, w in rule]


RULE = gauss_legendre(NODES)


def rule_defect():
    """Largest error of the rule on the even powers it must integrate exactly."""
    return max(abs(mp.fsum(w * x ** (2 * m) for x, w in RULE) - mp.mpf(2) / (2 * m + 1)) for m in range(NODES))


class Universe:
    """Flat universe with matter, radiation and a constant, in the variable v = sqrt(Or + Om a)."""

    def __init__(self, ol, orad):
        self.ol, self.orad = mp.mpf(ol), mp.mpf(orad)
        self.om = ONE - self.ol - self.orad
        self.v0 = mp.sqrt(self.orad)
        self.a_l = mp.cbrt(self.om / self.ol)
        self.width = mp.mpf("0.15") * mp.sqrt(self.om * self.a_l)

    def a_of(self, v):
        return (v * v - self.orad) / self.om

    def v_of(self, a):
        return mp.sqrt(self.orad + self.om * a)

    def deta(self, v):
        a = self.a_of(v)
        return 2 / (self.om * mp.sqrt(1 + self.ol * a ** 4 / (v * v)))

    def panels(self, v_end):
        edges = [self.v0]
        step = self.v0 if self.orad > 0 else self.width
        while True:
            step = min(step, self.width)
            if edges[-1] + step >= v_end - step / 4:
                edges.append(v_end)
                return edges
            edges.append(edges[-1] + step)
            step *= 2

    def eta(self, a):
        edges = self.panels(self.v_of(a))
        total = ZERO
        for lo, hi in zip(edges, edges[1:]):
            half, mid = (hi - lo) / 2, (hi + lo) / 2
            total += half * mp.fsum(w * self.deta(mid + half * x) for x, w in RULE)
        return total

    def march(self, edges, eta, integrands):
        """Carry eta across the panels and integrate each f(a, eta) d eta."""
        totals = [ZERO] * len(integrands)
        for lo, hi in zip(edges, edges[1:]):
            half, mid = (hi - lo) / 2, (hi + lo) / 2
            gain = ZERO
            for x, w in RULE:
                v = mid + half * x
                reach = (v - lo) / 2
                eta_v = eta + reach * mp.fsum(w2 * self.deta(lo + reach * (1 + x2)) for x2, w2 in RULE)
                rate = self.deta(v)
                gain += w * rate
                a = self.a_of(v)
                for i, f in enumerate(integrands):
                    totals[i] += half * w * rate * f(a, eta_v)
            eta += half * gain
        return eta, totals

    def source(self, name, a, eta):
        """Per unit eta: weight times (Om a^-3 + 2 Or a^-4 - 2 OL)."""
        if name in ("A", "H"):
            cone = eta ** 2 * (self.om + 2 * self.orad / a - 2 * self.ol * a ** 3)
            if name == "A":
                return cone
            return cone * (eta ** 2 * (self.orad + self.om * a + self.ol * a ** 4) / a ** 2 - 1)
        core = self.om * a + 2 * self.orad - 2 * self.ol * a ** 4
        return eta ** 3 * core if name == "B" else core

    def entry(self, name, a_guess):
        """Entry point by Newton's iteration on the upper limit of the integral."""
        v = self.v_of(a_guess)
        for _ in range(40):
            eta, (f,) = self.march(self.panels(v), ZERO, [lambda a, e: self.source(name, a, e)])
            dv = f / (self.deta(v) * self.source(name, self.a_of(v), eta))
            cap = (v - self.v0) * mp.mpf("0.3")
            dv = max(min(dv, cap), -cap)
            v -= dv
            if abs(dv) < mp.mpf(10) ** -13 * v:
                a = self.a_of(v)
                return a, self.eta(a)
        raise RuntimeError("no convergence for measure %s at Omega_Lambda %s" % (name, mp.nstr(self.ol, 8)))

    def cone_tail(self, v_from, eta_from, v_end, chi):
        """From v_from to v_end, on panels that keep the phase chi/eta within 4 pi: the integrals of
        eta^2 (1 - cos(chi/eta)) (Om + 2 Or/a) d eta and of eta^2 (1 - cos(chi/eta)) 2 a^3 d eta."""
        def numer(a, e):
            return e ** 2 * (1 - mp.cos(chi / e)) * (self.om + 2 * self.orad / a)

        def denom(a, e):
            return e ** 2 * (1 - mp.cos(chi / e)) * 2 * a ** 3

        n = d = ZERO
        v, eta, count = v_from, eta_from, 0
        while v < v_end:
            step = min(self.width, v - self.v0, 4 * mp.pi * eta ** 2 / (chi * self.deta(v)))
            nxt = v + step
            if nxt >= v_end - step / 4:
                nxt = v_end
            eta, (dn, dd) = self.march([v, nxt], eta, [numer, denom])
            n, d, v, count = n + dn, d + dd, nxt, count + 1
        return n, d, count

    def cone_rule(self, a_entry):
        """N - OL D of G21's eq. 31 at a trial entry point, as printed (with the factor replaced by its mean below
        A_CUT, and the bound on what that can change) and with the factor held at 2 where chi/eta >= pi."""
        def numer(a, e):
            return e ** 2 * (self.om + 2 * self.orad / a)

        def denom(a, e):
            return e ** 2 * 2 * a ** 3

        v_end, chi = self.v_of(a_entry), self.eta(a_entry)
        v_cut = self.v_of(A_CUT)
        eta_cut, (n0, d0) = self.march(self.panels(v_cut), ZERO, [numer, denom])
        n1, d1, panels = self.cone_tail(v_cut, eta_cut, v_end, chi)
        target = chi / mp.pi
        v = (self.v0 + v_end) / 2
        for _ in range(60):
            dv = (self.eta(self.a_of(v)) - target) / self.deta(v)
            v = v - dv if v - dv > self.v0 else (v + self.v0) / 2
            if abs(dv) < mp.mpf(10) ** -22:
                break
        else:
            raise RuntimeError("no point where eta = chi/pi")
        eta_k, (n2, d2) = self.march(self.panels(v), ZERO, [numer, denom])
        n3, d3, _ = self.cone_tail(v, eta_k, v_end, chi)
        return {"printed": (n0 + n1) - self.ol * (d0 + d1), "capped": (2 * n2 + n3) - self.ol * (2 * d2 + d3),
                "bound": n0 + self.ol * d0, "scale": n0 + n1, "chi": chi, "panels": panels, "a_kink": self.a_of(v),
                "eta_kink_gap": abs(eta_k - target)}


# ---------------------------------------------------------------- without radiation: closed forms

def h(x):
    return 2 * mp.sqrt(x) * mp.hyp2f1(ONE / 6, ONE / 2, mp.mpf(7) / 6, -x ** 3)


def ball_root():
    """The positive root of sinh 2T = 4T."""
    t = mp.mpf("1.1")
    for _ in range(60):
        dt = (mp.sinh(2 * t) - 4 * t) / (2 * mp.cosh(2 * t) - 4)
        t -= dt
        if abs(dt) < mp.mpf(10) ** -27:
            return t
    raise RuntimeError("no convergence for the root of sinh 2T = 4T")


def enclose(t):
    """Interval arithmetic: sinh 2T - 4T is negative at the lower decimal and positive at the upper one."""
    lower, upper = mp.nstr(t - mp.mpf(10) ** -25, 28), mp.nstr(t + mp.mpf(10) ** -25, 28)
    mp.iv.dps = 45

    def f(text):
        x = mp.iv.mpf(text)
        return (mp.iv.exp(2 * x) - mp.iv.exp(-2 * x)) / 2 - 4 * x

    f_lower, f_upper = f(lower), f(upper)
    return {"lower": lower, "upper": upper, "f_at_lower": str(f_lower), "f_at_upper": str(f_upper),
            "encloses": bool((f_lower < 0) is True and (f_upper > 0) is True)}


def pure_entry(name, u_guess):
    """Without radiation the rule is the vanishing of the integral over u = sqrt(a/a_L) of
    weight (1 - 2 u^6) 2/sqrt(1 + u^6), with weight h^2 (A), h^3 u^2 (B), u^2 (C) or h^2 ((1 + u^6) h^2/u^2 - 1) (H).
    Returns x = u^2."""
    def density(u):
        x = u * u
        if name == "H":
            weight = h(x) ** 2 * ((1 + x ** 3) * h(x) ** 2 / x - 1)
        else:
            weight = h(x) ** 2 if name == "A" else h(x) ** 3 * x if name == "B" else x
        return weight * (1 - 2 * u ** 6) * 2 / mp.sqrt(1 + u ** 6)

    u = mp.mpf(u_guess)
    for _ in range(40):
        du = mp.quad(density, [0, u / 2, u]) / density(u)
        u -= du
        if abs(du) < mp.mpf(10) ** -24:
            return u * u
    raise RuntimeError("no convergence for the pure entry point of measure " + name)


def bare_universe(ol, pure):
    """Without radiation, from the closed form."""
    ol = mp.mpf(ol)
    om = ONE - ol
    a_l = mp.cbrt(om / ol)
    stretch = mp.sqrt(a_l / om)
    chi_0 = stretch * h(1 / a_l)
    out = {"chi_0": chi_0, "chi_cmb": chi_0 - stretch * h(A_STAR / a_l)}
    for name, x in pure.items():
        chi = stretch * h(x)
        out[name] = {"a_entry": a_l * x, "chi_entry": chi, "theta_deg": mp.degrees(chi / out["chi_cmb"])}
    return out


def lit_universe(ol, pure, names=MEASURES):
    """With radiation, by quadrature; the closed-form entry points only start the iteration."""
    u = Universe(ol, OMEGA_R)
    chi_0 = u.eta(ONE)
    out = {"chi_0": chi_0, "chi_cmb": chi_0 - u.eta(A_STAR)}
    for name in names:
        a, chi = u.entry(name, u.a_l * pure[name])
        out[name] = {"a_entry": a, "chi_entry": chi, "theta_deg": mp.degrees(chi / out["chi_cmb"])}
    return out


# ---------------------------------------------------------------- comparison with the main run

def run(main_path, out_path):
    main = json.loads(Path(main_path).read_text())
    rows = []

    def compare(what, value, check, tol):
        gap = abs(mp.mpf(value) - check)
        rows.append({"what": what, "main": value, "check": mp.nstr(check, 18), "difference": float(gap),
                     "tolerance": tol, "agrees": bool(gap <= tol)})

    def compare_universe(tag, theirs, mine, names=MEASURES):
        compare(tag + ", chi_0", theirs["chi_0"], mine["chi_0"], TOL_ENTRY)
        compare(tag + ", chi_CMB", theirs["chi_cmb"], mine["chi_cmb"], TOL_ENTRY)
        for name in names:
            row = theirs["measures"][name]
            compare("%s, a_entry (%s)" % (tag, name), row["a_entry"], mine[name]["a_entry"], TOL_ENTRY)
            compare("%s, chi_entry (%s)" % (tag, name), row["chi_entry"], mine[name]["chi_entry"], TOL_ENTRY)
            compare("%s, angle in degrees (%s)" % (tag, name), row["theta_deg"], mine[name]["theta_deg"], TOL_ANGLE)

    # closed forms without radiation
    t_ball = ball_root()
    x_ball = mp.sinh(t_ball) ** (mp.mpf(2) / 3)
    pure = {name: pure_entry(name, mp.sqrt(x_ball)) for name in MEASURES + COMPANION}
    fraction = {name: pure[name] ** 3 / (1 + pure[name] ** 3) for name in MEASURES + COMPANION}
    h_inf = mp.gamma(ONE / 6) * mp.gamma(ONE / 3) / (3 * mp.gamma(ONE / 2))
    h_inf_quad = mp.quad(lambda u: 2 / mp.sqrt(1 + u ** 6), [0, 1, mp.inf])      # the integral of h' in u = sqrt(y)
    print("pure entry points x = a_entry/a_L:", {name: mp.nstr(pure[name], 15) for name in MEASURES + COMPANION})
    print("fractions at entry:", {name: mp.nstr(fraction[name], 15) for name in MEASURES + COMPANION})

    # the quadrature against the closed form, both in this script
    cross, bare = Universe(mp.mpf("0.69"), ZERO), bare_universe(mp.mpf("0.69"), pure)
    internal = [abs(cross.eta(ONE) - bare["chi_0"]), abs(cross.eta(ONE) - cross.eta(A_STAR) - bare["chi_cmb"])]
    for name in MEASURES + COMPANION:
        a, chi = cross.entry(name, cross.a_l * pure[name] * mp.mpf("1.01"))
        internal += [abs(a - bare[name]["a_entry"]), abs(chi - bare[name]["chi_entry"])]
    print("quadrature against closed form without radiation, largest difference: %s" % mp.nstr(max(internal), 3))

    # item 1
    for theirs in main["item1_g20"]["with_radiation"]:
        compare_universe("item 1, Omega_Lambda %.2f" % theirs["omega_lambda"], theirs, lit_universe(theirs["omega_lambda"], pure))
    theirs = main["item1_g20"]["without_radiation"]
    compare_universe("item 1, Omega_Lambda %.2f without radiation" % theirs["omega_lambda"], theirs,
                     bare_universe(theirs["omega_lambda"], pure))

    # item 2: the grid, the inversions, the ends
    item2 = main["item2_angle"]
    mine_grid = {name: [] for name in MEASURES + COMPANION}
    for ol in item2["grid"]:
        mine = lit_universe(ol, pure, MEASURES + COMPANION)
        for name in MEASURES + COMPANION:
            mine_grid[name].append(mine[name]["theta_deg"])
    for name in MEASURES:
        gaps = [abs(mp.mpf(a) - b) for a, b in zip(item2["theta_deg"][name], mine_grid[name])]
        worst = max(gaps)
        rows.append({"what": "item 2, angle on the grid of %d values (%s), largest difference in degrees" % (len(gaps), name),
                     "main": None, "check": None, "difference": float(worst), "tolerance": TOL_ANGLE,
                     "agrees": bool(worst <= TOL_ANGLE)})
        falls = all(b < a for a, b in zip(mine_grid[name], mine_grid[name][1:]))
        rows.append({"what": "item 2, angle falls along the whole grid (%s)" % name, "main": item2["monotone_decreasing"][name],
                     "check": falls, "difference": 0.0, "tolerance": 0.0, "agrees": falls == item2["monotone_decreasing"][name]})
    for found in item2["omega_lambda_at_angle"]:
        if found["omega_lambda"] is not None:
            mine = lit_universe(found["omega_lambda"], pure, "A")
            compare("item 2, angle at the main run's Omega_Lambda(%.2f deg) (A)" % found["angle_deg"], found["angle_deg"],
                    mine["A"]["theta_deg"], TOL_ANGLE)
    compare("item 2, angle at the Planck value (A)", item2["theta_at_planck_deg"],
            lit_universe(main["inputs"]["planck_omega_lambda"], pure, "A")["A"]["theta_deg"], TOL_ANGLE)
    for key, value in item2["towards_one"]["with_radiation"].items():
        compare("item 2, angle at Omega_Lambda %s (A)" % key, value, lit_universe(float(key), pure, "A")["A"]["theta_deg"], TOL_ANGLE)
    for key, value in item2["towards_one"]["without_radiation"].items():
        compare("item 2, angle at Omega_Lambda %s without radiation (A)" % key, value,
                bare_universe(float(key), pure)["A"]["theta_deg"], TOL_ANGLE)
    for key, value in item2["at_tenths_without_radiation"].items():
        compare("item 2, angle at Omega_Lambda %s without radiation (A)" % key, value,
                bare_universe(float(key), pure)["A"]["theta_deg"], TOL_ANGLE)
    for name in MEASURES:
        compare("item 2, limit of chi_entry/chi_0 without radiation, in degrees (%s)" % name,
                item2["limit_of_chi_entry_over_chi_0_without_radiation_deg"][name], mp.degrees(h(pure[name]) / h_inf), TOL_ANGLE)

    # item 3
    item3 = main["item3_measure"]
    for name in "BC":
        for key, angle in (("omega_lambda_at_60", 60.0), ("omega_lambda_at_65.9", 65.9)):
            if item3[key][name] is not None:
                mine = lit_universe(item3[key][name], pure, name)
                compare("item 3, angle at the main run's Omega_Lambda(%.1f deg) (%s)" % (angle, name), angle,
                        mine[name]["theta_deg"], TOL_ANGLE)
    for key, row in item3["fraction_at_entry_without_radiation"].items():
        for name in MEASURES:
            compare("item 3, fraction at entry without radiation (%s), main run at Omega_Lambda %s" % (name, key), row[name],
                    fraction[name], TOL_ENTRY)

    # item 4(b)
    ball = main["item4_ball"]
    compare("item 4(b), T", ball["T"], t_ball, 1e-12)
    compare("item 4(b), fraction tanh^2 T", ball["fraction_at_entry"], mp.tanh(t_ball) ** 2, 1e-12)
    compare("item 4(b), Lambda t^2", ball["lambda_t_squared"], 4 * t_ball ** 2 / 3, 1e-12)
    compare("item 4(b), entry at Omega_m 0.315 (C)", ball["entry_at_omega_m_0.315"]["a_entry"],
            mp.cbrt(mp.mpf("0.315") / mp.mpf("0.685")) * x_ball, TOL_ENTRY)
    enclosure = enclose(t_ball)

    # item 6 (Amendment 4): the companion paper's form, measure (H)
    item6 = main["item6_companion"]
    for theirs in item6["with_radiation"]:
        compare_universe("item 6, Omega_Lambda %.2f" % theirs["omega_lambda"], theirs,
                         lit_universe(theirs["omega_lambda"], pure, COMPANION), COMPANION)
    theirs = item6["without_radiation"]
    compare_universe("item 6, Omega_Lambda %.2f without radiation" % theirs["omega_lambda"], theirs,
                     bare_universe(theirs["omega_lambda"], pure), COMPANION)
    theirs = item6["at_planck_with_radiation"]
    compare_universe("item 6, Omega_Lambda %.4f" % theirs["omega_lambda"], theirs,
                     lit_universe(theirs["omega_lambda"], pure, "A" + COMPANION), "A" + COMPANION)
    theirs = item6["at_planck_without_radiation"]
    compare_universe("item 6, Omega_Lambda %.4f without radiation" % theirs["omega_lambda"], theirs,
                     bare_universe(theirs["omega_lambda"], pure), "A" + COMPANION)
    worst = max(abs(mp.mpf(a) - b) for a, b in zip(item6["theta_deg_on_the_grid"], mine_grid["H"]))
    rows.append({"what": "item 6, angle on the grid of %d values (H), largest difference in degrees" % len(mine_grid["H"]),
                 "main": None, "check": None, "difference": float(worst), "tolerance": TOL_ANGLE,
                 "agrees": bool(worst <= TOL_ANGLE)})
    for found in item6["omega_lambda_at_angle"]:
        if found["omega_lambda"] is not None:
            mine = lit_universe(found["omega_lambda"], pure, COMPANION)
            compare("item 6, angle at the main run's Omega_Lambda(%.0f deg) (H)" % found["angle_deg"], found["angle_deg"],
                    mine["H"]["theta_deg"], TOL_ANGLE)
    compare("item 6, fraction at entry without radiation (H)", item6["fraction_at_entry_without_radiation"], fraction["H"],
            TOL_ENTRY)

    # item 5: a sign change within 1e-5 of each of the main run's roots
    g21 = []
    half = mp.mpf(TOL_G21)
    for theirs in main["item5_g21"]["runs"]:
        u = Universe(theirs["omega_lambda"], OMEGA_R)
        compare("item 5, Omega_Lambda %.1f, chi_0" % theirs["omega_lambda"], theirs["chi_0"], u.eta(ONE), TOL_ENTRY)
        for key in ("printed", "capped"):
            for root in theirs[key]["roots_between_0.3_and_3"]:
                a = mp.mpf(root["a_entry"])
                below, above = u.cone_rule(a - half), u.cone_rule(a + half)
                f_lo, f_hi = below[key], above[key]
                bound = max(below["bound"], above["bound"]) if key == "printed" else ZERO
                crossing = a - half + 2 * half * f_lo / (f_lo - f_hi)
                chi_gap = abs(mp.mpf(root["chi_entry"]) - u.eta(a))
                agrees = bool(f_lo * f_hi < 0 and min(abs(f_lo), abs(f_hi)) > bound and chi_gap <= TOL_G21)
                g21.append({"omega_lambda": theirs["omega_lambda"], "formula": key, "a_entry_main": root["a_entry"],
                            "f_below_over_scale": float(f_lo / below["scale"]), "f_above_over_scale": float(f_hi / above["scale"]),
                            "bound_over_scale": float(bound / below["scale"]), "crossing_minus_main": float(crossing - a),
                            "chi_entry_difference": float(chi_gap), "panels": below["panels"],
                            "a_where_cap_is_full_sphere": mp.nstr(below["a_kink"], 12),
                            "eta_kink_gap": float(max(below["eta_kink_gap"], above["eta_kink_gap"])), "agrees": agrees})

    internal_ok = bool(max(internal) < mp.mpf(10) ** -20 and abs(pure["C"] - x_ball) < mp.mpf(10) ** -20
                       and abs(h_inf - h_inf_quad) < mp.mpf(10) ** -18 and rule_defect() < mp.mpf(10) ** -25)
    failures = [r["what"] for r in rows if not r["agrees"]] + \
        ["item 5, %s, Omega_Lambda %.1f, a %.6f" % (r["formula"], r["omega_lambda"], r["a_entry_main"]) for r in g21 if not r["agrees"]]
    all_agree = bool(not failures and internal_ok and enclosure["encloses"])
    out = {"unit": "COSMOS-ZERO-ACTION-BOUNDARY-20261201", "mpmath": mp.__version__, "digits": mp.mp.dps,
           "nodes_per_panel": NODES, "rule_defect": float(rule_defect()),
           "pure_entry_points": {name: mp.nstr(pure[name], 25) for name in MEASURES + COMPANION},
           "fraction_at_entry": {name: mp.nstr(fraction[name], 25) for name in MEASURES + COMPANION},
           "ball": {"T": mp.nstr(t_ball, 28), "fraction": mp.nstr(mp.tanh(t_ball) ** 2, 28),
                    "lambda_t_squared": mp.nstr(4 * t_ball ** 2 / 3, 28), "enclosure": enclosure,
                    "closed_form_minus_integral": float(abs(pure["C"] - x_ball))},
           "internal": {"quadrature_against_closed_form": float(max(internal)),
                        "h_infinity_gamma_minus_quadrature": float(abs(h_inf - h_inf_quad)), "holds": internal_ok},
           "rows": rows, "g21": g21, "failures": failures, "all_agree": all_agree}
    Path(out_path).write_text(json.dumps(out, indent=1) + "\n")

    worst = {}
    for r in rows:
        kind = "angle" if r["tolerance"] == TOL_ANGLE else "entry" if r["tolerance"] == TOL_ENTRY else "other"
        worst[kind] = max(worst.get(kind, 0.0), r["difference"])
    print("comparisons: %d, largest differences: %s" % (len(rows), {k: "%.2e" % v for k, v in sorted(worst.items())}))
    print("root of sinh 2T = 4T: %s, enclosed between %s and %s: %s" % (mp.nstr(t_ball, 25), enclosure["lower"],
                                                                      enclosure["upper"], enclosure["encloses"]))
    for r in g21:
        print("G21 %s  Omega_Lambda %.1f  a %.6f  sign change within 1e-5: %s  (crossing - main %.2e, bound/scale %.1e, %d panels)"
              % (r["formula"], r["omega_lambda"], r["a_entry_main"], r["agrees"], r["crossing_minus_main"],
                 r["bound_over_scale"], r["panels"]))
    for what in failures:
        print("DISAGREES:", what)
    print("internal checks hold:", internal_ok)
    print("all agree:", all_agree)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
