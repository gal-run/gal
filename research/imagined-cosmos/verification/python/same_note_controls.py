"""Independent RK4 replay and explicitly post-registration sensitivity checks."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from same_note_growth import RADIATIVE, TARGETS, background, growth, posterior, solution


def rk4(m, b, c, z, steps):
    a = np.linspace(0.02, 1, steps + 1)
    delta = a[1] - a[0]
    n = len(m)
    p = np.ones(n)
    d = 0.02 * p.copy()
    saved = np.zeros((len(a), n))
    saved[0] = 0.02

    def rhs(t, D, P):
        r = m * RADIATIVE
        k = 1 - m - r
        h2 = m * t**-3 + r * t**-4 + k * (1 + b * (1 - t**3))
        hdot = (-3 * m * t**-4 - 4 * r * t**-5 - 3 * k * b * t * t) / (2 * h2)
        return P, (1.5 * m * (1 + c[0] * t * t + c[1] * t**3) / (t**5 * h2)) * D - (
            3 / t + hdot
        ) * P

    for i, t in enumerate(a[:-1]):
        f, g = rhs(t, d, p)
        j, k = rhs(t + delta / 2, d + f * delta / 2, p + g * delta / 2)
        l, v = rhs(t + delta / 2, d + j * delta / 2, p + k * delta / 2)
        s, q = rhs(t + delta, d + l * delta, p + v * delta)
        d = d + delta * (f + 2 * j + 2 * l + s) / 6
        p = p + delta * (g + 2 * k + 2 * v + q) / 6
        saved[i + 1] = a[i + 1] * p

    def at(t):
        idx = np.searchsorted(a, t) - 1
        f = (t - a[idx]) / delta
        return saved[idx] * (1 - f) + saved[idx + 1] * f

    return np.column_stack([at(1 / (1 + v)) / at(1 / 1.1) for v in z])


def analyze(project):
    result = project / "verification/results"
    run = json.loads((result / "same-note-growth.json").read_text())
    bao = json.loads((project / "data/dr2-exact/bao.json").read_text())
    ma, ba, wa = posterior(bao, 64, True)
    mb, bb, wb = posterior(bao, 64, False)
    a_mu = run["models"]["A"]["0.35"]["mean"]

    def residual(c):
        return wb @ growth(mb, bb, np.array([0.35]), (c, 0.25 - c))[:, 0] - a_mu

    c = brentq(residual, -2, 2)
    a = np.linspace(0.02, 1, 2001)
    mu = 1 + c * a * a + (0.25 - c) * a**3
    if min(mu) < 0.75 or max(mu) > 1.25000001:
        raise ArithmeticError((min(mu), max(mu)))
    windows = json.loads((result / "same-note-windows.json").read_text())["tracers"]
    zs = np.unique(np.r_[TARGETS, windows["LRGpCMASS"]["z"], windows["QSO"]["z"]])
    bounded = wb @ growth(mb, bb, zs, (c, 0.25 - c))
    targets = {str(k): float(bounded[np.searchsorted(zs, k)]) for k in TARGETS}
    for name, d in windows.items():
        targets[name] = float(
            bounded[np.searchsorted(zs, d["z"])] @ np.array(d["weight"])
        )
    # Independent parameter-level inversion. Calculate the BAO-weight mass of histories for which the
    # constructed rival fits inside each amplitude envelope. It has no independent model evidence.
    grid = np.geomspace(0.02, 1, 351)
    inside = [0.0, 0.0]
    mask_counts = [0, 0]
    for k in range(0, len(ma), 192):
        m, b = ma[k : k + 192], ba[k : k + 192]
        n = len(m)
        d, v = np.split(solution(m, b)(np.log(grid)), 2)
        oa, ha = background(grid, m[:, None], b[:, None])
        ob, hb = background(grid, m[:, None], 0)
        req = (oa + 2 * (hb - ha) * v / (3 * d)) / ob
        for i, (lo, hi) in enumerate(((0.75, 1.25), (0.5, 1.5))):
            ok = (req.min(axis=1) >= lo) & (req.max(axis=1) <= hi)
            mask_counts[i] += int(ok.sum())
            inside[i] += float(wa[k : k + n] @ ok)
    cross = {}
    for name, m, b, w, cs in [
        ("A", ma, ba, wa, (0, 0)),
        ("GR", mb, bb, wb, (0, 0)),
        ("one", mb, bb, wb, (0, run["old_gamma"])),
        ("two", mb, bb, wb, run["coefficients"]),
    ]:
        independent = w @ rk4(m, b, cs, TARGETS, 1536)
        expected = [run["models"][name][str(t)]["mean"] for t in TARGETS]
        cross[name] = float(np.max(abs(independent / expected - 1)))
    if max(cross.values()) > 2e-6:
        raise ArithmeticError(cross)
    data = dict(
        independent_scale_factor_RK4_max_relative_error=cross,
        exploratory=dict(
            exact_mu_paired_octic_bao_weight_inside=inside,
            quadrature_nodes=len(wa),
            unweighted_node_counts=mask_counts,
            bounded_response=dict(
                c2=c,
                c3=0.25 - c,
                min_mu=float(min(mu)),
                max_mu=float(max(mu)),
                target_means=targets,
                rationale="After registration, impose mu(today)=1.25 and calibrate the remaining degree of freedom at z=0.35 only.",
            ),
        ),
        note="The paired exact inversion is a growth identifiability construction. The enclosed mass is conditional on the Octic BAO posterior and its beta prior, not a model probability or a joint fit.",
    )
    (result / "same-note-controls.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data))


if __name__ == "__main__":
    analyze(Path(sys.argv[1]))
