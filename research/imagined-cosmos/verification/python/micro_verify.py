"""Verify the Lean audit, release content hashes and substantive numerical checks."""
from hashlib import sha256
from pathlib import Path
import json,re
V=Path(__file__).resolve().parents[1]


def verify(v):
    def get(k):return json.loads((v/"results"/("micro-"+k+".json")).read_text())
    raw=(v/"lean/MicroCone.lean").read_text()
    names=re.findall(r"^theorem (\w+)",raw,re.M)
    audit=(v/"results/micro-lean-audit.txt").read_text()
    assert names==re.findall(r"^#print axioms MicroCone\.(\w+)",raw,re.M)
    assert len(set(names))==54 and names==re.findall(r"^'MicroCone\.(\w+)' (?:depends on axioms|does not depend on any axioms)",audit,re.M)
    assert not re.search(r"\b(?:sorry|admit|axiom|native_decide|ofReduceBool)\b",raw)
    assert not any(t in audit for t in ["sorryAx","warning:","error:","Lean.trustCompiler","ofReduceBool"])
    assert all(t in names for t in ["odd_mode_obstruction","fifth_residue_bound","resonance_cubic","transformed_scalar_dynamics","finite_euclidean_cap"])
    bib=get("sources");assert len(bib["articles"])==17
    r=get("replay");assert len(r["results"])==12
    for name,key in r["results"].items():assert sha256((v/"results"/("micro-"+name+".json")).read_bytes()).hexdigest()==key,name
    for name,key in r["source_inputs"].items():assert sha256((v/name).read_bytes()).hexdigest()==key,name
    t=get("thermal");assert len(t["tests"])==24 and t["kernel_max_error"]<2.3e-14
    weak=get("wick")["massive_leptonic"];at=next(q for q in weak if q["h_eV"]==185)
    assert 6.07e-17<at["neutral_contact_eV4"]<6.08e-17 and -4.72e-27<at["Z_derivative_eV4"]<-4.70e-27
    for case in t["pressure_cases"]:assert case["massless_sixth"]==0
    v0=get("certificate")["coverage"]
    for o,k in [("normal",743),("inverted",680)]:
        lo,hi=v0[o]["frequency_hull"];assert 4<lo<hi<5 and len(v0[o]["boxes"])==k
    m=get("moment");r0=m["massless_branches"];fits=m["fitted_branches"]
    assert len(r0)==48 and len(fits)==10 and m["max_endpoint_error"]<2e-12 and m["max_continuum_cubic_error"]<2e-6
    assert all(x["endpoint"]<m["fifth_bound"] for x in fits);assert -1.17293<m["fifth_bound"]<-1.17291
    even=m["even_weighted_measure"];assert even[0]["projection_combination"]>7.9 and even[-1]["projection_combination"]< -7.9 and abs(even[1]["projection_combination"])<1e-9
    cert=get("corners")["sectors"];assert len(cert)==8 and 3.22e-11<cert["normal_MMD"]["lower"]<3.23e-11
    observed=get("observe");fixed=observed["fixed_spectra"]
    assert len(fixed)==8 and [(x["order"],x["sector"]) for x in fixed if x["overlaps_local_3sigma_rectangle"]]==[("normal","MMD")]
    assert not any(x["overlaps_local_1sigma_rectangle"] for x in fixed)
    exact=get("exact");assert len(exact["lorentzian"])==8 and max(max(x["covariant_error"]) for x in exact["lorentzian"])<5e-12
    assert all(abs(x["sample"][-1][-1]-.5)<1e-6 for x in exact["euclidean"])
    print("Verified",len(names),"Lean statements,",len(r["results"]),"clean replays,",len(r0)+len(fits),"mode comparisons.")
    return len(names)


if __name__=="__main__":verify(V)
