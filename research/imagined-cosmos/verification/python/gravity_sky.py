"""Select the observed BOSS northern LOWZ wedge used as a photographic plate."""

from pathlib import Path
import sys
import numpy as np
from astropy.io import fits


def prepare(file, dest):
    with fits.open(file) as h:
        table = h[1].data
        ra, z, dec = (table[key].astype(float) for key in ("RA", "Z", "DEC"))
        ok = (ra > 123) & (ra < 246) & (z > 0.15) & (z < 0.43) & (dec > 10) & (dec < 17)
        rows = np.c_[ra[ok], z[ok]]
    assert len(rows) > 4000
    # Display radius represents observed redshift; the angle is measured right ascension.
    np.save(dest, rows, allow_pickle=False)
    print("BOSS radial wedge", len(rows), "galaxies")


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
