"""Retrieve the authors' unreconstructed velocity-spectrum inputs and verify fingerprints.

The release index and names encode the fine theory grid, the fine-to-coarse
window and the number of mocks. Keep the original compressed files outside Git.
"""

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

BASE = "https://fbeutler.github.io/hub/"
SAMPLES = {
    "6dF": ("6dFGS_DR3", 600, "600_600_600"),
    "QSO_N": ("eBOSS_DR16_QSO_NGC", 896, "0.8_2.2_1270_1270_1270"),
    "QSO_S": ("eBOSS_DR16_QSO_SGC", 1000, "0.8_2.2_1040_1040_1040"),
}


def filenames(s):
    tag, n, box = SAMPLES[s]
    return dict(
        M=f"M_{tag}_1_1_1_1_1_1200_2000.matrix.gz",
        W=f"W_{tag}_1_1_1_1_1_10_200_2000_averaged_v1.matrix.gz",
        C=f"C_{n}_{tag}_1_1_1_1_1_10_200_200_prerecon.matrix.gz",
        P=f"ps1D_{tag}_TSC_{box}_400_renorm.dat",
    )


def fetch(folder, target):
    folder.mkdir(parents=True, exist_ok=True)
    files = [name for sample in SAMPLES for name in filenames(sample).values()]
    prior = json.loads(target.read_text())["files"] if target.exists() else {}

    def get(name):
        dest = folder / name
        if not dest.exists():
            with urllib.request.urlopen(BASE + name, timeout=100) as src:
                data = src.read()
            tmp = dest.with_suffix(".retrieving")
            tmp.write_bytes(data)
            tmp.replace(dest)
        with dest.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        record = {"sha256": digest, "bytes": dest.stat().st_size}
        if prior and record != prior[name]:
            raise ValueError(("release fingerprint changed", name))
        return name, record

    with ThreadPoolExecutor(max_workers=3) as pool:
        vals = dict(pool.map(get, files))
    out = {
        "source": BASE + "deconv_paper.html",
        "doi": "10.1088/1475-7516/2021/11/031",
        "samples": {s: filenames(s) for s in SAMPLES},
        "files": vals,
    }
    target.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(
        "Release",
        len(vals),
        "original files,",
        sum(x["bytes"] for x in vals.values()),
        "bytes",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("manifest", type=Path)
    args = p.parse_args()
    fetch(args.directory, args.manifest)
