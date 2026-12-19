"""Profile flat LCDM and CPL with matched public Planck, DESI, and SN likelihoods."""

import argparse
from hashlib import sha256
import importlib.util
from importlib.metadata import version
import json
import math
from pathlib import Path

from cobaya.component import get_component_class
from cobaya.model import get_model
from cobaya.run import run

# The previous running-vacuum profile already defines the common Planck likelihoods,
# cosmological and foreground parameters, and public SN options.
ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = ROOT / "scripts" / "planck-geff-profile.py"
SPEC = importlib.util.spec_from_file_location("planck_profile_reference", PREVIOUS)
REFERENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REFERENCE)

CPL_BOUNDS = {"w0_fld": (-3.0, -0.2), "wa_fld": (-4.0, 3.0)}
CPL_START = {"w0_fld": -.83, "wa_fld": -.6}
CPL_PROPOSAL = {"w0_fld": .08, "wa_fld": .25}


def early_dark_energy_prior(w0_fld, wa_fld):
    # For this observed late-universe parametrization, dark energy must become
    # subdominant with respect to matter as a -> 0.
    return 0 if w0_fld + wa_fld < 0 else -math.inf


def build(args):
    ref = dict(REFERENCE.DESI_FULL_CMB_BESTFIT["params"])
    if args.cosmology == "cpl":
        ref.update(CPL_START)
    galaxy = args.lensing in ("des-y1", "pr4-des-y1")
    shear_params = get_component_class("des_y1.shear", "likelihood").get_defaults()["params"] if galaxy else {}
    for name, settings in shear_params.items():
        if "prior" in settings:
            ref[name] = settings["ref"]["loc"]
    if args.start:
        previous = json.loads(args.start.read_text())
        assert previous["cosmology"] == args.cosmology
        ref.update({key: value for key, value in previous["parameters"].items() if key in ref})
    info = REFERENCE.build_info(0.0, str(args.packages), ref, False, True, sn=args.sn)
    if galaxy:
        info["likelihood"]["des_y1.shear"] = None
        for name, settings in shear_params.items():
            if "prior" in settings:
                info["params"][name] = {**settings, "ref": ref[name]}
    info["params"]["Omega_m"] = None
    info["params"]["sigma8"] = None
    if args.cosmology == "cpl":
        for key, (low, high) in CPL_BOUNDS.items():
            info["params"][key] = {"prior": {"min": low, "max": high},
                                   "ref": ref[key], "proposal": CPL_PROPOSAL[key]}
        extra = info["theory"]["classy"]["extra_args"]
        extra.update({"Omega_Lambda": 0, "use_ppf": "yes"})
        info["prior"] = {"subdominant_early_fluid": early_dark_energy_prior}
    if args.lensing in ("pr4", "pr4-des-y1"):
        info["likelihood"]["planckpr4lensing.PlanckPR4Lensing"] = None
    if args.mode == "minimize":
        info["output"] = str(args.output / "fit")
        info["force"] = False
        info["sampler"] = {
            "minimize": {
                "method": "bobyqa",
                "ignore_prior": False,
                "best_of": 1,
                "max_evals": args.max_evals,
                "override_bobyqa": {"rhoend": args.rhoend},
            }
        }
    return info, ref


def calibration_penalty(point, parameter_specs):
    gaussian = {name: settings["prior"] for name, settings in parameter_specs.items()
                if isinstance(settings, dict) and settings.get("prior", {}).get("dist") == "norm"}
    return sum(((point[name] - prior["loc"]) / prior["scale"])**2
               for name, prior in gaussian.items())


def result_record(args, info, point, chis, derived):
    total = float(sum(chis.values()))
    total_penalty = float(calibration_penalty(point, info["params"]))
    params = {key: float(value) for key, value in point.items()}
    record = {
        "cosmology": args.cosmology,
        "supernovae": args.sn,
        "lensing": args.lensing,
        "parameters": params,
        "chi2_by_likelihood": chis,
        "chi2_total": total,
        "gaussian_foreground_penalty": total_penalty,
        "penalized_chi2": total + total_penalty,
        "derived": derived,
        "theory": info["theory"],
        "versions": {name: version(name) for name in ("cobaya", "classy", "py-bobyqa", "numpy", "scipy")},
        "rhoend": args.rhoend if args.mode == "minimize" else None,
        "max_evals": args.max_evals if args.mode == "minimize" else None,
        "fixed_supernova_fixture_sha256": sha256(
            (ROOT / "data/dr2-exact" / REFERENCE.SN_FIXTURES[args.sn]).read_bytes()
        ).hexdigest(),
    }
    if args.mode == "minimize":
        (args.output / "result.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("evaluate", "minimize"))
    parser.add_argument("--cosmology", choices=("lcdm", "cpl"), required=True)
    parser.add_argument("--packages", type=Path, required=True)
    parser.add_argument("--sn", choices=("pantheonplus", "desdovekie"), required=True)
    parser.add_argument("--lensing", choices=("none", "pr4", "des-y1", "pr4-des-y1"), required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--start", type=Path)
    parser.add_argument("--rhoend", type=float, default=.025)
    parser.add_argument("--max-evals", type=int, default=2400)
    args = parser.parse_args()
    if args.mode == "minimize" and not args.output:
        parser.error("--output is required for minimization")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
    info, point = build(args)
    if args.mode == "evaluate":
        model = get_model(info)
        posterior = model.logposterior(point)
        assert math.isfinite(posterior.logpost)
        chis = {key: float(-2 * val) for key, val in zip(model.likelihood.keys(), posterior.loglikes)}
        output = result_record(args, info, point, chis, {})
    else:
        _, sampler = run(info)
        minimum = sampler.products()["minimum"]
        point = {name: float(minimum[name]) for name in point}
        chis = {column.removeprefix("chi2__"): float(minimum[column])
                for column in minimum.data.columns if column.startswith("chi2__")}
        # Cobaya also records "chi2__CMB", "chi2__BAO" and "chi2__SN" group totals.
        chis = {key: chis[key] for key in info["likelihood"]}
        assert abs(sum(chis.values()) - float(minimum["chi2"])) < 1e-5
        derived = {key: float(minimum[key]) for key in ("Omega_m", "sigma8", "rs_drag")
                   if key in minimum.data.columns}
        output = result_record(args, info, point, chis, derived)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
