"""Identifiability of velocity and concrete common-mode experiment requirements."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from common_physics import NODES, ZEFF, fields
from common_inputs import LENSES
from velocity_volume import geometry, phase_nodes, KLO, KHI

KAISER = np.array([[1, 2 / 3, 1 / 5], [0, 4 / 3, 4 / 7], [0, 0, 8 / 35]])


def bump(k):
    x = (k - 0.03) / 0.012
    v = np.zeros_like(x)
    ok = abs(x) < 1
    v[ok] = np.exp(1 - 1 / (1 - x[ok] ** 2))
    return v


def nulls(data, ratio):
    direction = np.array([3 / 35, -3 / 7, 1])
    a = KAISER @ direction
    np.testing.assert_allclose(a, [0, 0, 8 / 35], atol=1e-13)
    # Two positive-definite, physically allowed (G,V) covariance matrices.
    positive = []
    for t in [0, 0.1]:
        v = np.array([2.0, 0.8, 1.0]) + t * direction
        positive.append(np.linalg.eigvalsh([[v[0], v[1]], [v[1], v[2]]]).tolist())
    assert np.min(positive) > 0
    grid = np.geomspace(0.01, 5, 37)

    def ratio20(b):
        a = KAISER @ np.array([1.0, b, b * b])
        return a[1] / a[0]

    inversion = max(
        abs(brentq(lambda b: ratio20(b) - ratio20(x), 0.00001, 10) - x) for x in grid
    )
    check = {}
    orig = np.array([2.3, 1.4, 0.9])
    ij = np.eye(10)
    for lens in LENSES:
        w = data["window_" + lens]
        err = np.exp(np.log(ratio) * bump(NODES)) - 1
        P = KAISER @ orig
        changed = KAISER @ np.array(
            [np.full(10, orig[0]), orig[1] * (1 + err), orig[2] * (1 + err) ** 2]
        )
        measured = []
        for n in [1, 2]:
            spline = CubicSpline(NODES, ij, axis=0, bc_type="natural")(
                [0.075, 0.125][:n]
            )
            op = np.vstack([spline @ w[:10], spline @ w[10:20]])
            delta = op @ (changed - P[:, None]).ravel()
            # P4 leaks into observed P0/P2. Test with three independent power spectra at each of the two active nodes.
            T = np.zeros((30, 6))
            for j, node in enumerate([1, 2]):
                for l in range(3):
                    T[np.arange(3) * 10 + node, 3 * j + l] = KAISER[:, l]
            response = op @ T
            ranks = int(np.linalg.matrix_rank(response))
            _, sv, vh = np.linalg.svd(response, full_matrices=True)
            null = vh[ranks:]
            independent_velocity = [float(np.linalg.norm(null[:, i])) for i in [2, 5]]
            measured.append(
                dict(
                    max_released_change=float(max(abs(delta))),
                    response_rank=ranks,
                    true_power_directions=6,
                    singular_values=sv.tolist(),
                    velocity_component_in_null=independent_velocity,
                )
            )
            assert max(abs(delta)) < 1e-10 and min(independent_velocity) > 1e-5
        check[lens] = measured
    # Modify long-mode motion at high z. W and galaxy density stay fixed. Underlying
    # arbitrary stochastic spectra may be perturbed in a positive-definite neighbourhood.
    target = np.exp(np.log(ratio) * (bump(np.array([0.03])) - bump(np.array([0.1]))))[0]
    np.testing.assert_allclose(target, ratio)
    return dict(
        kaiser=KAISER.tolist(),
        kaiser_null=direction.tolist(),
        P4_response=float(a[-1]),
        positive_cov_eigenvalues=positive,
        deterministic_beta_max_error=float(inversion),
        null_target=target,
        release=check,
        geometry="Fixed unit AP. Smooth compact velocity perturbation centered at k=.03, half-width .012 h/Mpc. It vanishes at all ten native theory nodes. The two forced cosmologies can still be compared conditionally on their shapes.",
    )


def orientation(data):
    bg = geometry()
    from velocity_neutrinos import H

    mu, wt = np.polynomial.legendre.leggauss(100)
    mu = (mu + 1) / 2
    wt /= 2

    def moment(chi, width, n, k):
        f = np.exp(1j * k * chi[:, None] * mu) * np.sinc(
            k * width[:, None] * mu / (2 * np.pi)
        )
        w = abs(n @ f) ** 2 * wt
        w /= w.sum()
        return dict(
            mu2=float(w @ (mu**2)),
            mu4=float(w @ (mu**4)),
            relative_RSD_mu4=float(5 * w @ (mu**4)),
        )

    narrow = moment(np.array([0]), np.array([1e-8]), np.ones(1), 0.10)
    np.testing.assert_allclose(narrow["relative_RSD_mu4"], 1, atol=1e-10)
    ans = {}
    for lens, z0 in zip(LENSES, ZEFF):
        z, n = data["lens_" + lens].T
        n = n / n.sum()
        dz = np.median(np.diff(z))

        def one(z, dz, n):
            a = bg.comoving_radial_distance(z - dz / 2) * H
            b = bg.comoving_radial_distance(z + dz / 2) * H
            return {str(k): moment((b + a) / 2, b - a, n, k) for k in (0.03, 0.10)}

        ans[lens] = {
            "released_foreground": one(z, dz, n),
            "slice_dz_0.02": one(np.array([z0]), 0.02, np.ones(1)),
        }
    return ans


def paired_design(funcs, target):
    F, V = funcs
    counts = []
    terms = []
    k2 = []
    for zlo, zhi in ((0.05, 0.15), (1.7, 2.3)):
        zs, v = phase_nodes(zlo, zhi, 20, "z")
        v /= v.sum()
        for a, b in (KLO, KHI):
            k, wt = phase_nodes(a, b, 20, "k")
            _, dv = phase_nodes(zlo, zhi, 20, "z")
            counts.append(float(sum(dv) * sum(wt)))
            wt /= wt.sum()
            k2.append(float(wt @ (k * k)))
            terms.append(float(wt @ (F((k[:, None], zs)) - V((k[:, None], zs))) @ v))
    band = float(np.array([1, -1, -1, 1]) @ terms)
    eps = abs(band) / 3
    mode = np.array(counts)
    dk = k2[1] - k2[0]
    designs = []
    for sky in [1.0, 0.25]:
        S = sum(1 / (sky * mode))
        for noise in (0.0, 0.01, 0.03):
            for cal in (0.0, 1.0):
                need = (1 + noise) ** 2 - (eps**2 - (cal * dk) ** 2) / S
                designs.append(
                    dict(
                        sky=sky,
                        noise_to_signal_each=noise,
                        sigma_delta_c2_Mpc_h_squared=cal,
                        minimum_intrinsic_field_correlation=float(np.sqrt(max(0, need)))
                        if need <= 1 and eps > cal * dk
                        else None,
                    )
                )
    # Independent paired Gaussian mock powers for the four cells. Integer real-mode counts,
    # Wishart factorization equivalent to drawing all modes and forming paired sample autos.
    rng = np.random.default_rng(271164)
    rho = 0.98
    sim = np.zeros(18000)
    for i, n in enumerate(np.rint(mode).astype(int)):
        a = np.sqrt(rng.chisquare(n, len(sim)))
        b = rng.normal(size=len(sim))
        c = np.sqrt(rng.chisquare(n - 1, len(sim)))
        p1 = a * a
        p2 = (rho * a + np.sqrt(1 - rho**2) * b) ** 2 + (1 - rho**2) * c * c
        sim += 0.5 * (1, -1, -1, 1)[i] * np.log(p1 / p2)
    pred = np.sqrt((1 - rho**2) * sum(1 / np.rint(mode)))
    assert abs(sim.std(ddof=1) / pred - 1) < 0.03
    return dict(
        point_ratio=target,
        band_ratio=float(np.exp(band)),
        band_log=band,
        band_log_precision_3sigma=eps,
        cells_modes_fullsky=counts,
        sky_grids=designs,
        delta_mean_k_squared=dk,
        max_sigma_delta_c2_if_other_errors_vanish=eps / dk,
        max_equal_independent_noise_fullsky_rho1=float(
            np.sqrt(1 + eps**2 / sum(1 / mode)) - 1
        ),
        simulated_18000_sigma=float(sim.std(ddof=1)),
        predicted_rho98_fullsky_sigma=float(pred),
        convention="Independent real Gaussian modes, P variance 2P²/N. For independent additive field noise fractions nW,nV and intrinsic signal correlation rho, variance per log amplitude ratio is [(1+nW)^2+(1+nV)^2-2rho²]/(2N). Includes differential velocity c2 in quadrature; no assumption that released statistic-level canonical r equals field-level rho.",
    )


def run(root):
    fs, target, _ = fields(root)
    with np.load(root / "verification/assets/common-volume-inputs.npz") as d:
        out = dict(
            nulls=nulls(d, target),
            orientation=orientation(d),
            design=paired_design(fs, target),
        )
    out["higher_redshift"] = {
        "publication": "https://doi.org/10.1093/mnras/staa3672",
        "z_eff": 1.5,
        "source": "Planck 2018 lensing × eBOSS DR16 quasars, 0.8 < z < 2.2. An RSD beta fitted across scales is reused in the E_G angular bins. Its logarithmic derivative in the ratio of two angular bins is exactly zero. Underlying quasar multipoles could be reanalysed; this statement concerns only the published E_G compression.",
    }
    (root / "verification/results/common-design.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print("DESIGN", out["design"])
    print("ORIENTATION", out["orientation"]["cmass"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
