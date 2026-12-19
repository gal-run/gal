"""Reduce streamed FLAMINGO fields to common-volume longitudinal velocity modes."""

import argparse
import json
from pathlib import Path

import numpy as np
from numba import njit
from scipy.ndimage import map_coordinates

MESHES = (96, 128)
LIMITS = ((5e11, 1e12), (1e12, 2e12))
KMIN, KMAX = 0.03, 0.10


@njit(cache=True)
def cic(grid, payload, positions, L):
    n = grid.shape[0]
    for row in range(len(positions)):
        x, y, z = positions[row] * (n / L)
        ix, iy, iz = int(x), int(y), int(z)
        dx, dy, dz = x - ix, y - iy, z - iz
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    f = (
                        (dx if a else 1 - dx)
                        * (dy if b else 1 - dy)
                        * (dz if c else 1 - dz)
                    )
                    g = grid[(ix + a) % n, (iy + b) % n, (iz + c) % n]
                    for dim in range(g.size):
                        g[dim] += f * payload[row, dim]


def lattice(L):
    n = int(KMAX * L / (2 * np.pi)) + 1
    x, y, z = np.mgrid[-n : n + 1, -n : n + 1, -n : n + 1]
    xyz = np.stack((x, y, z), axis=-1).reshape(-1, 3)
    k = np.linalg.norm(xyz, axis=1) * 2 * np.pi / L
    unique = (xyz[:, 0] > 0) | (
        (xyz[:, 0] == 0) & ((xyz[:, 1] > 0) | ((xyz[:, 1] == 0) & (xyz[:, 2] > 0)))
    )
    return xyz[unique & (k >= KMIN) & (k <= KMAX)]


def spectrum(dense, modes):
    return np.fft.fftn(dense, axes=(0, 1, 2))[tuple(modes.T)]


def longitudinal(spectrum, modes):
    unit = modes / np.linalg.norm(modes, axis=1)[:, None]
    return np.einsum("mi,mi->m", spectrum, unit)


def matter_grids(folder, key, n):
    # Split the interleaved index strata, so each half samples the entire box.
    info = json.loads((folder / (key + "-acquisition.json")).read_text())
    L = info["box_hmpc"]
    grids = np.zeros((2, n, n, n, 4))
    counts = np.zeros(2, dtype=np.int64)
    for name in sorted((folder / (key + "-chunks")).glob("part-*.npz")):
        with np.load(name) as p:
            x = p["x"]
            v = p["v"]
            xyz = x.reshape(-1, info["particles_per_block"], 3)
            values = v.reshape(xyz.shape)
        for part in (0, 1):
            xx = xyz[part::2].reshape(-1, 3)
            vv = values[part::2].reshape(-1, 3)
            mass = np.ones((len(xx), 4))
            mass[:, 1:] = vv
            cic(grids[part], mass, xx, L)
            counts[part] += len(xx)
    np.testing.assert_allclose(grids[..., 0].sum(axis=(1, 2, 3)), counts, rtol=1e-12)
    assert counts.sum() == info["particle_rows"]
    return grids


def divide_and_fill(grid):
    mass = grid[..., 0]
    good = mass > 0
    v = grid[..., 1:] / np.where(good, mass, 1.0)[..., None]
    empty = float((~good).mean())
    while not np.all(good):
        count = sum(
            np.roll(good.astype(np.int8), s, a) for s in (-1, 1) for a in range(3)
        )
        update = (~good) & (count > 0)
        assert update.any()
        summed = sum(
            np.roll(v * good[..., None], s, a) for s in (-1, 1) for a in range(3)
        )
        v[update] = summed[update] / count[update, None]
        good = good | update
    return v, empty


def make_templates(velocity, x, L):
    n = velocity.shape[0]
    gridpos = (x * n / L).T
    q = 2 * np.pi * np.fft.fftfreq(n) * n / L
    qr = 2 * np.pi * np.fft.rfftfreq(n) * n / L
    ksq = q[:, None, None] ** 2 + q[None, :, None] ** 2 + qr[None, None, :] ** 2
    accept = (ksq >= KMIN**2) & (ksq <= KMAX**2)
    payload = np.empty((len(x), 4, 3))
    for i in range(3):
        v = velocity[..., i]
        spec = np.fft.rfftn(v)
        payload[:, 0, i] = map_coordinates(
            v, gridpos, order=1, mode="grid-wrap", prefilter=False
        )
        for j in range(3):
            tmp = np.fft.irfftn(
                spec * accept * (ksq / KMAX**2) ** j, s=v.shape, axes=(0, 1, 2)
            )
            payload[:, j + 1, i] = map_coordinates(
                tmp, gridpos, order=1, mode="grid-wrap", prefilter=False
            )
    return payload


def measure(field, rows, L, modes):
    xyz = rows[:, :3] % L
    n = field.shape[0]
    xx = make_templates(field, xyz, L)
    xx[:, 0] = rows[:, 3:6] - xx[:, 0]
    matter = longitudinal(spectrum(field, modes) / n**3, modes)
    results = []
    controls = []
    for low, high in LIMITS:
        select = (rows[:, 6] >= low) & (rows[:, 6] < high)
        px = xyz[select]
        payload = xx[select]
        native = []
        assert len(px) > 80
        for channel in range(4):
            grid = np.zeros((n, n, n, 3))
            cic(grid, payload[:, channel, :].copy(), px, L)
            native.append(longitudinal(spectrum(grid, modes), modes) / len(px))
        data = np.array(native).T
        # Direct DFT at one low and one high k quantifies the finite-mesh operator.
        errors = []
        coeff = np.array([0.018, -0.036, 0.022])
        injected = np.einsum("pjd,j->pd", payload[:, 1:], coeff)
        control = np.zeros((n, n, n, 3))
        cic(control, injected, px, L)
        got = longitudinal(spectrum(control, modes), modes) / len(px)
        np.testing.assert_allclose(got, data[:, 1:] @ coeff, atol=2e-11, rtol=1e-9)
        for t in (
            np.argmin(np.linalg.norm(modes, axis=1)),
            np.argmax(np.linalg.norm(modes, axis=1)),
        ):
            angle = -2j * np.pi * (px @ modes[t]) / L
            unit = modes[t] / np.linalg.norm(modes[t])
            direct = np.exp(angle) @ (payload[:, 0] @ unit) / len(px)
            errors.append(
                dict(
                    wavenumber=float(np.linalg.norm(modes[t]) * 2 * np.pi / L),
                    complex_difference_kms=float(abs(data[t, 0] - direct)),
                    exact_amplitude_kms=float(abs(direct)),
                )
            )
        results.append(data)
        controls.append(
            dict(
                count=len(px),
                particle_count_percentiles=np.percentile(
                    rows[select, 7], [5, 50, 95]
                ).tolist(),
                injection_max_error_kms=float(np.max(abs(got - data[:, 1:] @ coeff))),
                df_checks=errors,
            )
        )
    return np.stack(results), matter, controls


def run(folder, run, snap):
    key = f"{run}-{snap}"
    output = folder / (key + "-modes.npz")
    if output.exists():
        return
    source = json.loads((folder / (key + "-acquisition.json")).read_text())
    L = source["box_hmpc"]
    modes = lattice(L)
    with np.load(folder / (key + "-haloes.npz"), allow_pickle=False) as f:
        rows = f["tracer"]
    rec = {}
    all_data = {}
    for n in MESHES:
        grids = matter_grids(folder, key, n)
        pieces = [("full", grids.sum(axis=0))]
        if n == 96:
            pieces += list(zip(("first", "second"), grids))
        for label, grid in pieces:
            field, occupancy = divide_and_fill(grid)
            data, matter, checks = measure(field, rows, L, modes)
            rec[f"{n}-{label}"] = dict(empty_cell_fraction=occupancy, samples=checks)
            all_data[f"data_{n}_{label}"] = data
            all_data[f"matter_{n}_{label}"] = matter
    np.savez_compressed(output, modes=modes, redshift=source["redshift"], **all_data)
    (folder / (key + "-measure.json")).write_text(
        json.dumps(dict(mode_pairs=len(modes), checks=rec, source=source), indent=2)
        + "\n"
    )
    print(
        "FLAMINGO_MODES",
        key,
        len(modes),
        rec["96-full"]["empty_cell_fraction"],
        [u["count"] for u in rec["96-full"]["samples"]],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("run")
    p.add_argument("snapshot", type=int)
    a = p.parse_args()
    run(a.folder, a.run, a.snapshot)
