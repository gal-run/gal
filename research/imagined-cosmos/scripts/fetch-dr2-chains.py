#!/usr/bin/env python3
"""Fetch the DESI DR2 w0waCDM chains this project summarises (stdlib only, public data).

Source: DESI Collaboration, "DESI DR2 Results II: Supplementary data", Zenodo
doi:10.5281/zenodo.16644577 (CC BY 4.0), the file `dr2-bao-zenodo.zip` (1.3 GB), which contains the
nested `cosmology_chains.zip` (1.3 GB uncompressed). Only the four DESI+CMB(+SN) `base_w_wa` chain
folders used by `derive-dr2-posteriors.mjs` are kept.

The nested archive is streamed out of the outer one with HTTP range requests (so the outer 1.3 GB is
never stored), CRC-32 checked against the zip directory, and deleted after extraction. Peak disk use
is about 1.4 GB in --workdir; what stays in --out is about 240 MB.

Usage: fetch-dr2-chains.py --out DIR [--workdir DIR]
Then:  node scripts/derive-dr2-posteriors.mjs DIR
"""
from __future__ import annotations

import argparse
import io
import os
import struct
import sys
import tempfile
import urllib.request
import zipfile
import zlib

URL = "https://zenodo.org/api/records/16644577/files/dr2-bao-zenodo.zip/content"
NESTED = "dr2-bao-zenodo/cosmology_chains.zip"
BASE = "cosmology_chains/cobaya/base_w_wa/"
CMB = (
    "planck2018-lowl-TT-clik_planck2018-lowl-EE-clik_planck-NPIPE-highl-CamSpec-TTTEEE"
    "_planck-act-dr6-lensing"
)
# folder in the archive -> local folder name (keep in sync with derive-dr2-posteriors.mjs)
WANTED = {
    f"desi-bao-all_{CMB}": "desi_cmb",
    f"desi-bao-all_pantheonplus_{CMB}": "desi_cmb_pantheonplus",
    f"desi-bao-all_union3_{CMB}": "desi_cmb_union3",
    f"desi-bao-all_desy5sn_{CMB}": "desi_cmb_desy5",
}


class HttpFile(io.RawIOBase):
    """Seekable read-only view of a URL via HTTP range requests."""

    def __init__(self, url: str) -> None:
        self.url, self.pos = url, 0
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": "bytes=0-0"}), timeout=60)
        self.size = int(r.headers["Content-Range"].split("/")[1])
        r.read()

    def seekable(self) -> bool:
        return True

    def readable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, off: int, whence: int = 0) -> int:
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def readinto(self, b) -> int:
        n = min(len(b), self.size - self.pos)
        if n <= 0:
            return 0
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{self.pos + n - 1}"})
        data = urllib.request.urlopen(req, timeout=120).read()
        b[: len(data)] = data
        self.pos += len(data)
        return len(data)


def stream_nested(dest: str) -> None:
    http = HttpFile(URL)
    outer = zipfile.ZipFile(io.BufferedReader(http, buffer_size=1 << 20))
    info = outer.getinfo(NESTED)
    http.seek(info.header_offset)
    sig, *_rest, nlen, elen = struct.unpack("<IHHHHHIIIHH", http.read(30))
    if sig != 0x04034B50 or info.compress_type != zipfile.ZIP_DEFLATED:
        raise SystemExit("unexpected zip layout")
    start = info.header_offset + 30 + nlen + elen
    req = urllib.request.Request(URL, headers={"Range": f"bytes={start}-{start + info.compress_size - 1}"})
    resp = urllib.request.urlopen(req, timeout=120)
    inflate, crc, size = zlib.decompressobj(-15), 0, 0
    with open(dest, "wb") as out:
        while chunk := resp.read(1 << 20):
            raw = inflate.decompress(chunk)
            crc, size = zlib.crc32(raw, crc), size + len(raw)
            out.write(raw)
        raw = inflate.flush()
        crc, size = zlib.crc32(raw, crc), size + len(raw)
        out.write(raw)
    if size != info.file_size or (crc & 0xFFFFFFFF) != info.CRC:
        raise SystemExit("nested archive failed its CRC-32 check; not using it")
    print(f"nested archive OK: {size} bytes, crc32 {crc & 0xFFFFFFFF:#010x}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True, help="directory that receives the four chain folders")
    ap.add_argument("--workdir", default=None, help="scratch directory for the 1.3 GB nested archive")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.workdir) as tmp:
        nested = os.path.join(tmp, "cosmology_chains.zip")
        stream_nested(nested)
        with zipfile.ZipFile(nested) as z:
            for member in z.namelist():
                if not member.startswith(BASE) or member.endswith("/"):
                    continue
                folder, _, name = member[len(BASE):].partition("/")
                if folder in WANTED and "/" not in name and (name.startswith("chain.") or name == "chain.margestats"):
                    target = os.path.join(args.out, WANTED[folder])
                    os.makedirs(target, exist_ok=True)
                    with open(os.path.join(target, name), "wb") as fh:
                        fh.write(z.read(member))
    print("extracted:", ", ".join(sorted(os.listdir(args.out))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
