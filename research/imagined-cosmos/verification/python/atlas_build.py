"""Build the offline-capable interactive atlas from the archival data and renderer."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def build(data, output):
    figures = ROOT / "whitepaper/figures"
    template = (figures / "observational-atlas.template.html").read_text()
    js = "\n".join(
        (figures / f).read_text()
        for f in ("observational-atlas-scene.js", "observational-atlas-viewer.js")
    )
    if template.count("__ATLAS_DATA__") != 1 or template.count("__ATLAS_CODE__") != 1:
        raise ValueError("Incorrect atlas template")
    payload = (
        data.read_text()
        .replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    output.write_text(
        template.replace("__ATLAS_DATA__", payload).replace("__ATLAS_CODE__", js)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("html", type=Path)
    args = ap.parse_args()
    build(args.data, args.html)
