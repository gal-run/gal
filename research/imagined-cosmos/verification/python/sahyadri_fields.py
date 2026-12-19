"""Stream the published, position-sorted Sahyadri release into periodic velocity meshes."""

import argparse
import gzip
import json
from pathlib import Path
import shutil
import sys
import tempfile

import h5py
import numpy as np
from astropy.io import fits
from numba import njit

MESHES = (64, 96, 128)
BOX = 200.0


@njit(cache=True)
def deposit(grid, positions, velocities):
    """CIC onto periodic grid nodes. The four channels are mass and momentum."""
    n = grid.shape[0]
    for i in range(len(positions)):
        x, y, z = positions[i] * (n / BOX)
        ix, iy, iz = int(x), int(y), int(z)
        dx, dy, dz = x - ix, y - iy, z - iz
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    weight = (
                        (dx if a else 1 - dx)
                        * (dy if b else 1 - dy)
                        * (dz if c else 1 - dz)
                    )
                    row = grid[(ix + a) % n, (iy + b) % n, (iz + c) % n]
                    row[0] += weight
                    row[1] += weight * velocities[i, 0]
                    row[2] += weight * velocities[i, 1]
                    row[3] += weight * velocities[i, 2]


def particle_meshes(cache, snap, redshift, reader, split=False):
    sys.path.insert(0, str(reader / "scripts/post-process"))
    import compression12bit as codec

    prefix = f"comp_snapshot_{snap:03d}_subsample1_"
    grids = {n: np.zeros((n, n, n, 4)) for n in MESHES}
    if split:
        grids = {i: np.zeros((96, 96, 96, 4)) for i in range(2)}
        rng = np.random.default_rng(67139 + snap)
    populations = {i: 0 for i in grids}
    momenta = {i: np.zeros(3) for i in grids}
    records = {}
    with h5py.File(cache / (prefix + "positions.h5")) as pos, h5py.File(
        cache / (prefix + "velocities.h5")
    ) as vel:
        for key in (
            "Ndata",
            "Ngrid",
            "L",
            "subsamp_percent",
            "vmax",
            "byteorder",
            "little_endian",
        ):
            assert pos.attrs[key] == vel.attrs[key], key
        attrs = pos.attrs
        nc, total = int(attrs["Ngrid"]), int(attrs["Ndata"])
        assert (
            attrs["L"] == BOX
            and attrs["full_count_bit_depth"] == 12
            and attrs["little_endian"]
        )
        counts = pos["full_counts"]
        exceptional = pos["full_counts_overflow_indices"][:]
        extras = pos["full_counts_overflow_values"][:]
        assert len(np.unique(exceptional)) == len(exceptional)
        packed_pos, packed_vel = (
            pos["compressed_positions"],
            vel["compressed_velocities"],
        )
        offset = 0
        check = 0.0
        sample_sum = np.zeros(3)
        for first in range(0, nc**3, 1_000_000):
            last = min(first + 1_000_000, nc**3)
            num = codec.decompress_12bit(
                counts[first * 3 // 2 : last * 3 // 2],
                None,
                last - first,
                allow_negative=False,
                little_endian=True,
                input_dtype="integer",
            ).astype(np.int64)
            take = (exceptional >= first) & (exceptional < last)
            num[exceptional[take] - first] = extras[take]
            owner = np.repeat(np.arange(first, last, dtype=np.int32), num)
            stop = offset + len(owner)
            if stop == offset:
                continue
            base = np.column_stack((owner % nc, (owner // nc) % nc, owner // nc**2))
            local = packed_pos[offset:stop]
            xyz = (base + local.astype(float) / 255.0) * (BOX / nc)
            # Codec packs two rows into three bytes per component. A spatial slice
            # can start on an odd particle and must be trimmed after decoding.
            begin = offset - offset % 2
            end = stop + stop % 2
            raw = packed_vel[begin * 3 // 2 : end * 3 // 2]
            velocity = np.column_stack(
                [
                    codec.decompress_12bit(
                        raw[:, j],
                        float(attrs["vmax"]),
                        end - begin,
                        allow_negative=True,
                        little_endian=True,
                    )
                    for j in range(3)
                ]
            )[offset - begin : stop - begin]
            if first == 0:
                b = raw[:3].astype(np.int64)
                code = np.stack([b[0] + 256 * (b[1] % 16), b[1] // 16 + 16 * b[2]])
                independent = (code / 2047.0 - 1) * float(attrs["vmax"])
                check = float(np.max(abs(independent - velocity[:2])))
                assert check < 1e-3, check
                np.testing.assert_allclose(
                    xyz[:5],
                    np.array(
                        [[(k % nc), (k // nc) % nc, k // nc**2] for k in owner[:5]]
                    )
                    * BOX
                    / nc
                    + local[:5] * (BOX / nc / 255.0),
                    atol=1e-10,
                )
            # The authors' writer copies GADGET-4's raw Velocities dataset.
            # Peculiar km/s = stored velocity times sqrt(scale factor).
            velocity = np.ascontiguousarray(velocity / np.sqrt(1 + redshift))
            sample_sum += velocity.sum(axis=0)
            half = rng.integers(0, 2, size=len(xyz), dtype=np.int8) if split else None
            for key, g in grids.items():
                if split:
                    choose = half == key
                    deposit(g, xyz[choose], velocity[choose])
                    populations[key] += int(choose.sum())
                    momenta[key] += velocity[choose].sum(axis=0)
                else:
                    deposit(g, xyz, velocity)
            offset = stop
        assert (
            offset == total == packed_pos.shape[0]
            and packed_vel.shape[0] * 2 == 3 * total
        )
    closure = 0.0
    if split:
        reference = np.load(cache / f"field-{snap}-96.npy", mmap_mode="r")
        total_mass = grids[0][..., 0] + grids[1][..., 0]
        assert total_mass.min() > 0
        for dim in range(3):
            recombined = (grids[0][..., dim + 1] + grids[1][..., dim + 1]) / total_mass
            closure = max(closure, float(np.max(abs(recombined - reference[dim]))))
        assert closure < 1e-8, closure
    for key, g in grids.items():
        n = g.shape[0]
        label = f"half{key}" if split else str(n)
        mass = g[..., 0]
        np.testing.assert_allclose(
            mass.sum(), populations[key] if split else total, rtol=1e-12
        )
        np.testing.assert_allclose(
            g[..., 1:].sum(axis=(0, 1, 2)),
            momenta[key] if split else sample_sum,
            rtol=1e-9,
            atol=0.05,
        )
        occupied = mass > 0
        field = np.moveaxis(g[..., 1:], -1, 0) / np.where(occupied, mass, 1)
        empty = int((~occupied).sum())
        while not np.all(occupied):
            neighbors = sum(
                np.roll(occupied.astype(int), s, a) for a in range(3) for s in (-1, 1)
            )
            fill = (~occupied) & (neighbors > 0)
            assert np.any(fill)
            for f in field:
                sums = sum(
                    np.roll(f * occupied, s, a) for a in range(3) for s in (-1, 1)
                )
                f[fill] = sums[fill] / neighbors[fill]
            occupied[fill] = True
        np.save(cache / f"field-{snap}-{label}.npy", field)
        records[label] = {
            "empty_before_periodic_fill": empty,
            "fraction_empty": empty / n**3,
        }
    if split:
        return dict(
            particles=[populations[i] for i in (0, 1)],
            recombined_max_error_kms=closure,
            meshes=records,
        )
    return dict(
        snapshot=snap,
        redshift=redshift,
        particles=total,
        velocity_decode_check_kms=check,
        meshes=records,
    )


def extract_haloes(cache, snap):
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        name = Path(tmp) / "halos.fits"
        with gzip.open(cache / f"out_{snap}_basic.fits.gz", "rb") as stream, name.open(
            "wb"
        ) as dest:
            shutil.copyfileobj(stream, dest, length=4 * 1024 * 1024)
        chunks = []
        with fits.open(name, memmap=True) as f:
            table = f[1].data
            names = {n.lower(): n for n in table.names}
            for start in range(0, len(table), 200_000):
                sub = table[start : start + 200_000]
                mass = sub[names["mvir"]]
                peak = sub[names["mpeak"]]
                hi = 1e12
                keep = ((mass >= hi / 2) & (mass < hi)) | (
                    (peak >= hi / 2) & (peak < hi)
                )
                cols = ["x", "y", "z", "vx", "vy", "vz", "mvir", "mpeak", "pid"]
                # Keep membership, avoiding any lossy conversion of catalogue IDs.
                rows = [sub[names[k]][keep] for k in cols[:-1]] + [
                    sub[names["pid"]][keep] == -1
                ]
                chunks.append(np.column_stack(rows).astype(float))
            count = len(table)
        data = np.vstack(chunks)
        assert np.isfinite(data).all() and np.all(
            (data[:, :3] >= 0) & (data[:, :3] <= BOX)
        )
        np.savez_compressed(cache / f"haloes-{snap}.npz", tracers=data)
        return count, len(data)


def run(cache, reader):
    epochs = json.loads((cache / "epochs.json").read_text())
    for key, redshift in epochs.items():
        snap = int(key)
        marker = cache / f"fields-{snap}.json"
        if marker.exists():
            continue
        record = particle_meshes(cache, snap, redshift, reader)
        record["total_haloes"], record["selected_union"] = extract_haloes(cache, snap)
        marker.write_text(json.dumps(record, indent=2) + "\n")
        print("MESH", snap, json.dumps(record), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("reader", type=Path)
    args = parser.parse_args()
    run(args.cache, args.reader)
