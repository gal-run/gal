"""Verify the experimental claims and hashes after a fresh GitHub object restore."""
from hashlib import sha256
from pathlib import Path
import json,re
def verify(v):
    def result(n):return json.loads((v/"results"/("phase-"+n+".json")).read_text())
    lean=(v/"lean/PhaseVacuum.lean").read_text();audit=(v/"results/phase-lean-audit.txt").read_text()
    names=set(re.findall(r"^theorem (\w+)",lean,re.M))
    logs=set(re.findall(r"^'PhaseVacuum\.(\w+)' (?:depends on axioms|does not depend on any axioms)",audit,re.M))
    assert len(names)==35 and names==logs==set(re.findall(r"^#print axioms PhaseVacuum\.(\w+)",lean,re.M))
    assert not re.search(r"\b(sorry|admit|axiom)\b",lean)
    assert not any(s in audit for s in ("sorryAx","warning:","error:","trustCompiler","native_decide","ofReduceBool"))
    s=result("spectrum");n,i=s["cases"]
    assert abs(s["reference_eV4"]/2.51451433e-11-1)<1e-7 and n["inversions"][0]["beta_eV"] is None
    assert .1963<i["inversions"][0]["beta_eV"]<.1964 and abs(n["mass_clock_ratio"]+.5228)<1e-5
    assert all(max(t["max_rel"] for t in case["spectral_checks"])<2e-8 for case in (n,i))
    assert all(.995<t["radial_cutoff_in_units_of_spectral_span"][-1][-1]<1 for t in result("cutoff").values())
    regions=result("region")["conditional_slices"]
    assert regions["normal"]["3"]["sample_count"]>5000 and regions["normal"]["3"]["matches_majorana"]==0
    assert .427<regions["normal"]["3"]["ranges"]["majorana_max_ratio"][1][-1]<.428
    contours=json.loads((v/"inputs/phase-contours.json").read_text())
    assert all(q["agreement"]>.993 and q["pixels"]>4000 for q in contours["independent_raster"].values())
    u=result("uniform");assert u["nominal"]["boxes"]>1000 and u["nominal"]["largest_leaf_upper_approx"]<.99
    assert u["stress"][3]["numerically_attained_Dirac_ratio"]>1 and u["stress"][0]["numerically_attained_Dirac_ratio"]<.87
    mo=result("mass")["conditional"]["inverted"]["2"]
    assert .0690<mo["double_beta_range_eV"][0]<.0691 and 1.18e27<mo["conservative_xenon_half_life_yr"]<1.19e27
    assert mo["sum_range_eV"][1]-mo["sum_range_eV"][0]<2.1e-7
    r=result("rival")["inverted"]["design"]["matched"]
    assert 1.92e-8<r["whole"]["sigma_independent_ratio"]<1.94e-8 and 4.5e-12<r["near_lab"]["sigma_independent_ratio"]<4.7e-12
    for h in result("harmonics").values():
        assert abs(h["threshold"]["scaled_sequence"][-1][-1]-1)<.00001 and abs(h["gapped"]["scaled_sequence"][-1][-1]-1)<.004
    for rows in result("lift").values():
        assert rows[0]["winding"] is None and abs(rows[1]["winding"][1]-1)<1e-13
        assert max(x["max_abs_Dirac_residual"] for x in rows)<1e-16
    dy=result("dynamics")["models"]
    assert .281<dy["0.1"]["first_acceleration_exit_H0"]<.282 and dy["3.0"]["first_acceleration_exit_H0"] is None
    assert len(result("sources")["papers"])==8 and sum("pages_with_terms" in p for p in result("sources")["papers"])==6
    replay=result("replay");assert len(replay["cases"])==9 and all(r["identical_bytes"] for r in replay["cases"])
    for p,h in replay["inputs"].items():assert sha256((v/"inputs"/p).read_bytes()).hexdigest()==h
    for r in replay["cases"]:assert sha256((v/"results"/("phase-"+r["script"]+".json")).read_bytes()).hexdigest()==r["sha256"]
    env=result("environment");assert len(env["mathlib"])==40 and "v4" in env["lean_toolchain"]
    return len(names)
if __name__=="__main__":print("Verified",verify(Path(__file__).resolve().parents[1]),"kernel statements and nine replayed calculations.")
