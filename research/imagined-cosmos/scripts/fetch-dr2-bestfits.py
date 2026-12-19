#!/usr/bin/env python3
"""Fetch DESI's own best-fit files and one LCDM chain for the compressed-CMB analyses (stdlib only).

Source: DESI Collaboration, "DESI DR2 Results II: Supplementary data", Zenodo doi:10.5281/zenodo.16644577
(CC BY 4.0), `dr2-bao-zenodo.zip` -> `cosmology_chains.zip`. Kept (about 50 MB):

  iminuit/{base,base_w_wa}/desi-bao-all[_<SN>]_CMB-compressed-theta-ombh2-ombch2/bestfit.minimum.txt
      DESI's CAMB-based best fits (LambdaCDM and w0waCDM) with the same BAO data and the same compressed CMB
      prior used here; they carry chi2 per likelihood, r_drag and z_drag. The prior itself is in the
      `bestfit.minimize.updated.yaml` kept next to them.
  cobaya/base/desi-bao-all_CMB-compressed-theta-ombh2-ombch2/chain.1.txt
      DESI's LambdaCDM chain with that prior (11,535 rows), the source of the z_drag regression.

The nested archive is streamed with HTTP range requests, CRC-32 checked, and deleted (peak disk use about
1.4 GB in --workdir). The streaming code is the one in fetch-dr2-chains.py.

Usage: fetch-dr2-bestfits.py --out DIR [--workdir DIR]
Then:  calibrate-early-sector.py --files DIR --raw RAW --out data/dr2-exact
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fetch_dr2_chains", os.path.join(HERE, "fetch-dr2-chains.py"))
chains = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chains)


def wanted(member: str) -> bool:
    p = member.split("/")
    if member.startswith("__MACOSX") or member.endswith("/") or len(p) < 5 or p[1] not in ("cobaya", "iminuit") or p[2] not in ("base", "base_w_wa"):
        return False
    folder, name = p[3], p[-1]
    if "CMB-compressed" not in folder or "zmin" in folder:
        return False
    if p[1] == "cobaya":
        return p[2] == "base" and folder == "desi-bao-all_CMB-compressed-theta-ombh2-ombch2" and name in ("chain.1.txt", "chain.input.yaml")
    return name == "bestfit.minimum.txt" or (name.endswith(".yaml") and "updated" in name and folder == "desi-bao-all_CMB-compressed-theta-ombh2-ombch2")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workdir", default=None)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.workdir) as tmp:
        nested = os.path.join(tmp, "cosmology_chains.zip")
        chains.stream_nested(nested)
        with zipfile.ZipFile(nested) as z:
            for info in z.infolist():
                if wanted(info.filename):
                    rel = "/".join(info.filename.split("/")[1:])
                    dest = os.path.join(args.out, rel)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with open(dest, "wb") as fh:
                        fh.write(z.read(info.filename))
                    print("extracted", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
