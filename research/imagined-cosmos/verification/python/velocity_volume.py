"""Count independent long modes and optimize a Gaussian 3-D light-cone shape test."""

from pathlib import Path
import json, sys
from functools import lru_cache
import numpy as np
import camb
from scipy.linalg import lstsq
from scipy.integrate import quad
from velocity_act import physics
from velocity_neutrinos import H, MATTER, OBH

KLO = (0.03, 0.04)
KHI = (0.09, 0.10)


@lru_cache
def geometry():
    p = camb.CAMBparams()
    p.set_cosmology(
        H0=100 * H, ombh2=OBH, omch2=MATTER * H * H - OBH, mnu=0, nnu=3.044, TCMB=2.7255
    )
    r = camb.get_background(p, no_thermo=True)
    return r


def phase_nodes(lo, hi, n, kind):
    q, w = np.polynomial.legendre.leggauss(n)
    x = (hi + lo) / 2 + (hi - lo) * q / 2
    wt = w * (hi - lo) / 2
    if kind == "k":
        return x, wt * x**2 / (2 * np.pi**2)
    r = geometry()
    d = r.comoving_radial_distance(x) * H
    return x, wt * 4 * np.pi * d**2 * 299792.458 * H / r.hubble_parameter(x)


def band(ratio, zlo, zhi):
    z, volume = phase_nodes(zlo, zhi, 20, "z")
    total = sum(volume)
    ans = []
    for lo, hi in (KLO, KHI):
        k, dk = phase_nodes(lo, hi, 14, "k")
        y = np.log(ratio((k[:, None], z[None, :])))
        ans.append(
            (float((dk / dk.sum()) @ y @ (volume / total)), float(dk.sum() * total))
        )
    chi = geometry().comoving_radial_distance(np.array([zlo, zhi])) * H
    analytic = (4 * np.pi / 3) * np.diff(chi**3)[0]
    assert abs(analytic / total - 1) < 1e-7
    return dict(
        z=[zlo, zhi],
        long_modes=ans[0][1],
        short_modes=ans[1][1],
        log_shape=ans[1][0] - ans[0][0],
        volume_Gpc_h_cubed=float(total / 1e9),
    )


def contrast(a, b):
    sigma = float(
        np.sqrt(
            0.5 * sum(1 / s[k] for s in (a, b) for k in ("long_modes", "short_modes"))
        )
    )
    diff = b["log_shape"] - a["log_shape"]
    return dict(
        low=a,
        high=b,
        log_double_ratio=diff,
        T=float(np.exp(diff)),
        sigma_log_T=sigma,
        D=abs(diff) / sigma,
    )


def full(ratio, nk, nz, independent):
    k, kn = phase_nodes(0.03, 0.10, nk, "k")
    z, vol = phase_nodes(0.05, 2.5, nz, "z")
    N = kn[:, None] * vol[None, :]
    w = np.sqrt(2 * N)
    y = np.log(ratio((k[:, None], z[None, :])))
    shape_log = y - y @ (vol / sum(vol))[:, None]
    phys = shape_log - (kn / sum(kn)) @ shape_log
    D = float(np.linalg.norm(w * phys))
    t = (k / 0.10) ** 2
    t -= np.average(t, weights=kn)
    slopes = (kn * t) @ phys / sum(kn * t**2)
    hard = phys - t[:, None] * slopes
    Dh = float(np.linalg.norm(w * hard))
    qr_err = None
    if independent:
        grids = np.arange(nk * nz).reshape(nk, nz)
        xx, zz = np.indices(grids.shape)
        design = np.c_[
            (xx.ravel()[:, None] == np.arange(nk)),
            (zz.ravel()[:, None] == np.arange(nz - 1)),
        ]
        Nw = design * w.reshape(-1, 1)
        signal = (y * w).ravel()
        co, _, rank, _ = lstsq(Nw, signal, cond=1e-11, lapack_driver="gelsy")
        qr_err = float(np.linalg.norm(signal - Nw @ co - (phys * w).ravel()))
        plus = np.column_stack(
            [
                Nw,
                np.array(
                    [(w * t[:, None] * (zz == b)).ravel() for b in range(nz - 1)]
                ).T,
            ]
        )
        co, _, rank2, _ = lstsq(plus, signal, cond=1e-11, lapack_driver="gelsy")
        qr_err = max(
            qr_err, float(np.linalg.norm(signal - plus @ co - (hard * w).ravel()))
        )
        assert qr_err < 1e-7 and rank == nk + nz - 1 and rank2 == nk + 2 * nz - 2
    return dict(
        total_modes=float(N.sum()),
        projected_field=dict(k=k.tolist(), z=z.tolist(), log_amplitude=phys.tolist())
        if independent
        else None,
        D_shape=D,
        D_shape_k2=Dh,
        QR_residual_norm=qr_err,
        D_by_sky_fraction={str(f): D * np.sqrt(f) for f in (1.0, 0.5, 0.25, 0.10)},
        sky_fraction_for_3sigma=(3 / D) ** 2,
    )


def run(root):
    r = root / "verification/results"
    ratio, _ = physics(root, np.linspace(0.05, 2.5, 147), np.linspace(0.03, 0.10, 71))
    fixed = contrast(band(ratio, 0.05, 0.15), band(ratio, 1.7, 2.3))
    edges = np.round(np.r_[np.arange(0.05, 2.46, 0.1), 2.5], 3).tolist()
    shells = [
        band(ratio, lo, hi)
        for i, lo in enumerate(edges)
        for hi in edges[i + 1 :]
        if hi - lo >= 0.1 - 1e-8
    ]
    pairs = [
        (a, b) for a in shells for b in shells if b["z"][0] - a["z"][1] >= 0.1 - 1e-8
    ]
    best = max((contrast(a, b) for a, b in pairs), key=lambda q: q["D"])
    hi = full(ratio, 40, 56, True)
    low = full(ratio, 24, 36, False)
    # Check both integration and the sampled gravity transfer independently of the QR test.
    ratio2, _ = physics(root, np.linspace(0.05, 2.5, 75), np.linspace(0.03, 0.10, 37))
    fine = full(ratio2, 40, 56, False)
    error = max(
        abs(t[s] / hi[s] - 1) for t in (low, fine) for s in ("D_shape", "D_shape_k2")
    )
    if error > 0.005:
        raise ArithmeticError(("mode-count convergence", error, low, hi, fine))
    # The conventional Fourier cell count uses the full k sphere and real-field P variance 2/N.
    rad = 2.469e-5 / H**2 * (2.7255 / 2.725) ** 4 * (1 + 0.227107 * 3.044)
    chi = (
        2997.92458
        * quad(
            lambda z: (
                1
                / np.sqrt(MATTER * (1 + z) ** 3 + rad * (1 + z) ** 4 + 1 - MATTER - rad)
            ),
            0,
            2.5,
        )[0]
    )
    check = abs(chi / (float(geometry().comoving_radial_distance(2.5)) * H) - 1)
    assert check < 3e-5
    out = dict(
        fixed=fixed,
        best_two_bands=best,
        searched_pairs=len(pairs),
        whole_shape=hi,
        coarser_quadrature=low,
        coarser_transfer=fine,
        max_relative_numerical_shift=error,
        independent_radial_distance_fractional_error=check,
        assumption="Ideal full-sky 3-D Weyl field, linear Gaussian independent volume elements and disjoint shell/scale powers. Actual lensing kernels, shot noise and mask decrease or mix information. Not a universal bound for joint same-mode tracers, other scales, nonlinear information or background geometry.",
    )
    # Exploratory co-spatial ratio outside the independent shell benchmark.
    light = json.loads((r / "velocity-weyl.json").read_text())["cases"]["paper"]["T"]
    vel = json.loads((r / "velocity-theory.json").read_text())["epochs"]["paper"]["T"]
    ratio_combined = light / vel
    out["co_spatial_template_target"] = dict(
        Weyl_over_velocity_double_ratio=ratio_combined,
        log_sigma_for_three_sigma=float(np.log(ratio_combined) / 3),
        c2_uncertainty_if_it_consumes_all_error=float(
            np.log(ratio_combined) / (3 * (0.10**2 - 0.03**2))
        ),
        status="Exploratory ratio of frozen transfers. Same-mode cancellation requires co-spatial fields and high cross-correlation. Joint noise and tracer calibration require measurements.",
    )
    (r / "velocity-volume.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(
        "VOLUME fixed",
        fixed,
        "OPTIMUM",
        best,
        "pairs",
        len(pairs),
        "FULL",
        hi,
        "ERR",
        error,
        check,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
