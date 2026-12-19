#!/usr/bin/env python3
"""Symbolic rederivation of the exact statements of the Planck-mass-variation unit (SymPy).

Each line printed ends in "ok"; any failure raises. Registered in PLANCK-MASS-VARIATION-PROTOCOL.md (statements
a to i and the convention check). Written from the equations of the letter (arXiv:1901.08588), not from the Lean
file: the curvature is computed from the metric."""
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
    """Record a sign statement that SymPy decides exactly."""
    global count
    assert condition is True or condition == sp.true, (label, condition)
    count += 1
    print(f"{count:2d}. {label}: ok")


t, r, th, ph = sp.symbols("t r theta phi", positive=True)
k = sp.symbols("k", real=True)
M, H, rho_m, rho_r, C, Cr, L, A = sp.symbols("M H rho_m rho_r C C_r L A", positive=True)
lam = sp.symbols("Lambda", real=True)
a = sp.Function("a", positive=True)(t)
coords = [t, r, th, ph]
standard = sp.diag(-1, a ** 2 / (1 - k * r ** 2), a ** 2 * r ** 2, a ** 2 * r ** 2 * sp.sin(th) ** 2)


def curvature(metric, ricci_sign):
    """Ricci tensor (times ricci_sign), Ricci scalar and Einstein tensor from the metric, with
    R^i_jmn = d_m G^i_nj - d_n G^i_mj + G^i_ml G^l_nj - G^i_nl G^l_mj and R_jn = R^i_jin."""
    inv = metric.inv()
    G = [[[sp.simplify(sum(inv[i, m] * (sp.diff(metric[m, j], coords[l]) + sp.diff(metric[m, l], coords[j])
                                        - sp.diff(metric[j, l], coords[m])) for m in range(4)) / 2)
           for l in range(4)] for j in range(4)] for i in range(4)]

    def riemann(i, j, m, n):
        return (sp.diff(G[i][n][j], coords[m]) - sp.diff(G[i][m][j], coords[n])
                + sum(G[i][m][l] * G[l][n][j] - G[i][n][l] * G[l][m][j] for l in range(4)))
    ricci = sp.Matrix(4, 4, lambda j, n: sp.simplify(ricci_sign * sum(riemann(i, j, i, n) for i in range(4))))
    scalar = sp.simplify(sum(inv[j, n] * ricci[j, n] for j in range(4) for n in range(4)))
    einstein = (ricci - metric * scalar / 2).applyfunc(sp.simplify)
    return ricci, scalar, einstein, inv


da, dda = sp.diff(a, t), sp.diff(a, t, 2)
ricci, R, einstein, inverse = curvature(standard, 1)
ok("Ricci scalar of the Friedmann metric is 6(a''/a + a'^2/a^2 + k/a^2)", R - 6 * (dda / a + da ** 2 / a ** 2 + k / a ** 2))
ok("trace of the Einstein tensor is -R", sum(inverse[i, i] * einstein[i, i] for i in range(4)) + R)
ok("G_tt = 3(a'^2 + k)/a^2", einstein[0, 0] - 3 * (da ** 2 + k) / a ** 2)
ok("G_rr = -(2 a a'' + a'^2 + k)/(1 - k r^2)", einstein[1, 1] + (2 * a * dda + da ** 2 + k) / (1 - k * r ** 2))
# The letter's eq. 2, G + Lambda g = T/M^2, with T_tt = rho and T_rr = p g_rr, is then the pair of Friedmann equations.
rho, p = sp.symbols("rho p", real=True)
first = sp.solve(sp.Eq(einstein[0, 0] + lam * standard[0, 0], rho / M ** 2), da ** 2)[0]
ok("eq. 2, tt: a'^2/a^2 = rho/(3M^2) - k/a^2 + Lambda/3", first / a ** 2 - (rho / (3 * M ** 2) - k / a ** 2 + lam / 3))
second = sp.solve(sp.Eq(einstein[1, 1] + lam * standard[1, 1], p * standard[1, 1] / M ** 2).subs(da ** 2, first), dda)[0]
ok("eq. 2, rr: a''/a = -(rho + 3p)/(6M^2) + Lambda/3", second / a + (rho + 3 * p) / (6 * M ** 2) - lam / 3)
ok("dust: trace of T_mn = rho u_m u_n is -rho", inverse[0, 0] * rho * standard[0, 0] ** 2 + rho)

# (a) On the solutions of eq. 2 the constraint integrand is 2 Lambda + (rho - 3p)/M^2.
on_shell = R.subs(dda, second).subs(da ** 2, first)
ok("a. R - 2 Lambda = 2 Lambda + (rho - 3p)/M^2", on_shell - 2 * lam - (2 * lam + (rho - 3 * p) / M ** 2))
ok("a. dust and radiation: R - 2 Lambda = 2 Lambda + rho_m/M^2",
   on_shell.subs({rho: rho_m + rho_r, p: rho_r / 3}) - 2 * lam - (2 * lam + rho_m / M ** 2))

# Convention check: metric signature s1 and the sign s2 of the Ricci tensor.
for s1 in (1, -1):
    for s2 in (1, -1):
        name = f"signature {'-+++' if s1 == 1 else '+---'}, Ricci sign {'+' if s2 == 1 else '-'}"
        metric = s1 * standard
        _, scalar, ein, inv = curvature(metric, s2)
        ok(f"convention ({name}): R is {s1 * s2:+d} times the standard one", scalar - s1 * s2 * R)
        de_sitter = {a: sp.exp(H * t), k: 0}
        scalar_ds = sp.simplify(scalar.subs(k, 0).subs(a, sp.exp(H * t)).doit())
        lam_c = scalar_ds / 4
        vacuum = (ein + lam_c * metric).subs(k, 0).subs(a, sp.exp(H * t)).doit().applyfunc(sp.simplify)
        ok(f"convention ({name}): de Sitter space solves the vacuum equation of R - 2 Lambda_c with Lambda_c = R/4",
           sum(abs(entry) for entry in vacuum))
        ok(f"convention ({name}): that Lambda_c is {s1 * s2:+d} times 3H^2", lam_c - s1 * s2 * 3 * H ** 2)
        scalar_dust = sp.simplify(scalar.subs(k, 0).subs(a, t ** sp.Rational(2, 3)).doit())
        yes(f"convention ({name}): R of a dust universe has the sign of R of de Sitter space",
            sp.simplify(scalar_dust / scalar_ds).is_positive)
        trace_dust = -M ** 2 * scalar_dust          # trace of T = M^2 (G + 0 g) for the dust solution
        yes(f"convention ({name}): trace of T for dust and Lambda_c of de Sitter space have opposite signs",
            sp.simplify(trace_dust * lam_c).is_negative)
        shell = scalar.subs(dda, second).subs(da ** 2, first).subs({rho: rho_m, p: 0})
        ok(f"convention ({name}): R - 2 Lambda_c = {s1 * s2:+d} (2 Lambda + rho_m/M^2), Lambda the physical constant",
           shell - 2 * s1 * s2 * lam - s1 * s2 * (2 * lam + rho_m / M ** 2))

# (b) The constraint on a region of four-volume V with Mm = integral of rho_m.
V, Mm = sp.symbols("V M_m", positive=True)
solution = sp.solve(sp.Eq(2 * lam * V + Mm / M ** 2, 0), lam)[0]
ok("b. the constraint gives Lambda = -<rho_m>/(2M^2)", solution + (Mm / V) / (2 * M ** 2))
yes("b. that Lambda is negative", solution.is_negative)

# (c), (d) The volume momentum a^2 a'.
x = sp.symbols("x", positive=True)                  # the scale factor as a variable
speed2 = C / x + Cr / x ** 2 - k + lam * x ** 2 / 3
accel = sp.diff(speed2, x) / 2                      # a'' = d(a'^2)/da / 2
ok("c. the acceleration is -C/(2a^2) - Cr/a^3 + Lambda a/3", accel - (-C / (2 * x ** 2) - Cr / x ** 3 + lam * x / 3))
rate = 2 * x * speed2 + x ** 2 * accel              # d(a^2 a')/dt
ok("c. d(a^2 a')/dt = 3C/2 + Cr/a - 2ka + Lambda a^3", rate - (3 * C / 2 + Cr / x - 2 * k * x + lam * x ** 3))
ok("d. 2 Lambda a^3 + 3C = 2 d(a^2 a')/dt - 2 Cr/a + 4ka", 2 * lam * x ** 3 + 3 * C - (2 * rate - 2 * Cr / x + 4 * k * x))
ok("d. (a^2 a')^2 = C a^3 + Cr a^2 - k a^4 + Lambda a^6/3", x ** 4 * speed2 - (C * x ** 3 + Cr * x ** 2 - k * x ** 4 + lam * x ** 6 / 3))
ok("d. the boundary term a^2 a' vanishes where a = 0", sp.limit(x ** 4 * speed2, x, 0))
Q, W, I = sp.symbols("Q W I", positive=True)
ok("d. with the boundary term gone the constraint integral is -2 Cr Q + 4 k W; it vanishes when Cr Q = 2 k W",
   (-2 * Cr * Q + 4 * k * W).subs(k, Cr * Q / (2 * W)))
yes("d. dust alone: 4 k W = 0 only for k = 0", sp.solve(sp.Eq(4 * k * W, 0), k) == [0])

# (e) Flat dust with Lambda = -L.
omega, amp = sp.sqrt(3 * L) / 2, sp.sqrt(3 * C / L)
u = amp * sp.sin(omega * t)
U = sp.Function("U", positive=True)(t)
ok("e. with a = u^(2/3), (9/4) a a'^2 = u'^2", sp.Rational(9, 4) * U ** sp.Rational(2, 3) * sp.diff(U ** sp.Rational(2, 3), t) ** 2 - sp.diff(U, t) ** 2)
ok("e. u = sqrt(3C/L) sin(sqrt(3L) t/2) solves u'^2 = (9/4)C - (3/4) L u^2", sp.diff(u, t) ** 2 - (sp.Rational(9, 4) * C - sp.Rational(3, 4) * L * u ** 2))
cycle = sp.pi / omega
volume = sp.integrate(u ** 2, (t, 0, cycle))
ok("e. integral of a^3 over the cycle is (3C/L) pi/(2 omega)", volume - amp ** 2 * sp.pi / (2 * omega))
ok("e. the mean density is twice the density at the turn", (3 * C * cycle / volume) / (3 * C / amp ** 2) - 2)
ok("e. the constraint 2 Lambda V + 3C T = 0 holds for every L", 2 * (-L) * volume + 3 * C * cycle)
yes("e. such a universe never accelerates: a''/a = -C/(2a^3) - L/3 < 0", (-C / (2 * x ** 3) - L / 3).is_negative)

# (f), (g) The cell (db/dt)^2 = 1/b - kappa + b^2.
b, kappa, bt, b2 = sp.symbols("b kappa b_t b_2", positive=True)
energy = 1 / b - kappa + b ** 2
bs = sp.Rational(1, 2) ** sp.Rational(1, 3)
ok("f. the acceleration b - 1/(2b^2) vanishes at b^3 = 1/2", (sp.diff(energy, b) / 2).subs(b, bs))
kappa_c = sp.solve(energy.subs(b, bs), kappa)[0]
ok("f. the cell is at rest there for kappa = 3 b^2", kappa_c - 3 * bs ** 2)
ok("f. its density there is 2 M^2 Lambda", 1 / bs ** 3 - 2)
ok("f. the letter's rule returns Lambda, the rule of (b) returns -Lambda", (2 * lam / 2 - lam) ** 2 + (-2 * lam / 2 + lam) ** 2)
ok("f. there R - 2 Lambda = 4 Lambda, so R = 6 Lambda, not 2 Lambda", (2 * lam + rho_m / M ** 2).subs(rho_m, 2 * M ** 2 * lam) - 4 * lam)
ok("g. 1 - kappa_c b + b^3 = (b - b_s)^2 (b + 2 b_s)", sp.expand((b - bs) ** 2 * (b + 2 * bs) - (1 - kappa_c * b + b ** 3)))
yes("g. 1/b + b^2 has its minimum at the static radius", sp.diff(1 / b + b ** 2, b, 2).subs(b, bs).is_positive)
ok("g. at a turn, b^3 - 1/2 is b^2 times the acceleration", b ** 3 - sp.Rational(1, 2) - b ** 2 * (b - 1 / (2 * b ** 2)))
ok("g. a cubic with roots b_t, b_2: (b - b_t)(b - b_2)(b + b_t + b_2) = b^3 - (b_t^2 + b_t b_2 + b_2^2) b + b_t b_2 (b_t + b_2)",
   sp.expand((b - bt) * (b - b2) * (b + bt + b2) - (b ** 3 - (bt ** 2 + bt * b2 + b2 ** 2) * b + bt * b2 * (bt + b2))))
rr = sp.symbols("r_0", positive=True)               # z = r_0^2, z = b/b_s on the critical cell
closed = 2 / sp.sqrt(3) * sp.atanh(sp.sqrt(3) * rr / sp.sqrt(rr ** 2 + 2)) - 2 * sp.asinh(rr / sp.sqrt(2))
ok("g. time on the critical cell: d/dr of (2/sqrt 3) atanh(sqrt(3z/(z+2))) - 2 asinh(sqrt(z/2)) is 2r^2/((1-r^2) sqrt(r^2+2))",
   sp.diff(closed, rr) - 2 * rr ** 2 / ((1 - rr ** 2) * sp.sqrt(rr ** 2 + 2)))

# (h) The homogeneous background, a^3 = sinh^2(3t/2) in units sqrt(Lambda/3) = 1.
X, S = sp.symbols("X S", positive=True)
bg = sp.sinh(sp.Rational(3, 2) * t)
ok("h. u = sinh(3t/2) solves u'^2 = (9/4)(1 + u^2)", sp.diff(bg, t) ** 2 - sp.Rational(9, 4) * (1 + bg ** 2))
ok("h. Omega_Lambda = a^3/(1 + a^3) = tanh^2(3t/2)", bg ** 2 / (1 + bg ** 2) - sp.tanh(sp.Rational(3, 2) * t) ** 2)
ok("h. integral of sinh^2 from 0 to x is (sinh 2x - 2x)/4", sp.integrate(sp.sinh(x) ** 2, (x, 0, X)) - (sp.sinh(2 * X) - 2 * X) / 4)
ok("h. the letter's rule, 2x/(S - 2x) = 1, means S = 4x", sp.solve(sp.Eq(2 * X / (S - 2 * X), 1), S)[0] - 4 * X)
ok("h. the precursor's rule, x/(S - 2x) = 1, means S = 3x", sp.solve(sp.Eq(X / (S - 2 * X), 1), S)[0] - 3 * X)

# (i) The letter's eq. 8.
Rbar, lv, alpha, mtau = sp.symbols("Rbar Lambda_v alpha mtau", real=True)
both = sp.solve([sp.Eq(Rbar - 2 * lam - 2 * alpha * lv, 0), sp.Eq(Rbar, 4 * (lam + lv) - mtau)], [Rbar, lv], dict=True)[0]
total = lam + both[lv]
ok("i. total constant is [(1 - alpha) Lambda + <tau>/(2M^2)]/(2 - alpha)", total - ((1 - alpha) * lam + mtau / 2) / (2 - alpha))
ok("i. alpha = 1 gives <tau>/(2M^2)", total.subs(alpha, 1) - mtau / 2)
ok("i. alpha = 0 gives <tau>/(4M^2) + Lambda/2", total.subs(alpha, 0) - (mtau / 4 + lam / 2))

# The letter's eq. 11 from the cell and the background, and the form used in check 1.
N = sp.symbols("N", real=True)
Y = sp.Function("y", positive=True)(N)
scale, hubble = sp.exp(N), sp.sqrt(1 + sp.exp(-3 * N))
radius = Y * scale
velocity = hubble * sp.diff(radius, N)
acceleration = hubble * sp.diff(velocity, N)
matter_fraction = sp.exp(-3 * N) / (1 + sp.exp(-3 * N))
eq11 = sp.diff(Y, N, 2) + (2 + sp.diff(hubble, N) / hubble) * sp.diff(Y, N) + matter_fraction / 2 * (Y ** -3 - 1) * Y
ok("eq. 11 is the cell equation b'' = -1/(2b^2) + b with b = y a",
   acceleration - (-1 / (2 * radius ** 2) + radius) - hubble ** 2 * scale * eq11)
ok("check 1: a^3 R = 4 u u'' + (4/3) u'^2 + 6 k u^(2/3) with u = a^(3/2)",
   (a ** 3 * R).subs(a, U ** sp.Rational(2, 3)).doit()
   - (4 * U * sp.diff(U, t, 2) + sp.Rational(4, 3) * sp.diff(U, t) ** 2 + 6 * k * U ** sp.Rational(2, 3)))

print(f"{count} identities, all ok")
