"""Test the archived velocity moment in matched Sahyadri cosmologies and tracer selections."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

SAMPLES = ("hosts", "all", "subhaloes", "peak_all")
MESHES = (64, 96, 128)


def archived_weight(design, epochs):
    k = np.array(design["k"])
    z = np.array(design["z"])
    psi = np.array(design["normalized_spectral_shapes"])
    target = np.array(design["target_weights"])
    x = k / 0.10
    nodes, w = np.polynomial.legendre.leggauss(len(k))
    np.testing.assert_allclose(k, 0.065 + 0.035 * nodes)
    wk = w * k * k
    wk /= wk.sum()
    # The stored nuisance weights are <x^p psi>_k times the redshift weight.
    # This recovers the original quadrature without querying a second cosmology solver.
    moments = np.array([x**2 * wk, x**4 * wk]) @ psi
    wz = (target * moments).sum(axis=0) / (moments * moments).sum(axis=0)
    assert wz.min() > 0 and epochs[0] <= z.min() and z.max() <= epochs[-1]
    np.testing.assert_allclose(wz.sum(), 1, atol=2e-13)
    np.testing.assert_allclose(moments * wz, target, atol=1e-13)
    np.testing.assert_allclose(np.sum(wk[:, None] * wz * psi**2), 1, atol=1e-12)
    interp = np.stack(
        [np.interp(z, epochs, row) for row in np.eye(len(epochs))], axis=1
    )
    exact = (wk[:, None] * psi * wz) @ interp
    return x, exact, interp.T @ target.T


def project(beta, weights):
    x, exact, linear = weights
    transfer = 1 + beta @ np.array([np.ones(len(x)), x * x, x**4])
    if np.min(transfer) <= 0:
        raise ValueError("Nonpositive response across the archived support")
    # Interpolate log response between measured epochs and integrate the signed shape.
    return np.sum(np.log(transfer) * exact.T, axis=(-2, -1)), np.sum(
        beta[..., 1:] * linear, axis=(-2, -1)
    )


def jackknife(values):
    values = np.asarray(values, float)
    return float(
        np.sqrt((len(values) - 1) / len(values) * np.sum((values - values.mean()) ** 2))
    )


def fit_epoch(table, align=None):
    if align is None:
        y = np.r_[table[:, 0].real, table[:, 0].imag]
        X = np.vstack((table[:, 1:].real, table[:, 1:].imag))
    else:
        X = (table[:, 1:] * align[:, None]).real
        y = (table[:, 0] * align).real
    beta, _, rank, sv = np.linalg.lstsq(X, y, rcond=None)
    assert rank == 3
    # Independent partial-regression solve for the two curved terms.
    Q, R = np.linalg.qr(X)
    bqr = np.linalg.solve(R, Q.T @ y)
    np.testing.assert_allclose(beta, bqr, atol=5e-12, rtol=1e-10)
    return beta, float(sv[0] / sv[-1])


def evaluate_epoch(tables, weights, phases, modes):
    nb = len(modes)
    primary = [fit_epoch(t) for t in tables]
    beta = np.stack([b for b, cond in primary])
    cross = np.stack(
        [fit_epoch(t, np.exp(-1j * np.angle(p)))[0] for t, p in zip(tables, phases)]
    )
    omit = []
    for i in range(nb):
        mask = np.arange(nb) != i
        omit.append([fit_epoch(t[mask])[0] for t in tables])
    value, first = project(beta, weights)
    trial, _ = project(np.asarray(omit), weights)
    cross_value, _ = project(cross, weights)
    norm2 = (modes**2).sum(axis=1)
    influences = (trial - trial.mean()) ** 2
    shell = {
        str(int(s)): float(influences[norm2 == s].sum() / influences.sum())
        for s in sorted(set(norm2))
    }
    record = dict(
        B=float(value),
        sigma_delete_mode=jackknife(trial),
        first_order_B=float(first),
        phase_cross_B=float(cross_value),
        max_design_condition=max(c for b, c in primary),
        coefficients=beta.tolist(),
        jackknife_variance_fractions=shell,
    )
    return record, trial


def difference(left, right, limit):
    a, ra = left
    b, rb = right
    delta = a["B"] - b["B"]
    se = jackknife(ra - rb)
    return dict(
        delta=delta,
        sigma_paired=se,
        shift_in_accuracy_budgets=abs(delta) / limit,
        paired_approximate_95_percent=[delta - 1.96 * se, delta + 1.96 * se],
    )


def run(research, folder, variant, output=None):
    results = research / "verification/results"
    design = json.loads((results / "common-joint.json").read_text())["design"]
    threshold = design["required_external_sigma"]
    metadata = {}
    data = {}
    ph = {}
    for name, cache in [
        ("default2048", folder / "survey"),
        (variant, folder / variant),
    ]:
        schedule = json.loads((cache / "epochs.json").read_text())
        keys = sorted(schedule, key=schedule.get)
        epochs = np.array([schedule[s] for s in keys])
        weights = archived_weight(design, epochs)
        info = json.loads((folder / f"{name}-info.json").read_text())
        metadata[name] = dict(
            omega_m=info["Parameters"]["Omega0"],
            snapshots=[int(s) for s in keys],
            redshifts=epochs.tolist(),
            scheduled_redshifts=[
                json.loads((cache / "scheduled-epochs.json").read_text())[s]
                for s in keys
            ],
            epoch_headers=[
                dict(
                    snapshot=int(s),
                    sha256=sha256(
                        (cache / f"header-{s}.json").read_bytes()
                    ).hexdigest(),
                )
                for s in keys
            ],
            source_header=f"https://sahyadri.tifr.res.in/data/sahyadri_sims/sims/sahyadri/{name}/r1/compressed/comp_snapshot_100_info.json",
            fields=[json.loads((cache / f"fields-{s}.json").read_text()) for s in keys],
            inputs=json.loads((cache / "input-manifest.json").read_text()),
        )
        data[name] = {}
        for n in MESHES:
            parts = []
            for s in keys:
                with np.load(cache / f"modes-{s}-{n}.npz", allow_pickle=False) as f:
                    parts.append({k: f[k] for k in f.files})
            modes = parts[0]["modes"]
            for p in parts:
                np.testing.assert_array_equal(modes, p["modes"])
            phases = [p["matter"] for p in parts]
            if n == 96:
                ph[name] = phases
                metadata[name]["selected_counts"] = {
                    label: [int(p["counts"][i]) for p in parts]
                    for i, label in enumerate(SAMPLES)
                }
                metadata[name]["independent_checks"] = [
                    json.loads(str(p["checks"])) for p in parts
                ]
            data[name][n] = {
                s: evaluate_epoch(
                    [p["measurements"][i] for p in parts], weights, phases, modes
                )
                for i, s in enumerate(SAMPLES)
            }
    a, b = "default2048", variant
    systematic = {}
    for name in data:
        fits = data[name]
        systematic[name] = {
            s: difference(fits[96][s], fits[96]["hosts"], threshold)
            for s in SAMPLES[1:]
        }
        for n in (64, 128):
            systematic[name][f"hosts_mesh_{n}_minus_96"] = difference(
                fits[n]["hosts"], fits[96]["hosts"], threshold
            )
    contrasts = {
        s: difference(data[b][96][s], data[a][96][s], threshold) for s in SAMPLES
    }
    coherence = [
        float(np.vdot(x, y).real / (np.linalg.norm(x) * np.linalg.norm(y)))
        for x, y in zip(ph[a], ph[b])
    ]
    # A paired contrast cannot be assigned the quadrature sum of the two phase errors.
    square = np.sum(modes**2, axis=1)
    res = dict(
        primary_mesh=96,
        box_mpc_h=200,
        primary_sample="hosts",
        reference="default2048",
        variant=variant,
        required_external_sigma=threshold,
        metadata=metadata,
        independent_complex_modes_per_epoch=len(modes),
        native_shells=[
            dict(
                index_squared=int(s),
                k_h_mpc=float(np.sqrt(s) * 2 * np.pi / 200),
                pairs=int(np.sum(square == s)),
            )
            for s in np.unique(square)
        ],
        matter_mode_coherence_across_backgrounds=coherence,
        fits={
            name: {
                n: {s: record for s, (record, jk) in cases.items()}
                for n, cases in grids.items()
            }
            for name, grids in data.items()
        },
        selection_and_grid_contrasts=systematic,
        matched_background_contrasts=contrasts,
        interpretation="A mode deletion is a within-realization sensitivity diagnostic. These are selected ROCKSTAR tracers in two matched-phase GR simulations. Galaxy selection, unequal-time interpolation and force-law transport contribute additional calibration uncertainty.",
    )
    (output or results / "sahyadri-velocity.json").write_text(
        json.dumps(res, indent=2, allow_nan=False) + "\n"
    )
    for name in data:
        print(
            "CALIBRATION",
            name,
            {
                s: (u["B"], u["sigma_delete_mode"])
                for s, (u, _) in data[name][96].items()
            },
        )
    print("SHARED_PHASE_COHERENCE", coherence)
    print("SENSITIVITIES", json.dumps(systematic))
    print("COSMOLOGY", json.dumps(contrasts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("research", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("variant")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    run(args.research, args.folder, args.variant, args.output)
