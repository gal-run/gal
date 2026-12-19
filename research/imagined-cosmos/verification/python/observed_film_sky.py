"""Prepare a masked 4096 by 2048 equatorial Planck temperature texture for the film."""

import argparse
from hashlib import file_digest
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy_healpix import HEALPix

SOURCE_SHA = "60952c645eb33d151905ddf5837477e15ca02a3261feca4ceca3c3feece4f9ac"
WIDTH, HEIGHT = 4096, 2048
MISSING = -32768


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    with args.source.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SOURCE_SHA:
            raise ValueError("Unexpected Planck source digest")
    hp = HEALPix(nside=1024, order="nested")
    with fits.open(args.source, memmap=True) as hdus:
        h = hdus[1]
        assert (
            h.header["NSIDE"],
            h.header["ORDERING"].strip(),
            h.header["COORDSYS"].strip(),
        ) == (2048, "NESTED", "GALACTIC")
        assert h.columns["I_STOKES"].unit.strip() == "K_CMB"
        t = h.data["I_STOKES"].reshape(-1, 4)
        mask = h.data["TMASK"].reshape(-1, 4)
        reduced = np.full(len(t), MISSING, dtype="<i2")
        for i in range(0, len(t), 32768):
            s = slice(i, i + 32768)
            vals = t[s]
            keep = (mask[s] > 0.5) & np.isfinite(vals) & (np.abs(vals) < 0.1)
            count = keep.sum(1)
            avg = (
                np.where(keep, vals, 0).sum(1, dtype=float) * 1e6 / np.maximum(1, count)
            )
            reduced[s] = np.where(count >= 2, np.rint(avg), MISSING).astype("<i2")
    grid = np.empty((HEIGHT, WIDTH), dtype="<i2")
    ra = (np.arange(WIDTH) + 0.5) * 360 / WIDTH
    for y in range(0, HEIGHT, 32):
        dec = 90 - (np.arange(y, y + 32) + 0.5) * 180 / HEIGHT
        rr, dd = np.meshgrid(ra, dec)
        gal = SkyCoord(rr * u.deg, dd * u.deg, frame="icrs").galactic
        grid[y : y + 32] = reduced[hp.lonlat_to_healpix(gal.l, gal.b)]
    np.save(args.output, grid, allow_pickle=False)
    print(
        "Planck PR3 SMICA",
        grid.shape,
        "valid",
        int((grid != MISSING).sum()),
        "of",
        grid.size,
        flush=True,
    )


if __name__ == "__main__":
    main()
