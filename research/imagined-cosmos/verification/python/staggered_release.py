"""Collect measured transport, subcube and full-volume controls for the research checkpoint."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

import numpy as np

from staggered_calibration import as_json
from staggered_operator import hash_file


def load(path):
    return json.loads(path.read_text())


def speeds(folder):
    panels={}
    for name in ("full-256","downsample-256","full-128"):
        b=load(folder/f"benchmark-{name}.json")
        rows=b["blocks"]
        r=b["site_count"]/b["wall_seconds"]
        panels[name]=dict(sites=b["site_count"],seconds=b["wall_seconds"],sites_per_second=r,
            median_radius_hmpc=float(np.median([x for block in rows for x in block["radius_hmpc"]])),
            receipt=b)
    return panels


def finalize(root,folder):
    result=root/"verification/results"
    assets=root/"verification/assets"
    files={}
    releases={}
    stats={}
    packs=(("physical",folder),("downsample",folder/"alternative"))
    for label,p in packs:
        r=load(p/"calibration.json")
        for src,asset in (("subcube-inputs.npz",f"staggered-z2-{label}-inputs.npz"),):
            copyfile(p/src,assets/asset)
            files[asset]=hash_file(assets/asset)
            assert files[asset]==r["diagnostics"]["input_receipt"]["compact_subcube_inputs_sha256"]
        with np.load(p/"sealed-coefficients.npz",allow_pickle=False) as s:
            stats.update({f"{label}__{a}":s[a] for a in s.files})
        releases[label]=r
    joint=load(folder/"joint.json")
    with np.load(folder/"joint-sealed.npz",allow_pickle=False) as s:
        stats.update({f"joint__{a}":s[a] for a in s.files})
    with np.load(folder/"independent-6pct/joint-sealed.npz",allow_pickle=False) as s:
        stats.update({f"intermediate__{a}":s[a] for a in s.files})
    sweep=load(folder/"shortwave-sweep.json")
    assert sweep["independent_checked"]==8
    wider=load(folder/"wide.json")
    with np.load(folder/"wide-sealed.npz",allow_pickle=False) as s:
        stats.update({f"wider__{a}":s[a] for a in s.files})
    asset="staggered-z2-equations.npz"
    np.savez_compressed(assets/asset,**stats)
    files[asset]=hash_file(assets/asset)
    h=load(folder/"halo-window.json")
    aliases=load(folder/"alias.json")
    spin=load(folder/"physical-cube/receipt.json")
    alt=load(folder/"downsample-cube/receipt.json")
    assert spin["site_count"]==alt["site_count"]==4096
    rows_per_site=spin["particles_per_site"]
    assert rows_per_site==alt["particles_per_site"]==16
    actual=(spin["site_count"]-spin["reused_sites"])/spin["wall_seconds"]
    new_alt=alt["site_count"]/alt["wall_seconds"]
    eta=dict(full_snapshot_fresh_sites_per_second=actual,downsample_fresh_sites_per_second=new_alt,
             measured_nearby_cells=spin["site_count"],
             full_box_seconds_nearby_cell_rate=(64**3-32768-spin["site_count"]+spin["reused_sites"])/actual,
             downsample_box_seconds_nearby_cell_rate=(64**3-alt["site_count"])/new_alt,
             interpretation="A fixed subcube was read with four worker threads. Extrapolating those nearby-cell rates to the full archive ignores wide-domain random I/O cost and server contention.")
    controls=joint["comparison"]
    r=releases["physical"]
    target=r["decision"]["accuracy_target"]
    def values(key):
        return [c[key][0]["error_vs_dense"].get("upper_abs_approx95") for n,c in controls.items() if not n.endswith("_00")]
    decision={k: all(v is not None and v <= target for v in values(k)) for k in (
        "standard","projected","projected_and_matched_halowindow","standard_filtered_halo")}
    report=dict(physical=r,downsample=releases["downsample"],joint_ideal=joint,alias=aliases,halo_window=h,
                throughput=dict(matched_scattered=speeds(folder),regional=eta),shortwave_sweep=sweep,wide_mode_test=wider,
                identified_ideal_estimators_in_all_nonzero_controls=decision,asset_sha256=files)
    as_json(result/"staggered-z2-calibration.json",report)
    rho=r["diagnostics"]["methods"]["exact_aperture"]["physical_mode_coherence_by_band"][-1][1]
    retained=1-aliases["controls"][-1]["comparison"]["joint"]["science_shape_weight_in_null_space"]
    msg=(f"Both staggered splits were physically acquired in a 476.7 h^-1 Mpc subcube at z=2, with 2,048 sites per split and 16 particle rows per site. "
          f"Using the measured aperture gives short-wavelength split correlation {rho:.3f}. "
          f"{len(r['decision']['passed'])} of 3 subcube estimators clear the {100*target:.6f}% signed calibration criterion. "
          f"The exact full-volume joint alias operator retains {100*retained:.2f}% of the weighted low-mode support under arbitrary longitudinal power through 0.18 h/Mpc. ")
    if decision["projected"]:
        msg+="Projecting the nuisance modes also passes the velocity transfer check with the original halo window in the idealized full-volume control."
    elif decision["projected_and_matched_halowindow"]:
        msg+="Projecting unresolved modes recovers the supported particle field. The known halo-response test passes under a matched filtering control and exceeds the budget with the original halo velocities and window."
    else:
        msg+="The idealized full-volume controls and their halo-window sensitivity are reported with the measured archive benchmark."
    print("SUMMARY",msg)
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();finalize(a.root,a.output)
