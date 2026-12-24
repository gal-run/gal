#!/usr/bin/env python3
"""Download the large files of this research that git doesn't hold: the grids our programs computed, and the earlier films.

Usage: python3 -I scripts/fetch_data.py                        the data (434 MB)
       python3 -I scripts/fetch_data.py films                  the earlier films and pages (67 MB)
       python3 -I scripts/fetch_data.py figures                the 190 figures of the studies as SVG (8 MB)
       python3 -I scripts/fetch_data.py --pack SOURCE OUT      makes the archives from a folder that holds the files

DATA.json names the archives. OPENING.tsv has the SHA-256 of every file in them. Nothing is kept that doesn't match.
"""

import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [line.split("\t") for line in (ROOT / "OPENING.tsv").read_text(encoding="utf-8").splitlines()[1:]]


def pack(source: Path, out: Path) -> None:
    """The same files always make the same archive."""
    record = json.loads((ROOT / "DATA.json").read_text(encoding="utf-8"))
    for name, entry in record["archives"].items():
        target = out / entry["url"].rsplit("/", 1)[1]
        with tarfile.open(target, "w", format=tarfile.USTAR_FORMAT) as archive:
            for path, size, digest, where, _ in FILES:
                if where != name:
                    continue
                data = (source / path).read_bytes()
                assert hashlib.sha256(data).hexdigest() == digest, path
                info = tarfile.TarInfo(path)
                info.size, info.mode = int(size), 0o644
                archive.addfile(info, io.BytesIO(data))
        with target.open("rb") as made:
            entry["sha256"] = hashlib.file_digest(made, "sha256").hexdigest()
        entry["bytes"] = target.stat().st_size
        print(f"{target} {entry['bytes']} {entry['sha256']}")
    (ROOT / "DATA.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def fetch(name: str) -> int:
    entry = json.loads((ROOT / "DATA.json").read_text(encoding="utf-8"))["archives"][name]
    wanted = {path: digest for path, _, digest, where, _ in FILES if where == name}
    there = {path for path, digest in wanted.items() if (ROOT / path).is_file() and hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest}
    if len(there) == len(wanted):
        print(f"{len(there)} of {len(wanted)} files are here already")
        return 0
    with urllib.request.urlopen(entry["url"], timeout=60) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        print(f"REFUSED  {entry['url']}")
        return 1
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for path, digest in wanted.items():
            content = archive.extractfile(path).read()
            assert hashlib.sha256(content).hexdigest() == digest, path
            (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / path).write_bytes(content)
    print(f"{len(wanted)} files fetched")
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--pack"]:
        pack(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        sys.exit(fetch(sys.argv[1] if len(sys.argv) > 1 else "data"))
