"""Compare dense-epoch velocity calibration and the registered high-redshift response."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import sys

import numpy as np

from sahyadri_projection import archived_weight, evaluate_epoch, jackknife

GR = ("default2048", "var_Om_p2048")
CASES = {
    "epoch_constant": (False, False),
    "stationary_quadratic": (True, False),
    "quartic_each_epoch": (True, True),
}


def step(z, law):
    phase = np.clip(
        (z - law["turn_on_redshift"])
        / (law["saturation_redshift"] - law["turn_on_redshift"]),
        0.0,
        1.0,
    )
    return (1 - np.cos(np.pi * phase)) / 2


def fit_columns(rows, z, law, stationary, quartic):
    """Linear tangent in the pre-specified amplitude and unconstrained nuisance columns."""
    ne, nm, _ = rows.shape
    const = rows[:, :, 1]
    x2 = rows[:, :, 2]
    x4 = rows[:, :, 3]
    X = np.empty((ne, nm, ne * (1 + quartic) + stationary + 1), dtype=complex)
    X[:] = 0
    epoch = np.arange(ne)
    X[epoch, :, epoch] = const
    if quartic:
        X[epoch, :, ne + epoch] = x4
    if stationary:
        X[:, :, -2] = x2
    X[:, :, -1] = x2 * step(z, law)[:, None]
    return X


def real_matrix(x):
    x = x.reshape(-1, x.shape[-1])
    return np.r_[x.real, x.imag]


def fit_response(rows, z, law, check=True, groups=None):
    ne, nm, _ = rows.shape
    # The same mode blocks are left out at every epoch.
    # Increase the block size for large boxes to capture directional clustering.
    groups = np.arange(nm) if groups is None else groups
    replicas = np.unique(groups)
    if not len(replicas) > 8:
        raise ValueError("Too few Fourier blocks")
    y = rows[:, :, :1]
    result = {}
    trials = {}
    for case, (stationary, quartic) in CASES.items():
        X = fit_columns(rows, z, law, stationary, quartic)
        design = real_matrix(X)
        yy = real_matrix(y).ravel()
        b, _, r, svals = np.linalg.lstsq(design, yy, rcond=1e-12)
        if r < X.shape[-1]:
            result[case] = {"rank": int(r), "columns": X.shape[-1], "identified": False}
            continue
        if check:
            Q, R = np.linalg.qr(design)
            np.testing.assert_allclose(
                np.linalg.solve(R, Q.T @ yy), b, atol=1e-11, rtol=1e-8
            )
            tests = law["alpha"] * design[:, -1]
            injected = np.linalg.lstsq(design, tests, rcond=1e-12)[0]
            np.testing.assert_allclose(injected[-1], law["alpha"], rtol=1e-9)
        rr = yy - design @ b
        full_gram = design.T @ design
        full_rhs = design.T @ yy
        leave = []
        for j in replicas:
            take = groups == j
            xx = real_matrix(X[:, take])
            zg = real_matrix(y[:, take]).ravel()
            par = np.linalg.solve(full_gram - xx.T @ xx, full_rhs - xx.T @ zg)
            leave.append(float(par[-1]))
        if check:
            keep = groups != replicas[0]
            deletion = np.linalg.lstsq(
                real_matrix(X[:, keep]), real_matrix(y[:, keep]).ravel(), rcond=1e-12
            )[0][-1]
            np.testing.assert_allclose(leave[0], deletion, atol=1e-11)
        sigma = jackknife(leave)
        result[case] = dict(
            identified=True,
            alpha=float(b[-1]),
            internal_sigma=sigma,
            sigma_over_probe=sigma / abs(law["alpha"]),
            conditional_probe_snr=abs(law["alpha"]) / sigma,
            condition=float(svals[0] / svals[-1]),
            mode_groups=len(replicas),
            residual_rms_kms=float(np.sqrt(np.mean(rr**2))),
        )
        trials[case] = np.array(leave)
    return result, trials


def compare(ld, rd):
    l, lp = ld
    r, rp = rd
    return {
        name: dict(
            delta=float(r[name]["alpha"] - l[name]["alpha"]),
            paired_internal_sigma=jackknife(rp[name] - lp[name]),
        )
        for name in list(l)
        if name in rp and name in lp
    }


def hash_source(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def assemble(base, add):
    older = json.loads((base / "epochs.json").read_text())
    rows = {}
    for s, z in older.items():
        rows[int(s)] = dict(z=z, path=base / f"modes-{s}-96.npz", anchor=True)
    for f in add.glob("measurement-*.json"):
        rec = json.loads(f.read_text())
        s, z = rec["metadata"]["snapshot"], rec["metadata"]["redshift"]
        rows[s] = dict(z=z, path=add / f"modes-{s}-96.npz", anchor=False, receipt=rec)
    expected = list(sorted(rows))
    assert len(expected) == 7, (add, expected)
    return sorted(rows.values(), key=lambda q: q["z"])


def read(row):
    with np.load(row["path"], allow_pickle=False) as f:
        return tuple(f[k] for k in ("measurements", "matter", "modes"))


def sahyadri(prior, added, design, law):
    result = {}
    laws = {}
    for name, sub in zip(GR, ("survey", GR[1])):
        source = assemble(prior / sub, added / name)
        z = np.array([r["z"] for r in source])
        packs = list(map(read, source))
        table = np.array([p[0] for p in packs])
        phases = [p[1] for p in packs]
        modes = packs[0][2]
        for p in packs:
            np.testing.assert_array_equal(modes, p[2])
        anchor = np.array([i for i, s in enumerate(source) if s["anchor"]])
        high = np.flatnonzero(z > 1.4)
        assert len(high) == 4
        refs = {
            "all": (z, table, phases, archived_weight(design, z)),
            "original": (
                z[anchor],
                table[anchor],
                [phases[i] for i in anchor],
                archived_weight(design, z[anchor]),
            ),
        }
        results = {}
        for label, sample in [
            ("hosts", 0),
            ("all", 1),
            ("subhaloes", 2),
            ("peak_all", 3),
        ]:
            f = {}
            for key, (xz, values, p, wt) in refs.items():
                f[key] = evaluate_epoch(values[:, sample], wt, p, modes)
            old, new = f["original"], f["all"]
            laws[name, label] = fit_response(table[high, sample], z[high], law)

            def illustrative_separation(record):
                sigma = record["sigma_delete_mode"]
                return np.hypot(
                    design["free_quadratic_quartic_D"],
                    design["rms_signal"] / np.hypot(design["internal_sigma"], sigma),
                )

            results[label] = dict(
                original=f["original"][0],
                augmented=new[0],
                forecast_D_if_box_error_were_external=dict(
                    original=float(illustrative_separation(old[0])),
                    augmented=float(illustrative_separation(new[0])),
                ),
                shift=new[0]["B"] - old[0]["B"],
                paired_internal_error=jackknife(new[1] - old[1]),
                response=laws[name, label][0],
            )
        result[name] = dict(
            epochs=z.tolist(),
            high_response_epochs=z[high].tolist(),
            source=[
                dict(
                    redshift=s["z"],
                    filename=s["path"].name,
                    sha256=hash_source(s["path"]),
                    anchor=s["anchor"],
                    receipt=s.get("receipt"),
                )
                for s in source
            ],
            fits=results,
        )
    changes = {s: compare(laws[GR[0], s], laws[GR[1], s]) for s in results}
    return dict(
        backgrounds=result,
        paired_background_response=changes,
        forecast_note="The forecast D values are conditional plugs of the within-box mode error into the optimistic quarter-sky forecast. They are not detection significances or validated external priors.",
    )


def measure(root, base, added):
    results = root / "verification/results"
    design = json.loads((results / "common-joint.json").read_text())["design"]
    law = json.loads((results / "sahyadri-coverage.json").read_text())["designs"][
        "only_above_1_4"
    ]["separable_quadratic"]
    value = sahyadri(base, added, design, law)
    output = dict(
        conditional_forecast_target=design["required_external_sigma"],
        archived_response_alpha=law["alpha"],
        sahyadri=value,
        interpretation="Mode deletion diagnostics condition on one phase per suite. The response fit uses the linear tangent in log velocity and fits only the registered redshift shape. Its amplitude is not the unrestricted calibration.",
    )
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("baseline", type=Path)
    p.add_argument("new_epochs", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    output = measure(a.root, a.baseline, a.new_epochs)
    a.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    for name, v in output["sahyadri"]["backgrounds"].items():
        h = v["fits"]["hosts"]
        print(name, v["epochs"], h["shift"], h["paired_internal_error"], h["response"])


if __name__ == "__main__":
    main()
