"""Prepare the film's actual sky positions, CMB photograph and forecast curves."""

import json, sys
from pathlib import Path
import numpy as np


def science(root, out):
    from same_note_growth import growth, posterior

    result = root / "verification/results"
    r = json.loads((result / "same-note-growth.json").read_text())
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    z = np.linspace(0.10, 2.2, 106)
    curves = {}
    for key, alt, c in [
        ("A", True, (0, 0)),
        ("one", False, (0, r["old_gamma"])),
        ("two", False, r["coefficients"]),
    ]:
        m, b, w = posterior(bao, 48, alt)
        curves[key] = (w @ growth(m, b, z, c)).tolist()
    out.joinpath("plates/curves.json").write_text(
        json.dumps(dict(z=z.tolist(), **curves)) + "\n"
    )
    d = np.load(out / "sdss/LRGpCMASS-NGC.npz")
    rng = np.random.default_rng(17803)
    ra, dec = np.deg2rad(np.column_stack([d["ra"], d["dec"]]).T.astype(float))
    z = d["z"]
    from scipy.integrate import cumulative_trapezoid

    gd = np.linspace(0, 1.01, 4001)
    dist = 2997.92458 * cumulative_trapezoid(
        1 / np.sqrt(0.31 * (1 + gd) ** 3 + 0.69), gd, initial=0
    )
    xyz = (
        np.stack(
            [np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=1
        )
        * np.interp(z, gd, dist)[:, None]
    )
    # North Galactic Cap around RA 195, Dec 28 degrees. All positions are spectroscopic.
    axis = lambda ra, dec: np.array(
        [np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
    )
    az, el = np.deg2rad([195.0, 28.0])
    n = axis(az, el)
    east = axis(az + np.pi / 2, 0)
    up = np.cross(n, east)
    origin = n * np.interp(0.70, gd, dist)
    p = np.column_stack([(xyz - origin) @ e for e in (east, up, n)])
    ix = np.flatnonzero(
        (abs(p[:, 0]) < 880) & (abs(p[:, 1]) < 740) & (abs(p[:, 2]) < 390)
    )
    ix = rng.choice(ix, min(6200, len(ix)), replace=False)
    np.save(out / "plates/lrg.npy", p[ix])
    print("CATALOGUE PLATE", len(ix), flush=True)


def sky(archive, out):
    from PIL import Image
    from observed_film_cinema import skytexture

    grid = np.load(archive / "sky.npy", mmap_mode="r")
    n = 1664
    yy, xx = np.mgrid[0:n, 0:n].astype("f4")
    x = (xx - (n - 1) / 2) / ((n - 3) / 2)
    y = ((n - 1) / 2 - yy) / ((n - 3) / 2)
    rs = x * x + y * y
    inside = rs <= 1
    zz = np.sqrt(np.maximum(0, 1 - rs))
    d = np.deg2rad(6.7)
    ra0 = np.deg2rad(240.2)
    phi = np.mod(ra0 + np.arctan2(x, zz * np.cos(d) - y * np.sin(d)), 2 * np.pi)
    lat = np.arcsin(np.clip(y * np.cos(d) + zz * np.sin(d), -1, 1))
    ids = np.minimum((phi / (2 * np.pi) * grid.shape[1]).astype(int), grid.shape[1] - 1)
    rows = np.minimum(
        ((np.pi / 2 - lat) / np.pi * grid.shape[0]).astype(int), grid.shape[0] - 1
    )
    c = skytexture(grid[rows, ids]).convert("RGBA")
    c.putalpha(Image.fromarray((inside * 255).astype("u1")))
    c.save(out / "plates/planck.png")


if __name__ == "__main__":
    mode, root, archive, out = sys.argv[1:]
    if mode == "science":
        science(Path(root), Path(out))
    else:
        sky(Path(archive), Path(out))
