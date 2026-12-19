"""Linear designer metric f(R) under the preregistered Octic distance posterior.

All k values are in h/Mpc, x=ln(a), and curvature is in H0^2 units.
The quasistatic treatment applies to linear subhorizon modes with minimally
coupled pressureless matter. An amplitude is shared by the entire B ensemble.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

from same_note_growth import background, posterior, quantile, solution

PIVOT = 0.08
SCALES = (0.03, 0.05, PIVOT, 0.10)
C_OVER_100 = 2997.92458
CAPS = (1e-6, 1e-4, 1e-2)


def integrate(rhs, initial, y, final=0.0, tol=2e-10):
    sol = solve_ivp(
        rhs,
        (initial, final),
        y,
        method="DOP853",
        rtol=tol,
        atol=tol * 0.005,
        dense_output=True,
    )
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.sol


def shape(m, start=1e-6):
    """Return the regular homogeneous solution and x derivative, normalized today."""
    m = np.asarray(m)
    n = len(m)

    def rhs(x, state):
        u, v = state.reshape(2, n)
        _, h = background(np.exp(x), m, 0)
        return np.r_[v, (1 - h) * v - 2 * h * u]

    raw = integrate(rhs, np.log(start), np.r_[np.ones(n), np.full(n, 4.0)])
    norm = raw(0)[:n]

    def normalized(x):
        s = raw(x)
        return np.array_split(
            s / np.concatenate((norm, norm)).reshape((-1,) + (1,) * np.ndim(x)), 2
        )

    return normalized


def response(a, m, amp, k, s, ds):
    F = 1 - amp * s
    FR = amp * ds * a**3 / (9 * m)
    q = (C_OVER_100 * k / a) ** 2 * FR / F
    return (1 + 4 * q) / ((1 + 3 * q) * F), 1 / F, (1 + 2 * q) / (1 + 4 * q), FR


def designer(m, amps, k, profile=None, start=0.02):
    """Solve independent initial-value problems for a cartesian amplitude/matter grid."""
    m = np.asarray(m)
    amps = np.atleast_1d(amps)[:, None]
    profile = profile or shape(m)
    dims = (len(amps), len(m))
    n = int(np.prod(dims))

    def rhs(x, state):
        a = np.exp(x)
        d, v = state.reshape((2,) + dims)
        omega, h = background(a, m, 0)
        mu = response(a, m, amps, k, *profile(x))[0]
        return np.r_[v.ravel(), (1.5 * omega * mu * d - (2 + h) * v).ravel()]

    sol = integrate(rhs, np.log(start), np.full(2 * n, start))

    def values(z):
        z = np.atleast_1d(z)
        d, v = sol(-np.log1p(z)).reshape((2,) + dims + (len(z),))
        v0 = sol(-np.log1p(0.10))[n:].reshape(dims)
        s = profile(-np.log1p(z))[0]
        F = 1 - amps[:, :, None] * s[None, :, :]
        return v / v0[:, :, None], m[None, :, None] * d / (F * v)

    return values


def characterize(bao, window, order, with_scan=True):
    ma, ba, wa = posterior(bao, order, True)
    mb, _, wb = posterior(bao, order, False)
    z = np.unique(
        np.r_[
            0.1,
            0.35,
            2.0,
            0.316,
            0.555,
            0.15,
            0.43,
            0.70,
            window["LRGpCMASS"]["z"],
            window["QSO"]["z"],
        ]
    )
    at = lambda zz: np.searchsorted(z, zz)
    lens_z = [0.15, 0.316, 0.43, 0.555, 0.70]
    lens_extra = np.unique(np.r_[lens_z, np.linspace(0.15, 0.70, 23)])
    sol = solution(ma, ba)
    d, v = np.split(sol(-np.log1p(z)), 2)
    va = v / v[:, at(0.10), None]
    targets = wa @ va
    target = targets[at(0.35)]

    def fields(r, w):
        result = {str(zz): quantile(r[:, at(zz)], w) for zz in (0.1, 0.35, 2.0)}
        for name, win in window.items():
            result[name] = quantile(r[:, at(win["z"])] @ np.asarray(win["weight"]), w)
        return result

    def lens_fields(eg, w):
        return {str(zz): quantile(eg[:, j], w) for j, zz in enumerate(lens_extra)}

    de, ve = np.split(sol(-np.log1p(lens_extra)), 2)
    result = {
        "order": order,
        "A": {"growth": fields(va, wa), "EG": lens_fields(ma[:, None] * de / ve, wa)},
    }
    oa, ha = background(1 / 3, ma, ba)
    ob, hb = background(1 / 3, ma, 0)
    req = (oa + (2 / 3) * (hb - ha) * v[:, at(2)] / d[:, at(2)]) / ob
    result["paired_mu_required_z2"] = {
        **quantile(req, wa),
        "min": float(req.min()),
        "max": float(req.max()),
    }
    profile = shape(mb)

    def anchor(amp):
        v, _ = designer(mb, [amp], PIVOT, profile)([0.35])
        return float(v[0, :, 0] @ wb - target)

    grid = np.r_[0, np.logspace(-9, -2, 113)]
    vg, _ = designer(mb, grid, PIVOT, profile)([0.35])
    residual = vg[:, :, 0] @ wb - target
    roots = []
    for left, right, u, v in zip(grid[:-1], grid[1:], residual[:-1], residual[1:]):
        if u == 0:
            roots.append(float(left))
        if u * v < 0:
            roots.append(brentq(anchor, left, right, xtol=1e-15))
    if residual[-1] == 0:
        roots.append(float(grid[-1]))
    extrema = []
    for i in range(1, len(grid) - 1):
        if (residual[i] - residual[i - 1]) * (residual[i + 1] - residual[i]) <= 0:
            sign = 1 if residual[i] < residual[i - 1] else -1
            opt = minimize_scalar(
                lambda x: sign * anchor(np.exp(x)),
                bounds=np.log(grid[[i - 1, i + 1]]),
                method="bounded",
                options={"xatol": 1e-9},
            )
            amp = float(np.exp(opt.x))
            extrema.append(amp)
            if abs(anchor(amp)) < 1e-10 and all(
                abs(amp - r) > 1e-7 * amp for r in roots
            ):
                roots.append(amp)
    trials = {}
    for cap in CAPS:
        available = [r for r in roots if r <= cap * (1 + 1e-9)]
        choices = available or [0, 1e-9, cap] + [a for a in extrema if a <= cap]
        best = min(choices, key=lambda b: abs(anchor(b)))
        trials[str(cap)] = {
            "roots": available,
            "closest": best,
            "residual": anchor(best),
        }
    chosen = sorted(set([0] + roots + [v["closest"] for v in trials.values()]))
    result.update(caps=trials, roots=roots, extrema=extrema, models={})
    if with_scan:
        result["anchor_scan"] = np.c_[grid, residual].tolist()
    for amp in chosen:
        prediction = {}
        for k in SCALES:
            solution_b = designer(mb, [amp], k, profile)
            r, _ = solution_b(z)
            _, eg = solution_b(lens_extra)
            g = fields(r[0], wb)
            prediction[str(k)] = {
                "growth": g,
                "EG": lens_fields(eg[0], wb),
                "log_A_over_B_z2": float(np.log(targets[at(2)] / g["2.0"]["mean"])),
            }
        result["models"][format(amp, ".13g")] = {"amplitude": amp, "scales": prediction}
    return result


def run(root):
    reg = root / "verification/GRAVITY-BENCH-PROTOCOL.md"
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    assert (
        digest(reg)
        == "123680a47c77456999136ca7f09fc4d0e6b5bfa0dc2aa95d56e190a1bdfa2140"
    )
    bao_file = root / "data/dr2-exact/bao.json"
    win = root / "verification/results/same-note-windows.json"
    bao = json.loads(bao_file.read_text())
    windows = json.loads(win.read_text())["tracers"]
    fine = characterize(bao, windows, 80)
    coarse = characterize(bao, windows, 48, False)
    errors = [
        abs(fine["A"]["growth"]["2.0"]["mean"] - coarse["A"]["growth"]["2.0"]["mean"])
    ]
    for cap in CAPS:
        f, c = fine["caps"][str(cap)], coarse["caps"][str(cap)]
        assert len(f["roots"]) == len(c["roots"])
        for which in (None, *range(len(f["roots"]))):
            af, ac = (
                (f["closest"], c["closest"])
                if which is None
                else (f["roots"][which], c["roots"][which])
            )
            for k in SCALES:
                fs = fine["models"][format(af, ".13g")]["scales"][str(k)]
                cs = coarse["models"][format(ac, ".13g")]["scales"][str(k)]
                errors.extend(
                    abs(fs["growth"][s]["mean"] - cs["growth"][s]["mean"])
                    for s in fs["growth"]
                )
                errors.extend(
                    abs(fs["EG"][s]["mean"] - cs["EG"][s]["mean"]) for s in fs["EG"]
                )
    fine.update(
        quadrature_max_error=max(errors),
        hashes={str(p.relative_to(root)): digest(p) for p in (reg, bao_file, win)},
    )
    if max(errors) > 1e-5:
        raise ArithmeticError(errors)
    out = root / "verification/results/gravity-bench.json"
    out.write_text(json.dumps(fine, indent=2, allow_nan=False) + "\n")
    print("ANCHOR", fine["A"]["growth"]["0.35"]["mean"], "CAPS", fine["caps"])
    print("PAIRED", fine["paired_mu_required_z2"], "QUADRATURE", max(errors))
    for label, model in fine["models"].items():
        print(
            label,
            [
                (
                    k,
                    round(p["growth"]["2.0"]["mean"], 6),
                    round(p["EG"]["0.555"]["mean"], 6),
                )
                for k, p in model["scales"].items()
            ],
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
