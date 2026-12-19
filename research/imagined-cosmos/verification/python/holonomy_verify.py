"""Check the released work against the physical questions, kernel output and independent numerical receipts."""
from hashlib import sha256
from pathlib import Path
import json,re
V=Path(__file__).resolve().parents[1]


def verify(v):
    def get(name):return json.loads((v/"results"/("holonomy-"+name+".json")).read_text())
    lean=(v/"lean/CompactHolonomy.lean").read_text()
    proofs=re.findall(r"^theorem (\w+)",lean,re.M)
    names=re.findall(r"^#print axioms CompactHolonomy\.(\w+)",lean,re.M)
    assert len(set(proofs))==55 and proofs==names
    audit=(v/"results/holonomy-lean-audit.txt").read_text()
    observed=re.findall(r"^'CompactHolonomy\.(\w+)' (?:depends on axioms|does not depend on any axioms)",audit,re.M)
    assert observed==names
    assert not re.search(r"\b(?:sorry|sorryAx|admit|axiom|native_decide|ofReduceBool)\b",lean,re.M)
    assert not any(x in audit for x in ("sorryAx","warning:","error:","Lean.trustCompiler","ofReduceBool"))
    k=get("wilson")["cases"]["one_keV"]
    assert -1156952<k["log10_leading_abs_m2ell2"]<-1156950 and k["uniform_log10_relative_error_upper"]<-1157015
    ss=get("spin");assert ss["common_phase_flip_count"]==0
    assert [r["fixed_color_period_in_electron_turns"] for r in ss["quotient_classes"]]==[6,3,6,3]
    assert [r["center_compensated_period_in_electron_turns"] for r in ss["quotient_classes"]]==[6,3,2,1]
    c=get("circle")["cases"];p=c["one_keV"]["angles"]["pi"]
    assert len(p["extrema"])==3 and 1.934e6<p["extrema"][2]["inverse_length_eV"]<1.935e6
    assert abs(c["one_keV"]["false_energy_eV4"])<abs(p["extrema"][2]["U_eV4"])*1e-42
    cert=get("certificate")
    for key,bounds in [("4",[1700130,1700200]),("5",[983620,983660])]:
        box=cert["critical_mass_boxes"][key];cells=box["strict_positive_cells"]
        assert box["critical_mass_bracket_eV"]==bounds and len(cells)>700 and cells[0][0]==20000 and cells[-1][1]==5000000
        assert all(a[1]==b[0] for a,b in zip(cells,cells[1:])) and min(c[2] for c in cells)>0 and box["rigorous_upper_at_witness"].startswith("[-")
    assert float(cert["one_keV_zero_interval"]["strict_lower_bound_eV4"])==8e23
    assert get("threshold")["floors"]["one_keV"]["ratio_to_cosmological_reference"]>3e34
    assert 195800<get("scan")["cases"]["one_keV"]["planar"]["turning_h_eV"]<195900
    cases=get("bounce")["cases"];assert {r["method"] for r in cases}=={"areal","proper"}
    for row in [*cases,*get("center")["cases"]]:
        assert 1.2958e78 <row["action_B"]<1.2959e78
    assert all(abs(r["boundary_match_residual"])<2e-6 and 1.28e-23<r["displacement"]<1.29e-23 for r in get("center")["cases"])
    m=get("modes");assert m["charged_pion_to_electron_derivative_uniform_upper"]<1e-26
    for r in m["radial_real_gauge"]:
        assert len(r["normalized_variation_eigenvalues"])==6 and max(r["normalized_variation_eigenvalues"])<0
        assert r["min_Q"] < -1e8
    for r in get("jacobi")["checks"]:
        assert .931<r["regular_source_derivative"]<.933 and r["fractional_difference"]<1e-4
        assert len(r["crossings"])==2 and all(abs(c["canonical_wronskian_ratio"]-1)<1e-7 for c in r["crossings"])
    for r in get("response")["cases"]:
        assert set(r["inputs"])=={"-1.0","0.0","1.0","10000.0"} and 6e-4<r["inputs"]["10000.0"]["fractional_action_shift"]<8e-4
    qed=get("qed");assert qed["source"]=="10.1088/1475-7516/2020/03/003"
    q=qed["orders"]["3"];assert 1360<q["critical_sterile"]["5"]["change_from_one_loop_eV"]<1380 and 1.30e78<q["saddle"]["action_B"]<1.31e78
    assert 8.4e23<q["fixed_radius_floor_eV4"]<8.5e23
    pi=get("pion");px=pi["comparison"];assert 3.81<pi["cases"]["one_keV"]["shift_ppm"]<3.83 and 1.27<px["three_sigma_total_relative_precision_ppm"]<1.28
    assert px["separation_sigma"]<.002 and max(px["line_displacements_over_FWHM"])<.065 and px["measured"]==.00012344
    articles=get("sources")["articles"];assert len(articles)==17 and len({a["doi"].lower() for a in articles})==17
    replay=get("replay")["replayed"];assert len(replay)==13
    for k,digest in replay.items():assert sha256((v/"results"/("holonomy-"+k+".json")).read_bytes()).hexdigest()==digest,k
    return len(names)


if __name__=="__main__":print("Validated science and",verify(V),"kernel-checked statements")
