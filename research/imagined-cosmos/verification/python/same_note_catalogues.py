"""Verify and extract official SDSS DR16 clustering catalogues for the pair-weight experiment."""

from hashlib import sha1, sha256
import json
from pathlib import Path
import sys
from astropy.io import fits
import numpy as np


def extract(root):
    table = root / "eboss_lss_catalogs_DR16.sha1sum"
    checks = {
        Path(row.split()[-1].lstrip("*")).name: row.split()[0]
        for row in table.read_text().splitlines()
        if row.strip()
    }
    rows = {}
    for tracer in ("LRGpCMASS", "QSO"):
        for cap in ("NGC", "SGC"):
            name = f"eBOSS_{tracer}_clustering_data-{cap}-vDR16.fits"
            raw = (root / name).read_bytes()
            if sha1(raw).hexdigest() != checks[name]:
                raise ValueError(name)
            with fits.open(root / name) as hdus:
                data = hdus[1].data
                lo, hi = (0.6, 1.0) if tracer == "LRGpCMASS" else (0.8, 2.2)
                z = data["Z"].astype(float)
                ok = (z >= lo) & (z <= hi)
                weights = np.ones(ok.sum())
                columns = (
                    ("WEIGHT_FKP", "WEIGHT_ALL_NOFKP")
                    if tracer == "LRGpCMASS"
                    else ("WEIGHT_FKP", "WEIGHT_CP", "WEIGHT_NOZ", "WEIGHT_SYSTOT")
                )
                for col in columns:
                    weights *= data[col][ok].astype(float)
                if not np.isfinite(weights).all() or min(weights) <= 0:
                    raise ValueError(name)
                np.savez(
                    root / f"{tracer}-{cap}.npz",
                    ra=data["RA"][ok],
                    dec=data["DEC"][ok],
                    z=z[ok],
                    w=weights,
                )
                rows[name] = dict(
                    sha1=checks[name],
                    sha256=sha256(raw).hexdigest(),
                    columns=list(columns),
                    total=len(data),
                    selected=int(ok.sum()),
                )
    (root / "catalogues.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
