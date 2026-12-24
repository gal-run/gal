#!/usr/bin/env python3
"""Download the files of others listed in THIRD-PARTY.json and keep each only if its SHA-256 matches.

Usage: python3 -I scripts/fetch_third_party.py            the files the tests need
       python3 -I scripts/fetch_third_party.py --inputs   also the files the studies read (65 MB)

A file already present with the right content is left alone. A download whose digest differs is discarded, and the
script exits non-zero. The digest is that of the content: of the member, if the download is an archive, and before it is
packed again, if "pack" says so.
"""

import gzip
import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def positions(table: bytes) -> bytes:
    """The table of the catalogue service without its header: name, right ascension, declination."""
    rows = [line.split("\t") for line in table.decode().splitlines() if line and not line.startswith("#")][3:]
    return ("name\tra_deg\tdec_deg\n" + "".join("\t".join(cell.strip() for cell in row[:3]) + "\n" for row in rows)).encode()


def stored(path: Path, entry: dict) -> bytes:
    data = path.read_bytes()
    return gzip.decompress(data) if entry.get("pack", "").startswith("gzip") else data


def present(entry: dict) -> bool:
    path = ROOT / entry["path"]
    return path.is_file() and digest(stored(path, entry)) == entry["sha256"]


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "imagined-cosmos-fetch/1"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main() -> int:
    entries = json.loads((ROOT / "THIRD-PARTY.json").read_text(encoding="utf-8"))["files"]
    entries = [entry for entry in entries if "set" not in entry or "--inputs" in sys.argv[1:]]
    failed = 0
    urls = sorted({entry["url"] for entry in entries if not present(entry)})
    with ThreadPoolExecutor(6) as pool:
        downloads = dict(zip(urls, pool.map(download, urls)))
    for entry in entries:
        path, pack = ROOT / entry["path"], entry.get("pack", "")
        if present(entry):
            print(f"ok       {entry['path']}")
            continue
        data = downloads[entry["url"]]
        if "member" in entry:
            data = tarfile.open(fileobj=io.BytesIO(data)).extractfile(entry["member"]).read()
        if pack == "positions":
            data = positions(data)
        if digest(data) != entry["sha256"]:
            print(f"REFUSED  {entry['path']}: sha256 {digest(data)} is not {entry['sha256']}")
            failed += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(data, int(pack.split()[1]), mtime=0) if pack.startswith("gzip") else data)
        print(f"fetched  {entry['path']}")
    print(f"{len(entries) - failed} of {len(entries)} third-party files verified")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
