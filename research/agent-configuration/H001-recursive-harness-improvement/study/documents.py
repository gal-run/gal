"""Optional audit of the PDF snapshots used for a bibliographic and affiliation check."""

import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit(folder):
    import pymupdf

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "version", "pdf_sha256", "first_page_checked"])
    for key in (ROOT / "sources.txt").read_text().splitlines():
        if not key.startswith("arXiv:"):
            continue
        aid = key.split(":")[1]
        path = folder / (aid + ".pdf")
        with pymupdf.open(path) as doc:
            first = doc[0].get_text()
            identity = re.search(re.escape(aid) + r"v([0-9]+)", first)
            if not identity:
                raise ValueError(aid)
            writer.writerow([aid, identity[1], hashlib.sha256(path.read_bytes()).hexdigest(), "yes"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdfs", type=Path)
    audit(parser.parse_args().pdfs)
