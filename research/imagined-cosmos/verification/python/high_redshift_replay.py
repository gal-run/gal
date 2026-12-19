"""Replay the high-redshift tracer measurements from the released Fourier arrays.

Run from the checkout with NumPy and SciPy. Raw Sahyadri acquisition additionally
uses the pinned official reader, h5py, Astropy and Numba. Raw FLAMINGO acquisition
uses hdfstream 0.0.28, followed by the local particle and halo mode reducer.
"""

import argparse
from contextlib import redirect_stdout
from hashlib import file_digest
import io
import json
from pathlib import Path
import tempfile
import zipfile

import numpy as np

from flamingo_fit import run as flamingo
from high_redshift_anchor import run as anchor
from flamingo_shared import run as matched
from flamingo_epoch_transfer import run as paired_epoch
from particle_sampling import run as sampling
from high_redshift_velocity import measure
from sahyadri_replay import compare, expand


def chosen(root):
    for p in root.glob("default2048/*"):
        if p.suffix == ".json" or p.name.endswith("-96.npz"):
            yield p
    for p in root.glob("var_Om_p2048/*"):
        if p.suffix == ".json" or p.name.endswith("-96.npz"):
            yield p
    for p in root.glob("anchor/*/*"):
        if p.suffix == ".json" or p.name.endswith("-96.npz"):
            yield p
    yield root / "sampling-control.npz"
    yield from root.glob("flamingo/shared-*.npz")
    yield from root.glob("flamingo/shared-*-matches.json")
    for proof in root.glob("flamingo/*-measure.json"):
        mode = proof.with_name(proof.name.replace("-measure.json", "-modes.npz"))
        if mode.is_file():
            yield proof
            yield mode


def bundle(folder, archive):
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        for p in sorted(chosen(folder)):
            relative = p.relative_to(folder).as_posix()
            entry = zipfile.ZipInfo(relative, date_time=(2026, 11, 27, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(entry, p.read_bytes())


def unpack(folder, archive):
    with zipfile.ZipFile(archive) as src:
        assert src.testzip() is None
        for p in src.namelist():
            relative = Path(p)
            assert not relative.is_absolute() and ".." not in relative.parts
            dest = folder / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(src.read(p))


def verify(root):
    result = root / "verification/results"
    assets = root / "verification/assets"

    def load(path):
        return json.loads(path.read_text())

    with tempfile.TemporaryDirectory() as work:
        base = Path(work)
        old, new = base / "old", base / "new"
        expand(assets / "sahyadri-velocity-modes.zip", old)
        unpack(new, assets / "high-redshift-velocity-modes.zip")
        expected = load(result / "high-redshift-velocity.json")
        compare(measure(root, old, new), expected)
        with redirect_stdout(io.StringIO()):
            a = anchor(root, old, new, base / "anchor.json")
        compare(a, load(result / "high-redshift-anchor.json"))
        if (result / "flamingo-velocity.json").exists():
            with redirect_stdout(io.StringIO()):
                flamingo(root, new / "flamingo", base / "flamingo.json")
            compare(
                load(base / "flamingo.json"), load(result / "flamingo-velocity.json")
            )
        with redirect_stdout(io.StringIO()):
            s = sampling(new / "sampling-control.npz", base / "sampling.json")
        compare(s, load(result / "particle-sampling.json"))
        if (result / "flamingo-shared-velocity.json").exists():
            with redirect_stdout(io.StringIO()):
                matched(new / "flamingo", base / "shared.json")
            compare(
                load(base / "shared.json"),
                load(result / "flamingo-shared-velocity.json"),
            )
        if (result / "flamingo-epoch-difference.json").exists():
            with redirect_stdout(io.StringIO()):
                diff = paired_epoch(new / "flamingo", base / "epoch.json")
            compare(diff, load(result / "flamingo-epoch-difference.json"))
        d = expected["sahyadri"]["backgrounds"]
        print(
            "Verified compact replay for",
            len(d),
            "Sahyadri backgrounds and all included FLAMINGO outputs.",
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle", type=Path)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    if a.bundle:
        bundle(a.bundle, root / "verification/assets/high-redshift-velocity-modes.zip")
    else:
        verify(root)
