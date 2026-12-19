"""Project only the registered differential Weyl growth into measured ACT lensing bands."""

import json, sys
from pathlib import Path
import numpy as np
import camb
from scipy.interpolate import RegularGridInterpolator
from scipy.linalg import cholesky
from gravity_bench import designer, shape
from same_note_growth import posterior
from velocity_assay import project
from velocity_neutrinos import H, MATTER, OBH, AS, NS


def physics(root, evolution_grid=None, wavenumbers=None):
    dest = root / "verification/results"
    b = -json.loads((dest / "velocity-theory.json").read_text())["f_R0"]
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    m, _, w = posterior(bao, 80, False)
    profile = shape(m)
    z = (
        np.linspace(0.10, 2.0, 97)
        if evolution_grid is None
        else np.unique(np.r_[evolution_grid, 0.10, 2.0])
    )
    near = int(np.searchsorted(z, 0.10))
    far = int(np.searchsorted(z, 2.0))
    ks = np.linspace(0.03, 0.10, 43) if wavenumbers is None else wavenumbers
    results = []
    for blocks in np.array_split(ks, 6):

        def tiled(x):
            return [
                np.tile(s, (len(blocks),) + (1,) * (s.ndim - 1)) for s in profile(x)
            ]

        v, e = designer(np.tile(m, len(blocks)), [b], np.repeat(blocks, len(m)), tiled)(
            z
        )
        field = (v * e).reshape(len(blocks), len(m), len(z)) * (1 + z)
        results.append(np.einsum("kmz,m->kz", field / field[:, :, near : near + 1], w))
    g = np.concatenate(results)
    ratio = g / g[:1, :]
    lens = json.loads((dest / "velocity-weyl.json").read_text())["cases"]["paper"]["T"]
    assert abs(ratio[-1, far] - lens) < 1e-7 and np.allclose(ratio[:, near], 1)
    return RegularGridInterpolator((ks, z), ratio), float(ratio[-1, far])


def kernel():
    p = camb.CAMBparams()
    p.WantCls = False
    p.WantTransfer = True
    p.set_cosmology(
        H0=100 * H,
        ombh2=OBH,
        omch2=MATTER * H**2 - OBH,
        mnu=0,
        nnu=3.044,
        TCMB=2.7255,
        tau=0.054,
    )
    p.InitPower.set_params(As=AS, ns=NS)
    p.set_matter_power(
        redshifts=np.linspace(0, 2.01, 34)[::-1],
        kmax=0.25,
        k_per_logint=50,
        silent=True,
    )
    p.set_accuracy(AccuracyBoost=1.5, lAccuracyBoost=1.5)
    res = camb.get_results(p)
    weyl = res.get_matter_power_interpolator(
        nonlinear=False, var1="Weyl", var2="Weyl", hubble_units=False, k_hunit=False
    )
    density = res.get_matter_power_interpolator(
        nonlinear=False,
        var1="delta_tot",
        var2="delta_tot",
        hubble_units=False,
        k_hunit=False,
    )
    zstar = res.get_derived_params()["zstar"]
    chistar = res.comoving_radial_distance(zstar)
    zs = np.linspace(0.1, 2.0, 2001)
    chis = res.comoving_radial_distance(zs)
    return weyl, density, chistar, zs, chis


def project_patch(lines, fields, ratio, n, taper=False):
    weyl, delta, chistar, zs, chis = fields
    allowed = (
        (lines >= 2)
        & ((lines + 0.5) / (0.03 * H) > chis[0])
        & ((lines + 0.5) / (0.10 * H) < chis[-1])
    )
    l = lines[allowed, None]
    lo = np.maximum((l + 0.5) / (0.10 * H), chis[0])
    hi = np.minimum((l + 0.5) / (0.03 * H), chis[-1])
    nodes, weights = np.polynomial.legendre.leggauss(n)
    ch = (hi + lo) / 2 + (hi - lo) * nodes / 2
    z = np.interp(ch, chis, zs)
    k = (l + 0.5) / ch

    def interp(P):
        return P.P(z.ravel(), k.ravel(), grid=False).reshape(k.shape)

    ratio_k = ratio((k / H, z))
    # For P(k² Phi_W), the two powers of the potential require k^-4.
    window = (l * (l + 1)) ** 2 * ((chistar - ch) / (chistar * ch**2)) ** 2 / k**4
    pw = interp(weyl)
    # Independent GR subhorizon Poisson reconstruction from the matter power.
    pw_delta = (1.5 * MATTER * (100 * H / 299792.458) ** 2 * (1 + z)) ** 2 * interp(
        delta
    )
    shape = ratio_k**2 - 1
    if taper:

        def rise(x):
            return 0.5 - 0.5 * np.cos(np.pi * np.clip(x, 0.0, 1.0))

        shape *= (
            rise((k / H - 0.03) / 0.007)
            * rise((0.10 - k / H) / 0.007)
            * rise((z - 0.10) / 0.19)
            * rise((2.0 - z) / 0.19)
        )

    def integrate(v):
        a = np.zeros(len(lines))
        a[allowed] = np.sum(v * weights, axis=1) * (hi - lo).ravel() / 2
        return a

    return (
        integrate(window * pw * shape),
        integrate(window * pw),
        integrate(window * pw_delta * shape),
    )


def run(root):
    r = root / "verification/results"
    ratio, far = physics(root)
    bg = kernel()
    with np.load(root / "verification/assets/velocity-lensing-inputs.npz") as a:
        ell, b, y, c, fid = [
            a[n] for n in ("ell", "binning", "observed", "cov", "fiducial")
        ]
    hart = (792 - len(y) - 2) / 791
    L = cholesky(c / hart, lower=True)
    base = b @ fid
    g = np.log((ell + 0.5) / 200)

    def measure(d):
        return {
            key: project(L, b @ d, y - base, cols, False)
            for key, cols in (
                ("fixed", []),
                ("amplitude", [base]),
                ("amplitude_tilt", [base, b @ (fid * g)]),
            )
        }

    fine, patch, poisson = project_patch(ell, bg, ratio, 64)
    low = project_patch(ell, bg, ratio, 32)[0]
    smooth = project_patch(ell, bg, ratio, 64, True)[0]
    f = b @ fine
    quad = float(np.max(abs(b @ low - f)) / np.max(abs(f)))
    pcheck = float(np.max(abs(b @ poisson - f)) / np.max(abs(f)))
    if not (
        quad < 0.001
        and pcheck < 0.012
        and all(f <= 1e-16)
        and max(b @ patch / base) < 1.001
    ):
        raise ArithmeticError(
            ("lensing projection checks", quad, pcheck, f, b @ patch / base)
        )
    out = dict(
        cases={"sharp": measure(fine), "taper": measure(smooth)},
        n_real_bins=len(y),
        hartlap=hart,
        centers=(b @ ell).tolist(),
        reference=base.tolist(),
        observed=y.tolist(),
        delta_band=f.tolist(),
        linear_patch_fraction=(b @ patch / base).tolist(),
        fractional_band_change=(f / base).tolist(),
        sharp_corner_ratio=far,
        quadrature_relative_error=quad,
        independent_Poisson_relative_error=pcheck,
        source="NASA LAMBDA ACT DR6 v1.2, ACT-only lensing-only baseline. Common fiducial remaining power. Differential quasistatic force-law growth over 0.03–0.10 h/Mpc and z 0.10–2. CMB auto-projection, no tracer-velocity bias.",
    )
    (r / "velocity-act.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(
        "ACT",
        len(y),
        out["fractional_band_change"],
        {
            s: {n: (v["D"], v.get("score")) for n, v in ca.items()}
            for s, ca in out["cases"].items()
        },
        quad,
        pcheck,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
