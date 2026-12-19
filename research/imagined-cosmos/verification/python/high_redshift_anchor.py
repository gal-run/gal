"""Measure the improvement from a velocity anchor before the registered redshift transition."""

import argparse
import json
from math import ceil
from pathlib import Path

import numpy as np

from high_redshift_velocity import (
    GR,
    assemble,
    compare,
    fit_columns,
    fit_response,
    hash_source,
    read,
    real_matrix,
    step,
)


def projected_power(rows, z, law, stationary, quartic):
    design = real_matrix(fit_columns(rows, z, law, stationary, quartic))
    col = design[:, -1]
    x = design[:, :-1]
    q, _ = np.linalg.qr(x)
    residual = col - q @ (q.T @ col)
    return float(residual @ residual), float(col @ col)


def run(root, prior, added, output):
    law = json.loads(
        (root / "verification/results/sahyadri-coverage.json").read_text()
    )["designs"]["only_above_1_4"]["separable_quadratic"]
    target = law["alpha"]
    reply = {}
    for name, sub in zip(GR, ("survey", GR[1])):
        source = assemble(prior / sub, added / name)
        high = [r for r in source if r["z"] > 1.4]
        before = next(r for r in source if 0.9 < r["z"] < 1.1)
        directory = added / "anchor" / name
        rows = list(directory.glob("measurement-*.json"))
        assert len(rows) == 1
        record = json.loads(rows[0].read_text())
        m = record["metadata"]
        onset = dict(z=m["redshift"], path=directory / f"modes-{m['snapshot']}-96.npz")
        assert 1.25 < onset["z"] <= 1.4
        assert len(high) == 4
        fits = {}
        all_result = {}
        for key, picked in {
            "high_only": high,
            "anchor_near_1": [before, *high],
            "anchor_near_onset": [onset, *high],
        }.items():
            z = np.array([r["z"] for r in picked])
            table = np.array([read(r)[0][0] for r in picked])
            full = fit_response(table, z, law)
            design = {}
            for label, flags in [
                ("stationary_quadratic", (True, False)),
                ("quartic_each_epoch", (True, True)),
            ]:
                power, total = projected_power(table, z, law, *flags)
                design[label] = dict(
                    residual_template_power=power,
                    raw_template_power=total,
                    residual_fraction=power / total,
                    conditional_unit_signal_kms=float(abs(target) * np.sqrt(power)),
                )
            all_result[key] = dict(
                z=z.tolist(),
                rise=step(z, law).tolist(),
                data_fit=full[0],
                template_power=design,
            )
            fits[key] = full
        all_result["near_anchor_vs_high"] = compare(
            fits["high_only"], fits["anchor_near_onset"]
        )
        ref = all_result["high_only"]["data_fit"]
        for key in ("anchor_near_1", "anchor_near_onset"):
            d = all_result[key]
            d["improvement"] = dict(
                (s, ref[s]["internal_sigma"] / c["internal_sigma"])
                for s, c in d["data_fit"].items()
            )
        all_result["conditional_phase_volume_scaling"] = {}
        for key, record in all_result["anchor_near_onset"]["data_fit"].items():
            ratio = record["sigma_over_probe"]
            all_result["conditional_phase_volume_scaling"][key] = dict(
                independent_equal_boxes_at_1_sigma=ceil(ratio**2),
                independent_equal_boxes_at_3_sigma=ceil(9 * ratio**2),
                box_length_hmpc_at_3_sigma=200 * (9 * ratio**2) ** (1 / 3),
            )
        all_result["new_source"] = dict(
            redshift=onset["z"], measurement=record, sha256=hash_source(onset["path"])
        )
        reply[name] = all_result
        print(
            "ANCHOR",
            name,
            [
                (
                    k,
                    all_result[k]["z"],
                    [
                        (j, c["alpha"], c["internal_sigma"], c["sigma_over_probe"])
                        for j, c in all_result[k]["data_fit"].items()
                    ],
                )
                for k in fits
            ],
            flush=True,
        )
    output.write_text(json.dumps(reply, indent=2, allow_nan=False) + "\n")
    return reply


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("baseline", type=Path)
    p.add_argument("new_epochs", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    run(a.root, a.baseline, a.new_epochs, a.output)
