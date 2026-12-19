"""Demonstrate how spatially clustered reads alter a velocity field at fixed particle count."""

import argparse
import json
from pathlib import Path
import sys

import h5py
import numpy as np

from flamingo_modes import divide_and_fill
from sahyadri_fields import BOX, deposit
from sahyadri_modes import lattice_modes, operator
from sahyadri_projection import fit_epoch, jackknife

SNAP = 25
SEEDS = (41072, 41073, 41074)
BLOCKS = 4096
WIDTH = 1024
N = 96


def selections(total):
    s = {}
    edges = np.linspace(0, total, BLOCKS + 1, dtype=np.int64)
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        uniform = np.sort(rng.choice(total, BLOCKS * WIDTH, replace=False))
        start = rng.integers(edges[:-1], edges[1:] - WIDTH + 1)
        block = (start[:, None] + np.arange(WIDTH)).ravel()
        s[seed, "uniform"] = uniform
        s[seed, "blocks"] = block
    for indices in s.values():
        assert len(indices) == BLOCKS * WIDTH and np.min(np.diff(indices)) > 0
    return s


def subset_grids(survey, reader, redshift):
    sys.path.insert(0, str(reader / "scripts/post-process"))
    from compression12bit import decompress_12bit

    prefix = f"comp_snapshot_{SNAP:03d}_subsample1_"
    with h5py.File(survey / (prefix + "positions.h5")) as pos, h5py.File(
        survey / (prefix + "velocities.h5")
    ) as vel:
        nc, total = int(pos.attrs["Ngrid"]), int(pos.attrs["Ndata"])
        assert pos.attrs["L"] == BOX and pos.attrs["little_endian"] and nc % 2 == 0
        picks = selections(total)
        grid = {key: np.zeros((N, N, N, 4)) for key in picks}
        counts = pos["full_counts"]
        overflow = pos["full_counts_overflow_indices"][:]
        overflow_values = pos["full_counts_overflow_values"][:]
        packed_pos, packed_vel = (
            pos["compressed_positions"],
            vel["compressed_velocities"],
        )
        offset = 0
        for start in range(0, nc**3, 1_000_000):
            stop = min(start + 1_000_000, nc**3)
            ctr = decompress_12bit(
                counts[start * 3 // 2 : stop * 3 // 2],
                None,
                stop - start,
                allow_negative=False,
                input_dtype="integer",
            ).astype(np.int64)
            mask = (overflow >= start) & (overflow < stop)
            ctr[overflow[mask] - start] = overflow_values[mask]
            rows = np.repeat(np.arange(start, stop, dtype=np.int32), ctr)
            end = offset + len(rows)
            if end == offset:
                continue
            xyz = np.column_stack((rows % nc, (rows // nc) % nc, rows // nc**2))
            pts = (xyz + packed_pos[offset:end].astype(float) / 255) * (BOX / nc)
            begin = offset - offset % 2
            edge = end + end % 2
            raw = packed_vel[begin * 3 // 2 : edge * 3 // 2]
            vv = np.column_stack(
                [
                    decompress_12bit(
                        raw[:, i],
                        float(pos.attrs["vmax"]),
                        edge - begin,
                        allow_negative=True,
                    )
                    for i in range(3)
                ]
            )
            vv = vv[offset - begin : end - begin] / np.sqrt(1 + redshift)
            for name, indices in picks.items():
                lo, hi = np.searchsorted(indices, [offset, end])
                t = indices[lo:hi] - offset
                deposit(grid[name], pts[t], vv[t])
            offset = end
        assert offset == total
        for x in grid.values():
            np.testing.assert_allclose(x[..., 0].sum(), BLOCKS * WIDTH, rtol=1e-13)
        return grid


def fit(t):
    beta, _ = fit_epoch(t)
    assert 1 + beta.sum() > 0
    return float(np.log1p(beta.sum()))


def extract(root, survey, reader):
    redshift = json.loads((survey / "epochs.json").read_text())[str(SNAP)]
    with np.load(survey / f"haloes-{SNAP}.npz", allow_pickle=False) as f:
        tracers = f["tracers"]
    full = np.load(survey / f"field-{SNAP}-96.npy")
    modes = lattice_modes()
    design = {}
    baseline, c, a, tests = operator(full, tracers, modes)
    occupancy = {}
    phases = {"full": a}
    design["full"] = baseline[0]
    for (seed, name), g in subset_grids(survey, reader, redshift).items():
        field, empty = divide_and_fill(g)
        fitted, counts, matter, _ = operator(np.moveaxis(field, -1, 0), tracers, modes)
        np.testing.assert_array_equal(counts, c)
        label = f"{name}-{seed}"
        design[label] = fitted[0]
        phases[label] = matter
        occupancy[label] = empty
    asset = root / "sampling-control.npz"
    np.savez_compressed(
        asset,
        redshift=redshift,
        modes=modes,
        labels=np.array(list(design)),
        measurements=np.stack(list(design.values())),
        matter=np.stack(list(phases.values())),
        empty=np.array([occupancy.get(label, 0.0) for label in design]),
    )
    return asset


def run(asset, output):
    with np.load(asset, allow_pickle=False) as r:
        labels = r["labels"]
        values = r["measurements"]
        phase = r["matter"]
        empty = r["empty"]
        z = float(r["redshift"])
    samples = []
    for label, v, m, void in zip(labels, values, phase, empty):
        b = fit(v)
        ref = fit(values[0])
        if label == "full":
            continue
        coherence = (
            np.vdot(m, phase[0]).real / np.linalg.norm(m) / np.linalg.norm(phase[0])
        )
        leave = []
        for i in range(len(v)):
            keep = np.arange(len(v)) != i
            leave.append(fit(v[keep]) - fit(values[0][keep]))
        samples.append(
            dict(
                case=str(label),
                empty_fraction=float(void),
                coherence=float(coherence),
                delta_log_velocity_at_k_0p10=b - ref,
                internal_mode_error=jackknife(leave),
            )
        )
    data = dict(
        samples=samples,
        particles_each=BLOCKS * WIDTH,
        fiducial_redshift=z,
        reference_log_velocity=fit(values[0]),
        interpretation="The particle counts are identical and halo positions and velocities are fixed. Uniform bytes are used to sample particle rows across the file. Blocks reproduce the selection method used in the FLAMINGO pilot. Random draws share one snapshot.",
    )
    output.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print("PARTICLE_SAMPLING", json.dumps(data))
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("asset_directory", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--raw", type=Path)
    p.add_argument("--reader", type=Path)
    a = p.parse_args()
    if a.raw:
        extract(a.asset_directory, a.raw, a.reader)
    run(a.asset_directory / "sampling-control.npz", a.output)
