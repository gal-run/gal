"""Calibrate the combined quadratic and quartic contaminant along the gravity template."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.linalg import lstsq
from scipy.interpolate import PchipInterpolator
from common_physics import fields
from common_halo import kmean, sharp_error_bound
from velocity_volume import phase_nodes


def study(f, nk, nz, verify):
    k, dk = phase_nodes(0.03, 0.10, nk, "k")
    z, dv = phase_nodes(0.05, 2.25, nz, "z")
    wk = dk / dk.sum()
    wz = dv / dv.sum()
    prob = wk[:, None] * wz
    N = dk.sum() * dv.sum() * 0.25 / (1.05**2 - 0.9**2)
    W = np.sqrt(N * prob)
    q = f(k, z)
    q -= q @ wz[:, None]
    q -= wk @ q
    raw = np.c_[(k / 0.1) ** 2, (k / 0.1) ** 4]
    t = raw - wk @ raw
    co = np.linalg.solve(t.T @ (wk[:, None] * t), t.T @ (wk[:, None] * q))
    peak = t @ co
    per = q - peak
    rms = np.sqrt((prob * peak**2).sum())
    psi = peak / rms
    np.testing.assert_allclose((prob * psi**2).sum(), 1, atol=1e-14)
    dp = float(np.linalg.norm(W * per))
    internal = 1 / np.sqrt(N)
    cap = float(np.sqrt(rms * rms / (9 - dp**2) - internal**2))
    scale = (wk[:, None] * raw).T @ psi
    B = scale * wz
    if verify:
        Z = np.eye(nz) - wz[None, :]
        X = np.concatenate(
            [
                (W[:, :, None] * t[:, j, None, None] * Z[None, :, :]).reshape(-1, nz)
                for j in range(2)
            ],
            axis=1,
        )
        col = B.ravel()
        for tau in [cap / 3, cap, cap * 3]:
            xx = np.vstack([X, col / tau])
            yy = np.r_[(W * q).ravel(), 0.0]
            beta, _, _, _ = lstsq(xx, yy, cond=1e-11, lapack_driver="gelsy")
            ans = np.linalg.norm(yy - xx @ beta)
            np.testing.assert_allclose(
                ans**2,
                dp * dp + rms * rms / (internal * internal + tau * tau),
                rtol=2e-10,
            )
    return dict(
        z=z.tolist(),
        k=k.tolist(),
        target_weights=B.tolist(),
        normalized_spectral_shapes=psi.tolist(),
        rms_signal=float(rms),
        internal_sigma=float(internal),
        required_external_sigma=cap,
        free_quadratic_quartic_D=dp,
        perfect_D=float(np.linalg.norm(W * q)),
        conditional_D_at_requirement=float(
            np.sqrt(dp * dp + rms * rms / (internal * internal + cap * cap))
        ),
        equivalent_extra_tracer_fractional_precision_percent=100 * cap,
    )


def project(group, test, measure, nb, logtime=False):
    zz = np.array(group["z"])
    zr = np.array(test["z"])
    ww = np.array(test["target_weights"])
    data = np.array(group["velocity_and_sigma"])[:, :nb, :]
    P = np.array(
        [
            np.interp(
                np.log1p(zr) if logtime else zr, np.log1p(zz) if logtime else zz, e
            )
            for e in np.eye(len(zz))
        ]
    )
    m2 = kmean(2, measure)[:nb] / 0.1**2
    m4 = kmean(4, measure)[:nb] / 0.1**4
    x = np.c_[np.ones(nb), m2, m4]
    op = np.linalg.pinv(x)[1:, :]
    B = P @ ww.T @ op
    w = B * data[:, :, 1] / data[:, :, 0]
    central = float(np.sum(B * np.log(data[:, :, 0])))
    limit = sharp_error_bound(w)
    unc = np.linalg.norm(w)
    bygen = np.array(
        [
            PchipInterpolator(zz, row)(np.clip(zr, zz.min(), zz.max()))
            for row in op @ np.log(data[:, :, 0]).T
        ]
    )
    covered = zr <= max(zz)
    cover = float(
        np.sum(((P[:, covered] @ ww[:, covered].T) @ op) * np.log(data[:, :, 0]))
    )
    return dict(
        mean=central,
        no_tail_contribution=cover,
        std_bounds=limit,
        independent_error=float(unc),
        pchip_mean=float((ww * bygen).sum()),
        linear_amplitude_mean=float(np.sum(B * (data[:, :, 0] - 1))),
        weights_by_epoch_and_band=B.tolist(),
        guaranteed_statistical_margin_if_model_and_selection_correct=float(
            test["required_external_sigma"] / limit[1]
        ),
        D_if_upper_bound_only=float(
            np.sqrt(
                test["free_quadratic_quartic_D"] ** 2
                + test["rms_signal"] ** 2
                / (test["internal_sigma"] ** 2 + limit[1] ** 2)
            )
        ),
    )


def run(root):
    results = root / "verification/results"
    (W, V), _, _ = fields(root)

    def f(k, z):
        return W((k[:, None], z)) - V((k[:, None], z))

    base = study(f, 40, 54, True)
    lower = study(f, 26, 36, False)
    check = abs(base["required_external_sigma"] / lower["required_external_sigma"] - 1)
    assert check < 0.004
    control = json.loads((results / "common-halo.json").read_text())["halo_sets"]
    out = dict(
        design=base,
        coarser_relative_threshold_shift=check,
        observed_halo_controls={},
        interpretation="Exploratory design after examining J6620. Calibrate the signed projection of log b_v onto the gravity-aligned span of k² and k⁴. K weights are theory-mode weights; survey selection and the published band averages may differ. Errors are first-order propagation of published marginal standard deviations. A1/A2 freeze response beyond z=2, A3 brackets the target throughout. The target is a dimensionless fractional field response.",
    )
    for name, sample in control.items():
        cases = {
            key: project(sample, base, measure, nb, logtime)
            for key, measure, nb, logtime in [
                ("primary", "phase", 3, False),
                ("midpoints", "centres", 3, False),
                ("uniform", "flat", 3, False),
                ("log1pz", "phase", 3, True),
                ("extended_four_bands", "phase", 4, False),
            ]
        }
        out["observed_halo_controls"][name] = cases
        print(
            "COMBINED",
            name,
            {k: (v["mean"], v["std_bounds"][1]) for k, v in cases.items()},
        )
    print(
        "COMBINED DESIGN",
        base["rms_signal"],
        base["internal_sigma"],
        base["required_external_sigma"],
        base["free_quadratic_quartic_D"],
        check,
    )
    (results / "common-joint.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
