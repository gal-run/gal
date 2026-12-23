#!/usr/bin/env python3
"""Download the recordings of real instruments that music.py plays, and check each one against its Git hash.

  python3 samples.py FOLDER        307 MB; what is already there and right is kept

samples.tsv lists them. They come from VSCO 2 Community Edition and VCSL by Versilian Studios, which are in the public domain (CC0 1.0).
"""
import concurrent.futures
import csv
import hashlib
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE, FOLDER = Path(__file__).parent, Path(sys.argv[1])


def right(raw, blob):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == blob


def fetch(row):
    path = FOLDER / row["repository"] / row["path"]
    if path.is_file() and right(path.read_bytes(), row["blob"]):
        return
    url = f"https://raw.githubusercontent.com/sgossner/{row['repository']}/{row['commit']}/{urllib.parse.quote(row['path'])}"
    with urllib.request.urlopen(url, timeout=120) as answer:
        raw = answer.read()
    if not right(raw, row["blob"]):
        raise SystemExit(f"{url} isn't the file that samples.tsv names")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


with open(HERE / "samples.tsv", encoding="utf-8", newline="") as table:
    rows = list(csv.DictReader(table, delimiter="\t"))
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    list(pool.map(fetch, rows))
print(f"{len(rows)} recordings are in {FOLDER}")
