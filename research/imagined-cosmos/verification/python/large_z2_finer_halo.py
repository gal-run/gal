"""Assess whether more catalogue strata improve the halo window at fixed input volume."""
import argparse
import json
from pathlib import Path

import numpy as np

from large_z2_blind import design_for, sample_applied_field, synthetic
from large_z2_inverse import reduce, summarize
from large_z2_modes import cuts, gather, projection, templates
from large_z2_study import coverage


def run(root, data, fine, output, hidden):
    L, halves = gather(data, 1)
    answer = json.loads((hidden / "answer.json").read_text())
    fixed = np.asarray(answer["coefficients"])
    field = synthetic(128, L, answer["dense_field_seed"], True)
    samples = sample_applied_field(data, 1, halves, field, L)
    weights = projection(design_for(root))
    result = {}
    stats = {}
    for label, folder in (("coarse", data), ("fine", fine)):
        halos, receipt = cuts(folder)
        observed, _ = reduce(halos, halves, L)
        controlled = halos.copy()
        truth = templates(field, controlled[:, :3] % L, L)
        controlled[:, 3:6] = truth[:, 0] + np.einsum("pjd,j->pd", truth[:, 1:], fixed)
        injected, _ = reduce(controlled, samples, L)
        estimated = summarize(injected, weights)
        for cases in estimated["cases"].values():
            for sample in cases:
                recovered = sample["combined"]
                if recovered["valid"]:
                    delta = recovered["node_B"] - answer["expected_node_B"]
                    recovered["signed_bias"] = delta
                    recovered["upper_abs_error_approx95"] = abs(delta) + 1.96 * recovered["sigma_node_B"]
        result[label] = dict(sample=receipt, coverage=coverage(halos, L), measured=summarize(observed, weights),
                             known_response=estimated)
        for kind, rows in (("observed", observed), ("injected", injected)):
            stats.update({f"{label}__{kind}__{k}": row for k, row in rows.items()})
    result["true_node_B"] = answer["expected_node_B"]
    result["interpretation"] = "Exploratory re-stratification of the same number of catalogue rows. The particle window and known response are held fixed."
    np.savez_compressed(output / "finer-halo-stats.npz", **stats)
    (output / "finer-halo.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("FINER_HALO", [(k, v["coverage"][0], v["known_response"]["cases"]["mesh_96"][0]["combined"]) for k, v in result.items() if k in ("coarse", "fine")], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "data", "fine", "output", "hidden"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    run(a.root, a.data, a.fine, a.output, a.hidden)
