"""Replay matched best fits and the nested LCDM limit with the full numerical likelihoods."""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from cobaya.model import get_model

from profile_current_dark_energy import ROOT, REFERENCE, build


def model_for(args, record, model_name=None):
    config = SimpleNamespace(
        cosmology=model_name or record["cosmology"],
        mode="evaluate",
        lensing=record["lensing"],
        packages=args.packages,
        sn=record["supernovae"],
        start=None,
    )
    info, reference = build(config)
    point = {key: record["parameters"].get(key, value) for key, value in reference.items()}
    return get_model(info), point


def likelihood_values(model, point):
    posterior = model.logposterior(point)
    if not math.isfinite(posterior.logpost):
        raise ValueError("The likelihood returned a non-finite posterior at the requested point")
    return {key: float(-2 * value) for key, value in zip(model.likelihood.keys(), posterior.loglikes)}


def full_supernova(model, point, record, raw_root):
    sys.path.insert(0, str(ROOT / "scripts"))
    from exact_rvm_reference import SnFull, load_sn_full

    sn_fixture = ROOT / "data/dr2-exact" / REFERENCE.SN_FIXTURES[record["supernovae"]]
    encoded = sn_fixture.read_bytes()
    assert sha256(encoded).hexdigest() == record["fixed_supernova_fixture_sha256"]
    for raw_name, checksum in json.loads(encoded)["sha256"].items():
        assert sha256((raw_root / raw_name).read_bytes()).hexdigest() == checksum
    data = SnFull(*load_sn_full(record["supernovae"], str(raw_root)))
    model.add_requirements({"angular_diameter_distance": {"z": np.unique(data.z_hd)}})
    scores = likelihood_values(model, point)
    distances = (1 + data.z_hd) * model.provider.get_angular_diameter_distance(data.z_hd)
    residual = data.mag - 5 * np.log10(distances)
    residual -= residual[0]
    exact = float(residual @ data.p_mat @ residual)
    compressed = scores["sn_" + record["supernovae"]]
    assert abs(exact - compressed) < .01
    return {
        "observations": data.n, "full_covariance_chi2": exact,
        "compressed_chi2": compressed, "full_minus_compressed_chi2": exact - compressed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--packages", type=Path, required=True)
    parser.add_argument("--raw-sn", type=Path)
    parser.add_argument("--nested", action="store_true",
                        help="evaluate the CPL model at the same LCDM parameters with wa=0 and w0=-1")
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    model, point = model_for(args, record, "cpl" if args.nested else None)
    if args.nested:
        assert record["cosmology"] == "lcdm"
        point.update({"w0_fld": -1, "wa_fld": 0})
    replay = likelihood_values(model, point)
    differences = {key: replay[key] - value for key, value in record["chi2_by_likelihood"].items()}
    assert abs(sum(differences.values())) < .01, differences
    assert max(abs(value) for value in differences.values()) < .01, differences
    output = {
        "source_cosmology": record["cosmology"], "replay_cosmology": "cpl" if args.nested else record["cosmology"],
        "supernovae": record["supernovae"], "lensing": record["lensing"],
        "replayed_chi2": replay, "difference_per_likelihood": differences,
        "change_in_total_chi2": float(sum(differences.values())),
    }
    if args.raw_sn:
        output["raw_supernova"] = full_supernova(model, point, record, args.raw_sn)
    if "des_y1.shear" in model.likelihood:
        shear = model.likelihood["des_y1.shear"]
        output["shear_components"] = list(shear.used_types)
        output["shear_measurements"] = len(shear.used_items)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
