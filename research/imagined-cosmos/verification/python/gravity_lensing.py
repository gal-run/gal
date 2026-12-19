"""Radial and multipole sensitivity of the ACT x BOSS E_G comparison.

This computes the estimator's redshift-matching kernel and its linear-mode
support. It is descriptive: a ratio of masked angular bandpowers and an RSD
fit are not an average of a local 3D E_G. No observational likelihood is used.
"""

import json
import sys
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_trapezoid
from gravity_bench import C_OVER_100, designer, shape
from same_note_growth import posterior, solution, quantile

SAMPLES = {
    "CMASS": dict(
        z=0.555, median=0.31, low=0.26, high=0.37, ell_max=420, systematic_fraction=0.03
    ),
    "LOWZ": dict(
        z=0.316, median=0.49, low=0.38, high=0.63, ell_max=233, systematic_fraction=0.04
    ),
}
EDGES = np.array([48, 59, 71, 87, 106, 129, 157, 191, 233, 283, 345, 420])


def run(root):
    directory = root / "verification/results"
    radial = json.loads((directory / "gravity-catalog.json").read_text())
    params = json.loads((directory / "gravity-bench.json").read_text())
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    a = params["caps"]["0.0001"]["roots"][0]
    ma, ba, wa = posterior(bao, 80, True)
    mb, _, wb = posterior(bao, 80, False)
    ga = solution(ma, ba)
    profile = shape(mb)
    kk = np.linspace(0.03, 0.1, 15)
    gb = [designer(mb, [a], k, profile) for k in kk]
    release = {}
    for name, src in SAMPLES.items():
        data = radial["samples"][name]
        edges = np.array(data["edges"])
        z = (edges[1:] + edges[:-1]) / 2
        dz = np.diff(edges)
        dn = np.asarray(data["weighted_counts"]) / dz
        fine_z = np.linspace(0, 1, 10001)

        def projection(m, galaxy_auto=True):
            chi = C_OVER_100 * cumulative_trapezoid(
                1 / np.sqrt(m * (1 + fine_z) ** 3 + 1 - m), fine_z, initial=0
            )
            dist = np.interp(z, fine_z, chi)
            weights = dz * (dn / dist) ** 2
            if galaxy_auto:
                weights *= np.sqrt(
                    m * (1 + z) ** 3 + 1 - m
                )  # Wenzl 2024 Eq. 23: convert the two galaxy kernels from chi to z.
            return dist, weights / weights.sum()

        dist, w = projection(0.31)
        eff = float(w @ z)
        cross_eff = float(projection(0.31, False)[1] @ z)
        zshift = max(abs(projection(m)[1] @ z - eff) for m in (0.29, 0.33))
        d, v = np.split(ga(-np.log1p(z)), 2)
        ea = ma[:, None] * d / v
        eb = np.array([g(z)[1][0] for g in gb])
        rows = []
        for l, r in zip(EDGES[:-1], EDGES[1:]):
            if r > src["ell_max"]:
                continue
            ell = np.arange(l, r)
            kval = (ell[:, None] + 0.5) / dist[None, :]
            support = (kval >= kk[0]) & (kval <= kk[-1])
            weight = support * w[None, :] / len(ell)
            inside = float(weight.sum())
            row = {"ell": [int(l), int(r)], "weight_inside_linear_k_band": inside}
            # Provide forecasts only for bins containing at least 95% modelled radial/multipole weight.
            if inside >= 0.95:
                weight = weight / inside
                row["A"] = quantile(ea @ weight.sum(axis=0), wa)
                predicted = np.zeros(len(mb))
                for j in range(len(z)):
                    if not np.any(weight[:, j]):
                        continue
                    center = kval[:, j].clip(kk[0], kk[-1])
                    ix = (
                        np.searchsorted(kk, center, side="right").clip(1, len(kk) - 1)
                        - 1
                    )
                    t = (center - kk[ix]) / (kk[ix + 1] - kk[ix])
                    vals = (
                        eb[ix, :, j] * (1 - t[:, None]) + eb[ix + 1, :, j] * t[:, None]
                    )
                    predicted += weight[:, j] @ vals
                row["B"] = quantile(predicted, wb)
            rows.append(row)
        fixed = {}
        zp = np.array([src["z"]])
        da, va = np.split(ga(-np.log1p(zp)), 2)
        ca = quantile(ma * da[:, 0] / va[:, 0], wa)
        for k in (0.03, 0.05, 0.08, 0.10):
            func = designer(mb, [a], k, profile)
            v = func(z)[1][0]
            fixed[str(k)] = {
                "A": quantile(ea @ w, wa),
                "B": quantile(v @ w, wb),
                "A_at_zeff": ca,
                "B_at_zeff": quantile(func(zp)[1][0, :, 0], wb),
            }
        count = sum(data["counts"])
        assert abs(eff - src["z"]) < 0.015 and count > 50000
        band_check = any("A" in row for row in rows)
        release[name] = {
            **src,
            "galaxies_selected": count,
            "reconstructed_zeff": eff,
            "any_band_passes_95_percent": band_check,
            "cross_kernel_without_H_zeff": cross_eff,
            "zeff_sensitivity_fiducial_m": zshift,
            "bands": rows,
            "fixed_k_kernel": fixed,
        }
        print(
            name,
            count,
            eff,
            [
                (
                    r["ell"],
                    round(r["weight_inside_linear_k_band"], 3),
                    round(r.get("A", {}).get("mean", 0), 4),
                    round(r.get("B", {}).get("mean", 0), 4),
                )
                for r in rows
            ],
        )
    result = dict(
        source_doi="10.1103/PhysRevD.111.043535",
        estimator_doi="10.1103/PhysRevD.109.083540",
        samples=release,
        covariance="Paper uses 400 simulations including cross/auto cross-covariance and non-Gaussian ratio with RSD beta. These are reported marginal intervals. No cross-tracer independence assumption or joint significance.",
        approximation="Galaxy auto-kernel H(z) Wg^2/chi^2 (Wenzl 2024 Eq. 23); alternate cross-kernel zeff also provided. Full-catalogue weights and equal integer ell weights. No pixel completeness or mask mixing, P(k,z) angular spectra, magnification recalibration, or beta RSD refit. Averages of local E_G diagnose radial and scale sensitivity only.",
    )
    (directory / "gravity-lensing.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
