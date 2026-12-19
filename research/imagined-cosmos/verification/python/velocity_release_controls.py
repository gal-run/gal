"""Verify both compiled survey inputs through the original authors' pinned Python loaders."""

from pathlib import Path
import importlib.util
import urllib.request
import hashlib
import json
import sys
import numpy as np
from velocity_inputs import SAMPLES, filenames

ORIGINALS = {
    "pk": (
        "https://raw.githubusercontent.com/fbeutler/pk_tools/953f452f299ec5c7c3a8e8e098ab9f361a811232/pk_tools.py",
        "818898a7f952d2398ac232126336743965ca24fc6616ecdc556fdbdf6c76c069",
    ),
    "act": (
        "https://raw.githubusercontent.com/ACTCollaboration/act_dr6_lenslike/b386ddbb5821c1216c709f051c9289292f174d30/act_dr6_lenslike/act_dr6_lenslike.py",
        "dc8148148f55c6a319b82e81a66b1d1567c2c8e9d96b1319589828fcd462c284",
    ),
}


def loader(folder, key):
    url, digest = ORIGINALS[key]
    p = folder / f"velocity-pinned-{key}.py"
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(url, timeout=60).read())
    if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected {key} loader")
    spec = importlib.util.spec_from_file_location(f"velocity_official_{key}", p)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(root, folder):
    raw = loader(folder, "pk")
    with np.load(root / "verification/assets/velocity-spectrum-inputs.npz") as reduced:
        for sample in SAMPLES:
            q = raw.read_power(str(folder / filenames(sample)["P"]))
            k, p = raw.dict_to_vec(q)
            # First no-mode bins can be masked. Verify all populated bins across the release.
            supported = np.asarray(q["Nmodes"]) > 0
            np.testing.assert_allclose(
                reduced[sample + "_k"][supported],
                np.asarray(k)[:40][supported],
                rtol=1e-12,
                atol=0,
            )
            np.testing.assert_allclose(
                reduced[sample + "_observed"].reshape(5, -1)[:, supported],
                p.reshape(5, -1)[:, supported],
                rtol=1e-12,
                atol=0,
            )
    official = loader(folder, "act")
    ref = official.load_data(
        ddir=str(folder / "act"),
        variant="act_baseline",
        lens_only=True,
        like_corrections=False,
        nsims_act=792,
        trim_lmax=2998,
    )
    with np.load(root / "verification/assets/velocity-lensing-inputs.npz") as reduced:
        for original, key in (
            ("binmat_act", "binning"),
            ("data_binned_clkk", "observed"),
            ("cov", "cov"),
        ):
            np.testing.assert_allclose(
                reduced[key], ref[original], rtol=1e-12, atol=0.0
            )
        precision = (
            np.linalg.inv(reduced["cov"]) * (792 - len(reduced["observed"]) - 2) / 791
        )
        np.testing.assert_allclose(precision, ref["cinv"], rtol=2e-11, atol=1e-7)
        bins = list(reduced["binning"].shape)
    out = dict(
        modules={k: {"url": v[0], "sha256": v[1]} for k, v in ORIGINALS.items()},
        galaxy_samples=list(SAMPLES),
        checked="All populated original bins and all five multipoles. ACT standardizer, retained data, CMB-marginalized covariance and simulator-count precision.",
        ACT_shape=bins,
        ACT_precision_fractional_error=float(
            np.linalg.norm(precision - ref["cinv"]) / np.linalg.norm(precision)
        ),
    )
    (root / "verification/results/velocity-loader-parity.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    print(
        "Primary release code agrees",
        out["ACT_shape"],
        out["ACT_precision_fractional_error"],
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
