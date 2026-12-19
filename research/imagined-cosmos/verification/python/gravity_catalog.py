"""Rebuild the all-sky DR12 radial weights in Wenzl et al. Eqs. 16, 19, 21.
The angular completeness mask and pseudo-Cl response are separate operations.
"""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj
import numpy as np
from astropy.io import fits

BASE = "https://data.sdss.org/sas/dr12/boss/lss/"
SAMPLES = {"LOWZ": (0.15, 0.43), "CMASS": (0.43, 0.70)}


def collect(catalog_dir, path, fetch=False):
    catalog_dir.mkdir(parents=True, exist_ok=True)
    manifest = catalog_dir / "boss_lss.sha1sum"
    if not manifest.exists():
        with urlopen(BASE + manifest.name, timeout=45) as src:
            manifest.write_bytes(src.read())
    declared = {
        v.split()[-1].lstrip("*./"): v.split()[0].lower()
        for v in manifest.read_text().splitlines()
        if len(v.split()) == 2
    }
    raw = {}
    output = {
        "source": BASE,
        "weight": "FKP*(NOZ+CP-1)*SEEING*STAR",
        "files": raw,
        "samples": {},
    }
    for label, (lo, hi) in SAMPLES.items():
        grid = np.linspace(lo, hi, int(round((hi - lo) / 0.005)) + 1)
        total = np.zeros(len(grid) - 1)
        counts = np.zeros(len(total), dtype=int)
        for cap in ("North", "South"):
            name = f"galaxy_DR12v5_{label}_{cap}.fits.gz"
            p = catalog_dir / name
            if not p.exists() and fetch:
                tmp = p.with_suffix(".download")
                with urlopen(BASE + name, timeout=300) as src, tmp.open("wb") as dst:
                    copyfileobj(src, dst)
                tmp.replace(p)
            with p.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            with p.open("rb") as stream:
                release_digest = hashlib.file_digest(stream, "sha1").hexdigest()
            if release_digest != declared[name]:
                raise ValueError("SDSS release checksum mismatch: " + name)
            with fits.open(p) as hdus:
                d = hdus[1].data
                z = d["Z"].astype(float)
                ok = (z > lo) & (z < hi)
                w = (
                    d["WEIGHT_FKP"].astype(float)
                    * (d["WEIGHT_NOZ"].astype(float) + d["WEIGHT_CP"].astype(float) - 1)
                    * d["WEIGHT_SEEING"].astype(float)
                    * d["WEIGHT_STAR"].astype(float)
                )
                assert ok.any() and np.all(np.isfinite(w[ok])) and np.all(w[ok] > 0)
                h = np.histogram(z[ok], grid, weights=w[ok])[0]
                n = np.histogram(z[ok], grid)[0]
                assert sum(n) == ok.sum() and abs(h.sum() / w[ok].sum() - 1) < 1e-10
                raw[name] = {
                    "sha256": digest,
                    "released_sha1": release_digest,
                    "total": len(d),
                    "selected": int(np.sum(ok)),
                }
                total += h
                counts += n
        output["samples"][label] = {
            "edges": grid.tolist(),
            "weighted_counts": total.tolist(),
            "counts": counts.tolist(),
        }
    # When available use the immutable fingerprints cached with the project as a replay check.
    if path.exists():
        prior = json.loads(path.read_text())
        if prior["files"] != raw:
            raise ValueError("SDSS DR12 catalogue fingerprints or counts changed")
    path.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print("DR12", raw)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--download", action="store_true")
    a = p.parse_args()
    collect(a.directory, a.output, a.download)
