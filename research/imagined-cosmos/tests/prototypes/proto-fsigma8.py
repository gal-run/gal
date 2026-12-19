"""Cross-implementation prototype: linear growth + f*sigma8 chi2.

SCOPE, stated plainly: this is a TRANSCRIPTION check, not independent
physics evidence. It re-implements the same growth equation, same
anchor formula and same approximations as the TypeScript in a second
language, so agreement validates coding fidelity (a transcription or
sign slip in either implementation fails), never the model itself.
Physics-model validation against published values lives elsewhere:
the Einstein-de Sitter analytic oracle, the analytic matter-era
growing-mode asymptote, the Carroll-Press-Turner fit comparison, and
the Planck rs*/distance-prior pins in the regression suite.

Committed as the cross-check artifact for src/lib/physics/fsigma8.ts and
growth.ts (values pinned in tests/physics-regression.test.cjs:
unit f*D/D(1) at (nu=0, Om=0.315), profiled sigma8/chi2 at Om=0.30,
CMB-anchored chi2 and sigma8). Executed by the regression suite:
labelled fields are compared numerically against
proto-fsigma8.expected.txt (per-field tolerance); a missing python3
HARD-FAILS unless the developer sets IC_ALLOW_NO_PYTHON=1 explicitly.
Run manually:

    python3 tests/prototypes/proto-fsigma8.py

Growth ODE (smooth-DE, u = ln a):
  D'' + (2 + dlnH/dlna) D' - (3/2) Om(a) D = 0,
  E^2(a) = [Om0 a^-3 + OL0 - nu] / (1 - nu),  Om(a) = Om0 a^-3 / E^2(a),
  D(a_i) = D'(a_i) = a_i at a_i = 1e-3, RK4 in ln a.
Data: Alam et al. (2021), arXiv:2007.08991, Table 2, BAO+RSD consensus
f*sigma8(z_eff) column (same six points and diagonal errors as
fsigma8.ts; see that header for the row-by-row provenance — this
prototype cross-checks the computation on the transcribed table).

The anchored comparison uses an Omega_m-dependent Planck anchor at
constant S8: anchor(Om) = 0.8111 * sqrt(0.3153 / Om), mirroring
fsigma8.ts `planckSigma8AnchorFor`.
"""
import math

POINTS = [
    (0.15, 0.53, 0.16),
    (0.38, 0.497, 0.045),
    (0.51, 0.459, 0.038),
    (0.70, 0.473, 0.041),
    (0.85, 0.315, 0.095),
    (1.48, 0.462, 0.045),
]


def solve_growth(nu, om0, a_targets, a_start=1e-3, steps=4000):
    ol0 = 1 - om0

    def deriv(u, y):
        a = math.exp(u)
        m = om0 * a**-3
        num = m + ol0 - nu
        e2 = num / (1 - nu)
        om_a = m / e2
        dlnh = -3 * m / (2 * num)
        return (y[1], -(2 + dlnh) * y[1] + 1.5 * om_a * y[0])

    u0, u1 = math.log(a_start), 0.0
    h = (u1 - u0) / steps
    # Exact matter-era growing mode (matches growth.ts): D ~ a^p with
    # p^2 + (2 - 3/2) p - (3/2)(1 - nu) = 0; EdS transplant p=1 would
    # inject a decaying mode for nu != 0.
    p = (-0.5 + math.sqrt(0.25 + 6 * (1 - nu))) / 2
    y = (a_start ** p, p * a_start ** p)  # equal primordial amplitude: D ~ A a^p, A = 1
    targets = sorted(a_targets)
    out = {}
    ti = 0
    u_prev, y_prev = u0, y
    for i in range(steps + 1):
        u = u0 + i * h
        a = math.exp(u)
        # Record targets bracketed by [u_prev, u] by linear interpolation
        # in u between the bracketing RK4 states (recording the first
        # overshooting step instead would bias D by up to ~h in ln a).
        while ti < len(targets) and a >= targets[ti] * (1 - 1e-12):
            u_t = math.log(targets[ti])
            frac = 0.0 if u == u_prev else (u_t - u_prev) / (u - u_prev)
            out[targets[ti]] = (
                y_prev[0] + frac * (y[0] - y_prev[0]),
                y_prev[1] + frac * (y[1] - y_prev[1]),
            )
            ti += 1
        if i == steps:
            break
        u_prev, y_prev = u, y
        k1 = deriv(u, y)
        k2 = deriv(u + h / 2, (y[0] + h / 2 * k1[0], y[1] + h / 2 * k1[1]))
        k3 = deriv(u + h / 2, (y[0] + h / 2 * k2[0], y[1] + h / 2 * k2[1]))
        k4 = deriv(u + h, (y[0] + h * k3[0], y[1] + h * k3[1]))
        y = (y[0] + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
             y[1] + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
    out[1.0] = y
    return out


def unit_predictions(nu, om0):
    a_vals = [1 / (1 + z) for z, _, _ in POINTS]
    sol = solve_growth(nu, om0, a_vals)
    d1 = sol[1.0][0]
    units = []
    for a in a_vals:
        d, dp = sol[a]
        units.append(dp / d1)  # f*D/D1 = Dprime/D1 exactly
    return units, d1


def chi2_with_sigma8(q, sigma8):
    return sum(((v - sigma8 * qi) / s) ** 2 for (_, v, s), qi in zip(POINTS, q))


def profiled(nu, om0):
    q, _ = unit_predictions(nu, om0)
    sqd = sum(qi * v / s**2 for (_, v, s), qi in zip(POINTS, q))
    sqq = sum(qi * qi / s**2 for (_, _, s), qi in zip(POINTS, q))
    s8 = sqd / sqq
    return chi2_with_sigma8(q, s8), s8


def planck_anchor_for(om_twin):
    return 0.8111 * math.sqrt(0.3153 / om_twin)


def anchored(nu, om0, anchor=None):
    q, d1_model = unit_predictions(nu, om0)
    om_twin = om0 / (1 - nu)
    _, d1_twin = unit_predictions(0.0, om_twin)
    if anchor is None:
        anchor = planck_anchor_for(om_twin)
    s8 = anchor * d1_model / d1_twin
    return chi2_with_sigma8(q, s8), s8


if __name__ == "__main__":
    # Pure prototype stdout: TS pin values live only in the test file, so
    # this golden changes only when the prototype itself changes.
    q, d1 = unit_predictions(0.0, 0.315)
    print(f"D(1) LCDM = {d1:.8f}")
    print("unit f*D/D(1) at (0, 0.315):", [round(x, 3) for x in q])
    c2, s8 = profiled(0.0, 0.30)
    print(f"profiled (0, 0.30): sigma8 = {s8:.3f} chi2 = {c2:.2f}")
    c2m, _ = profiled(0.1, 0.30)
    print(f"profiled (0.1, 0.30): chi2 = {c2m:.2f} (flat-in-nu check, |dChi2| < 0.25)")
    c2p, _ = profiled(0.15, 0.30)
    c2n, _ = profiled(-0.1, 0.30)
    print(f"profiled (0.15, 0.30): chi2 = {c2p:.2f}; profiled (-0.1, 0.30): chi2 = {c2n:.2f} (widened flatness range)")
    _, d1_model = unit_predictions(0.05, 0.30)
    _, d1_twin = unit_predictions(0.0, 0.30 / 0.95)
    print(f"D1 ratio (0.05, 0.30)/(0, 0.30/0.95) = {d1_model / d1_twin:.5f}")
    c2a, s8a = anchored(0.0, 0.30)
    print(f"anchored (0, 0.30): sigma8 = {s8a:.4f} chi2 = {c2a:.2f} (Om-dependent anchor)")
    c2b, s8b = anchored(0.05, 0.30)
    print(f"anchored (0.05, 0.30): sigma8 = {s8b:.3f} chi2 = {c2b:.2f} dChi2 = {c2b - c2a:.1f}")

def solve_growth_exchange(nu, om0, a_start=1e-3, steps=4000):
    """Exchange variant: matter dilutes as a^-3(1-nu); E^2 closed form.
    Independent re-derivation of growth.ts's exchange branch."""
    ol0 = 1 - om0
    mexp = 3 * (1 - nu)

    def deriv(u, y):
        a = math.exp(u)
        m = om0 * a ** (-mexp)
        num = m + ol0 - nu
        e2 = num / (1 - nu)
        om_a = m / e2
        dlnh = -mexp * m / (2 * num)
        return (y[1], -(2 + dlnh) * y[1] + 1.5 * om_a * y[0])

    u0, u1 = math.log(a_start), 0.0
    h = (u1 - u0) / steps
    fric = 2 - mexp / 2
    pexp = (-fric + math.sqrt(fric * fric + 6 * (1 - nu))) / 2
    y = (a_start ** pexp, pexp * a_start ** pexp)  # equal primordial amplitude
    u = u0
    for _ in range(steps):
        k1 = deriv(u, y)
        k2 = deriv(u + h / 2, (y[0] + h / 2 * k1[0], y[1] + h / 2 * k1[1]))
        k3 = deriv(u + h / 2, (y[0] + h / 2 * k2[0], y[1] + h / 2 * k2[1]))
        k4 = deriv(u + h, (y[0] + h * k3[0], y[1] + h * k3[1]))
        y = (y[0] + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
             y[1] + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
        u += h
    return y[0], y[1] / y[0]


if __name__ == "__main__":
    d1x, f1x = solve_growth_exchange(0.05, 0.315)
    print(f"exchange D1 (0.05, 0.315) = {d1x:.8f} f1 = {f1x:.8f}")
