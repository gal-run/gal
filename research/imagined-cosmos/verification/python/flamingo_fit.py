"""Estimate the registered response in FLAMINGO and bound mesh and matter-sample effects."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

from high_redshift_velocity import compare, fit_response, step
from sahyadri_projection import fit_epoch, jackknife

CASES = ("data_96_full", "data_128_full", "data_96_first", "data_96_second")
RUNS = ("L1_m9_DMO", "L1_m9")
NOMINALS = {48: 1.45, 43: 1.7, 37: 2.0, 32: 2.25}


def quadrants(modes):
    khat = modes / np.linalg.norm(modes, axis=1, keepdims=True)
    alpha = np.mod(np.arctan2(khat[:, 2], khat[:, 1]), 2 * np.pi)
    cross = np.minimum((4 * khat[:, 0]).astype(int), 3)
    return cross * 8 + np.minimum((8 * alpha / (2 * np.pi)).astype(int), 7)


def read_epoch(folder, run, snap):
    name = folder / f"{run}-{snap}-modes.npz"
    if not name.exists():
        return None
    with np.load(name, allow_pickle=False) as f:
        p = {k: f[k] for k in f.files}
    doc = json.loads((folder / f"{run}-{snap}-measure.json").read_text())
    with name.open("rb") as inp:
        doc["mode_file_sha256"] = file_digest(inp, "sha256").hexdigest()
    assert (
        len(p["modes"]) == doc["mode_pairs"]
        and abs(float(p["redshift"]) - NOMINALS[snap]) < 1e-7
    )
    return p, doc


def point_response(t, group):
    beta, condition = fit_epoch(t)

    def effect(b):
        value = 1 + b.sum()
        assert value > 0
        return float(np.log(value))

    omitted = np.array([effect(fit_epoch(t[group != g])[0]) for g in np.unique(group)])
    return (
        dict(
            coefficients=beta.tolist(),
            log_response_k_0p10=effect(beta),
            k_0p10_internal_sigma=jackknife(omitted),
            condition=condition,
        ),
        omitted,
    )


def run(root, folder, output):
    law = json.loads(
        (root / "verification/results/sahyadri-coverage.json").read_text()
    )["designs"]["only_above_1_4"]["separable_quadratic"]
    records = {n: {} for n in RUNS}
    intrinsic = {}
    histories = {}
    for n in RUNS:
        for s in NOMINALS:
            pair = read_epoch(folder, n, s)
            if pair is None:
                continue
            p, m = pair
            modes = p["modes"]
            groups = quadrants(modes)
            estimates = {}
            trials = {}
            for field in CASES:
                values = [point_response(t, groups) for t in p[field]]
                estimates[field] = [v[0] for v in values]
                trials[field] = [v[1] for v in values]
            diags = []
            for j, primary in enumerate(estimates["data_96_full"]):
                x = lambda k: estimates[k][j]["log_response_k_0p10"]
                u = lambda k: trials[k][j]
                diags.append(
                    dict(
                        mesh_change=x("data_128_full") - primary["log_response_k_0p10"],
                        mesh_change_internal_sigma=jackknife(
                            u("data_128_full") - u("data_96_full")
                        ),
                        matter_split_half_difference=(
                            x("data_96_first") - x("data_96_second")
                        )
                        / 2,
                        matter_split_internal_sigma=jackknife(
                            (u("data_96_first") - u("data_96_second")) / 2
                        ),
                    )
                )
            rho = []
            for key in ("matter_96_first", "matter_96_second"):
                t, u = p[key], p["matter_96_full"]
                rho.append(
                    float(np.vdot(t, u).real / (np.linalg.norm(t) * np.linalg.norm(u)))
                )
            records[n][s] = dict(
                measurement=m,
                tracer_fits=estimates,
                sample_diagnostics=diags,
                split_matter_coherence_with_full=rho,
                mode_blocks=len(np.unique(groups)),
            )
            intrinsic[n, s] = (p, trials)
        keys = list(records[n])
        if len(keys) >= 2 and 48 in keys:
            z = np.array([float(intrinsic[n, s][0]["redshift"]) for s in keys])
            response = {}
            per_field = {}
            for case in CASES:
                values = []
                for bin_number in (0, 1):
                    tables = np.asarray(
                        [intrinsic[n, s][0][case][bin_number] for s in keys]
                    )
                    modes = intrinsic[n, keys[0]][0]["modes"]
                    for s in keys:
                        np.testing.assert_array_equal(
                            modes, intrinsic[n, s][0]["modes"]
                        )
                    values.append(fit_response(tables, z, law, groups=quadrants(modes)))
                per_field[case] = values
                response[case] = [a[0] for a in values]
            changes = {}
            ref = per_field["data_96_full"]
            for case in CASES[1:]:
                changes[case] = [compare(a, b) for a, b in zip(ref, per_field[case])]
            histories[n] = (
                dict(
                    actual_epochs=z.tolist(),
                    shape_values=step(z, law).tolist(),
                    fits=response,
                    paired_change_from_primary=changes,
                ),
                per_field,
                keys,
            )
    contrast = {}
    for s in NOMINALS:
        if not all((n, s) in intrinsic for n in RUNS):
            continue
        dm, hyd = (intrinsic[n, s] for n in RUNS)
        p, q = dm[0], hyd[0]
        np.testing.assert_array_equal(p["modes"], q["modes"])
        a, b = p["matter_96_full"], q["matter_96_full"]
        coherence = float(np.vdot(a, b).real / (np.linalg.norm(a) * np.linalg.norm(b)))
        primary = "data_96_full"
        estimates = []
        for j, (l, r) in enumerate(
            zip(
                records[RUNS[0]][s]["tracer_fits"][primary],
                records[RUNS[1]][s]["tracer_fits"][primary],
            )
        ):
            estimates.append(
                dict(
                    hydro_minus_dmo=r["log_response_k_0p10"] - l["log_response_k_0p10"],
                    paired_error=jackknife(hyd[1][primary][j] - dm[1][primary][j]),
                )
            )
        contrast[s] = dict(coherence=coherence, velocity_contrast=estimates)
    paired_law = {}
    if len(histories) == 2 and histories[RUNS[0]][2] == histories[RUNS[1]][2]:
        uu, vv = (histories[n][1] for n in RUNS)
        paired_law = {k: [compare(a, b) for a, b in zip(uu[k], vv[k])] for k in CASES}
    data = dict(
        runs=records,
        law_fits={k: v[0] for k, v in histories.items()},
        paired_epoch_comparison=contrast,
        paired_law=paired_law,
        archived_amplitude=law["alpha"],
        interpretation="The point statistics describe COM halo motion relative to gridded particle dark matter. Angular block deletion conditions on one phase. The rising-response fit assumes a fixed redshift shape and admits stationary and quartic nuisance terms. Mesh and particle splits describe numerical sensitivity.",
    )
    output.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for n, entries in records.items():
        for s, x in entries.items():
            print(
                "FLAMINGO_READBACK",
                n,
                s,
                (
                    x["tracer_fits"][primary]
                    if contrast
                    else x["tracer_fits"]["data_96_full"]
                ),
                x["sample_diagnostics"],
            )
    for n, x in histories.items():
        print("RESPONSE", n, x[0]["fits"]["data_96_full"])
    print("MATCHED_PHYSICS", contrast, paired_law)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    run(a.root, a.folder, a.output)
