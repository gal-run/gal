"""Prospectively registered growth, catalogue projection, geometry and covariance experiment."""

import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import root
from scipy.special import logsumexp
from survey_prediction import (
    MASS,
    RADIATION,
    OMEGA_LIMITS,
    distance_shapes,
    scale_posterior,
    uniform_rule,
)

RADIATIVE = RADIATION / MASS
ANCHOR = 0.1
TARGETS = np.array([0.35, 0.8, 2.0])


def posterior(bao, order, cap):
    m, mw = uniform_rule(*OMEGA_LIMITS, order)
    b, bw = uniform_rule(0, 0.5, order // 2) if cap else (np.zeros(1), np.ones(1))
    mm, bb = np.meshgrid(m, b)
    mm, bb = mm.ravel(), bb.ravel()
    s = distance_shapes(np.array(bao["z"]), bao["kind"], mm, bb)
    lp = scale_posterior(s, np.array(bao["value"]), np.array(bao["cov"]))[0] + np.log(
        np.outer(bw, mw).ravel()
    )
    return mm, bb, np.exp(lp - logsumexp(lp))


def background(a, m, b):
    r = m * RADIATIVE
    d = 1 - m - r
    matter = m / a**3
    rad = r / a**4
    e2 = matter + rad + d * (1 + b * (1 - a**3))
    return matter / e2, (-3 * matter - 4 * rad - 3 * d * b * a**3) / (2 * e2)


def solution(m, b, coeff=(0.0, 0.0)):
    n = len(m)
    a0 = 0.02
    c2, c3 = coeff

    def rhs(x, y):
        a = np.exp(x)
        omega, h = background(a, m, b)
        d, v = y[:n], y[n:]
        return np.r_[v, 1.5 * omega * (1 + c2 * a * a + c3 * a**3) * d - (2 + h) * v]

    path = solve_ivp(
        rhs,
        (np.log(a0), 0),
        np.full(2 * n, a0),
        method="DOP853",
        dense_output=True,
        rtol=2e-10,
        atol=1e-12,
    )
    if not path.success:
        raise ArithmeticError(path.message)
    return path.sol


def growth(m, b, z, coeff=(0, 0)):
    sol = solution(m, b, coeff)
    return sol(-np.log1p(z))[len(m) :] / sol(-np.log1p(ANCHOR))[len(m) :, None]


def quantile(v, w):
    ix = np.argsort(v)
    cdf = np.cumsum(w[ix]) - 0.5 * w[ix]
    return dict(
        mean=float(w @ v),
        q025=float(np.interp(0.025, cdf, v[ix])),
        q975=float(np.interp(0.975, cdf, v[ix])),
    )


def paired(m, b):
    g = solution(np.array([m]), np.array([b]))
    a = np.geomspace(0.02, 1, 2401)
    d, v = g(np.log(a))
    oa, ha = background(a, m, b)
    ob, hb = background(a, m, 0)
    mu = (oa + 2 * (hb - ha) * v / (3 * d)) / ob
    # Independent solver in a rather than ln a. Source is frozen to tabulated response.
    spline = CubicSpline(a, mu)

    def rhs(t, y):
        rad = m * RADIATIVE
        t4 = t**4
        e2 = m / t**3 + rad / t4 + 1 - m - rad
        dhda = (-3 * m / t4 - 4 * rad / t**5) / (2 * e2)
        return [y[1], 1.5 * m * spline(t) * y[0] / (t**5 * e2) - (3 / t + dhda) * y[1]]

    out = solve_ivp(
        rhs, (0.02, 1), [0.02, 1.0], method="Radau", rtol=2e-10, atol=1e-12, t_eval=a
    )
    if not out.success:
        raise ArithmeticError(out.message)
    independent = a * out.y[1]
    err = float(np.max(abs(independent / v - 1)))
    return dict(
        omega=m,
        beta=b,
        min_mu=float(mu.min()),
        max_mu=float(mu.max()),
        independent_max_rel_error=err,
    )


def experiment(bao, win, order, gamma):
    z = np.unique(np.r_[TARGETS, win["LRGpCMASS"]["z"], win["QSO"]["z"]])
    ma, ba, wa = posterior(bao, order, True)
    mb, bb, wb = posterior(bao, order, False)
    va = growth(ma, ba, z)
    anchor = np.searchsorted(z, TARGETS[:2])
    wants = wa @ va[:, anchor]

    def eq(c):
        return wb @ growth(mb, bb, TARGETS[:2], c) - wants

    fit = root(eq, [0, 0.23], tol=1e-10)
    if not fit.success or np.max(abs(eq(fit.x))) > 1e-9:
        raise ArithmeticError(fit.message)
    samples = {
        "A": (va, wa),
        "GR": (growth(mb, bb, z), wb),
        "one": (growth(mb, bb, z, (0, gamma)), wb),
        "two": (growth(mb, bb, z, fit.x), wb),
    }
    models = {}
    for name, (v, w) in samples.items():
        fields = {str(t): v[:, np.searchsorted(z, t)] for t in TARGETS}
        for key, window in win.items():
            fields[key] = v[:, np.searchsorted(z, window["z"])] @ np.array(
                window["weight"]
            )
        fields["log_Q_over_L"] = np.log(fields["QSO"] / fields["LRGpCMASS"])
        models[name] = {key: quantile(vals, w) for key, vals in fields.items()}
    ap = {}
    for label, (m, b, w) in [("A", (ma, ba, wa)), ("B", (mb, bb, wb))]:
        zz = np.array([0.8, 0.8, 1.48, 1.48])
        vals = distance_shapes(zz, ["DM_over_rs", "DH_over_rs"] * 2, m, b, 32)
        ap[label] = {
            str(t): quantile(vals[:, j] / vals[:, j + 1], w)
            for t, j in [(0.8, 0), (1.48, 2)]
        }
    a = np.linspace(0.02, 1, 4097)
    c2, c3 = fit.x
    mu = 1 + c2 * a * a + c3 * a**3
    gaps = {}
    for target in ["2.0", "LRGpCMASS", "QSO"]:
        base = models["A"][target]["mean"]
        gap = {
            name: float(np.log(base / models[name][target]["mean"]))
            for name in ["GR", "one", "two"]
        }
        gap["two_collapsed"] = bool(abs(gap["two"]) < min(0.01, 0.2 * abs(gap["one"])))
        gap["two_material"] = bool(abs(gap["two"]) >= 0.03)
        gaps[target] = gap
    return dict(
        order=order,
        models=models,
        ap=ap,
        gaps=gaps,
        coefficients=fit.x.tolist(),
        two_range=[float(mu.min()), float(mu.max())],
        fit_residual=float(max(abs(eq(fit.x)))),
        two_inside_primary=bool(mu.min() >= 0.75 and mu.max() <= 1.25),
        two_inside_stress=bool(mu.min() >= 0.5 and mu.max() <= 1.5),
    )


def run(project, window, output):
    reg = project / "verification/SAME-NOTE-PROTOCOL.md"
    checksum = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    assert (
        checksum(reg)
        == "cf03e33e4013e78476635fe91bad812471fb99ec8cbf4892487f15abe828eb44"
    )
    inp = project / "data/dr2-exact/bao.json"
    bao = json.loads(inp.read_text())
    arrays = json.loads(window.read_text())
    win = arrays["tracers"]
    assert all(
        "WEIGHT_ALL_NOFKP" in v["columns"]
        for k, v in arrays["catalogues"].items()
        if "LRGpCMASS" in k
    )
    archive = json.loads(
        (project / "verification/results/growth-response.json").read_text()
    )["variants"]["0.5"]
    coarse = experiment(bao, win, 48, archive["gamma"])
    fine = experiment(bao, win, 80, archive["gamma"])
    err = max(
        abs(coarse["models"][m][k]["mean"] - v["mean"])
        for m, fields in fine["models"].items()
        for k, v in fields.items()
    )
    legacy = max(
        abs(fine["models"][m]["2.0"]["mean"] - archive[key][-1])
        for m, key in [("A", "octic_GR"), ("one", "reference_with_response")]
    )
    controls = [paired(m, b) for m in (0.25, 0.31, 0.37) for b in (0.0, 0.25, 0.5)]
    if (
        max(i["independent_max_rel_error"] for i in controls) > 1e-6
        or legacy > 2e-6
        or err > 5e-5
    ):
        raise ArithmeticError((err, legacy, controls))
    groups = json.loads((project / "public/observational-data.json").read_text())[
        "groups"
    ]

    def row(group, z):
        return next(
            r
            for g in groups
            if g["key"] == group
            for r in g["rows"]
            if r["label"] == "fσ₈" and r["z"] == z
        )

    l, q = row("rsdLRG", 0.698), row("rsdQSO", 1.48)
    u, v = l["e"] / l["v"], q["e"] / q["v"]
    observed = float(np.log(q["v"] / l["v"]))
    common = [
        float(np.log((q["v"] * (1 + g)) / (l["v"] * (1 + g))) - observed)
        for g in (0.0, 0.02, 0.05)
    ]
    errors = {
        str(r): float(np.sqrt(max(0, u * u + v * v - 2 * r * u * v)))
        for r in (-1.0, -0.5, 0.0, 0.5, 1.0)
    }
    fine.update(
        window_sha256=checksum(window),
        bao_sha256=checksum(inp),
        protocol_sha256=checksum(reg),
        old_gamma=archive["gamma"],
        controls=controls,
        convergence=err,
        legacy_error=legacy,
        observed=dict(
            LRG=l,
            QSO=q,
            log_Q_over_L=observed,
            delta_method_sigma_by_rho=errors,
            common_calibration_changes=common,
            differential_log_offsets=[float(np.log1p(k)) for k in (0.01, 0.02)],
        ),
    )
    output.write_text(json.dumps(fine, indent=2, allow_nan=False) + "\n")
    print(
        json.dumps(
            {
                k: fine[k]
                for k in (
                    "coefficients",
                    "two_range",
                    "gaps",
                    "convergence",
                    "legacy_error",
                )
            }
        )
    )
    print(
        "MODELS", [(k, v["2.0"], v["log_Q_over_L"]) for k, v in fine["models"].items()]
    )
    print("AP", fine["ap"])
    print("CONTROLS", controls)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
