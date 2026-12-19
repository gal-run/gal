"""Rebuild the Sahyadri measurement from compact Fourier data or from all public inputs.

    python verification/python/sahyadri_replay.py
    python verification/python/sahyadri_replay.py --full /path/to/25GB-of-scratch

Compact replay requires NumPy and SciPy. Raw replay also uses scipy, numba, astropy, h5py
and git. Raw replay used NumPy 2.5.5, SciPy 1.18.1, h5py 3.16.0, Astropy 8.0.3 and Numba 0.68.1.
"""

import argparse
from contextlib import redirect_stdout
from hashlib import file_digest
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

import numpy as np
from sahyadri_projection import run as project

READER = "2d9cbf0ca701fe1e7a3b20bb53c615a27fbb7723"
VARIANT = "var_Om_p2048"
SNAPS = (100, 64, 46, 35, 25)
MESHES = (64, 96, 128)
PRIMARY = "default2048"


def files():
    for name, sub in [(PRIMARY, "survey"), (VARIANT, VARIANT)]:
        yield name + "-info.json"
        if name == PRIMARY:
            for snap in SNAPS:
                yield sub + f"/thinning-{snap}.npz"
        for rel in (
            ["epochs.json", "scheduled-epochs.json", "input-manifest.json"]
            + [f"header-{s}.json" for s in SNAPS]
            + [f"fields-{s}.json" for s in SNAPS]
            + [f"modes-{s}-{n}.npz" for s in SNAPS for n in MESHES]
        ):
            yield sub + "/" + rel


def bundle(folder, archive):
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as f:
        for rel in files():
            item = zipfile.ZipInfo(rel, date_time=(2026, 11, 27, 0, 0, 0))
            item.compress_type = zipfile.ZIP_DEFLATED
            f.writestr(item, (folder / rel).read_bytes())


def expand(archive, folder):
    with zipfile.ZipFile(archive) as f:
        assert sorted(f.namelist()) == sorted(files()) and f.testzip() is None
        for rel in files():
            path = folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f.read(rel))


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def full(folder, archive):
    from sahyadri_acquire import main as acquire
    import sahyadri_acquire
    from sahyadri_fields import run as fields
    from sahyadri_modes import run as modes

    reader = folder / "sahyadri-sandbox"
    if not reader.exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--filter=blob:none",
                "--no-checkout",
                "https://github.com/a-paranjape/sahyadri-sandbox.git",
                str(reader),
            ],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(reader), "checkout", "--detach", READER], check=True
        )
    assert (
        subprocess.check_output(
            ["git", "-C", str(reader), "rev-parse", "HEAD"], text=True
        ).strip()
        == READER
    )
    pairs = [(PRIMARY, "survey"), (VARIANT, VARIANT)]
    for name, rel in pairs:
        cache = folder / rel
        cache.mkdir(exist_ok=True)
        sahyadri_acquire.COSMO = name
        acquire(cache)
        (folder / (name + "-info.json")).write_bytes(
            (cache / "header-100.json").read_bytes()
        )
        with zipfile.ZipFile(archive) as f:
            reference = json.loads(f.read(rel + "/input-manifest.json"))
        for row in reference:
            raw = cache / row["url"].rsplit("/", 1)[1]
            assert (
                raw.stat().st_size == row["bytes"] and digest(raw) == row["sha256"]
            ), raw
        fields(cache, reader)
        modes(cache)
    from sahyadri_thinning import extract

    extract(folder, reader)


def compare(actual, expected, path=""):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys(), path
        for k, v in expected.items():
            compare(actual[k], v, path + "/" + str(k))
    elif isinstance(expected, list):
        assert len(actual) == len(expected), path
        for i, v in enumerate(expected):
            compare(actual[i], v, path + "/" + str(i))
    elif isinstance(expected, float):
        np.testing.assert_allclose(
            actual, expected, rtol=2e-8, atol=2e-11, err_msg=path
        )
    else:
        assert actual == expected, path


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--full",
        type=Path,
        help="Fetch and validate all raw bytes before reconstructing the fields",
    )
    parser.add_argument(
        "--bundle",
        type=Path,
        help="Package the measured Fourier arrays in this completed calculation directory",
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    archive = root / "verification/assets/sahyadri-velocity-modes.zip"
    expected = root / "verification/results/sahyadri-velocity.json"
    results = expected.parent
    design = json.loads((results / "common-joint.json").read_text())["design"]
    law = json.loads((results / "sahyadri-coverage.json").read_text())["designs"][
        "only_above_1_4"
    ]["separable_quadratic"]
    z = np.array(design["z"])
    rise = (
        1
        - np.cos(
            np.pi
            * np.clip(
                (z - law["turn_on_redshift"])
                / (law["saturation_redshift"] - law["turn_on_redshift"]),
                0,
                1,
            )
        )
    ) / 2
    np.testing.assert_allclose(
        law["alpha"] * np.dot(design["target_weights"][0], rise),
        design["required_external_sigma"],
        atol=5e-16,
    )
    np.testing.assert_allclose(
        np.expm1(law["alpha"]), law["actual_fractional_velocity_at_peak"], atol=1e-15
    )

    if args.bundle:
        bundle(args.bundle, archive)
        return
    with tempfile.TemporaryDirectory() as tmp:
        if args.full:
            folder = args.full.resolve()
            folder.mkdir(parents=True, exist_ok=True)
            full(folder, archive)
        else:
            folder = Path(tmp)
            expand(archive, folder)
        actual = Path(tmp) / "actual.json"
        with redirect_stdout(io.StringIO()):
            project(root, folder, VARIANT, actual)
        compare(json.loads(actual.read_text()), json.loads(expected.read_text()))
        from sahyadri_mixture import run as mixture

        output = Path(tmp) / "mixture.json"
        with redirect_stdout(io.StringIO()):
            mixture(root, folder, VARIANT, output, actual)
        compare(
            json.loads(output.read_text()),
            json.loads((expected.parent / "sahyadri-mixture.json").read_text()),
        )
        from sahyadri_thinning import measure

        thinning = Path(tmp) / "thinning.json"
        with redirect_stdout(io.StringIO()):
            measure(root, folder, thinning)
        compare(
            json.loads(thinning.read_text()),
            json.loads((expected.parent / "sahyadri-thinning.json").read_text()),
        )
        print(
            "Sahyadri replay verified two backgrounds, five epochs, four tracer selections and three meshes."
        )


if __name__ == "__main__":
    main()
