"""Count alias null directions for ideal regularly spaced velocity samples in the FLAMINGO cube."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path

import numpy as np


def aliases(L, cutoff, stride=32):
    limit = int(np.ceil(cutoff*L/(2*np.pi)))
    axis = np.arange(-limit, limit+1)
    xyz = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), axis=-1).reshape(-1,3)
    n = np.linalg.norm(xyz, axis=1)
    xyz = xyz[(n > 0) & (2*np.pi*n/L <= cutoff)]
    residue = np.ravel_multi_index((xyz % stride).T, (stride,)*3)
    order = np.argsort(residue, kind="stable")
    vectors = xyz[order]
    lengths = np.bincount(residue, minlength=stride**3)
    edges = np.r_[0, lengths.cumsum()]
    quotient = vectors // stride
    unit = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    output = {}
    for size in range(1,lengths.max()+1):
        starts = edges[:-1][lengths == size]
        if len(starts) == 0:
            continue
        indices = starts[:,None] + np.arange(size)[None,:]
        output[size] = (unit[indices], quotient[indices])
    return len(xyz), output


def measure(groups, shifts):
    zeros = 0
    near = 0
    worst = 1.
    spectrum = []
    for size,(v, parity) in groups.items():
        phase = 1 - 2 * (np.einsum("gsi,ai->gas",parity,shifts) % 2)
        matrix = np.einsum("gas,gsi->gais", phase, v).reshape(len(v), 3*len(shifts), size)
        singular = np.linalg.svd(matrix, compute_uv=False)
        relative = singular / singular[:,:1]
        measure = np.sum(relative > 1e-12, axis=1)
        zeros += int(np.sum(size - measure))
        near += int(np.count_nonzero((relative > 1e-12) & (relative < .05)))
        worst = min(worst,float(relative[relative > 1e-12].min()))
        spectrum.append(relative[relative > 1e-12])
    return dict(null_modes=zeros, below_point_zero_five_and_nonzero=near, minimum_nonzero_relative_singular_value=worst,
                nonzero_relative_singular_value_percentiles=np.percentile(np.concatenate(spectrum),[1,5,50]).tolist())


def analyze(L, cut):
    # Arrays are in native-cell spacings. The second split can use a translated
    # copy of each proposed pattern, whose singular values are identical.
    design = {
        "one_coset": [[0,0,0]],
        "two_cosets_axial": [[0,0,0],[1,0,0]],
        "two_cosets_diagonal": [[0,0,0],[1,1,1]],
        "four_cosets_parity": [[0,0,0],[1,1,0],[1,0,1],[0,1,1]],
        "four_cosets_corner": [[0,0,0],[1,0,0],[0,1,0],[0,0,1]],
    }
    results = {}
    for key, edge in (("necessary_forecast_cutoff",cut), ("full_science_cutoff",.10)):
        count, grouped = aliases(L, edge)
        results[key] = dict(kmax_hmpc_inverse=edge, real_longitudinal_modes=count, designs={})
        locations = tuple(product((0,1),repeat=3))
        for name, shifts in design.items():
            q = measure(grouped,np.asarray(shifts))
            q.update(sites_per_split=32**3*len(shifts), shifts_native_cells=shifts)
            results[key]["designs"][name] = q
        candidates = []
        for chosen in combinations(locations[1:],3):
            pair = ((locations[0], *chosen), tuple(s for s in locations if s not in chosen and s != locations[0]))
            sides = [measure(grouped,np.asarray(s)) for s in pair]
            dims = [r["null_modes"] for r in sides]
            near = [r["below_point_zero_five_and_nonzero"] for r in sides]
            candidates.append(((max(dims),sum(dims),max(near),sum(near)),pair,sides))
        score, pair, sides = min(candidates,key=lambda row:row[0])
        results[key]["best_complementary_four_cosets"] = dict(
            patterns=pair, sites_per_split=32**3*4, splits=sides, tested_complementary_pairs=len(candidates))
    return dict(box_hmpc=L, results=results, interpretation="Idealized rank from native-cell centers, point velocities and a band-limited periodic potential. Measured particle centroids, aperture smoothing, halo selection and out-of-band power can change the numerical transfer. This is a design calculation.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rank",type=Path)
    p.add_argument("output",type=Path)
    a = p.parse_args()
    r = json.loads(a.rank.read_text())
    r = analyze(r["box_hmpc"],r["necessary_cutoff_for_forecast_D3"]["required_minimum_k_hmpc_inverse"])
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print("ALIAS_DESIGN",json.dumps(r,separators=(",",":")),flush=True)
