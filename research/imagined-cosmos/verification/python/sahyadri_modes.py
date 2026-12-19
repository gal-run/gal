"""Measure tracer and matter responses at the identical catalogue positions and wavevectors."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from sahyadri_fields import BOX, MESHES

SAMPLES = ("hosts", "all", "subhaloes", "peak_all")
KMIN, KMAX = 0.03, 0.10


def lattice_modes():
    bound = int(np.ceil(KMAX * BOX / (2 * np.pi)))
    modes = []
    for x in range(-bound, bound + 1):
        for y in range(-bound, bound + 1):
            for z in range(-bound, bound + 1):
                index = (x, y, z)
                # Exactly one representative of the conjugate pair.
                if (
                    index > (0, 0, 0)
                    and KMIN <= np.linalg.norm(index) * 2 * np.pi / BOX <= KMAX
                ):
                    modes.append(index)
    return np.asarray(modes)


def periodic_sample(field, xyz):
    return np.stack(
        [
            map_coordinates(
                grid,
                (xyz * (grid.shape[0] / BOX)).T,
                order=1,
                mode="grid-wrap",
                prefilter=False,
            )
            for grid in field
        ],
        axis=1,
    )


def manual_sample(grid, point):
    position = point * (grid.shape[0] / BOX)
    integer = np.floor(position).astype(int)
    delta = position - integer
    value = 0.0
    for corner in np.ndindex(2, 2, 2):
        weight = np.prod(np.where(corner, delta, 1 - delta))
        value += weight * grid[tuple((integer + corner) % len(grid))]
    return value


def operator(field, rows, modes, extra_masks=()):
    n = field.shape[-1]
    xyz = rows[:, :3]
    real = rows[:, 3:6]
    reference = periodic_sample(field, xyz)
    grid_check = max(
        abs(manual_sample(field[0], x) - v) for x, v in zip(xyz[:32], reference[:32, 0])
    )
    assert grid_check < 2e-10
    axis = np.fft.fftfreq(n) * n
    square = (
        axis[:, None, None] ** 2
        + axis[None, :, None] ** 2
        + (np.fft.rfftfreq(n) * n)[None, None, :] ** 2
    ) * (2 * np.pi / BOX) ** 2
    band = (square >= KMIN**2) & (square <= KMAX**2)
    X = np.zeros((len(rows), 3, 3))
    for dim, grid in enumerate(field):
        spectrum = np.fft.rfftn(grid)
        for order in range(3):
            filtered = np.fft.irfftn(
                spectrum * band * (square / KMAX**2) ** order,
                s=grid.shape,
                axes=(0, 1, 2),
            )
            X[:, order, dim] = periodic_sample(filtered[None], xyz)[:, 0]
    phases = np.zeros(len(modes), complex)
    k_hat = modes / np.linalg.norm(modes, axis=1)[:, None]
    for dim in range(3):
        spec = np.fft.fftn(field[dim])
        phases += k_hat[:, dim] * spec[tuple(modes.T)] / n**3
    inside = (rows[:, 6] >= 5e11) & (rows[:, 6] < 1e12)
    peak = (rows[:, 7] >= 5e11) & (rows[:, 7] < 1e12)
    host = rows[:, 8].astype(bool)
    masks = [inside & host, inside, inside & ~host, peak, *extra_masks]
    assert np.all(masks[1] == (masks[0] | masks[2]))
    # Catalogue Fourier transform of v_h-u, then the three equally sampled response templates.
    counts = np.array([m.sum() for m in masks])
    assert counts.min() > 3
    q = np.concatenate([(real - reference)[:, None, :], X], axis=1)
    # Real-space positive and null controls follow the complete Fourier path at real positions.
    controls = np.array([0.018, -0.036, 0.022])
    y_test = reference + np.einsum("pjd,j->pd", X, controls)
    q = np.concatenate(
        [q, (y_test - reference)[:, None, :], (reference - reference)[:, None, :]],
        axis=1,
    )
    sums = np.zeros((len(masks), len(modes), q.shape[1], 3), complex)
    for start in range(0, len(rows), 4096):
        section = slice(start, start + 4096)
        ex = np.exp((-2j * np.pi / BOX) * (modes @ xyz[section].T))
        batch = q[section]
        for a, mask in enumerate(masks):
            chosen = mask[section]
            if np.any(chosen):
                flat = batch[chosen].reshape(chosen.sum(), -1)
                sums[a] += (ex[:, chosen] @ flat).reshape(len(modes), q.shape[1], 3)
    obs = np.einsum("smtd,md->smt", sums, k_hat) / counts[:, None, None]
    # An independent direct sum uses real trigonometric functions, recomputes the
    # longitudinal contraction before summing, and checks a mixed-sign wavevector.
    m = len(modes) // 2
    angle = (2 * np.pi / BOX) * (xyz[masks[0]] @ modes[m])
    v = (real - reference)[masks[0]] @ k_hat[m]
    independent = np.mean(v * np.cos(angle)) - 1j * np.mean(v * np.sin(angle))
    check = abs(independent - obs[0, m, 0])
    assert check < 1e-9
    for table in obs:
        cols = np.concatenate([table[:, 1:4].real, table[:, 1:4].imag])
        fy = lambda v: np.r_[v.real, v.imag]
        cal = np.linalg.lstsq(cols, fy(table[:, 4]), rcond=None)[0]
        np.testing.assert_allclose(cal, controls, atol=4e-12, rtol=0)
        np.testing.assert_array_equal(table[:, 5], np.zeros(len(modes)))
    return (
        obs[:, :, :4],
        counts,
        phases,
        dict(
            interpolation_kms=float(grid_check),
            complex_mode_kms=float(check),
            injected_coefficients=controls.tolist(),
        ),
    )


def run(cache):
    modes = lattice_modes()
    for key in json.loads((cache / "epochs.json").read_text()):
        snap = int(key)
        rows = np.load(cache / f"haloes-{snap}.npz")["tracers"]
        for n in MESHES:
            name = cache / f"modes-{snap}-{n}.npz"
            if name.is_file():
                continue
            field = np.load(cache / f"field-{snap}-{n}.npy", mmap_mode="r")
            response, counts, phases, checks = operator(field, rows, modes)
            np.savez_compressed(
                name,
                modes=modes,
                measurements=response,
                counts=counts,
                matter=phases,
                checks=np.array(json.dumps(checks)),
            )
            print("MODES", snap, n, len(modes), counts.tolist(), checks, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    run(parser.parse_args().cache)
