"""Reduce the masked Planck PR3 SMICA temperature map onto an equatorial angular grid."""

from pathlib import Path
from hashlib import file_digest
import argparse, base64, json
import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy_healpix import HEALPix

URL = "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/maps/component-maps/cmb/COM_CMB_IQU-smica_2048_R3.00_full.fits"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fits", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with fits.open(args.fits, memmap=True) as handle:
        hdu = handle[1]
        assert (
            hdu.header["ORDERING"].strip() == "NESTED" and hdu.header["NSIDE"] == 2048
        )
        assert (
            hdu.header["COORDSYS"].strip() == "GALACTIC"
            and hdu.columns["I_STOKES"].unit.strip() == "K_CMB"
        )
        temp = hdu.data["I_STOKES"].reshape(-1, 256)
        mask = hdu.data["TMASK"].reshape(-1, 256)
        reduced = np.full(len(temp), np.nan)
        coverage = np.zeros(len(temp))
        for start in range(0, len(temp), 1024):
            s = slice(start, start + 1024)
            v = temp[s]
            m = (mask[s] > 0.5) & np.isfinite(v) & (np.abs(v) < 0.1)
            count = m.sum(axis=1)
            coverage[s] = count / 256
            reduced[s] = np.divide(
                np.where(m, v, 0).sum(axis=1, dtype=float) * 1e6,
                count,
                out=np.full(len(count), np.nan),
                where=count >= 128,
            )
    height, width = 180, 360
    ra, dec = np.meshgrid(np.arange(width) + 0.5, 89.5 - np.arange(height))
    g = SkyCoord(ra * u.deg, dec * u.deg, frame="icrs").galactic
    pixels = HEALPix(nside=128, order="nested").lonlat_to_healpix(g.l, g.b)
    grid = reduced[pixels]
    valid = np.isfinite(grid)
    assert 0.35 < valid.mean() < 1 and np.nanstd(grid) > 20
    values = np.where(valid, np.rint(grid), -32768).astype("<i2")
    with args.fits.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
    assert digest == "60952c645eb33d151905ddf5837477e15ca02a3261feca4ceca3c3feece4f9ac"
    result = dict(
        source=URL,
        sha256=digest,
        product=args.fits.name,
        width=width,
        height=height,
        temperature="Masked I_STOKES, µK relative to the mean CMB; measured PR3 sky for orientation. The likelihood uses the separate spectra and lensing vectors.",
        inputNside=2048,
        averagedNside=128,
        mask="At least half of the 256 nested input pixels must pass TMASK > 0.5. Grey sky cells are masked.",
        angularFrame="ICRS; row zero at +89.5° declination, first column at 0.5° right ascension",
        sentinel=-32768,
        validCells=int(valid.sum()),
        skyFractionAtNside128=float(np.isfinite(reduced).mean()),
        values=base64.b64encode(values.tobytes()).decode(),
    )
    args.output.write_text(json.dumps(result, separators=(",", ":")))
    print("SMICA equatorial grid", result["validCells"], values.size, digest)


if __name__ == "__main__":
    main()
