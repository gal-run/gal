"""A single preregistered velocity-growth contrast in released, windowed multipoles."""

import json
import sys
from pathlib import Path
import numpy as np
from scipy import linalg
from velocity_inputs import SAMPLES

G = np.array([1.0, 0.0, 0.0])
X = np.array([2 / 3, 4 / 3, 0.0])
V = np.array([1 / 5, 4 / 7, 8 / 35])


def bins(k, cut, width):
    inner = np.arange(0.02, cut - 1e-8, width)
    edges = np.unique(np.round(np.r_[0, inner, cut, max(0.16, cut), 0.25, 0.4], 5))
    return [(k >= a) & (k < b) for a, b in zip(edges[:-1], edges[1:])]


def project(L, d, res, columns, keep_weights):
    v = linalg.solve_triangular(L, d, lower=True)
    r = linalg.solve_triangular(L, res, lower=True)
    if columns:
        N = linalg.solve_triangular(L, np.column_stack(columns), lower=True)
        size = linalg.norm(N, axis=0)
        N = N[:, size > 1e-14] / size[size > 1e-14]
        u, s, _ = linalg.svd(N, full_matrices=False, lapack_driver="gesdd")
        rank = int(np.count_nonzero(s > s[0] * 1e-9))
        q = u[:, :rank]
        x = v - q @ (q.T @ v)
        rperp = r - q @ (q.T @ r)
        # Independent pivoted-QR fit, including its own estimate of the nuisance rank.
        qr, _, qrank, _ = linalg.lstsq(N, v, cond=1e-9, lapack_driver="gelsy")
        qr_error = float(linalg.norm(v - N @ qr - x))
        nuisance_error = float(linalg.norm(N.T @ x))
        mixture = N @ np.sin(np.arange(N.shape[1]) * 1.73 + 0.41)
    else:
        rank = qrank = 0
        x = v
        rperp = r
        qr_error = nuisance_error = 0.0
        mixture = np.zeros_like(v)
    D = float(linalg.norm(x))
    result = dict(
        D=D,
        rank=rank,
        n=len(d),
        residual_dof=len(d) - rank,
        QR_rank=int(qrank),
        QR_difference=qr_error,
        nuisance_dot_norm=nuisance_error,
        profile_chi2_A=float(rperp @ rperp),
        profile_chi2_B=float((rperp - x) @ (rperp - x)),
    )
    if D < 1e-10:
        result["resolvable_direction"] = False
        return result
    unit = x / D
    weights = linalg.solve_triangular(L.T, unit, lower=False)
    noise = float(linalg.norm(L.T @ weights))
    response = float(weights @ d)
    difference = float(weights @ res)
    result.update(
        resolvable_direction=True,
        score=difference,
        expected_A=0.0,
        expected_B=response,
        noise=noise,
        delta_chi2_A_minus_B=float(2 * D * difference - D * D),
        sigma_template_amplitude=1 / D,
        injected_unit_amplitude=response / D,
    )
    result["injected_nuisance_score_change"] = float(unit @ mixture)
    result["direct_injected_A_score"] = float(weights @ (L @ mixture))
    result["direct_injected_B_score"] = float(weights @ (d + L @ mixture))
    assert (
        abs(result["direct_injected_A_score"]) < 2e-7
        and abs(result["direct_injected_B_score"] - D) < 2e-7
    )
    if keep_weights:
        result["weights"] = weights.tolist()
    if not (
        abs(noise - 1) < 1e-9
        and abs(response / D - 1) < 2e-6
        and qr_error < 2e-7
        and nuisance_error < 2e-7
    ):
        raise ArithmeticError(("projection control", result))
    return result


def assay(comp, th, nu, cut, width, epoch, keep, mock_counts=None):
    k = np.asarray(nu["grid"])
    t = th["epochs"][epoch]
    globalk = np.asarray(th["k_h_Mpc"])
    ra = t["A_growth"]
    rb = np.interp(k, globalk, t["B_growth"])
    plow = np.array(nu["reference_templates"]["0.096"]["P_velocity"])
    inside = (k >= 0.02) & (k < cut)
    boxes = bins(k, cut, width)
    shared = bins(k, cut, 0.02)
    registry = []
    columns = {}
    arrays = []
    cv = []
    obs = []
    fid = []
    delta = []
    details = {}
    for s, (_, mocks, _) in SAMPLES.items():
        if mock_counts is not None:
            mocks = mock_counts[s]
        low = s == "6dF"
        ztag = "0.096" if low else "1.52"
        kk = comp[s + "_k"]
        rows = np.flatnonzero((kk >= 0.02) & (kk < cut))
        ind = np.concatenate([40 * l + rows for l in (0, 2, 4)])
        operator = comp[s + "_response"][ind].reshape(len(ind), 3, len(k))
        subcov = comp[s + "_cov"][np.ix_(ind, ind)]
        hartlap = (mocks - len(ind) - 2) / (mocks - 1)
        cv.append(subcov / hartlap)

        def apply(components):
            return np.einsum("ijk,jk->i", operator, components)

        def response(multipole, amplitude):
            return apply(multipole[:, None] * amplitude)

        ds = (1.5 if low else 2.4) ** 2 * np.asarray(
            nu["reference_templates"][ztag]["P_density"]
        )
        vv = plow * (1 if low else ra * ra)
        cross = np.sqrt(ds * vv)
        fid.append(apply(G[:, None] * ds + X[:, None] * cross + V[:, None] * vv))
        delta.append(response(V, plow * ((0.0 * k) if low else rb**2 - ra**2) * inside))
        obs.append(comp[s + "_observed"][ind])
        n = len(ind)
        arrays.append(n)
        details[s] = dict(
            indices=ind.tolist(), k_eff=kk[rows].tolist(), mocks=mocks, Hartlap=hartlap
        )
        for j, b in enumerate(boxes):
            for component, template, axis in (("density", ds, G), ("cross", cross, X)):
                columns.setdefault(("bias", s, component, j), {})[s] = response(
                    axis, template * b
                )
        for j, b in enumerate(shared):
            columns.setdefault(("shape", j), {})[s] = response(V, vv * b)
        ep = "lo" if low else "hi"
        for order, name in enumerate(("norm", "k2", "k4")):
            columns.setdefault((name, ep), {})[s] = response(
                V, vv * (k / 0.10) ** (2 * order) * inside
            )
        # Independent epoch response outside fitted theory range. Common shape already includes guards.
        for j, b in enumerate(shared):
            if not np.any(inside & b):
                columns.setdefault(("guard", ep, j), {})[s] = response(V, vv * b)
        registry.append(s)

    def stacked(c):
        return np.concatenate([c.get(s, np.zeros(n)) for s, n in zip(registry, arrays)])

    L = linalg.cholesky(linalg.block_diag(*cv), lower=True)
    y = np.concatenate(obs)
    a = np.concatenate(fid)
    d = np.concatenate(delta)
    results = {}
    active = []
    for name, groups in [
        ("fixed_velocity_channel", ()),
        ("density_cross", ("bias",)),
        ("free_shape_norm", ("shape", "norm", "guard")),
        ("free_k2", ("k2",)),
        ("free_k4", ("k4",)),
    ]:
        active.extend(stacked(val) for key, val in columns.items() if key[0] in groups)
        results[name] = project(L, d, y - a, active, keep and name == "free_k2")
    distances = [p["D"] for p in results.values()]
    if any(x + 3e-8 < y for x, y in zip(distances[:-1], distances[1:])):
        raise ValueError(distances)
    if keep:
        weights = np.array(results["free_k2"]["weights"])
        offset = 0
        for s, n, v1 in zip(registry, arrays, fid):
            w = weights[offset : offset + n]
            details[s]["fiducial_score"] = float(w @ v1)
            details[s]["raw_cov_score_variance"] = float(
                w
                @ comp[s + "_cov"][np.ix_(details[s]["indices"], details[s]["indices"])]
                @ w
            )
            offset += n
    return dict(
        redshifts=epoch,
        density_cross_band_width=width,
        k_upper=cut,
        samples=details if keep else None,
        channels=results,
    )


def run(root):
    dest = root / "verification/results"
    th, nu = [
        json.loads((dest / name).read_text())
        for name in ("velocity-theory.json", "velocity-neutrinos.json")
    ]
    with np.load(
        root / "verification/assets/velocity-spectrum-inputs.npz", allow_pickle=False
    ) as comp:
        configs = [
            ("primary", 0.12, 0.02, "survey"),
            ("narrow", 0.10, 0.02, "survey"),
            ("wide", 0.15, 0.02, "survey"),
            ("coarse_bias", 0.12, 0.04, "survey"),
            ("fine_bias", 0.12, 0.01, "survey"),
            ("radial", 0.12, 0.02, "quasar_radial"),
        ]
        cases = {
            name: assay(comp, th, nu, c, w, ep, name == "primary")
            for name, c, w, ep in configs
        }
    doc = dict(
        cases=cases,
        units="k in h/Mpc, measured P in (Mpc/h)^3",
        definition="Gaussian linearized, conditional velocity-only contrast with density and cross held identical before profiling. Observed residual is data minus A. C_eff=C/Hartlap per sample. No cross-covariance supplied across epochs or disjoint caps. Signal injected inside fitted theory band only. Measurements use their native signs and mode counts.",
    )
    assert cases["primary"]["channels"]["fixed_velocity_channel"]["D"] > 0
    (dest / "velocity-survey.json").write_text(
        json.dumps(doc, indent=2, allow_nan=False) + "\n"
    )
    for name, v in cases.items():
        print(
            name,
            [
                (tag, round(i["D"], 7), round(i.get("score", 0), 4), i["rank"], i["n"])
                for tag, i in v["channels"].items()
            ],
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
