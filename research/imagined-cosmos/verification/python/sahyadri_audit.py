"""Independent continuum quadrature and complex normal-equation check of the primary result."""

import argparse
import json
from pathlib import Path

import numpy as np
from velocity_volume import phase_nodes


def audit(root, folder, variant):
    res = root / "verification/results"
    design = json.loads((res / "common-joint.json").read_text())["design"]
    result = json.loads((res / "sahyadri-velocity.json").read_text())
    k, dk = phase_nodes(0.03, 0.10, 40, "k")
    z, dz = phase_nodes(0.05, 2.25, 54, "z")
    shape = np.asarray(design["normalized_spectral_shapes"]) * (
        (dk / dk.sum())[:, None] * (dz / dz.sum())[None, :]
    )
    design_basis = np.stack([np.ones_like(k), (k / 0.10) ** 2, (k / 0.10) ** 4])
    answer = {}
    for name, sub in [("default2048", "survey"), (variant, variant)]:
        source = folder / sub
        meta = result["metadata"][name]
        dat = []
        for snap in meta["snapshots"]:
            with np.load(source / f"modes-{snap}-96.npz") as f:
                dat.append(f["measurements"][0])
        dat = np.stack(dat)

        def value(mask, epoch_times):
            coeff = []
            for d in dat[:, mask]:
                x = d[:, 1:]
                gram = (x.conj().T @ x).real
                rhs = (x.conj().T @ d[:, 0]).real
                coeff.append(np.linalg.solve(gram, rhs))
            vals = np.log(1 + np.stack(coeff) @ design_basis)
            return float(
                sum(
                    shape[i] @ np.interp(z, epoch_times, vals[:, i])
                    for i in range(len(k))
                )
            )

        modes = dat.shape[1]
        all_modes = np.ones(modes, dtype=bool)
        times = np.array(meta["redshifts"])
        full = value(all_modes, times)
        omit = np.array([value(np.arange(modes) != j, times) for j in range(modes)])
        # Pseudovalue variance gives the same paired mode deletion error through an independent expression.
        pseudo = modes * full - (modes - 1) * omit
        error = np.std(pseudo, ddof=1) / np.sqrt(modes)
        expected = result["fits"][name]["96"]["hosts"]
        np.testing.assert_allclose(
            [full, error], [expected["B"], expected["sigma_delete_mode"]], atol=2e-12
        )
        nominal = meta["scheduled_redshifts"]
        answer[name] = dict(
            physical_quadrature_B=full,
            pseudovalue_sigma=float(error),
            numerical_agreement=max(
                abs(full - expected["B"]), abs(error - expected["sigma_delete_mode"])
            ),
            B_with_scheduled_interpolation_only=value(all_modes, nominal),
            maximum_particle_velocity_conversion_relative_shift=float(
                np.max(abs(np.sqrt((1 + np.array(nominal)) / (1 + times)) - 1))
            ),
            equivalent_iid_boxes_for_statistical_target=int(
                np.ceil((error / result["required_external_sigma"]) ** 2)
            ),
        )
    return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("variant")
    args = parser.parse_args()
    answer = audit(args.root, args.folder, args.variant)
    (args.root / "verification/results/sahyadri-audit.json").write_text(
        json.dumps(answer, indent=2) + "\n"
    )
    print("INDEPENDENT", json.dumps(answer))
