"""Measure real DR16 pair-redshift distributions for the registered separation band."""

from pathlib import Path
import json, sys
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist


def pairs(x, z, w):
    tree = cKDTree(x)
    edges = np.linspace(0.6, 2.2, 161)
    sw = np.zeros(160)
    sz = sw.copy()
    counts = np.zeros(160, dtype="i8")
    for start in range(0, len(z), 192):
        end = min(start + 192, len(z))
        lists = tree.query_ball_point(x[start:end], 150.0)
        ii = np.repeat(np.arange(start, end), [len(j) for j in lists])
        jj = np.concatenate(lists).astype(np.int64)
        keep = jj > ii
        ii, jj = ii[keep], jj[keep]
        dx = x[ii] - x[jj]
        take = np.einsum("ij,ij->i", dx, dx) >= 2500.0
        ii, jj = ii[take], jj[take]
        mid = (z[ii] + z[jj]) / 2
        ww = w[ii] * w[jj]
        k = np.clip(np.searchsorted(edges, mid, side="right") - 1, 0, 159)
        counts += np.bincount(k, minlength=160)
        sw += np.bincount(k, weights=ww, minlength=160)
        sz += np.bincount(k, weights=ww * mid, minlength=160)
    return counts, sw, sz


def measure(root, out):
    g = np.linspace(0, 2.201, 12001)
    dist = 2997.92458 * cumulative_trapezoid(
        1 / np.sqrt(0.31 * (1 + g) ** 3 + 0.69), g, initial=0
    )
    outdata = {
        "catalogues": json.loads((root / "catalogues.json").read_text()),
        "separation_hinv_Mpc": [50, 150],
        "z_bin_width": 0.01,
        "tracers": {},
    }
    for tracer in ("LRGpCMASS", "QSO"):
        caps = {}
        sw = np.zeros(160)
        sz = sw.copy()
        for cap in ("NGC", "SGC"):
            d = np.load(root / f"{tracer}-{cap}.npz")
            z, w = d["z"], d["w"]
            ra, dec = (
                np.deg2rad(d["ra"].astype(float)),
                np.deg2rad(d["dec"].astype(float)),
            )
            x = (
                np.stack(
                    [np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)],
                    axis=1,
                )
                * np.interp(z, g, dist)[:, None]
            )
            ids = np.linspace(0, len(z) - 1, 1551, dtype=int)
            a, b, _ = pairs(x[ids], z[ids], w[ids])
            r = pdist(x[ids])
            ii, jj = np.triu_indices(len(ids), 1)
            sel = (r >= 50) & (r <= 150)
            if a.sum() != sel.sum() or not np.isclose(
                b.sum(), (w[ids[ii[sel]]] * w[ids[jj[sel]]]).sum(), rtol=1e-12
            ):
                raise ArithmeticError("pair validation")
            c, s, t = pairs(x, z, w)
            sw += s
            sz += t
            caps[cap] = dict(
                objects=len(z),
                pairs=int(c.sum()),
                weighted_pairs=float(s.sum()),
                mean_z=float(t.sum() / s.sum()),
                brute_pairs=int(sel.sum()),
            )
            print(tracer, cap, caps[cap], flush=True)
        ix = sw > 0
        outdata["tracers"][tracer] = dict(
            caps=caps,
            mean_z=float(sz.sum() / sw.sum()),
            bins=np.flatnonzero(ix).tolist(),
            z=(sz[ix] / sw[ix]).tolist(),
            weight=(sw[ix] / sw.sum()).tolist(),
        )
    out.write_text(json.dumps(outdata, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    measure(Path(sys.argv[1]), Path(sys.argv[2]))
