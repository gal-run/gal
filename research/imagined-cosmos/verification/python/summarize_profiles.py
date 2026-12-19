"""Assemble matched observations, refinements, and independent replay controls."""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path


PANELS = {
    "pantheonplus": ("none", "des-y1", "pr4", "pr4-des-y1"),
    "desdovekie": ("none", "des-y1"),
}
PR4_SOURCE = "https://github.com/carronj/planck_PR4_lensing/tree/e08f1dc256f0c442662a708eb22e2cb488408fee"


def report_value(path):
    body = path.read_text()
    start = body.rfind("\n{")
    assert start >= 0, path
    data, _ = json.JSONDecoder().raw_decode(body[start + 1:])
    return data


def stored(root, prefix):
    return json.loads((root / prefix / "result.json").read_text())


def input_provenance(packages):
    data = packages / "data"
    targets = ("planck_2018_lowT_native", "planck_sroll2_lowE_native", "planck_NPIPE_CamSpec",
               "bao_data/desi_bao_dr2", "des_data")
    result = {}
    for name in targets:
        folder = data / name
        assert folder.is_dir(), folder
        files = {}
        for path in sorted(folder.rglob("*")):
            if path.is_file() and not path.name.startswith("."):
                with path.open("rb") as stream:
                    digest = sha256()
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                files[str(path.relative_to(data))] = {"bytes": path.stat().st_size, "sha256": digest.hexdigest()}
        assert files, folder
        result[name] = files
    return result


def summary(root, packages):
    checks = {}
    fits = {}
    for sample, panels in PANELS.items():
        fits[sample] = {}
        for panel in panels:
            reference = dict()
            for model in ("lcdm", "cpl"):
                prefix = f"{sample}-{model}-{panel}"
                original = prefix if (root / prefix / "result.json").is_file() else prefix + "-retry"
                first = stored(root, original)
                final = stored(root, prefix + "-refine")
                assert (first["lensing"], first["cosmology"], first["supernovae"]) == (panel, model, sample)
                assert (final["lensing"], final["cosmology"], final["supernovae"]) == (panel, model, sample)
                assert first["chi2_by_likelihood"].keys() == final["chi2_by_likelihood"].keys()
                assert math.isclose(final["chi2_total"],sum(final["chi2_by_likelihood"].values()),rel_tol=0,abs_tol=1e-7)
                refinement = final["penalized_chi2"] - first["penalized_chi2"]
                assert refinement <= 0.01, (prefix, refinement)
                replay = report_value(root / f"replay-{prefix}.log")
                assert replay["source_cosmology"] == replay["replay_cosmology"] == model
                assert replay["supernovae"] == sample and replay["lensing"] == panel
                checks[prefix] = {
                    "first_pass_parameters": first["parameters"],
                    "first_pass_penalized_chi2": first["penalized_chi2"],
                    "first_rhoend": first["rhoend"], "refinement_change": refinement,
                    "cold_replay": replay,
                }
                final["derived"]["S8"] = final["derived"]["sigma8"] * math.sqrt(final["derived"]["Omega_m"] / .3)
                reference[model] = final
            lcdm, cpl = reference["lcdm"], reference["cpl"]
            assert lcdm["chi2_by_likelihood"].keys() == cpl["chi2_by_likelihood"].keys()
            assert set(cpl["parameters"]) - set(lcdm["parameters"]) == {"w0_fld", "wa_fld"}
            assert set(lcdm["parameters"]) <= set(cpl["parameters"])
            fits[sample][panel] = {
                "models": reference,
                "delta_chi2_lcdm_minus_cpl": lcdm["chi2_total"] - cpl["chi2_total"],
                "delta_penalized_chi2_lcdm_minus_cpl": lcdm["penalized_chi2"] - cpl["penalized_chi2"],
                "delta_chi2_by_likelihood": {key: lcdm["chi2_by_likelihood"][key] - chi
                                            for key, chi in cpl["chi2_by_likelihood"].items()},
            }
        baseline = fits[sample]["none"]["delta_penalized_chi2_lcdm_minus_cpl"]
        for panel in panels:
            fit = fits[sample][panel]
            if panel != "none":
                fit["change_in_advantage_on_adding_lensing"] = fit["delta_penalized_chi2_lcdm_minus_cpl"] - baseline
    return {
        "meaning_of_positive_delta": "The best fit in the evolving CPL model scores lower than the best fit in flat LCDM",
        "profiles": fits, "controls": checks,
        "nested_limit": {
            label: report_value(root / f"nested-{label}.log") for label in ("none", "des-y1", "pr4", "pr4-des-y1")
        },
        "pr4_lensing_package": {"version": "1.0.3", "source": PR4_SOURCE},
        "input_bytes_and_sha256": input_provenance(packages),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outputs", type=Path)
    parser.add_argument("--packages", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(summary(args.outputs, args.packages), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
