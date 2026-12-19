"""Expose three identically phased fixed-parameter simulations through one optical camera."""

import argparse
import json
from pathlib import Path
import numpy as np
from paired_volume import NAMES, ROOT, deposit, growth, initial_displacement

EPOCHS = (("early", 2.0), ("middle", 0.35), ("late", 0.10))


def generate(folder, reference):
    displacement, camb_version = initial_displacement()
    gamma = json.loads(
        (ROOT / "verification/results/growth-response.json").read_text()
    )["variants"]["0.5"]["gamma"]
    amplitudes = [growth(0.5, 0), growth(0, gamma)]
    metadata = {
        "camb": camb_version,
        "gamma": gamma,
        "matched_seed": 261135,
        "epochs": {},
    }
    for i, (name, z) in enumerate(EPOCHS):
        fields = {
            key: deposit(displacement, factors[i])
            for key, factors in zip(NAMES, amplitudes)
        }
        if name == "middle" and reference:
            with np.load(reference) as baseline:
                assert all(np.array_equal(fields[k], baseline[k]) for k in NAMES)
        a, b = fields.values()
        metadata["epochs"][name] = {
            "z": z,
            "factors": [j[i] for j in amplitudes],
            "density_rms_difference": float(
                np.sqrt(np.mean((a.astype(float) - b) ** 2))
            ),
            "correlation": float(np.corrcoef(a.ravel(), b.ravel())[0, 1]),
        }
        np.savez_compressed(folder / (name + ".npz"), **fields)
    (folder / "field-audit.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print("PAIRED_EPOCHS", metadata, flush=True)


def expose(folder, kind):
    from matter_optics import MatterLens

    camera = MatterLens(folder / (kind + ".npz"), 3840, 2160)
    for id, wipe in (("A", 1.1), ("B", -0.1)):
        image = camera.frame(0.63, wipe, 162)
        image.save(folder / (kind + "-" + id + ".jpg"), quality=96, subsampling=0)
        if kind == "early":
            image.save(
                folder / ("unstruck-" + id.lower() + ".webp"), quality=91, method=4
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("reference", type=Path, nargs="?")
    p.add_argument("--expose", choices=[e[0] for e in EPOCHS])
    args = p.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    if args.expose:
        expose(args.folder, args.expose)
    else:
        generate(args.folder, args.reference)
