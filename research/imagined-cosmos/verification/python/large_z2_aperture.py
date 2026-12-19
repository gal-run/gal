"""Compare nested block widths at fixed particle sites in the real FLAMINGO field."""
import argparse
import json
from pathlib import Path

import numpy as np

from flamingo_modes import lattice, longitudinal, spectrum
from large_z2_modes import reconstruct


WIDTHS = (16, 64, 256)
BANDS = (.03, .05, .07, .085, .10)


def summarize(directory, round_pairs):
    raw = np.load(directory / "matter-plan.npz", allow_pickle=False)
    L = float(raw["box"])
    center = raw["cells"]
    sites = {width: [[], []] for width in WIDTHS}
    for p in range(2*round_pairs):
        file = directory / f"matter-{p:02d}.json"
        record = json.loads(file.read_text())
        for item in record["files"]:
            with np.load(directory / item["file"], allow_pickle=False) as data:
                x = data["positions"]
                u = data["velocities"]
                j = data["cell_id"]
            off = (x - center[j,None] + L/2) % L - L/2
            for width in WIDTHS:
                subsample = off[:,:width]
                shift = subsample.mean(axis=1)
                radius = np.linalg.norm(subsample - shift[:,None],axis=2).max(axis=1)
                velocity = u[:,:width].mean(axis=1,dtype=float)
                sites[width][p%2].append(((center[j] + shift) % L, velocity, j, radius))
    wave = lattice(L)
    k = 2 * np.pi * np.linalg.norm(wave,axis=1) / L
    groups = np.digitize(k,BANDS[1:-1])
    result = {}
    for width in WIDTHS:
        halves = [tuple(np.concatenate([r[c] for r in part]) for c in range(4)) for part in sites[width]]
        fields, geometry = reconstruct(halves,96,L,"cic")
        a,b = [longitudinal(spectrum(m,wave),wave) for m in fields[:2]]
        co = []
        for j in range(4):
            x,y = a[groups==j],b[groups==j]
            co.append(float((x.conj() @ y).real/(np.linalg.norm(x)*np.linalg.norm(y))))
        result[str(width)] = dict(median_radius_hmpc=geometry[2]["median_site_radius_hmpc"],
                                  split_correlation_by_band=co, source_sites_per_split=len(halves[0][0]))
    return dict(results=result, wave_band_edges_hmpc_inverse=BANDS, box_hmpc=L, round_pairs=round_pairs,
                interpretation="Exploratory sensitivity using nested prefixes of the same full-snapshot cell blocks. Site membership is fixed. This measures a bandwidth and physical-window tradeoff using the actual simulated velocities, with no claim about absolute halo-to-matter calibration.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("round_pairs",type=int)
    a = p.parse_args()
    r = summarize(a.directory,a.round_pairs)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print("APERTURE",json.dumps(r),flush=True)
