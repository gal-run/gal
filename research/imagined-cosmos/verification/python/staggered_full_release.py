"""Archive and independently replay the physical full-volume velocity calibration."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

import numpy as np

from large_z2_blind import design_for
from large_z2_independent import check as independent_fit, jackknife, quadrature
from sahyadri_replay import compare
from staggered_full import check
from staggered_operator import hash_file
from staggered_mesh import replay as verify_mesh
from staggered_mesh_check import check as verify_corrected


def verify(root):
    verification=root/"verification"
    d=json.loads((verification/"results/staggered-z2-full-volume.json").read_text())
    reference=json.loads((verification/"results/staggered-z2-full-blind-commitment.json").read_text())
    raw=(json.dumps(d["truth"],sort_keys=True)+"\n").encode()
    assert d["commitment"]==reference and reference["answer_sha256"]==sha256(raw).hexdigest()
    p=verification/"assets/staggered-z2-full-equations.npz"
    assert d["diagnostics"]["equations_sha256"]==hash_file(p)
    assert d["diagnostics"]["particles"]["site_count"]==262144
    compare(check(root,p,d["truth"],d["diagnostics"]),d["comparison"])
    basis,w=quadrature(design_for(root))
    audited=0
    with np.load(p,allow_pickle=False) as f:
        for method in ("ideal_center","spline_aperture"):
            for case in ("band_limited","unresolved"):
                dense=f[case+"__dense"]
                ds=f[case+"__"+method]
                for j in range(2):
                    target=d["comparison"][method]["known"][case][j]
                    a=independent_fit(ds[j,2],basis,w,1)
                    b=independent_fit(dense[j,2],basis,w,1)
                    assert b is not None
                    if a is None:
                        assert not target["valid"]
                    else:
                        change=a[0]-b[0]
                        error=jackknife(a[1]-b[1])
                        np.testing.assert_allclose(
                            (change,abs(change)+1.96*error),
                            (target["node_difference"],target["upper_abs_approx95"]),atol=3e-10,rtol=5e-9)
                    audited+=1
    if "mesh_sensitivity" in d:
        stats=verification/"assets/staggered-z2-full-halowindow.npz"
        measured=d["mesh_sensitivity"]
        assert hash_file(stats)==measured["equations_sha256"]
        compare(verify_mesh(root,stats),measured["measured"])
        fixed=d["corrected_halo_recheck"]
        auxiliary=verification/"assets/staggered-z2-corrected-halowindow.npz"
        assert hash_file(auxiliary)==fixed["asset_sha256"]
        compare(verify_corrected(root,auxiliary,d["truth"],measured),fixed["comparison"])
        print("MESH_REPLAY", "both mass cuts and both assignment schemes",flush=True)
    assert audited==8
    print("FULL_REPLAY",audited,"separate eigensolver comparisons and all main reported results",flush=True)
    return d


def archive(root,folder):
    verification=root/"verification"
    copyfile(folder/"physical-full-equations.npz",verification/"assets/staggered-z2-full-equations.npz")
    copyfile(folder/"physical-full.json",verification/"results/staggered-z2-full-volume.json")
    check_data=verify(root)
    p=check_data["diagnostics"]
    report=check_data["comparison"]
    participants=len([x for x in report.values() if x["passed"]])
    corr=p["split_coherence"]["spline_aperture"][-1][1]
    target=report["spline_aperture"]["target"]
    text=(f"The full-volume 1% FLAMINGO snapshot supplied {p['particles']['site_count']:,} native cells and "
          f"{p['particles']['site_count']*p['particles']['particles_per_site']:,} position–velocity records. "
          f"The measured-aperture split correlation in the shortest tested band is {corr:.3f}. "
          f"{participants} of {len(report)} estimators cleared all {100*target:.6f}% accuracy checks. ")
    a=report["spline_aperture"]["known"]["unresolved"][0].get("upper_abs_approx95")
    if a is not None:
        text+=f"The hidden response with added short-wavelength power gives a {100*a:.4f}% upper error bound with the aperture estimator."
    print("SUMMARY",text,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("--source",type=Path)
    a=p.parse_args()
    if a.source:
        archive(a.root,a.source)
    else:
        verify(a.root)
