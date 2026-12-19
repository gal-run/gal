"""Validate the self-contained experimental evidence and the kernel audit after GitHub restoration."""
from pathlib import Path
from hashlib import sha256
import re,json

def verify(v):
    def get(k):return json.loads((v/"results"/("neutrino-"+k+".json")).read_text())
    lean=(v/"lean/NeutrinoScale.lean").read_text();audit=(v/"results/neutrino-lean-audit.txt").read_text()
    statements=set(re.findall(r"^theorem (\w+)",lean,re.M))
    assert statements==set(re.findall(r"^#print axioms NeutrinoScale\.(\w+)",lean,re.M))
    assert statements==set(re.findall(r"^'NeutrinoScale\.(\w+)' (?:depends on axioms|does not depend on any axioms)",audit,re.M))
    assert len(statements)==37
    assert not any(x in audit for x in ("sorryAx","warning:","error:","native_decide","ofReduceBool","trustCompiler"))
    assert not re.search(r"\b(sorry|admit|axiom)\b",lean)
    lab=get("laboratory");assert len(lab["rows"])==12 and 1.80e-5<lab["budget_fraction"]<1.82e-5
    pre=get("pressure");assert pre["moment_crosscheck_max_rel"]<1e-9 and pre["coexistence"]["minimum_equilibrium_pressure"]>=-1e-12
    k=get("kinetic");assert k["models"]["stable"]["rates"]==[] and len(k["models"]["two_unstable"]["rates"])==2
    assert abs(k["direct"]["slope"]/k["models"]["compensated"]["rates"][0]-1)<.003 and k["compensated_sound_squared"]>0
    e=get("envelope");assert all(r["relative_gap"]<.01 for r in e["joint"]) and e["realizations"]["constructed"]==128
    assert get("expansion")["rows"][1]["measured_linear_efolds"]>9
    t=get("trial");assert 4<t["universal_analytic_minimum_beta_eV"]<4.2 and all(r["required_excess_fraction"]>.89 for r in t["records"])
    assert 11<get("log")["endpoint"]["required_empty_beta_eV"]<11.2
    p=get("pauli");assert 8.49<p["minimum_relativistic_species_equivalent_at_045_eV"]<8.50 and all(r["LP_fraction_500"]>.99998 for r in p["fixed_mass_tests"])
    sn=get("supernova");assert (sn["near"],sn["far"])==(26,10)
    assert len(json.loads((v/"inputs/neutrino-supernovae.json").read_text())["rows"])==37
    assert .19<sn["cases"][4]["delta_mag"]<.21 and .07<sn["cases"][4]["se_mag"]<.08
    papers=get("sources")["papers"];assert len(papers)==10 and sum("pages_with_terms" in z for z in papers)==7
    rep=get("replay");assert len(rep["cases"])==9 and all(x["identical_bytes"] for x in rep["cases"])
    for f,h in rep["inputs"].items():assert sha256((v/"inputs"/f).read_bytes()).hexdigest()==h
    for q in rep["cases"]:assert sha256((v/"results"/("neutrino-"+q["script"]+".json")).read_bytes()).hexdigest()==q["sha256"]
    return len(statements)
if __name__=="__main__":print("Verified",verify(Path(__file__).resolve().parents[1]),"kernel statements and nine replays.")
