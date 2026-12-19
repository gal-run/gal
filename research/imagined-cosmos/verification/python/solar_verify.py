"""Verify the mathematical, numerical, observational, and provenance evidence."""
from hashlib import sha256
from pathlib import Path
import json,re
V=Path(__file__).resolve().parents[1]


def verify(v):
    def get(k):return json.loads((v/"results"/("solar-"+k+".json")).read_text())
    source=(v/"lean/SolarBoundary.lean").read_text()
    names=re.findall(r"^theorem (\w+)",source,re.M)
    printed=re.findall(r"^#print axioms SolarBoundary\.(\w+)",source,re.M)
    assert len(set(names))==55 and names==printed
    audit=(v/"results/solar-lean-audit.txt").read_text()
    seen=re.findall(r"^'SolarBoundary\.(\w+)' (?:depends on axioms|does not depend on any axioms)",audit,re.M)
    assert seen==names and not re.search(r"\b(?:sorry|axiom|admit|native_decide|ofReduceBool)\b",source)
    assert not any(k in audit for k in ("warning:","error:","sorryAx","Lean.trustCompiler","ofReduceBool"))
    for n in ["infinite_linear_modes","oscillator_two_cones","turnaround_by_quarter_period","direct_odd_residue",
              "scaling_residual","eighth_power_sets_source","incompatible_parent_and_linear_cone"]:assert n in names
    c=get("counts")["sums"]
    assert 4.23e-5<c["all_fiducial"]<4.24e-5 and c["fit_window_gaussian"]<2.09e-5 and .000278<c["upper_flux_vessel_bound"]<.00028
    sp=get("spin");assert sp["max_invariant_trace_error"]<2e-14 and sp["max_polar_moment_error"]<2e-14
    assert all(2.68<r["ratio"]<5.98 for r in sp["control"].values())
    la=get("lapse");assert len(la["checks"])==5 and max(max(r["relative_errors"]) for r in la["checks"])<5e-43
    assert abs(la["jump"][1]+3)<1e-13 and len(la["saddles"])==4
    co=get("cone");assert 4.4947<co["linear"]["omega"]<4.4948 and co["linear"]["scaled_ode_error"]<2e-10
    assert get("interval")["omega_conservative"]==[4.47,4.52] and get("interval")["uniform_external_MeV4"]==["-0.0001","0.0001"]
    dom=get("domain");assert dom["species_absolute_count"]==28 and dom["positive_second_all"] and dom["signed_density_strictly_decreasing"]
    assert dom["all_integer_n_at_least"]==128 and dom["phase_spectrum_relative_difference"]<1e-13
    for row in get("interior")["rows"]:
        assert 1.079e-12<row["doubled_R"]["scale"]<1.081e-12 and row["patch_exit"]["R_over_k2"]< -1e27
    assert [round(q["omega"],3) for q in get("spectrum")["radiative"]]==[4.495,4.498,4.498]
    t=get("tower");assert t["cases"][-1]["n"]==1024 and .85813<t["rho_c_MeV4"]<.85814
    assert [round(r["field_projection"],3) for r in t["nonlinear"][:2]]==[-.195,-1.319]
    mats=get("matching")["cases"];assert len(mats)==8 and max(abs(r["measured_to_perturbative_shift"]-1) for r in mats)<.0063
    tu=get("tuned");assert .52209403<tu["dirac_mass_keV"]<.52209405 and tu["mass_precision_keV_for_reference"]<4e-33
    assert all(q["matched"] and 4.15e7<q["density_over_reference"]<4.16e7 for q in tu["cases"])
    sc=get("scaling");assert all(r["omega2"]==25 for r in sc["two_powers"]) and abs(sc["actual_gap_squared"]+4.79714)<1e-5
    assert len(sc["eighth_power"])==4 and 184.94<sc["inverse_length_eV_required_by_eighth_term_only"]<184.96
    primary=json.loads((v/"inputs/solar-primary.json").read_text())
    assert len(primary["table_IV"])==155 and len(primary["figure_5_lower_90"])==30
    bib=get("sources");assert len(bib["articles"])==13 and bib["author_artifacts"]==primary["file_sha256"]
    replay=get("replay")["replayed"];assert len(replay)==12
    for k,h in replay.items():assert sha256((v/"results"/("solar-"+k+".json")).read_bytes()).hexdigest()==h,k
    print("Verified",len(names),"Lean declarations and",len(replay),"numerical replays.")
    return len(names)


if __name__=="__main__":verify(V)
