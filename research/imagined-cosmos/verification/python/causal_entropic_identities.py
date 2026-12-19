"""COSMOS-CAUSAL-ENTROPIC-20261211: SymPy identities behind the Causal Entropic Principle computation.

Registered checks (S):
  1. a(t) = t_L^(2/3) sinh^(2/3)(3t / 2t_L) solves both Friedmann equations for dust plus rho_L, t_L^2 = 3 / (8 pi rho_L).
  2. The closed form tau(0) = -Gamma(1/3) Gamma(1/6) / (3 sqrt(pi)) t_L^(1/3) (= -Gamma(4/3) Gamma(1/6) / Gamma(1/2) t_L^(1/3),
     the paper's eq. 3.8, about -2.804) equals the conformal-time integral -int_0^inf dt / a.
  3. The diamond's comoving radius min(eta, Dtau - eta) peaks at eta = Dtau / 2, i.e. at tau(0) / 2, reached at u = ln(2) / 2.
  4. With a constant entropy rate, rho_L * DeltaS does not depend on rho_L (the paper's eq. 4.3).
  5. Eq. 3.20 inverts the lifetime t*(M) = 1e10 yr (Msun / M)^2.5, and is continuous at 1e5 yr (100 Msun).
Added in Amendment 1: 6. the incomplete-beta form of the conformal time used by the main script.
Controls that must fail: C1 a = t^(1/2) in check 1; C2 Gamma(3/4) in place of Gamma(1/3) in check 2.

Usage: python3 causal_entropic_identities.py OUT.json
"""
import json
import sys

import sympy as sp

DPS = 30
t, tl, u, eta, D, M, T = sp.symbols("t t_L u eta Delta M T", positive=True)
results = []


def record(name, expect_pass, passed, detail):
    results.append({"name": name, "expect_pass": expect_pass, "passed": bool(passed),
                    "as_expected": bool(passed) == expect_pass, "detail": detail})


def friedmann(a_expr, label, expect_pass):
    """H^2 = (8 pi / 3)(rho_m + rho_L) with rho_m a^3 constant, and a''/a = -(4 pi / 3) rho_m + (8 pi / 3) rho_L."""
    rho_l = 3 / (8 * sp.pi * tl ** 2)
    h = sp.diff(a_expr, t) / a_expr
    rho_m = sp.simplify((3 * h ** 2 / (8 * sp.pi) - rho_l))
    conserved = sp.simplify(sp.diff(rho_m * a_expr ** 3, t).rewrite(sp.exp))
    accel = sp.simplify((sp.diff(a_expr, t, 2) / a_expr + sp.Rational(4, 3) * sp.pi * rho_m - sp.Rational(8, 3) * sp.pi * rho_l).rewrite(sp.exp))
    positive = sp.simplify(rho_m.subs({t: 1, tl: 2})) > 0
    ok = conserved == 0 and accel == 0 and positive
    record(label, expect_pass, ok, {"d(rho_m a^3)/dt": str(conserved), "acceleration residual": str(accel),
                                     "rho_m a^3": str(sp.simplify((rho_m * a_expr ** 3).rewrite(sp.exp)))})


a_true = tl ** sp.Rational(2, 3) * sp.sinh(3 * t / (2 * tl)) ** sp.Rational(2, 3)
friedmann(a_true, "S1 Friedmann equations for a(t)", True)
friedmann(t ** sp.Rational(1, 2), "C1 control: a = t^(1/2) must fail", False)

# S2: int_0^inf dt / a = (2/3) t_L^(1/3) int_0^inf sinh^(-2/3)(u) du; with x = e^(-2u) the u-integral is 2^(-1/3) B(1/3, 1/3).
third = sp.Rational(1, 3)
beta_integral = sp.integrate(sp.Symbol("x", positive=True) ** (-sp.Rational(2, 3)) * (1 - sp.Symbol("x", positive=True)) ** (-sp.Rational(2, 3)),
                             (sp.Symbol("x", positive=True), 0, 1))
i_total = 2 ** (-third) * beta_integral
closed = sp.gamma(third) * sp.gamma(sp.Rational(1, 6)) / (3 * sp.sqrt(sp.pi))
paper_form = sp.gamma(sp.Rational(4, 3)) * sp.gamma(sp.Rational(1, 6)) / sp.gamma(sp.Rational(1, 2))
numeric_integral = sp.Integral(sp.sinh(u) ** (-sp.Rational(2, 3)), (u, 0, sp.oo)).evalf(DPS)
diff_closed = sp.N(sp.Rational(2, 3) * i_total - closed, DPS)
symbolic_equal = sp.simplify(sp.gammasimp(sp.Rational(2, 3) * i_total - closed)) == 0
record("S2 tau(0) closed form equals the conformal-time integral", True,
       abs(sp.N(sp.Rational(2, 3) * numeric_integral - closed, DPS)) < sp.Float("1e-25") and abs(diff_closed) < sp.Float("1e-25")
       and abs(sp.N(paper_form - closed, DPS)) < sp.Float("1e-25") and abs(sp.N(closed, DPS) - sp.Float("2.804")) < sp.Float("5e-4"),
       {"(2/3) int sinh^(-2/3)": str(sp.N(sp.Rational(2, 3) * numeric_integral, DPS)), "closed": str(sp.N(closed, DPS)),
        "paper eq. 3.8 form": str(sp.N(paper_form, DPS)), "beta form": str(sp.N(sp.Rational(2, 3) * i_total, DPS)),
        "gammasimp equal": bool(symbolic_equal)})
wrong = sp.gamma(sp.Rational(3, 4)) * sp.gamma(sp.Rational(1, 6)) / (3 * sp.sqrt(sp.pi))
record("C2 control: Gamma(3/4) in place of Gamma(1/3) must fail", False,
       abs(sp.N(sp.Rational(2, 3) * numeric_integral - wrong, DPS)) < sp.Float("1e-25"),
       {"wrong closed form": str(sp.N(wrong, DPS))})

# S3: r(eta) = min(eta, D - eta) is largest at eta = D/2; the edge J(u) = I/2 sits at u = ln(2)/2 by the symmetry I_x(a, a) = 1 - I_(1-x)(a, a).
r_left, r_right = eta, D - eta
crossing = sp.solve(sp.Eq(r_left, r_right), eta)
x_edge = 1 - sp.exp(-2 * (sp.log(2) / 2))
sym_half = sp.N(sp.betainc_regularized(third, third, 0, sp.Rational(1, 2)), DPS)
j_edge = sp.Integral(sp.sinh(u) ** (-sp.Rational(2, 3)), (u, 0, sp.log(2) / 2)).evalf(DPS)
record("S3 the diamond's comoving volume peaks at tau(0)/2 (u = ln(2)/2)", True,
       crossing == [D / 2] and sp.diff(r_left, eta) > 0 and sp.diff(r_right, eta) < 0 and sp.simplify(x_edge - sp.Rational(1, 2)) == 0
       and abs(sym_half - sp.Rational(1, 2)) < sp.Float("1e-25") and abs(j_edge - sp.N(i_total / 2, DPS)) < sp.Float("1e-25"),
       {"crossing": str(crossing), "I_(1/2)(1/3,1/3)": str(sym_half), "J(ln2/2)": str(j_edge), "I/2": str(sp.N(i_total / 2, DPS))})

# S4: V_c(t) = c t_L g(3t / 2t_L) for any profile g, so rho * int V_c R0 dt with t = 2 t_L u / 3 and rho t_L^2 = 3 / (8 pi).
R0, c = sp.symbols("R_0 c", positive=True)
g = sp.Function("g")
weight_t = sp.Integral(c * T * g(3 * t / (2 * T)) * R0, (t, 0, sp.oo))
weight_u = weight_t.transform(t, (2 * T * u / 3, u))
w_of_T = (3 / (8 * sp.pi * T ** 2)) * weight_u
d_dT = sp.simplify(sp.diff(w_of_T, T).doit())
record("S4 constant entropy rate: rho_L DeltaS independent of rho_L (eq. 4.3)", True,
       d_dT == 0 and weight_u.free_symbols >= {T},
       {"after t = 2 T u / 3": str(weight_u), "rho * weight": str(sp.simplify(w_of_T)), "d/dT": str(d_dT)})

# S5: eq. 3.20 inverts eq. 3.16.
lifetime = 10 ** 10 * M ** (-sp.Rational(5, 2))            # years, M in Msun
dt = sp.Symbol("dt", positive=True)
inverse = [r for r in sp.solve(sp.Eq(lifetime, dt), M) if r.is_positive]   # the one positive real root
expected = (10 ** 10 / dt) ** sp.Rational(2, 5)
record("S5 eq. 3.20 inverts the lifetime and is continuous at 1e5 yr", True,
       len(inverse) == 1 and sp.simplify(inverse[0] - expected) == 0 and sp.simplify(expected.subs(dt, 10 ** 5) - 100) == 0
       and sp.simplify(lifetime.subs(M, expected) - dt) == 0,
       {"solve": str(inverse), "M_max(1e5 yr)": str(sp.simplify(expected.subs(dt, 10 ** 5)))})

# S6 (Amendment 1): J(u) = I * I_(1 - e^(-2u))(1/3, 1/3); derivative identity and values at five u.
x = sp.Symbol("x", positive=True)
tail_expr = 2 ** (-third) * sp.Integral(x ** (-sp.Rational(2, 3)) * (1 - x) ** (-sp.Rational(2, 3)), (x, 0, sp.exp(-2 * u)))
deriv = sp.diff(tail_expr, u).doit()
deriv_check = [abs(sp.N((deriv + sp.sinh(u) ** (-sp.Rational(2, 3))).subs(u, uv), DPS)) for uv in (sp.Rational(1, 10), 1, 7)]
value_check = []
for uv in (sp.Rational(1, 1000), sp.Rational(1, 10), sp.log(2) / 2, 1, 5):
    direct = sp.Integral(sp.sinh(u) ** (-sp.Rational(2, 3)), (u, 0, uv)).evalf(DPS)
    beta_form = sp.N(i_total * sp.betainc_regularized(third, third, 0, 1 - sp.exp(-2 * uv)), DPS)
    value_check.append(abs(direct - beta_form) / direct)
record("S6 incomplete-beta form of the conformal time (Amendment 1)", True,
       max(deriv_check) < sp.Float("1e-25") and max(value_check) < sp.Float("1e-20"),
       {"derivative residuals": [str(v) for v in deriv_check], "relative value residuals": [str(v) for v in value_check]})

summary = {"sympy": sp.__version__, "dps": DPS, "checks": results,
           "all_as_expected": all(r["as_expected"] for r in results),
           "count": "%d of %d as expected" % (sum(r["as_expected"] for r in results), len(results))}
with open(sys.argv[1], "w") as handle:
    json.dump(summary, handle, indent=1)
for r in results:
    print(("OK  " if r["as_expected"] else "BAD ") + r["name"], "| passed =", r["passed"])
print("identities:", summary["count"])
