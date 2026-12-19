#!/usr/bin/env python3
"""Symbolic rederivation of the exact statements of the diffusion-estimate unit (SymPy).

Each line printed ends in "ok"; any failure raises. Registered in DIFFUSION-ESTIMATE-PROTOCOL.md
(statements a to e and check 1)."""
import sympy as sp

count = 0


def ok(label, expression):
    """Record an identity: the expression must simplify to zero."""
    global count
    assert sp.simplify(expression) == 0, (label, sp.simplify(expression))
    count += 1
    print(f"{count:2d}. {label}: ok")


u, x, T, Tew, Tend, m, mp, g, alpha, lam, v0, T0 = sp.symbols("u x T T_ew T_end m m_p g alpha lambda v_0 T_0", positive=True)

# (a) The normalized spin average: cos(theta) is uniform on [-1, 1] for an isotropic rest-frame spin.
c = sp.symbols("c", real=True)
ok("a. integral of |c| over [-1, 1], divided by 2, is 1/2", sp.integrate(sp.Abs(c), (c, -1, 1)) / 2 - sp.Rational(1, 2))
theta = sp.symbols("theta", real=True)
sphere = 2 * sp.pi * (sp.integrate(sp.cos(theta) * sp.sin(theta), (theta, 0, sp.pi / 2))
                      - sp.integrate(sp.cos(theta) * sp.sin(theta), (theta, sp.pi / 2, sp.pi)))
ok("a. the same over the sphere: integral of |cos| is 2 pi, the area 4 pi", sphere - 2 * sp.pi)

# (b) The letter's epsilon as a polynomial in x = T_end/T_ew.
eps = 3 * sp.integrate((1 - u ** 2) ** 2 * u ** 2, (u, x, 1))
ok("b. 3 * integral_x^1 (1-u^2)^2 u^2 du = 8/35 - x^3 + (6/5) x^5 - (3/7) x^7",
   eps - (sp.Rational(8, 35) - x ** 3 + sp.Rational(6, 5) * x ** 5 - sp.Rational(3, 7) * x ** 7))
ok("b. without the cut epsilon = 8/35", eps.subs(x, 0) - sp.Rational(8, 35))

# (c) The cut 2 m_t(T_end) = T_end with m_t(T)^2 = m^2 (1 - T^2/T_ew^2).
x_end = sp.sqrt(4 * m ** 2 / (Tew ** 2 + 4 * m ** 2))
ok("c. 2 m sqrt(1 - x^2) = x T_ew at x^2 = 4 m^2/(T_ew^2 + 4 m^2)",
   (2 * m * sp.sqrt(1 - x_end ** 2)) ** 2 - (x_end * Tew) ** 2)

# (d) The prefactor.
ok("d. 32 pi^3 sqrt(45/(4 pi^3 g)) = 48 sqrt(5 pi^3/g)",
   32 * sp.pi ** 3 * sp.sqrt(45 / (4 * sp.pi ** 3 * g)) - 48 * sp.sqrt(5 * sp.pi ** 3 / g))

# Check 1: eq. 13 from eqs. 10 to 12 (hbar = c = 1, G = 1/m_p^2).
G = 1 / mp ** 2
trace = m ** 2 * (1 - T ** 2 / Tew ** 2) * T ** 2 / 2                       # eq. 12 with the running mass
hubble = sp.sqrt(8 * sp.pi * G / 3 * sp.pi ** 2 * g * T ** 4 / 30)          # eq. 11
integrand = 2 * sp.pi * alpha / mp ** 2 * (8 * sp.pi * G * trace) ** 2 * T / (T * hubble)       # eq. 10, dt = -dT/(T H)
eq13 = 16 * alpha * sp.sqrt(5 * sp.pi ** 3 / g) * m ** 4 * Tew ** 3 / mp ** 5 * (
    3 / Tew ** 3 * sp.integrate((1 - T ** 2 / Tew ** 2) ** 2 * T ** 2, (T, Tend, Tew)))
ok("1. eq. 13 follows from eqs. 10, 11 and 12", sp.integrate(sp.expand(sp.simplify(integrand)), (T, Tend, Tew)) - eq13)
# The working formula of the protocol with the letter's inputs: N = 4 pi, the top alone (spin 1/2, 12 states),
# flux factor pi^2/6, Delta = m_t(T)^2/(2 T^2), c_s^2 = 1/3 and e/T^4 = pi^2 g/30.
mT2 = m ** 2 * (1 - T ** 2 / Tew ** 2)
working = (16 * 4 * sp.pi / mp ** 5 * T ** 4 * (mT2 / (2 * T ** 2)) * (sp.Rational(1, 2) * 12 * mT2 * sp.pi ** 2 / 6)
           / (3 * sp.Rational(1, 3) * sp.sqrt(8 * sp.pi / 3 * sp.pi ** 2 * g / 30)))
ok("1. the working formula with the letter's inputs is the integrand of eq. 13",
   working - 48 * sp.sqrt(5 * sp.pi ** 3 / g) * mT2 ** 2 * T ** 2 / mp ** 5)

# Check 1: massless limits of the thermal integrals.
zeta3 = sp.zeta(3)
for label, expression, value in (
        ("Fermi-Dirac trace integral, x/(e^x + 1)", u / (sp.exp(u) + 1), sp.pi ** 2 / 12),
        ("Bose-Einstein trace integral, x/(e^x - 1)", u / (sp.exp(u) - 1), sp.pi ** 2 / 6),
        ("Fermi-Dirac flux integral, x^2/(e^x + 1)", u ** 2 / (sp.exp(u) + 1), sp.Rational(3, 2) * zeta3),
        ("Bose-Einstein flux integral, x^2/(e^x - 1)", u ** 2 / (sp.exp(u) - 1), 2 * zeta3)):
    done = sp.integrate(expression, (u, 0, sp.oo))
    if not done.has(sp.Integral) and sp.simplify(done - value) == 0:
        ok(f"1. {label} = {value}", done - value)
    else:                                           # no usable closed form: compare to 35 digits instead
        assert abs(sp.Integral(expression, (u, 0, sp.oo)).evalf(40) - value.evalf(40)) < sp.Float(10) ** -35, label
        count += 1
        print(f"{count:2d}. 1. {label} = {value} to 35 digits: ok")

# The letter's eq. 7: normalized, the mean of |s_0| is |s| <p>/(2m); with Boltzmann weights <p> = 2T.
p = sp.symbols("p", positive=True)
mean_p = sp.integrate(p * p * sp.exp(-p / T), (p, 0, sp.oo)) / sp.integrate(p * sp.exp(-p / T), (p, 0, sp.oo))
ok("eq. 7: with the measure d^3p/(2E) and Boltzmann weights the mean momentum is 2T", mean_p - 2 * T)
s_abs = sp.symbols("s", positive=True)
normalized = (2 * sp.pi * s_abs / m * mean_p) / (4 * sp.pi)                   # sphere integral over sphere area
ok("eq. 7: the normalized mean of |s_0| is |s| T/m", normalized - s_abs * T / m)
ok("eq. 8 as printed uses 4 pi |s| T/m: larger by 4 pi", (2 * sp.pi * s_abs / m * mean_p) / normalized - 4 * sp.pi)
# The letter pairs the Fermi-Dirac trace factor pi^2/12 with the Boltzmann mean momentum 2T, a flux factor pi^2/6;
# the Fermi-Dirac flux factor is 3 zeta(3)/2, larger by 9 zeta(3)/pi^2 = 1.0961.
assert abs(float(sp.Rational(3, 2) * zeta3 / (sp.pi ** 2 / 6)) - 1.0961) < 1e-4
count += 1
print(f"{count:2d}. Fermi-Dirac flux factor over the letter's: {float(9 * zeta3 / sp.pi ** 2):.6f}: ok")

# Check 1: eqs. 1 and 3 keep u.u, s.u and s.s constant; eq. 2 is a loss in the cosmic frame.
k = sp.symbols("k", real=True)                      # alpha (m/m_p^2) sign(s.xi) R
uu = sp.symbols("u0:4", real=True)
ss = sp.symbols("s0:4", real=True)
eta = sp.diag(-1, 1, 1, 1)
dot = lambda a, b: (sp.Matrix(a).T * eta * sp.Matrix(b))[0]
du = [k * c for c in ss]                            # eq. 1
ds = [k * dot(ss, ss) * c for c in uu]              # eq. 3
ok("eq. 1: d(u.u)/dtau = 2 k (s.u)", 2 * dot(uu, du) - 2 * k * dot(ss, uu))
ok("eqs. 1 and 3: d(s.u)/dtau = k (s.s)(u.u + 1)", dot(ds, uu) + dot(ss, du) - k * dot(ss, ss) * (dot(uu, uu) + 1))
ok("eq. 3: d(s.s)/dtau = 2 k (s.s)(s.u)", 2 * dot(ss, ds) - 2 * k * dot(ss, ss) * dot(ss, uu))
xi = (1, 0, 0, 0)
kappa = sp.symbols("kappa", positive=True)          # alpha m R / m_p^2
for sign_s0 in (1, -1):                             # s.xi = -s^0, so sign(s.xi) = -sign(s^0)
    rate = m * (kappa * (-sign_s0) * ss[0])         # dE/dtau = m du^0/dtau with E = -m u.xi = m u^0
    ok(f"eq. 2: dE/dtau = -kappa m |s^0| when s^0 has sign {sign_s0:+d}", rate + kappa * m * sign_s0 * ss[0])
ok("E = -m u.xi is m u^0", -m * dot(uu, xi) - m * uu[0])

# (e) Mean field: gas trace plus four times the potential energy.
v2 = v0 ** 2 * (1 - T ** 2 / T0 ** 2)
two_D = lam * v0 ** 2 / T0 ** 2
gas = two_D * T ** 2 * v2
potential = lam / 4 * (v2 - v0 ** 2) ** 2
ok("e. gas trace is lambda v0^4 (T^2/T0^2)(1 - T^2/T0^2)", gas - lam * v0 ** 4 * T ** 2 / T0 ** 2 * (1 - T ** 2 / T0 ** 2))
ok("e. gas trace + 4 V = lambda v0^4 T^2/T0^2", gas + 4 * potential - lam * v0 ** 4 * T ** 2 / T0 ** 2)
phi = sp.symbols("phi", positive=True)
V_eff = two_D / 2 * T ** 2 * phi ** 2 + lam / 4 * (phi ** 2 - v0 ** 2) ** 2
ok("e. v^2 = v0^2 (1 - T^2/T0^2) minimizes D T^2 phi^2 + (lambda/4)(phi^2 - v0^2)^2",
   sp.diff(V_eff, phi).subs(phi, sp.sqrt(v2)))
pressure = -V_eff.subs(phi, sp.sqrt(v2))            # the part of the pressure that depends on the field
ok("e. thermodynamic trace T dp/dT - 4p of that part equals lambda v0^4 T^2/T0^2",
   T * sp.diff(pressure, T) - 4 * pressure - lam * v0 ** 4 * T ** 2 / T0 ** 2)

print(f"{count} identities, all ok")
