#!/usr/bin/env python3
"""Download the third-party files listed in THIRD-PARTY.json and keep each only if its SHA-256 matches.

Usage: python3 -I scripts/fetch_third_party.py

A file already present with the right digest is left alone. A download whose digest differs is discarded, and the
script exits non-zero.
"""

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    entries = json.loads((ROOT / "THIRD-PARTY.json").read_text(encoding="utf-8"))["files"]
    failed = 0
    for entry in entries:
        path = ROOT / entry["path"]
        if path.is_file() and digest(path.read_bytes()) == entry["sha256"]:
            print(f"ok       {entry['path']}")
            continue
        request = urllib.request.Request(entry["url"], headers={"User-Agent": "imagined-cosmos-fetch/1"})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read()
        if digest(data) != entry["sha256"]:
            print(f"REFUSED  {entry['path']}: sha256 {digest(data)} is not {entry['sha256']}")
            failed += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        print(f"fetched  {entry['path']}")
    print(f"{len(entries) - failed} of {len(entries)} third-party files verified")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
