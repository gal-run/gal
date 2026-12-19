"""Recover published same-volume dark matter and halo velocities from vector figures."""

import json, re, sys, tarfile
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from common_inputs import fetch

DOI = "https://doi.org/10.3847/1538-4357/aaca2f"
URL = "https://arxiv.org/src/1803.00728v2"
SHA = "d0e3326bf2d02cce9d4e94c4507d55b037517084e69da3c3c047eacecee376bc"
DIGITS = dict(
    zip(
        (
            "zero",
            "one",
            "two",
            "three",
            "four",
            "five",
            "six",
            "seven",
            "eight",
            "nine",
            "period",
            "minus",
        ),
        "0123456789.-",
    )
)
BINS = np.array(
    [
        [0, 0.05],
        [0.05, 0.1],
        [0.1, 0.15],
        [0.15, 0.20],
        [0.20, 0.25],
        [0.25, 0.30],
        [0.30, 0.40],
    ]
)


def tables(tex):
    out = []
    for text in re.findall(r"\\begin\{table\}.*?\\end\{table\}", tex, re.S)[:2]:
        r = {}
        group = None
        for ln in text.splitlines():
            m = re.search(r"(?:([ABC][1-4])\()?z=([0-9.]+)", ln)
            if not m or "&" not in ln:
                continue
            if m[1]:
                group = m[1]
            if group not in ("A1", "A2", "A3"):
                continue
            z = float(m[2])
            vals = ln.split("&")[1:]
            if len(vals) == 4:
                v = float(re.search(r"[\d.]+", vals[-1])[0])
            elif len(vals) == 3:
                v = [
                    [float(a), float(b)]
                    for a, b in re.findall(r"(-?[\d.]+)\s*\\pm\s*([\d.]+)", ln)
                ]
            else:
                continue
            r.setdefault(group, {})[z] = v
        out.append(r)
    return out


def curves(eps):
    """Calibrate the y axis independently of the table using printed tick glyphs."""
    s = eps[eps.index("mpldict begin") :]
    horizontals = re.findall(r"clipbox\n([\d.]+) ([\d.]+) m\n([\d.]+) \2 l\nstroke", s)
    x0 = float(horizontals[0][0])
    ygrid = np.unique(
        [float(y) for x, y, h in horizontals if float(h) - float(x) > 400]
    )
    ticks = []
    for x, y, g in re.findall(
        r"gsave\n([\d.\-]+) ([\d.\-]+) translate\n0.000000 rotate\n((?:[^\n]+glyphshow\n)+)grestore",
        s,
    ):
        symbols = re.findall(r"/([A-Za-z]+) glyphshow", g)
        if float(x) < x0 - 2 and symbols and all(c in DIGITS for c in symbols):
            yy = float(y)
            unit = float("".join(DIGITS[c] for c in symbols))
            ticks.append((ygrid[np.argmin(abs(ygrid - yy))], unit))
    design = np.array(ticks)
    slope, offset = np.polyfit(design[:, 0], design[:, 1], 1)
    assert (
        len(ticks) >= 6
        and max(abs(design[:, 1] - np.polyval([slope, offset], design[:, 0]))) < 3e-8
    )
    line = r"gsave\n[^\n]+ clipbox\n([\d.\-]+) ([\d.\-]+) m\n([\d.\-]+) ([\d.\-]+) l\nstroke\ngrestore\n"
    run = re.findall("(?:" + re.sub(r"\((\[.*?\]\+)\)", r"\1", line) + "){5,}", s)
    lines = []
    for group in run:
        v = np.array(re.findall(line, group), float)
        assert len(v) == len(BINS)
        np.testing.assert_array_equal(v[:, 0], v[:, 2])
        # First six equally spaced plotted k centres. Authors shift entire sets horizontally.
        np.testing.assert_allclose(
            np.diff(v[:6, 0]), np.full(5, v[1, 0] - v[0, 0]), atol=5e-5
        )
        mid = offset + slope * (v[:, 1] + v[:, 3]) / 2
        err = slope * (v[:, 3] - v[:, 1]) / 2
        assert np.all(err > 0)
        lines.append(np.stack([mid, err], axis=-1))
    return np.array(lines)


def kmean(order, measure):
    lo, hi = BINS.T
    if measure == "centres":
        return ((lo + hi) / 2) ** order
    a = 3 if measure == "phase" else 1
    return a / (order + a) * (hi ** (order + a) - lo ** (order + a)) / (hi**a - lo**a)


def sharp_error_bound(w):
    v = abs(w.ravel())
    upper = v.sum()
    return [float(max(0.0, 2 * v.max() - upper)), float(upper)]


def assess(z, per, bt, cal):
    zr = np.array(cal["z"])
    w = np.array(cal["signed_calibration_weights"])
    inrange = zr <= z[-1]
    vw = np.array(cal["redshift_volume_weights"])
    basis = np.eye(len(z))

    def project(grid, allz):
        nodes = zr if allz else zr[inrange]
        weights = w if allz else w[inrange]
        P = np.array([np.interp(grid(nodes), grid(z), one) for one in basis])
        return P @ weights

    az = project(lambda s: s, False)
    held = project(lambda s: s, True)
    alna = project(np.log1p, True)
    results = {}
    for model, nb in [
        ("fixed_origin", 1),
        ("two_bins_free_offset", 2),
        ("three_bins_free_quartic", 3),
    ]:
        for measure in ["phase", "flat", "centres"]:
            m2 = kmean(2, measure)
            m4 = kmean(4, measure)
            if nb == 1:
                ix = np.array([1])
                op = 1 / m2[ix]
            else:
                ix = np.arange(nb)
                X = np.stack(
                    [np.ones(nb), m2[ix]] + ([m4[ix]] if nb == 3 else []), axis=1
                )
                op = np.linalg.inv(X)[1]
            # Taylor coefficients of b_v and log b_v at a unit large-scale limit agree at k².
            # Free-offset variants fit b_v directly. Fourth order also includes the log-expansion correction.
            x = per[:, ix, 0] - 1
            err = per[:, ix, 1]
            perz = x @ op
            grad = held[:, None] * op[None, :]
            error_terms = grad * err
            c = float(held @ perz)
            results[model + "_" + measure] = dict(
                full_with_endpoint_hold=c,
                on_available_support=float(az @ perz),
                log1pz_interpolation=float(alna @ perz),
                PCHIP_interpolation=float(
                    w @ PchipInterpolator(z, perz)(np.clip(zr, z[0], z[-1]))
                ),
                conditional_std_if_independent=float(np.linalg.norm(error_terms)),
                std_bounds_from_marginals=sharp_error_bound(error_terms),
                c2_per_redshift=perz.tolist(),
                coefficients_by_epoch_and_band=grad.tolist(),
                aggregation_weights=held.tolist(),
            )
    bz = bt - 1
    c2 = 0.138 - 0.186 * bz
    out = dict(
        z=z.tolist(),
        density_bias=bt.tolist(),
        illustrative_fit_C_with_endpoint_hold=float(held @ c2),
        fit_C_on_observed_support=float(az @ c2),
        coefficient_only_error_if_density_fixed=float(0.007 * abs(held @ bz)),
        measured_volume_fraction=float(vw[inrange].sum()),
        covered_weight_l1_fraction=float(abs(w[inrange]).sum() / abs(w).sum()),
        signed_weights_outside_support=float(w[~inrange].sum()),
        velocity_and_sigma=per.tolist(),
        cases=results,
    )
    assert abs(held.sum()) < 1e-11
    return out


def run(root, cache):
    cache.mkdir(parents=True, exist_ok=True)
    file = cache / "chen-2018-source.tar"
    fetch(file, URL, SHA)
    cal = json.loads(
        (root / "verification/results/common-calibration.json").read_text()
    )["result"]
    cases = {}
    with tarfile.open(file) as f:
        tex = f.extractfile("v3.tex").read().decode()
        bias, published = tables(tex)
        assert "-0.138" in tex and "0.186" in tex
        for index in ("A1", "A2", "A3"):
            z = np.array(sorted(bias[index]))
            per = curves(f.extractfile("bv" + index + ".eps").read().decode("latin1"))
            assert per.shape == (len(z), 7, 2)
            table = np.array([published[index][epoch] for epoch in z]) / 100
            table[:, :, 0] += 1
            tab_error = np.abs(per[:, [1, 3, 5]] - table)
            # Table entries are rounded to the nearest 0.01 percentage point.
            # Quantify any source discrepancies separately from the axis-calibrated values.
            if np.max(tab_error[:, :, 0]) > 0.000055:
                raise ValueError(("table central", index, tab_error[:, :, 0]))
            res = assess(z, per, np.array([bias[index][epoch] for epoch in z]), cal)
            res.update(
                max_table_difference_absolute=tab_error.max(axis=(0, 1)).tolist(),
                table2_values=table.tolist(),
            )
            cases[index] = res
    summary = dict(
        source=DOI,
        author_source=URL,
        archive_sha256=SHA,
        simulation="J6620: 1200 Mpc/h, 3072³ particles, LambdaCDM, FoF halo centre-of-mass velocities. Figures 2–4 and Tables 1–2.",
        bands_k_h_Mpc=BINS.tolist(),
        halo_sets=cases,
        threshold=cal["external_sigma_required_3sigma"],
        interpretation="Axis-calibrated EPS error bars. Cross-epoch and cross-band covariance for all three mass selections is not printed in the paper or its author source package. The example inverse Fisher figure at z=0 for A2 does not specify the required full covariance. Given printed marginal errors, sharp covariance-agnostic statistical lower/upper bounds follow from the polygon/triangle inequalities. Assumes piecewise interpolation, an effective k weight and velocity power expansion. The A1/A2 full-window controls hold the last measured value past z=2; A3 has bracketing snapshots through z=3. Errors in tracer matching, time interpolation, ignoring new k powers and transferring cosmology are additional.",
    )
    (root / "verification/results/common-halo.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    for key, x in cases.items():
        for n in (
            "fixed_origin_phase",
            "two_bins_free_offset_phase",
            "three_bins_free_quartic_phase",
        ):
            y = x["cases"][n]
            print(
                "HALO",
                key,
                n,
                y["full_with_endpoint_hold"],
                y["std_bounds_from_marginals"],
                y["conditional_std_if_independent"],
                "fit",
                x["illustrative_fit_C_with_endpoint_hold"],
                "max table",
                x["max_table_difference_absolute"],
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
