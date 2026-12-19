"""A light-deflection transfer null independent of statistical galaxy velocity bias."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from gravity_bench import designer, shape
from same_note_growth import RADIATIVE, posterior, quantile, solution
from velocity_theory import CHECK, curvature
from velocity_neutrinos import MASSES, camb_velocity, contrast

EPOCHS = {"paper": (0.10, 2.0), "survey": (0.096, 1.52)}


def via_scale_factor(m, b, k, z):
    # Separate integration of the background action (u, du/da) and density (D,dD/da).
    r = m * RADIATIVE
    L = 1 - m - r

    def density(a):
        return m / a**3 + r / a**4 + L

    def h(a):
        return (-1.5 * m / a**3 - 2 * r / a**4) / density(a)

    def integrate(rhs, start, initial):
        s = solve_ivp(
            rhs,
            (start, 1.0),
            initial,
            method="Radau",
            rtol=1e-9,
            atol=8e-13,
            dense_output=True,
        )
        if not s.success:
            raise ArithmeticError(s.message)
        return s.sol

    u = integrate(
        lambda a, v: (v[1], -h(a) * v[1] / a - 2 * h(a) * v[0] / a**2), 1e-6, (1.0, 4e6)
    )
    norm = u(1.0)[0]

    def force(a):
        val, der = -b * u(a) / norm
        F = 1 + val
        lam = (2997.92458 * k / a) ** 2 * der / (-9 * m / a**4)
        return (F + 4 * lam) / (F * (F + 3 * lam)), F

    def dust(a, v):
        mu, _ = force(a)
        return (v[1], 1.5 * mu * m * v[0] / (a**5 * density(a)) - (3 + h(a)) * v[1] / a)

    grow = integrate(dust, 0.02, (0.02, 1.0))
    a = 1 / (1 + np.array(z))
    return grow(a)[0] / (force(a)[1] * a)


def run(root):
    dest = root / "verification/results"
    th = json.loads((dest / "velocity-theory.json").read_text())
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    ma, ba, wa = posterior(bao, 80, True)
    m, _, weights = posterior(bao, 80, False)
    b = -th["f_R0"]
    z = np.unique([v for pair in EPOCHS.values() for v in pair])
    values = []
    profile = shape(m)
    for k in CHECK:
        velocity, EG = designer(m, [b], k, profile)(z)
        values.append((velocity * EG)[0] * (1 + z))
    answer = {}
    direct_error = 0
    for name, (lo, hi) in EPOCHS.items():
        il, ih = np.searchsorted(z, [lo, hi])
        vals = np.asarray(values)
        # Form each draw's time ratio before marginalization and the k-ratio after.
        paired = vals[:, :, ih] / vals[:, :, il]
        r = paired @ weights
        d = np.split(solution(ma, ba)(-np.log1p(z)), 2)[0]
        a = float(wa @ (d[:, ih] * (1 + hi) / (d[:, il] * (1 + lo))))
        l = np.log(r)
        val = float(l[2] - l[0])
        ix = curvature(CHECK, l)
        answer[name] = dict(
            T=float(np.exp(val)),
            log_T=val,
            I3=ix,
            A_transfers=[a] * 3,
            B_transfers=r.tolist(),
            T_paired=quantile(paired[2] / paired[0], weights),
            sigma_log_T_for_3sigma=abs(val) / 3,
        )
    for mm in (0.25, 0.31, 0.37):
        for k in CHECK:
            v, eg = designer(np.array([mm]), [b], k)(z)
            w = (v * eg).ravel() * (1 + z)
            q = via_scale_factor(mm, b, k, z)
            direct_error = max(direct_error, float(np.max(abs(q / q[0] - w / w[0]))))
    controls = {}
    for tag, beta in (
        ("constant_density", 0.0),
        ("representative_octic", th["beta_A"]),
    ):
        controls[tag] = {}
        for mass in MASSES:
            rows, _ = camb_velocity(mass, beta, with_weyl=True)
            controls[tag][str(mass)] = contrast(rows, "weyl")
    result = dict(
        cases=answer,
        independent_scale_factor_max_difference=direct_error,
        GR_Weyl=controls,
        DES_Y3=dict(
            source="https://doi.org/10.1038/s41467-024-53363-6",
            tracer="MAGLIM",
            effective_redshifts=[0.295, 0.467, 0.626, 0.771],
            published_amplitudes=4,
            precision_percent=[5, 10],
            support="One scale-independent amplitude per redshift in this compression. Neither the redshift pair nor two separate wavelength amplitudes are supplied. Raw angular shear spectra require their line-of-sight kernels, magnification, intrinsic alignments and covariance.",
        ),
    )
    assert direct_error < 3e-6
    (dest / "velocity-weyl.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print("LIGHT", answer, "independent", direct_error)
    print(
        "GR control",
        [(name, group["0.3"]["paper"]) for name, group in controls.items()],
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
