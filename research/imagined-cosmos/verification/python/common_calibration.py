"""Identify the signed redshift moment of velocity bias that limits a gravity test."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.linalg import lstsq, null_space
from common_physics import fields
from velocity_volume import phase_nodes


def solve(f, nk, nz, explicit):
    k, dk = phase_nodes(0.03, 0.10, nk, "k")
    z, dv = phase_nodes(0.05, 2.25, nz, "z")
    wk = dk / dk.sum()
    wz = dv / dv.sum()
    t = k**2 - wk @ (k**2)
    tvar = wk @ (t * t)
    q = f(k, z)
    q = q - (q @ wz)[:, None]
    q -= wk @ q
    a = (wk * t) @ q / tvar
    rms = float(np.sqrt(wz @ (a * a)))
    u = a / rms
    assert abs(wz @ u) < 1e-10 and abs(wz @ (u * u) - 1) < 1e-12
    per = q - t[:, None] * a
    factor = 0.25 / (1.05**2 - 0.90**2)
    weight = np.sqrt(factor * dk[:, None] * dv)
    d0 = float(np.linalg.norm(weight * q))
    dp = float(np.linalg.norm(weight * per))
    dl = float(np.linalg.norm(weight * t[:, None] * a))
    np.testing.assert_allclose(dp**2 + dl**2, d0**2)
    internal = rms / dl

    def predicted(tau):
        return float(np.sqrt(dp * dp + rms * rms / (internal**2 + tau**2)))

    cap = float(np.sqrt(rms * rms / (9 - dp**2) - internal**2)) if dp < 3 < d0 else None
    checks = {}
    if explicit:
        # Partial out the stationary spectrum and epoch means analytically. Fit free
        # epoch c2 with an independent scalar calibration equation and ordinary QR.
        Z = np.eye(nz) - wz[None, :]
        X = (weight[:, :, None] * t[:, None, None] * Z[None, :, :]).reshape(-1, nz)
        Y = (weight * q).ravel()
        moment = wz * u

        def objective(A, B):
            co, _, _, _ = lstsq(A, B, cond=1e-11, lapack_driver="gelsy")
            return float(np.linalg.norm(B - A @ co))

        def constraint(tau):
            xx = np.vstack([X, moment / tau])
            yy = np.r_[Y, 0.0]
            return objective(xx, yy)

        for tau in (cap / 4, cap, 4 * cap, 1.0, 4.0):
            d = constraint(tau)
            np.testing.assert_allclose(d, predicted(tau), atol=1e-9)
            checks[str(tau)] = d
        fixed = X @ null_space(moment[None, :])
        perfect = objective(fixed, Y)
        useless = objective(X @ null_space(wz[None, :]), Y)
        np.testing.assert_allclose([perfect, useless], [d0, dp], atol=1e-9)
        t4 = (k / 0.1) ** 4
        t4 -= wk @ t4
        X4 = (weight[:, :, None] * t4[:, None, None] * Z[None, :, :]).reshape(-1, nz)
        quartic = objective(np.column_stack([fixed, X4]), Y)

        # Orthogonal complement of an unrestricted k4 at every epoch, then remove
        # the allowed k2 components. This independent route uses no augmented design.
        def remove4(x):
            return x - t4[:, None] * ((wk * t4) @ x) / (wk @ (t4 * t4))

        qt = remove4(q)
        ct = remove4(t[:, None])[:, 0]
        a4 = (wk * ct) @ qt / (wk @ (ct * ct))
        fitted = a4 - u * (wz @ (u * a4))
        check4 = np.linalg.norm(weight * (qt - ct[:, None] * fitted))
        np.testing.assert_allclose(check4, quartic, atol=1e-8)
        checks.update(
            perfect_targeted=perfect,
            perfect_mean_only=useless,
            perfect_targeted_plus_free_k4=quartic,
            independent_k4=float(check4),
        )
    return dict(
        k_h_Mpc=k.tolist(),
        z=z.tolist(),
        redshift_volume_weights=wz.tolist(),
        u=u.tolist(),
        signed_calibration_weights=(wz * u).tolist(),
        low_k_centered_square_mean=float(wk @ (k * k)),
        rms_signal_equivalent_c2_Mpc_h_squared=rms,
        proxy_internal_sigma_c2=internal,
        external_sigma_required_3sigma=cap,
        unconstrained_D=dp,
        perfect_D=d0,
        leading_fraction_squared_separation=float(dl * dl / (d0 * d0)),
        conditional_D_by_external_sigma={
            str(t): predicted(t) for t in (0, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0)
        },
        independent_fits=checks,
    )


def run(root):
    (w, v), _, _ = fields(root)

    def f(k, z):
        return w((k[:, None], z)) - v((k[:, None], z))

    res = solve(f, 40, 54, True)
    co = solve(f, 28, 32, False)
    frac = abs(
        co["external_sigma_required_3sigma"] / res["external_sigma_required_3sigma"] - 1
    )
    assert frac < 0.005
    out = dict(
        result=res,
        coarser_relative_sigma_shift=frac,
        interpretation="Independent external measurement of C = integral p(z)u(z)c2(z) dz, unit (Mpc/h)^2. For log tracer velocity bias c2(z) k² and arbitrary stationary shape and epoch amplitudes. Independent Gaussian calibration variance; the case allowing uncalibrated k4 is separately fitted. Sky fraction 0.25, signal-field correlation 0.90, independent additive noise powers each 5% of signal. No calibration has been measured here.",
    )
    (root / "verification/results/common-calibration.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(
        "CALIBRATION",
        {
            k: v
            for k, v in res.items()
            if k
            not in (
                "z",
                "u",
                "k_h_Mpc",
                "redshift_volume_weights",
                "signed_calibration_weights",
            )
        },
        "CONVERGENCE",
        frac,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
