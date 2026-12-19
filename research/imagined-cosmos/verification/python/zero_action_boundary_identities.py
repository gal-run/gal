#!/usr/bin/env python3
"""Symbolic rederivation of the exact statements of the zero-action-boundary unit (SymPy).

Each line printed ends in "ok"; any failure raises. Registered in ZERO-ACTION-BOUNDARY-PROTOCOL.md (item 4, a to d,
and the forms the numerical runs integrate). Written from the equations of the papers (arXiv:2003.11544 and
arXiv:2101.07368), not from the Lean file: the curvature is computed from the metric."""
import mpmath as mp
import sympy as sp

count = 0


def zero(expression):
    for attempt in (sp.simplify, lambda e: sp.simplify(e.rewrite(sp.exp)), lambda e: sp.simplify(sp.expand(e)),
                    lambda e: sp.simplify(sp.powsimp(sp.expand(e), force=True))):
        if attempt(expression) == 0:
            return True
    return False


def ok(label, expression):
    """Record an identity: the expression must simplify to zero."""
    global count
    assert zero(expression), (label, sp.simplify(expression))
    count += 1
    print(f"{count:2d}. {label}: ok")


def yes(label, condition):
    """Record a statement that is decided exactly or to the stated numerical tolerance."""
    global count
    assert condition is True or condition == sp.true, (label, condition)
    count += 1
    print(f"{count:2d}. {label}: ok")


t, x1, x2, x3 = sp.symbols("t x1 x2 x3", positive=True)
G, V, Mrho = sp.symbols("G V M_rho", positive=True)
lam, rho, p, rho_v, Mp = sp.symbols("Lambda rho p rho_v M_p", real=True)
a = sp.Function("a", positive=True)(t)
coords = [t, x1, x2, x3]
metric = sp.diag(-1, a ** 2, a ** 2, a ** 2)                 # signs of G21: (-, +, +, +)


def curvature(g):
    """Ricci tensor and scalar from the metric, with
    R^i_jmn = d_m G^i_nj - d_n G^i_mj + G^i_ml G^l_nj - G^i_nl G^l_mj and R_jn = R^i_jin."""
    inv = g.inv()
    C = [[[sp.simplify(sum(inv[i, m] * (sp.diff(g[m, j], coords[l]) + sp.diff(g[m, l], coords[j])
                                        - sp.diff(g[j, l], coords[m])) for m in range(4)) / 2)
           for l in range(4)] for j in range(4)] for i in range(4)]

    def riemann(i, j, m, n):
        return (sp.diff(C[i][n][j], coords[m]) - sp.diff(C[i][m][j], coords[n])
                + sum(C[i][m][l] * C[l][n][j] - C[i][n][l] * C[l][m][j] for l in range(4)))
    ricci = sp.Matrix(4, 4, lambda j, n: sp.simplify(sum(riemann(i, j, i, n) for i in range(4))))
    scalar = sp.simplify(sum(inv[j, n] * ricci[j, n] for j in range(4) for n in range(4)))
    return ricci, scalar, inv


da, dda = sp.diff(a, t), sp.diff(a, t, 2)
ricci, R, inverse = curvature(metric)
R00 = inverse[0, 0] * ricci[0, 0]
volume = sp.sqrt(-metric.det())
ok("the mixed component R^0_0 of the flat Friedmann metric is 3 a''/a", R00 - 3 * dda / a)
ok("its Ricci scalar is 6 (a''/a + a'^2/a^2)", R - 6 * (dda / a + da ** 2 / a ** 2))
ok("its volume element is a^3", volume - a ** 3)

# The field equations G_mn + Lambda g_mn = 8 pi G T_mn for a perfect fluid at rest.
einstein = (ricci - metric * R / 2).applyfunc(sp.simplify)
first = sp.solve(sp.Eq(einstein[0, 0] + lam * metric[0, 0], 8 * sp.pi * G * rho), da ** 2)[0]
ok("tt equation: a'^2/a^2 = 8 pi G rho/3 + Lambda/3", first / a ** 2 - (8 * sp.pi * G * rho / 3 + lam / 3))
second = sp.solve(sp.Eq(einstein[1, 1] + lam * metric[1, 1], 8 * sp.pi * G * p * metric[1, 1]).subs(da ** 2, first), dda)[0]
ok("xx equation: a''/a = -4 pi G (rho + 3p)/3 + Lambda/3", second / a + 4 * sp.pi * G * (rho + 3 * p) / 3 - lam / 3)
on_shell_R = R.subs(dda, second).subs(da ** 2, first)
ok("G21 eq. 18: on solutions R^0_0 = Lambda - 4 pi G (rho + 3p)", R00.subs(dda, second) - (lam - 4 * sp.pi * G * (rho + 3 * p)))
ok("G21 eq. 18: on solutions R = 4 Lambda + 8 pi G (rho - 3p)", on_shell_R - (4 * lam + 8 * sp.pi * G * (rho - 3 * p)))

# (a) The integrand of the integral of R^0_0 is not a total derivative.
ok("a. a^2 a'' = (a^2 a')' - 2 a a'^2", a ** 2 * dda - (sp.diff(a ** 2 * da, t) - 2 * a * da ** 2))
theta = 3 * da / a
ok("a. sqrt(-g) R^0_0 = (sqrt(-g) theta)' - (2/3) sqrt(-g) theta^2, with theta = 3a'/a the expansion",
   volume * R00 - (sp.diff(volume * theta, t) - sp.Rational(2, 3) * volume * theta ** 2))
pull = [0, dda / a * x1, dda / a * x2, dda / a * x3]            # G21's acceleration field, eqs. 10 to 12
ok("a. G21 eq. 12 is an identity: g^mu = (0, (a''/a) x^i) has covariant divergence R^0_0",
   sum(sp.diff(volume * pull[i], coords[i]) for i in range(4)) / volume - R00)
X, M_point, r = sp.symbols("X M r", positive=True)
ok("a. flux of g through the wall of a comoving ball of radius X = comoving volume times 3 a^2 a''",
   4 * sp.pi * (a * X) ** 2 * (dda / a * (a * X)) - sp.Rational(4, 3) * sp.pi * X ** 3 * 3 * a ** 2 * dda)
ok("a. Gauss's law: the flux of -G M/r^2 through a sphere is -4 pi G M at every radius, not zero at infinity",
   4 * sp.pi * r ** 2 * (-G * M_point / r ** 2) + 4 * sp.pi * G * M_point)
matter = t ** sp.Rational(2, 3)
dm, ddm = sp.diff(matter, t), sp.diff(matter, t, 2)
ok("a. matter era, a = t^(2/3): a^2 a'' = -2/9", matter ** 2 * ddm + sp.Rational(2, 9))
ok("a. matter era: the flux term (a^2 a')' = 2/3", sp.diff(matter ** 2 * dm, t) - sp.Rational(2, 3))
ok("a. matter era: the bulk term -2 a a'^2 = -8/9", -2 * matter * dm ** 2 + sp.Rational(8, 9))

# (b) Matter and a constant from the start of the expansion, units H0 = 1: a^3 = (Om/OL) sinh^2 tau.
Om, OL, T = sp.symbols("Omega_m Omega_L T", positive=True)
tau = sp.Rational(3, 2) * sp.sqrt(OL) * t
flat = (Om / OL) ** sp.Rational(1, 3) * sp.sinh(tau) ** sp.Rational(2, 3)
hubble = sp.simplify(sp.diff(sp.log(flat), t))
ok("b. a^3 = (Om/OL) sinh^2 tau with tau = (3/2) sqrt(OL) t", flat ** 3 - Om / OL * sp.sinh(tau) ** 2)
ok("b. it solves a'^2/a^2 = Om/a^3 + OL", hubble ** 2 - (Om / flat ** 3 + OL))
ok("b. and a''/a = OL - Om/(2 a^3)", sp.diff(hubble, t) + hubble ** 2 - (OL - Om / (2 * flat ** 3)))
ok("b. the integrand of the rule over a comoving ball: a^3 (Om/a^3 - 2 OL) = Om (1 - 2 sinh^2 tau)",
   flat ** 3 * (Om / flat ** 3 - 2 * OL) - Om * (1 - 2 * sp.sinh(tau) ** 2))
s = sp.symbols("s", positive=True)
ok("b. integral of (1 - 2 sinh^2) from 0 to T is 2T - sinh(2T)/2",
   sp.integrate(1 - 2 * sp.sinh(s) ** 2, (s, 0, T)) - (2 * T - sp.sinh(2 * T) / 2))
ok("b. fraction of the constant: OL/(Om/a^3 + OL) = tanh^2 tau", OL / (Om / flat ** 3 + OL) - sp.tanh(tau) ** 2)
ok("b. with Lambda = 3 OL (units H0 = 1), tau = (3/2) sqrt(Lambda/3) t and Lambda t^2 = 4 tau^2/3",
   3 * OL * t ** 2 - 4 * tau ** 2 / 3)
ok("b. the same condition as the earlier unit's sinh 2x = 4x: 2T - sinh(2T)/2 = -(sinh 2T - 4T)/2",
   (2 * T - sp.sinh(2 * T) / 2) + (sp.sinh(2 * T) - 4 * T) / 2)

# (c) The on-shell action density for the two on-shell matter Lagrangians.
density_rho = (on_shell_R - 2 * lam) / (16 * sp.pi * G) - rho
density_p = (on_shell_R - 2 * lam) / (16 * sp.pi * G) + p
ok("c. with L = -rho: (R - 2 Lambda)/16 pi G - rho = [Lambda - 4 pi G (rho + 3p)]/8 pi G",
   density_rho - (lam - 4 * sp.pi * G * (rho + 3 * p)) / (8 * sp.pi * G))
ok("c. with L = p: (R - 2 Lambda)/16 pi G + p = [Lambda + 4 pi G (rho - p)]/8 pi G",
   density_p - (lam + 4 * sp.pi * G * (rho - p)) / (8 * sp.pi * G))
ok("c. the two densities differ by rho + p, whatever Lambda", density_p - density_rho - (rho + p))
zero_rho = sp.solve(sp.Eq(lam * V - 4 * sp.pi * G * (Mrho + 3 * Mp), 0), lam)[0]
ok("c. zero action with L = -rho: Lambda = 4 pi G <rho + 3p>", zero_rho - 4 * sp.pi * G * (Mrho + 3 * Mp) / V)
zero_p = sp.solve(sp.Eq(lam * V + 4 * sp.pi * G * (Mrho - Mp), 0), lam)[0]
ok("c. zero action with L = p: Lambda = -4 pi G <rho - p>", zero_p + 4 * sp.pi * G * (Mrho - Mp) / V)
yes("c. that Lambda is negative for pressureless matter", zero_p.subs(Mp, 0).is_negative)

# (d) A constant vacuum energy drops out.
rule = lambda density, pressure: (density + 3 * pressure) / 2           # Lambda/8 pi G under the rule, per unit volume
ok("d. Lambda/8 pi G + rho_v under the rule does not depend on rho_v",
   rule(rho + rho_v, p - rho_v) + rho_v - rule(rho, p))
rho_m, rho_r = sp.symbols("rho_m rho_r", positive=True)
ok("d. for matter and radiation it is <rho_m/2 + rho_r>", rule(rho_m + rho_r, rho_r / 3) - (rho_m / 2 + rho_r))

# The forms that the numerical runs integrate.
A, E, eta, Or, v, x = sp.symbols("a E eta Omega_r v x", positive=True)
E2 = Om / A ** 3 + Or / A ** 4 + OL
ok("runs: (a^2 E)^2 = Or + Om a + OL a^4", A ** 4 * E2 - (Or + Om * A + OL * A ** 4))
ok("runs: measure (A), a^3 eta^2 d eta = (a eta^2/E) da", A ** 3 * eta ** 2 / (A ** 2 * E) - A * eta ** 2 / E)
ok("runs: measure (B), a^3 eta^3 dt = (a^2 eta^3/E) da with dt = da/(a E)", A ** 3 * eta ** 3 / (A * E) - A ** 2 * eta ** 3 / E)
ok("runs: measure (C), a^3 dt = (a^2/E) da", A ** 3 / (A * E) - A ** 2 / E)
ok("runs: the rule rho_Lambda = <rho_m/2 + rho_r> is <Om a^-3 + 2 Or a^-4 - 2 OL> = 0",
   2 * (Om / A ** 3 / 2 + Or / A ** 4 - OL) - (Om / A ** 3 + 2 * Or / A ** 4 - 2 * OL))
ok("runs: main variable s = sqrt(a): (d eta/ds)^2 = 4/(Or/s^2 + Om + OL s^6)",
   ((2 * s) ** 2 / (A ** 4 * E2)).subs(A, s ** 2) - 4 / (Or / s ** 2 + Om + OL * s ** 6))
a_of_v = (v ** 2 - Or) / Om
ok("runs: check variable v = sqrt(Or + Om a): (d eta/dv)^2 = (4/Om^2)/(1 + OL a^4/v^2)",
   ((2 * v / Om) ** 2 / (A ** 4 * E2)).subs(A, a_of_v) - 4 / Om ** 2 / (1 + OL * a_of_v ** 4 / v ** 2))
a_L = (Om / OL) ** sp.Rational(1, 3)
ok("runs: without radiation and with a = a_L x, a_L^3 = Om/OL: (a^2 E)^2 = Om a_L x (1 + x^3)",
   (A ** 4 * E2).subs(Or, 0).subs(A, a_L * x) - Om * a_L * x * (1 + x ** 3))
ok("runs: and a^3 (Om a^-3 - 2 OL) = Om (1 - 2 x^3)", (A ** 3 * (Om / A ** 3 - 2 * OL)).subs(A, a_L * x) - Om * (1 - 2 * x ** 3))
ok("runs: the fraction at entry OL/E^2 is x^3/(1 + x^3)", (OL / E2).subs(Or, 0).subs(A, a_L * x) - x ** 3 / (1 + x ** 3))
# Item 6 (Amendment 4): the factor 1 - H^2 r^2 of arXiv:1911.13199 eq. 25 on the cone, r = a eta, H = E.
ok("runs: companion form, a^2 E^2 = 4/(q^2 a) with q = d eta/ds and a = s^2",
   (A ** 2 * E2).subs(A, s ** 2) - (Or / s ** 2 + Om + OL * s ** 6) / s ** 2)
ok("runs: companion form without radiation, a = a_L x: a^2 E^2 a_L/Om = (1 + x^3)/x",
   (A ** 2 * E2).subs(Or, 0).subs(A, a_L * x) * a_L / Om - (1 + x ** 3) / x)
ok("companion form: in a matter era, eta = 2 sqrt(a/Om), a^2 E^2 eta^2 = 4, so 1 - H^2 r^2 = -3 on the cone",
   (A ** 2 * E2).subs({Or: 0, OL: 0}) * (2 * sp.sqrt(A / Om)) ** 2 - 4)
ok("companion form: in a radiation era, eta = a/sqrt(Or), a^2 E^2 eta^2 = 1, so 1 - H^2 r^2 = 0 on the cone",
   (A ** 2 * E2).subs({Om: 0, OL: 0}) * (A / sp.sqrt(Or)) ** 2 - 1)

# The closed conformal time without radiation: h(x) = 2 sqrt(x) 2F1(1/6, 1/2; 7/6; -x^3) has h' = 1/sqrt(x (1 + x^3)).
for n in range(13):
    term = sp.rf(sp.Rational(1, 6), n) * sp.rf(sp.Rational(1, 2), n) / (sp.rf(sp.Rational(7, 6), n) * sp.factorial(n))
    assert sp.simplify((6 * n + 1) * term * (-1) ** n - sp.binomial(-sp.Rational(1, 2), n)) == 0, n
count += 1
print(f"{count:2d}. closed form: the series of h' is the binomial series of (1 + x^3)^(-1/2)/sqrt(x), terms 0 to 12: ok")
mp.mp.dps = 30


def h(value):
    return 2 * mp.sqrt(value) * mp.hyp2f1(mp.mpf(1) / 6, mp.mpf(1) / 2, mp.mpf(7) / 6, -value ** 3)


worst = max(abs(mp.diff(h, point) - 1 / mp.sqrt(point * (1 + point ** 3))) for point in (mp.mpf("0.3"), mp.mpf("1.2"), mp.mpf("2.5")))
yes("closed form: h' = 1/sqrt(x (1 + x^3)) at x = 0.3, 1.2, 2.5 beyond the unit circle, to 1e-12", bool(worst < mp.mpf(10) ** -12))
# In u = sqrt(y) the integrand 1/sqrt(y (1 + y^3)) dy is 2 du/sqrt(1 + u^6), with no singularity at the lower end.
direct = max(abs(h(point) - mp.quad(lambda u: 2 / mp.sqrt(1 + u ** 6), [0, mp.sqrt(point) / 2, mp.sqrt(point)]))
             for point in (mp.mpf("0.3"), mp.mpf("1.2"), mp.mpf("2.5")))
yes("closed form: h(x) is the integral of 1/sqrt(y (1 + y^3)) from 0 to x at the same points, taken in u = sqrt(y), to 1e-20",
    bool(direct < mp.mpf(10) ** -20))
h_inf = mp.gamma(mp.mpf(1) / 6) * mp.gamma(mp.mpf(1) / 3) / (3 * mp.gamma(mp.mpf(1) / 2))
total = mp.quad(lambda u: 2 / mp.sqrt(1 + u ** 6), [0, 1, mp.inf])
yes("closed form: h(infinity) = Gamma(1/6) Gamma(1/3)/(3 Gamma(1/2)), to 1e-18", bool(abs(h_inf - total) < mp.mpf(10) ** -18))

print(f"{count} identities hold (SymPy {sp.__version__}, mpmath {mp.__version__}).")
