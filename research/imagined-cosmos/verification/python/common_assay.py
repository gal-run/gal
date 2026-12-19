"""Matched scores, nuisance projections and exact null tests on two survey cuts."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.linalg import block_diag, solve_triangular
from common_physics import NODES, fields, cosmology, theory, active


def score(c, d, y, columns):
    # Rescaling avoids combining shear (~1e-4) and power (~1e4) in one tolerance.
    sig = np.sqrt(c.diagonal())
    L = np.linalg.cholesky(c / sig[:, None] / sig[None, :])

    def whiten(x):
        return solve_triangular(L, x / sig, lower=True)

    a = whiten(d)
    N = (
        np.array([whiten(x) for x in columns]).T
        if len(columns)
        else np.empty((len(a), 0))
    )
    nn = np.linalg.norm(N, axis=0)
    N = N[:, nn > 1e-13] / nn[nn > 1e-13]
    u, s, _ = np.linalg.svd(N, full_matrices=False)
    rank = int(sum(s > 1e-12 * s[0])) if len(s) else 0
    t = a - u[:, :rank] @ (u[:, :rank].T @ a)
    D = float(np.linalg.norm(t))
    from scipy.linalg import qr, svd

    Q, R = qr(N, mode="economic")
    h, _, _ = svd(R, full_matrices=False, lapack_driver="gesvd")
    # Project after resolving the same singular subspace in QR coordinates.
    q = Q @ h[:, :rank]
    alt = a - q @ (q.T @ a)
    discrepancy = float(np.linalg.norm(t - alt))
    if discrepancy > 3e-9:
        raise ArithmeticError(("QR/SVD", rank, discrepancy))
    sensitivity = {}
    for tol in (1e-8, 1e-10, 1e-12):
        ri = int(sum(s > tol * s[0])) if len(s) else 0
        sensitivity[str(tol)] = [
            ri,
            float(np.linalg.norm(a - u[:, :ri] @ (u[:, :ri].T @ a))),
        ]
    res = dict(
        D=D,
        rank_sensitivity=sensitivity,
        qr_projector_difference=discrepancy,
        nuisance_rank=rank,
        residual_dimensions=len(a) - rank,
        expected_A=None,
        expected_B=None,
        score=None,
    )
    if D < 1e-11:
        return res
    w = solve_triangular(L.T, t / D, lower=False) / sig
    np.testing.assert_allclose(w @ c @ w, 1, atol=1e-10)
    res.update(
        score=float(w @ y),
        expected_A=0,
        expected_B=D,
        unit_noise=float(np.sqrt(w @ c @ w)),
        weights=w.tolist(),
    )
    return res


def model(arrays):
    rays, lens, rsd, dens, boot = arrays

    def pack(l, v):
        return np.r_[np.ravel(l), np.ravel(v)]

    base = pack(lens, rsd)
    noneL = np.zeros_like(lens)
    noneR = np.zeros_like(rsd)

    def optical(fun):
        return np.array(
            [
                np.einsum(
                    "szk,zk->s", p["lr"], np.broadcast_to(fun(p), p["lr"].shape[1:])
                )
                for p in rays
            ]
        )

    def motion(fun):
        return np.array([p["rv"] @ fun(p) for p in rays])

    def one(v, i):
        r = np.zeros_like(v)
        r[i] = v[i]
        return r

    def wv(l, v):
        return pack(optical(l), motion(v))

    def q(p):
        return p["opt"] - p["vel"]

    lq = optical(q)
    rvq = motion(lambda p: p["q"])
    light = pack(lq, noneR)
    motiononly = pack(noneL, -rvq)
    joint = light - motiononly
    pure = (light + motiononly) / 2
    phys = wv(lambda p: p["opt"], lambda p: p["v"])
    # The common mode may evolve identically in W and V at each (k,z).
    # Include both possible splits of the target and the actual model pair's common component.
    shared = [joint, phys - pure]
    density = []
    offset = []
    shear = []
    k2 = []
    band = []
    lv = optical(lambda p: 1.0)
    spect = motion(lambda p: active(NODES).astype(float))
    for i in range(4):
        density.append(pack(one(lens, i), one(dens, i)))
        offset.extend(
            [
                pack(one(lens, i), noneR),
                pack(noneL, one(motion(lambda p: np.ones(10)), i)),
            ]
        )
        band.extend([pack(one(lv, i), noneR), pack(noneL, one(spect, i))])
        k2.append(pack(noneL, one(motion(lambda p: (NODES / 0.1) ** 2), i)))
        source = lens.reshape(4, 4, 4).copy()
        source[:, np.arange(4) != i] = 0.0
        shear.append(pack(source, noneR))
    # Source calibration bootstraps correspond across bins. Form their measured leading response modes.
    sb = boot.transpose(2, 0, 1, 3).reshape(1000, 64)
    sb -= sb.mean(axis=0)
    _, s, vt = np.linalg.svd(sb, full_matrices=False)
    calib = [pack(x, noneR) for x in vt[:4]]

    def shape(count):
        cols = []
        for l, h in zip(
            np.linspace(0.03, 0.10, count + 1)[:-1],
            np.linspace(0.03, 0.10, count + 1)[1:],
        ):

            def mask(k):
                return (k >= l - 1e-12) & (
                    (k < h - 1e-12) if h < 0.1 - 1e-12 else (k <= h + 1e-12)
                )

            cols.extend(
                [
                    pack(optical(lambda p: mask(p["k"])), noneR),
                    pack(noneL, motion(lambda p: mask(NODES).astype(float))),
                ]
            )
        return cols

    # A velocity offset and differential k² coefficient restricted to the tested patch
    # remove external assumptions about the spectrum outside. Two active theory nodes.
    vk = motion(lambda p: (NODES / 0.1) ** 2 * active(NODES))
    patchk = [pack(noneL, one(vk, i)) for i in range(4)]
    nuisance = density + offset + shear + shape(6) + shared
    cases = {
        "fixed_pair": (phys, []),
        "fixed_ratio": (pure, []),
        "common_shape": (pure, nuisance),
        "velocity_k2": (pure, nuisance + k2 + calib),
        "independent_band": (pure, nuisance + k2 + calib + band + patchk),
        "fine_shape": (
            pure,
            density + offset + shear + shape(12) + shared + k2 + calib,
        ),
        "light_split": (light, nuisance),
        "motion_split": (motiononly, nuisance),
    }
    frac = (s[:4] ** 2).sum() / (s * s).sum()
    return base, cases, float(frac)


def calc(data, arrays):
    base, cases, frac = model(arrays)
    out = {}
    for cut, take, split in [
        (
            "conservative",
            np.r_[[i for i in range(64) if i % 4 > 0], 64 + np.arange(0, 16, 2)],
            48,
        ),
        ("fiducial", np.arange(80), 64),
    ]:
        c = data[cut + "_cov"]
        y = data[cut + "_y"] - base[take]
        block = block_diag(c[:split, :split], c[split:, split:])

        def fit(cc):
            return {
                key: score(cc, d[take], y, [v[take] for v in nn])
                for key, (d, nn) in cases.items()
            }

        full = fit(c)
        zero = fit(block)
        np.testing.assert_allclose(
            [full[k]["D"] for k in ["common_shape", "light_split", "motion_split"]],
            full["common_shape"]["D"],
            atol=1e-10,
        )
        assert full["independent_band"]["D"] < 1e-10
        out[cut] = {
            "full": full,
            "zero_cross": zero,
            "reference": base[take].tolist(),
            "observed": data[cut + "_y"].tolist(),
            "fraction_source_bootstrap_variance_first4": frac,
        }
    return out


def run(root):
    funcs, target, epochs = fields(root)
    bg, pk, pklin = cosmology()
    with np.load(root / "verification/assets/common-volume-inputs.npz") as data:
        parms = (root, data, funcs, bg, pk, pklin)
        ans = calc(data, theory(*parms))
        variants = {}
        for name, kw in [
            ("angular_centres", dict(angle="center")),
            ("double_quadrature", dict(resolution=2)),
            ("spline_boundary", dict(spline="not-a-knot")),
            ("different_bias", dict(bias=(2.0, 1.7, 1.8, 2.0))),
        ]:
            var = calc(data, theory(*parms, **kw))
            variants[name] = {
                cut: {
                    k: dict(D=v["D"], score=v["score"]) for k, v in obj["full"].items()
                }
                for cut, obj in var.items()
            }
    out = dict(
        point_target=target,
        at_spectroscopic_epochs=epochs,
        results=ans,
        variants=variants,
        theory_nodes=NODES.tolist(),
        assumptions="Fixed common distance-to-redshift relation (unit Alcock–Paczynski scalings), linear RSD with f=Omega_m(z)^0.55 and fiducial biases, CAMB Takahashi common shear reference, area-weighted logarithmic angular bins, Gaussian metric on released covariance. Shape injection only. Source bootstrap uncertainty enters sensitivity through four free principal modes. Excludes a full fit of intrinsic alignments, nonlinear velocity damping, AP and collaboration nuisance priors.",
    )
    dest = root / "verification/results/common-assay.json"
    dest.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for cut, case in ans.items():
        print(
            cut,
            {
                k: (round(v["D"], 7), v["score"], v["nuisance_rank"])
                for k, v in case["full"].items()
            },
        )
    print(
        "RATIOS",
        target,
        epochs,
        "VARIANTS",
        {k: v["conservative"]["velocity_k2"] for k, v in variants.items()},
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
