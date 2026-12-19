"""Build the closed-network screening and its deterministic offline download."""

import base64, json, sys, zipfile
from pathlib import Path
from bell_story import Evidence
from same_note_story import tracks


def build(root, out):
    pub = root / "public"
    tracks(pub, out)
    e = Evidence(root)
    template = (root / "whitepaper/figures/same-note-player.html").read_text()
    captions = (
        "data:text/vtt;base64,"
        + base64.b64encode((pub / "same-note.vtt").read_bytes()).decode()
    )
    doc = template.replace("__CAPTIONS__", captions).replace(
        "__EVIDENCE__",
        json.dumps(dict(mean=e.anchor, error=e.error, A=e.means[0], B=e.means[1])),
    )
    fit = json.loads((root / "verification/results/gravity-bench.json").read_text())
    key = format(fit["caps"]["0.0001"]["roots"][0], ".13g")
    base = fit["A"]["growth"]["2.0"]
    values = {
        "A": base,
        "B": {k: v["growth"]["2.0"] for k, v in fit["models"][key]["scales"].items()},
    }
    coda = (
        "data:text/vtt;base64,"
        + base64.b64encode((pub / "gravity-afterword.vtt").read_bytes()).decode()
    )
    doc = doc.replace("__GRAVITY_DATA__", json.dumps(values)).replace(
        "__GRAVITY_CAPTIONS__", coda
    )
    results = root / "verification/results"

    def result(name):
        return json.loads((results / ("velocity-" + name + ".json")).read_text())

    predicted = result("theory")["epochs"]["paper"]
    light = result("weyl")["cases"]["paper"]
    survey = result("survey")["cases"]["primary"]["channels"]["free_k2"]
    measured = dict(
        matter=predicted["T"],
        c2=predicted["cancel_log_velocity_c2_Mpc_h_squared"],
        curvature=predicted["exp_I3"],
        light=light["T"],
        lightPrecision=light["sigma_log_T_for_3sigma"],
        D=survey["D"],
        score=survey["score"],
    )
    design = result("volume")
    combined = design["co_spatial_template_target"]
    measured.update(
        act=result("act")["cases"]["sharp"]["amplitude_tilt"]["D"],
        modes=design["fixed"]["low"]["long_modes"],
        paired=combined["Weyl_over_velocity_double_ratio"],
        pairedPrecision=100 * combined["log_sigma_for_three_sigma"],
    )
    joint = json.loads((results / "common-covariance.json").read_text())["conservative"]
    target = json.loads((results / "common-calibration.json").read_text())["result"]
    measured.update(
        gain=joint["D_gain_max"],
        required=target["external_sigma_required_3sigma"],
        internal=target["proxy_internal_sigma_c2"],
        amplitude=target["rms_signal_equivalent_c2_Mpc_h_squared"],
        floor=target["unconstrained_D"],
        quartic=target["independent_fits"]["perfect_targeted_plus_free_k4"],
    )
    halo_joint = json.loads((results / "common-joint.json").read_text())
    measured.update(
        haloBound=100
        * halo_joint["observed_halo_controls"]["A3"]["primary"]["std_bounds"][1],
        jointRequired=100 * halo_joint["design"]["required_external_sigma"],
    )
    independent = json.loads((results / "sahyadri-velocity.json").read_text())
    mixture = json.loads((results / "sahyadri-mixture.json").read_text())
    halves = json.loads((results / "sahyadri-thinning.json").read_text())
    measured["simulation"] = {
        key: {
            "selections": {
                label: [100 * fit["B"], 100 * fit["sigma_delete_mode"]]
                for label, fit in independent["fits"][name]["96"].items()
            },
            "width": 100 * mixture[name]["finite_fraction_error"],
        }
        for key, name in (
            ("fiducial", independent["reference"]),
            ("denser", independent["variant"]),
        )
    }
    measured["hostThinning"] = 100 * halves["halo_half_difference_over_two_rms"]
    measured["matterThinning"] = (
        100 * halves["absolute_particle_half_difference_over_two"]
    )
    coverage = json.loads((results / "sahyadri-coverage.json").read_text())
    measured["highRedshift"] = coverage["designs"]["only_above_1_4"][
        "separable_quadratic"
    ]
    study = json.loads((results / "high-redshift-anchor.json").read_text())
    measured["anchorStudy"] = {
        key: {
            scenario: {
                "stationary": 100
                * value["data_fit"]["stationary_quadratic"]["internal_sigma"],
                "quartic": 100
                * value["data_fit"]["quartic_each_epoch"]["internal_sigma"],
                "count": len(value["z"]),
            }
            for scenario, value in study[name].items()
            if scenario in ("high_only", "anchor_near_1", "anchor_near_onset")
        }
        for key, name in (("fiducial", "default2048"), ("denser", "var_Om_p2048"))
    }
    reconstruction = json.loads((results / "large-z2-reconstruction.json").read_text())
    reference = reconstruction["observed"]
    decision = reconstruction["decision"]
    measured["largeZ2"] = {
        "sites": 4096 * reference["round_pairs"],
        "coherence": reference["field_diagnostics"]["cic_96"]["matter_coherence"][-1][1],
        "sparseCoherence": reconstruction["early"]["1"]["field_diagnostics"]["cic_96"]["matter_coherence"][-1][1],
        "budget": 100 * decision["accuracy_target"],
        "passed": len(decision["passed_candidates"]),
        "total": len(decision["results"]),
        "idealLimit": reconstruction["rank"]["rank_counts"][str(reference["round_pairs"])]["split"]["optimistic_forecast_D_upper_bound_for_cutoff"],
    }
    staggered = json.loads((results / "staggered-z2-calibration.json").read_text())
    primary = staggered["physical"]
    measured["staggeredZ2"] = {
        "support": {
            f'{r["high_limit_hmpc_inverse"]:.2f}': {
                layout: {"kept": 100*(1 - q["science_shape_weight_in_null_space"]), "null": q["null_directions"]}
                for layout, q in r["comparison"].items()
            } for r in staggered["alias"]["controls"]
        },
        "fullCoherence": primary["diagnostics"]["methods"]["exact_aperture"]["physical_mode_coherence_by_band"][-1][1],
        "controlCoherence": staggered["downsample"]["diagnostics"]["methods"]["exact_aperture"]["physical_mode_coherence_by_band"][-1][1],
        "passed": len(primary["decision"]["passed"]),
        "testCount": len(primary["decision"]["results"]),
        "budget": 100*primary["decision"]["accuracy_target"],
    }
    volume = json.loads((results / "staggered-z2-full-volume.json").read_text())
    d = volume["diagnostics"]
    fit = volume["comparison"]
    measured["staggeredFull"] = {
        "siteCount": d["particles"]["site_count"],
        "centerCorrelation": d["split_coherence"]["ideal_center"][-1][1],
        "apertureCorrelation": d["split_coherence"]["spline_aperture"][-1][1],
        "qualified": sum(row["passed"] for row in fit.values()),
        "estimatorCount": len(fit),
        "budget": 100*fit["spline_aperture"]["target"],
    }
    joint = json.loads((results / "joint-halo-calibration.json").read_text())
    independent = joint["phases"]["independent"]
    measured["jointHalo"] = {
        "budget": 100*joint["signed_accuracy_budget"],
        "independentSites": independent["evidence"]["provenance"]["matter_sites"],
        "cases": {
            method: {case: (100*q["upper_abs_approx95"] if q.get("valid") else None)
                     for case, q in m["known"].items()}
            for method, m in independent["decision"].items()
        },
        "physicalSplit": 100 * joint["refinement"]["independent"]["pairs"]["particle_split"]["upper_abs_approx95"],
        "passedBoth": len(joint["passed_both"]),
    }
    window = json.loads((results / "window-cutoff-calibration.json").read_text())
    phases = {}
    for name, phase in window["phases"].items():
        decision = {
            model: {key: 100 * x["upper_abs_approx95"] if x["valid"] else None
                    for key, x in record.items() if key in ("combined", "particle_split", "halo_window")}
            for model, record in phase["decisions"].items()
        }
        phases[name] = {"cases": decision, "sites": phase["evidence"]["source"]["particle_sites"]}
    measured["windowCutoff"] = {
        "budget": 100 * window["signed_accuracy_budget"], "phases": phases,
        "qualified": len(window["qualified_both_phases"]),
    }
    halo_run = json.loads((results / "halo-weighting-calibration.json").read_text())
    measured["haloWeights"] = {
        "target": 100 * halo_run["signed_accuracy_budget"],
        "cases": {tag: {
            rule: {
                "effective": row["evidence"]["geometry"]["windows"]["main"]["weights"][rule]["effective_count"],
                "count": row["evidence"]["geometry"]["windows"]["main"]["count"],
                "bounds": {key: (100*v["upper_abs_approx95"] if v.get("valid") else None)
                           for key,v in fit.items() if key != "qualified"},
            } for rule,fit in row["fit_decisions"].items()
        } for tag,row in halo_run["runs"].items()},
        "qualified": len(halo_run["qualified_both_original_phases"]),
        "potential": halo_run["potential_closure"]["nodes"],
    }
    clocks = json.loads((results / "time-potential-dense.json").read_text())
    measured["clockTest"] = {
        "point": clocks["model"]["point"]["R"],
        "lapseFactor": clocks["two_sided_clocks"][0]["proper_clock_factor"],
        "windows": {name: {
            "ratio": row["same_weyl_ratio"],
            "redshift": row["z_effective"],
            "error": row["log_ratio_error_for_three_sigma"],
        } for name, row in clocks["samples"].items()},
    }
    near = json.loads((results / "nearby-lensing-forecast-fine.json").read_text())
    optical = json.loads((results / "nearby-shear-forecast.json").read_text())
    measured["nearbyVacuum"] = {
        "planck": near["windows"][1]["expected_Z_shared_fsky_approx"],
        "optical": optical["windows"][1]["expected_Z_shape_noise_only"],
        "area": optical["windows"][1]["needed_area_at_reported_density_for_Z3_deg2"],
        "overlap": near["pr3_shared_weighted_fsky"],
    }
    doc = doc.replace("__VELOCITY_EVIDENCE__", json.dumps(measured))
    (pub / "same-note.html").write_text(doc)


def package(root):
    pub = root / "public"
    z = pub / "same-note-screening.zip"
    paths = [
        "same-note.html",
        "same-note.mp4",
        "same-note-720p.mp4",
        "same-note.vtt",
        "gravity-afterword.mp4",
        "gravity-afterword-720p.mp4",
        "gravity-afterword.vtt",
        "gravity-afterword.jpg",
        "same-note-poster.jpg",
        "mono-whitepaper.pdf",
    ]
    with zipfile.ZipFile(z, "w", compression=zipfile.ZIP_STORED) as f:
        for name in paths:
            p = root / "whitepaper" / name if name.endswith("pdf") else pub / name
            data = p.read_bytes()
            if name.endswith("html"):
                data = data.replace(
                    b"private file research/imagined-cosmos/whitepaper/mono-whitepaper.pdf at monorepo cosmos-observed-evidence-film-4k-20261126",
                    b"mono-whitepaper.pdf",
                ).replace(
                    b'<a href="same-note-screening.zip" download>Download the offline screening</a>',
                    b"",
                )
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 26, 0, 0, 0))
            info.external_attr = 0o644 << 16
            f.writestr(info, data)
    if z.stat().st_size >= 100 * 1024**2:
        raise ValueError(("Git individual file size", z.stat().st_size))
    with zipfile.ZipFile(z) as f:
        assert not f.testzip()
    print("ZIP", z.stat().st_size)


if __name__ == "__main__":
    cmd, root, out = sys.argv[1:]
    if cmd == "build":
        build(Path(root), Path(out))
    elif cmd == "package":
        package(Path(root))
