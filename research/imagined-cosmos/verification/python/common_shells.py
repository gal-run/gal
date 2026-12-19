"""Move the reference shell, then test the full differential growth shape."""

import json, sys
from pathlib import Path
from itertools import combinations
import numpy as np
from scipy.linalg import lstsq
from common_physics import fields
from velocity_volume import phase_nodes, KLO, KHI


def shell(f, zlo, zhi, n=16):
    z, dv = phase_nodes(zlo, zhi, n, "z")
    q = []
    N = []
    for kl, kh in (KLO, KHI):
        k, dk = phase_nodes(kl, kh, n, "k")
        q.append(float((dk / dk.sum()) @ f(k, z) @ (dv / dv.sum())))
        N.append(dk.sum() * dv.sum())
    return {"z": [float(zlo), float(zhi)], "log_shape": q[1] - q[0], "N": list(N)}


def compare(a, b, sky, rho, noise, c2):
    g = b["log_shape"] - a["log_shape"]

    def k2(lo, hi):
        return 3 / 5 * (hi**5 - lo**5) / (hi**3 - lo**3)

    sigma = np.sqrt(
        ((1 + noise) ** 2 - rho * rho) * sum(1 / q for q in a["N"] + b["N"]) / sky
        + (c2 * (k2(*KHI) - k2(*KLO))) ** 2
    )
    return dict(
        low=a,
        high=b,
        log_signal=g,
        ratio=float(np.exp(g)),
        sigma_log=float(sigma),
        D=float(abs(g) / sigma),
    )


def independent(f, a, b, n):
    # Midpoint volume integral on a uniform grid, independent of the quadrature rule.
    from velocity_volume import geometry
    from velocity_neutrinos import H

    bg = geometry()
    z = np.linspace(a, b, n + 1)
    zc = (z[1:] + z[:-1]) / 2
    chi = bg.comoving_radial_distance(z) * H
    dv = 4 * np.pi / 3 * np.diff(chi**3)
    N = []
    q = []
    for lo, hi in (KLO, KHI):
        ed = np.linspace(lo, hi, n + 1)
        k = (ed[:-1] + ed[1:]) / 2
        dk = np.diff(ed**3) / (6 * np.pi**2)
        q.append(float((dk / dk.sum()) @ f(k, zc) @ (dv / dv.sum())))
        N.append(dk.sum() * dv.sum())
    return dict(z=[a, b], log_shape=q[1] - q[0], N=N)


def whole(f, nk, nz, verify=False):
    k, dk = phase_nodes(0.03, 0.10, nk, "k")
    z, dv = phase_nodes(0.05, 2.25, nz, "z")
    wk = dk / dk.sum()
    wz = dv / dv.sum()
    y = f(k, z)
    wt = np.sqrt(dk[:, None] * dv)
    y0 = y - (y @ wz)[:, None]
    res = y0 - (wk @ y0)[None, :]
    k2 = k * k
    k2 -= wk @ k2
    hard = res - k2[:, None] * ((wk * k2) @ res) / (wk @ (k2 * k2))
    Ds = [float(np.linalg.norm(wt * q)) for q in (res, hard)]
    if verify:
        ii, jj = np.indices(y.shape)
        cols = [ii.ravel() == j for j in range(nk)] + [
            jj.ravel() == j for j in range(nz - 1)
        ]
        ex = [(k2[:, None] * (jj == j)).ravel() for j in range(nz - 1)]
        for c, ans in [(cols, Ds[0]), (cols + ex, Ds[1])]:
            X = np.stack(c, axis=1) * wt.ravel()[:, None]
            yy = (y * wt).ravel()
            co, _, rank, _ = lstsq(X, yy, lapack_driver="gelsy", cond=1e-11)
            assert rank == X.shape[1]
            np.testing.assert_allclose(np.linalg.norm(yy - X @ co), ans, rtol=1e-9)
    limits = {}
    for case, D in zip(["absolute_velocity_calibrated", "free_epoch_k2"], Ds):
        rq = {}
        for n in (0.0, 0.01, 0.05):
            required = (1 + n) ** 2 - 0.25 * D**2 / 9.0
            rq[str(n)] = float(np.sqrt(max(0, required))) if required <= 1 else None
        limits[case] = dict(
            fullsky_independent_D=D,
            quarter_sky_required_rho=rq,
            quarter_sky_rho90_noise05_D=float(D * np.sqrt(0.25 / (1.05**2 - 0.9**2))),
        )
    return limits


def run(root):
    (W, V), _, _ = fields(root)

    def f(k, z):
        points = (k[:, None], z)
        return W(points) - V(points)

    edges = np.round(np.arange(0.05, 2.26, 0.1), 2)
    bins = [shell(f, lo, hi) for lo, hi in combinations(edges, 2)]
    pair = [(a, b) for a in bins for b in bins if b["z"][0] - a["z"][1] >= 0.1 - 1e-8]
    original = [shell(f, 0.05, 0.15), shell(f, 1.7, 2.3)]
    cases = {}
    for name, params in [
        ("full_independent", (1.0, 0.0, 0.0, 0.0)),
        ("quarter_correlated", (0.25, 0.9, 0.05, 1.0)),
    ]:
        best = max((compare(a, b, *params) for a, b in pair), key=lambda s: s["D"])
        other = compare(
            *[independent(f, *best[j]["z"], 180) for j in ("low", "high")], *params
        )
        err = abs(other["D"] / best["D"] - 1)
        assert err < 0.003
        cases[name] = dict(
            original=compare(*original, *params),
            best=best,
            midpoint_check=other,
            relative_check=err,
        )
    W1 = whole(f, 48, 68)
    W2 = whole(f, 26, 36, True)
    for k in W1:
        assert (
            abs(W1[k]["fullsky_independent_D"] / W2[k]["fullsky_independent_D"] - 1)
            < 0.007
        )
    out = dict(
        cases=cases,
        candidate_pairs=len(pair),
        whole=W1,
        independent_coarser_shape=W2,
        assumptions="Ideal 3D field amplitudes and full common modes. No radial kernel mixing, non-Gaussian covariance, parameter posterior widening, or signal significance from selection. The quarter-sky two-shell design assumes an externally known c2 difference to one (Mpc/h)^2. The complete-shape conservative design profiles an arbitrary leading velocity response at every epoch.",
    )
    (root / "verification/results/common-shells.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(
        "SHELLS",
        len(pair),
        [
            (
                k,
                v["best"]["low"]["z"],
                v["best"]["high"]["z"],
                v["best"]["D"],
                v["best"]["ratio"],
                v["original"]["D"],
            )
            for k, v in cases.items()
        ],
        "WHOLE",
        W1,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
