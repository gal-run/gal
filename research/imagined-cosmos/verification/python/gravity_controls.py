"""Independent scale-factor integration, background action reconstruction, and null test."""

import json
import sys
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp, quad
from gravity_bench import C_OVER_100, designer, response, shape
from same_note_growth import RADIATIVE, background, posterior, quantile


def independent(m, b, k):
    r = m * RADIATIVE
    L = 1 - m - r

    def bg(a):
        X = m / a**3 + r / a**4 + L
        Hlog = (-1.5 * m / a**3 - 2 * r / a**4) / X
        return X, Hlog

    def curvature(a, y):
        _, h = bg(a)
        return (y[1], -h * y[1] / a - 2 * h * y[0] / a**2)

    def solve(rhs, a0, y):
        s = solve_ivp(
            rhs, (a0, 1.0), y, method="Radau", rtol=7e-10, atol=8e-13, dense_output=True
        )
        if not s.success:
            raise ArithmeticError(s.message)
        return s.sol

    start = 1e-6
    profile = solve(curvature, start, [1.0, 4.0 / start])
    norm = profile(1.0)[0]

    def grav(a):
        val, da = -b * profile(a) / norm
        F = 1 + val
        dFdR = da / (-9 * m / a**4)
        l2 = (C_OVER_100 * k / a) ** 2 * dFdR
        geff = (F + 4 * l2) / (F * (F + 3 * l2))
        return geff, F, da * a, dFdR, val

    def matter(a, y):
        X, h = bg(a)
        return (y[1], 1.5 * grav(a)[0] * m * y[0] / (a**5 * X) - (3 + h) * y[1] / a)

    vel = solve(matter, 0.02, [0.02, 1.0])
    z = np.array([0.10, 0.316, 0.35, 0.555, 1.0, 2.0])
    a = 1 / (1 + z)
    d, der = vel(a)
    v = a * der
    FF = grav(a)[1]
    ratios = v / v[0]
    egs = m * d / (FF * v)
    direct = designer(np.array([m]), [b], k)(z)
    err = max(
        float(np.max(abs(ratios - direct[0].ravel()))),
        float(np.max(abs(egs - direct[1].ravel()))),
    )
    s = shape(np.array([m]))
    ss = shape(np.array([m]), start=1e-7)
    grid = np.geomspace(0.02, 1, 150)
    s0, ds0 = s(np.log(grid))
    mue, sig, eta, FR = response(grid, m, b, k, s0, ds0)
    early = designer(np.array([m]), [b], k, start=0.01)(z)[0]
    # Subtract the GR part of the action algebraically before checking closure.
    R = lambda a: 3 * m / a**3 + 12 * L

    def g_constraint(a):
        X, _ = bg(a)
        _, _, up, _, u = grav(a)
        return u * (R(a) - 6 * X) - 6 * X * up

    def g_integral(a):
        return (
            g_constraint(1.0)
            + quad(
                lambda aa: grav(aa)[4] * (-9 * m / aa**4),
                1.0,
                a,
                epsabs=max(b * 2e-12, 1e-22),
                epsrel=2e-10,
            )[0]
        )

    gdiff = max(abs(g_constraint(a) - g_integral(a)) for a in np.geomspace(0.02, 1, 21))
    F = 1 / sig
    if b:
        mass = (F / FR - R(grid)) / 3
        assert np.min(mass) > 0 and np.min(FR) > 0
    return dict(
        omega=m,
        amplitude=b,
        k=k,
        coordinate_max_abs_error=err,
        early_designer_shape_max_abs=float(np.max(abs(s0 - ss(np.log(grid))[0]))),
        growth_start_001_vs_002=float(np.max(abs(early - direct[0]))),
        gr_reduction_max_abs=float(np.max(abs(mue - 1))) if b == 0 else None,
        scalaron_min_mass2_H02=float(np.min(mass)) if b else None,
        min_F=float(F.min()),
        min_FR_H02=float(FR.min()),
        min_mu=float(mue.min()),
        max_Weyl_identity=float(np.max(abs(mue * (1 + eta) / 2 - sig))),
        action_Friedmann_abs_H02=float(gdiff),
        action_error_per_amplitude=float(gdiff / b) if b else 0.0,
    )


def evaluate(root):
    file = root / "verification/results/gravity-bench.json"
    fit = json.loads(file.read_text())
    resolved = fit["caps"]["0.0001"]["roots"]
    controls = [
        independent(m, b, k)
        for m, k in ((0.25, 0.03), (0.31, 0.08), (0.37, 0.1))
        for b in sorted(set([0, 1e-6, 1e-4, 0.01] + resolved))
    ]
    for row in controls:
        assert row["coordinate_max_abs_error"] < 1e-5 and row["min_F"] > 0
        assert (
            row["max_Weyl_identity"] < 1e-12
            and row["action_error_per_amplitude"] < 1e-6
        )
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    m, _, w = posterior(bao, 80, False)
    model = {}
    for b in sorted(set([0, 1e-6] + resolved)):
        prof = shape(m)
        small = designer(m, [b], 0.10, prof)([0.35, 2.0])[0][0]
        large = designer(m, [b], 0.03, prof)([0.35, 2.0])[0][0]
        u, du = prof(0)
        _, h = background(1.0, m, 0.0)
        model[format(b, ".13g")] = dict(
            T_z2=quantile(small[:, 1] / large[:, 1], w),
            T_z035=quantile(small[:, 0] / large[:, 0], w),
            B0=quantile(-b * du / ((1 - b * u) * h), w),
        )
    answer = dict(
        controls=controls,
        scale_contrast=model,
        A_scale_contrast=1.0,
        definition="T(z)=R_0.10(z)/R_0.03(z), same draw, each normalized at z=0.10",
    )
    (root / "verification/results/gravity-controls.json").write_text(
        json.dumps(answer, indent=2, allow_nan=False) + "\n"
    )
    print(
        "CONTROLS",
        len(controls),
        {
            k: max(r[k] for r in controls)
            for k in (
                "coordinate_max_abs_error",
                "early_designer_shape_max_abs",
                "growth_start_001_vs_002",
                "action_error_per_amplitude",
                "max_Weyl_identity",
            )
        },
    )
    print("SCALE CONTRAST", model)


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
