"""Disjoint-particle and disjoint-tracer checks of the velocity measurement."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from sahyadri_projection import archived_weight, project


def extract(folder, reader):
    from sahyadri_fields import particle_meshes
    from sahyadri_modes import lattice_modes, operator

    cache = folder / "survey"
    for s, z in json.loads((cache / "epochs.json").read_text()).items():
        snap = int(s)
        name = cache / f"thinning-{s}.npz"
        if name.exists():
            continue
        checks = particle_meshes(cache, snap, z, reader, split=True)
        rows = np.load(cache / f"haloes-{s}.npz")["tracers"]
        m = (rows[:, 6] >= 5e11) & (rows[:, 6] < 1e12) & rows[:, 8].astype(bool)
        labels = np.full(len(rows), -1, int)
        permutation = np.random.default_rng(77809 + snap).permutation(np.flatnonzero(m))
        labels[permutation] = np.arange(len(permutation)) % 16
        field = np.load(cache / f"field-{s}-96.npy", mmap_mode="r")
        modes = lattice_modes()
        o, count, _, _ = operator(field, rows, modes, [labels == g for g in range(16)])
        combined = np.einsum("g,gmt->mt", count[4:] / count[4:].sum(), o[4:])
        np.testing.assert_allclose(combined, o[0], atol=1e-11, rtol=1e-11)
        halves = []
        for i in range(2):
            field = np.load(cache / f"field-{s}-half{i}.npy", mmap_mode="r")
            half, _, _, _ = operator(field, rows, modes)
            halves.append(half[0])
        np.savez_compressed(
            name,
            halves=halves,
            groups=o[4:],
            counts=count[4:],
            checks=np.array(json.dumps(checks)),
        )
        print(
            "THINNING",
            snap,
            checks["particles"],
            checks["recombined_max_error_kms"],
            flush=True,
        )


def batch_moment(tables, w):
    X = tables[..., 1:]
    y = tables[..., :1]
    h = X.conj().swapaxes(-1, -2)
    b = np.linalg.solve((h @ X).real, (h @ y).real)[..., 0]
    return project(b, w)[0]


def measure(root, folder, output=None):
    res = root / "verification/results"
    design = json.loads((res / "common-joint.json").read_text())["design"]
    cache = folder / "survey"
    times = json.loads((cache / "epochs.json").read_text())
    keys = sorted(times, key=times.get)
    wt = archived_weight(design, np.array([times[s] for s in keys]))
    half = []
    groups = []
    counts = []
    info = []
    for snap in keys:
        with np.load(cache / f"thinning-{snap}.npz") as f:
            half.append(f["halves"])
            groups.append(f["groups"])
            counts.append(f["counts"])
            info.append(json.loads(str(f["checks"])))
    Bhalf = batch_moment(np.stack(half, axis=1), wt)
    groups = np.array(groups)
    counts = np.array(counts)

    def grouped(mask):
        numerator = np.einsum("bg,egmt,eg->bemt", mask, groups, counts, optimize=True)
        denom = mask @ counts.T
        return batch_moment(numerator / denom[:, :, None, None], wt)

    full = float(grouped(np.ones((1, 16)))[0])
    # The first group fixes a representative of each complementary pair.
    combos = list(itertools.combinations(range(1, 16), 7))
    half_difference = []
    for start in range(0, len(combos), 32):
        subset = combos[start : start + 32]
        mask = np.zeros((len(subset), 16))
        mask[:, 0] = 1
        for row, indices in zip(mask, subset):
            row[list(indices)] = 1
        half_difference.extend((grouped(mask) - grouped(1 - mask)) / 2)
    diff = np.array(half_difference)
    assert len(diff) == 6435
    result = dict(
        full_host_B=full,
        particle_half_B=Bhalf.tolist(),
        absolute_particle_half_difference_over_two=float(abs(np.diff(Bhalf)[0]) / 2),
        halo_partitions=len(diff),
        halo_half_difference_over_two_rms=float(np.sqrt(np.mean(diff**2))),
        halo_half_difference_over_two_absolute_quantiles=np.quantile(
            abs(diff), [0.5, 0.9, 0.95]
        ).tolist(),
        particle_groups_by_epoch=info,
        counts_by_epoch=counts.tolist(),
        target=design["required_external_sigma"],
        interpretation="Conditional thinning of one finite realisation. Random assignments are independent at each epoch. All 6,435 complementary partitions share the same 16 host groups. Their distribution is a sensitivity to the host catalogue, not 6,435 independent universes or an external covariance.",
    )
    (output or res / "sahyadri-thinning.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(
        "SAMPLING",
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("particle_groups_by_epoch", "counts_by_epoch")
            }
        ),
    )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--extract", type=Path)
    args = p.parse_args()
    if args.extract:
        extract(args.folder, args.extract)
    measure(args.root, args.folder)
