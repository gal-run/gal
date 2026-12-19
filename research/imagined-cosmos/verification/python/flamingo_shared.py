"""Measure hydro-minus-gravity halo motion at common halo sites."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from flamingo_modes import (
    cic,
    divide_and_fill,
    lattice,
    longitudinal,
    make_templates,
    matter_grids,
    spectrum,
)
from flamingo_fit import quadrants
from sahyadri_projection import fit_epoch, jackknife

MASS_EDGES = (5e11, 1e12, 2e12)
DMO, HYDRO = "L1_m9_DMO", "L1_m9"


def catalogue(root, run, snap):
    with np.load(root / f"{run}-{snap}-haloes.npz", allow_pickle=False) as data:
        return data["tracer"]


def match(dmo, hydro, L):
    px = dmo[:, :3] % L
    qx = hydro[:, :3] % L
    tree1 = cKDTree(px, boxsize=L)
    tree2 = cKDTree(qx, boxsize=L)
    distance, j = tree2.query(px, distance_upper_bound=0.20, workers=2)
    a = np.flatnonzero(np.isfinite(distance))
    b = j[a]
    _, returned = tree1.query(qx[b], distance_upper_bound=0.20, workers=2)
    mutual = returned == a
    a, b = a[mutual], b[mutual]
    ratio = hydro[b, 6] / dmo[a, 6]
    mask = (ratio >= 0.5) & (ratio <= 2.0)
    assert len(np.unique(b[mask])) == int(mask.sum())
    return a[mask], b[mask], distance[a[mask]]


def reduce_modes(values, x, field, modes, L):
    n = field.shape[0]
    spectra = []
    for component in range(4):
        g = np.zeros((n, n, n, 3))
        cic(g, np.ascontiguousarray(values[:, component]), x, L)
        spectra.append(longitudinal(spectrum(g, modes), modes) / len(x))
    return np.stack(spectra, axis=1)


def project(response, group):
    def fit(t):
        return float(fit_epoch(t)[0].sum())

    v = fit(response)
    samples = np.array([fit(response[group != j]) for j in np.unique(group)])
    return v, samples


def extract(folder, snap):
    output = folder / f"shared-{snap}.npz"
    if output.exists():
        return
    info = json.loads((folder / f"{DMO}-{snap}-acquisition.json").read_text())
    L = info["box_hmpc"]
    dmo, hydro = [catalogue(folder, n, snap) for n in (DMO, HYDRO)]
    a, b, dist = match(dmo, hydro, L)
    x = dmo[a, :3] % L
    v = hydro[b, 3:6] - dmo[a, 3:6]
    modes = lattice(L)
    results = {}
    counts = {}
    direct = {}
    for n in (96, 128):
        grid = matter_grids(folder, f"{DMO}-{snap}", n).sum(axis=0)
        field, _ = divide_and_fill(grid)
        values = make_templates(field, x, L)
        values[:, 0, :] = v
        for radius in (0.10, 0.20):
            for j, (low, high) in enumerate(zip(MASS_EDGES[:-1], MASS_EDGES[1:])):
                select = (dmo[a, 6] >= low) & (dmo[a, 6] < high) & (dist <= radius)
                key = f"mesh_{n}_radius_{radius:.2f}_mass_{j}"
                assert select.sum() > 80
                rows = values[select]
                position = x[select]
                response = reduce_modes(rows, position, field, modes, L)
                # Swapping the matched catalogue velocities reverses the score.
                if n == 96 and radius == 0.20:
                    alt = rows.copy()
                    alt[:, 0] *= -1
                    reverse = reduce_modes(alt, position, field, modes, L)
                    np.testing.assert_allclose(
                        reverse[:, 0], -response[:, 0], atol=1e-12
                    )
                    np.testing.assert_array_equal(reverse[:, 1:], response[:, 1:])
                results[key] = response
                # This direct cross-transfer uses matched halo velocities alone.
                # The numerator and denominator share the same catalogue window.
                g = np.zeros((n, n, n, 3))
                cic(g, dmo[a[select], 3:6].copy(), position, L)
                reference = longitudinal(spectrum(g, modes), modes) / len(position)
                direct[key] = np.column_stack((response[:, 0], reference))
                counts[key] = {
                    "matched": int(select.sum()),
                    "eligible_dmo": int(
                        np.sum((dmo[:, 6] >= low) & (dmo[:, 6] < high))
                    ),
                    "median_distance_hmpc": float(np.median(dist[select])),
                    "median_delta_speed_kms": float(
                        np.median(np.linalg.norm(v[select], axis=1))
                    ),
                }
    np.savez_compressed(
        output,
        modes=modes,
        k=np.linalg.norm(modes, axis=1) * 2 * np.pi / L,
        **results,
        **{"direct_" + k: v for k, v in direct.items()},
    )
    (folder / f"shared-{snap}-matches.json").write_text(
        json.dumps(counts, indent=2) + "\n"
    )
    print(
        "MATCHES",
        snap,
        counts["mesh_96_radius_0.20_mass_0"],
        counts["mesh_96_radius_0.20_mass_1"],
        flush=True,
    )


def run(folder, output):
    results = {}
    for path in sorted(folder.glob("shared-*.npz")):
        snap = path.stem.rsplit("-", 1)[-1]
        tables = np.load(path, allow_pickle=False)
        group = quadrants(tables["modes"])
        states = {
            k: project(tables[k], group) for k in tables.files if k.startswith("mesh_")
        }
        counts = json.loads((folder / f"shared-{snap}-matches.json").read_text())
        d = dict(
            results={
                k: dict(delta_b_at_k_0p10=v, sigma=jackknife(u), **counts[k])
                for k, (v, u) in states.items()
            }
        )
        d["mesh_and_radius_changes"] = {}
        d["halo_momentum_cross_transfer"] = {}
        for key in states:
            raw = tables["direct_" + key]
            k = tables["k"]
            bands = []
            for lo, hi in zip((0.03, 0.05, 0.07, 0.085), (0.05, 0.07, 0.085, 0.10)):
                keep = (k >= lo) & (k < hi)

                def cross(mask):
                    y = raw[mask, 1]
                    return float(np.vdot(y, raw[mask, 0]).real / np.vdot(y, y).real)

                cen = cross(keep)
                trial = [cross(keep & (group != p)) for p in np.unique(group)]
                bands.append(
                    dict(
                        k_range=[lo, hi],
                        mode_pairs=int(keep.sum()),
                        delta=cen,
                        sigma=jackknife(trial),
                    )
                )
            d["halo_momentum_cross_transfer"][key] = bands
        for j in range(2):
            base, base_j = states[f"mesh_96_radius_0.20_mass_{j}"]
            for alt in (
                f"mesh_128_radius_0.20_mass_{j}",
                f"mesh_96_radius_0.10_mass_{j}",
            ):
                value, trial = states[alt]
                d["mesh_and_radius_changes"][alt] = dict(
                    change=value - base, sigma=jackknife(trial - base_j)
                )
        with path.open("rb") as stream:
            d["input_sha256"] = file_digest(stream, "sha256").hexdigest()
        results[snap] = d
        print(
            "SHARED",
            snap,
            d["results"]["mesh_96_radius_0.20_mass_0"],
            d["mesh_and_radius_changes"],
        )
    output.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--extract", type=int, nargs="+")
    a = p.parse_args()
    for s in a.extract or ():
        extract(a.folder, s)
    run(a.folder, a.output)
