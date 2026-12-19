"""Verify experiment-specific claims from a restored research tree. The SHA manifest checks the entire replay."""
from hashlib import sha256
from pathlib import Path
import json,re
V=Path(__file__).resolve().parents[1]


def verify(v=V):
    def result(k):return json.loads((v/"results"/("micro-window-"+k+".json")).read_text())
    source=(v/"lean/EvenWindow.lean").read_text()
    names=re.findall(r"^theorem (\w+)",source,re.M)
    audit=(v/"results/window-lean-audit.txt").read_text()
    assert len(names)==53 and all("'EvenWindow."+n+"' depends on axioms:" in audit for n in names)
    assert all(t not in audit for t in ("sorryAx","warning:","error:","Lean.trustCompiler","ofReduceBool"))
    assert set(names)>={"static_curvature_response","screened_scalar_is_unstable","stable_scalar_tidal_response"}
    replay=result("replay")
    assert len(replay["result_sha256"])==11
    for name,oid in replay["result_sha256"].items():assert sha256((v/"results"/name).read_bytes()).hexdigest()==oid,name
    for name,oid in replay["source_inputs"].items():assert sha256((v/name).read_bytes()).hexdigest()==oid,name
    verification=result("check");assert verification["tree_nodes"]==19294 and verification["lattice_nodes"]==2309
    assert verification["winding_vs_rapidity_max_relative_distance"]<2e-12
    assert verification["tree_sha256"]==replay["result_sha256"]["micro-window-tree.json"]
    cover=result("cover")["results"];assert len(cover)==4 and all(not r["unresolved"] for r in cover.values())
    lower=min(v for row in cover.values() for k,v in row["bounds"].items() if k.endswith(":cubic+"));assert lower>.0002728
    families=result("families");assert len(families["inverse_fitted"])==10 and families["number_of_endpoint_checks"]==20
    shots=result("finite");caps=result("cap")["rows"];assert len(caps)==sum(len(row.get("solutions",[])) for row in shots["cases"])==11
    assert all(z[b]["classification"]=="trapped" and z[b]["E"]>z["minus_V_lower_bound"] for z in caps for b in ("first","independent"))
    assert [z["density_ratio"] for z in shots["source_variation"]]==[.8,.95,1.,1.05,1.2]
    rad=result("radion");limits=result("fivecert");radius=limits["radius"];shift=result("shift")
    assert 4.5335<radius["normal_max_radius"]["threshold_um"]["lower_density"][1]<4.534
    assert 2.2837<radius["inverted_max_radius"]["threshold_um"]["lower_density"][1]<2.284
    assert 2.722e-10<limits["matter_density_critical_eV4"]["lower"]<limits["matter_density_critical_eV4"]["upper"]<2.733e-10
    assert abs(shift["response"]["tidal_times_3MP0sq_eV4"]-1.03143)<.00001 and shift["max_relative_mpf_error"]<1e-11
    assert rad["cassini"]["gamma_unscreened"]==.5 and rad["independent_momentum_max_error"]<2e-13
    mod=result("moduli");assert len(mod["stable"])==12 and min(r["response_tide"] for r in mod["stable"])>=1
    assert mod["max_jordan_error"]<1e-6 and mod["controls"][2]["response_tide"]<0
    gauss=result("gauss");zero=gauss["controls"][0]
    assert all(abs(x["h"]-1)<2e-13 for x in gauss["shifting_exact_saddle"])
    assert abs(zero["predicted_tidal_response"])<1e-12 and .239<zero["fastest_rate"]<.2391
    assert 68.7<zero["trajectory"]["relative_field_norm"][-1]<68.9
    assert all(r["fastest_rate"]<0 and r["predicted_tidal_response"]>=1-1e-13 for r in gauss["controls"][1:])
    assert len(result("sources")["articles"])==12
    print("Verified 53 Lean declarations, 11 regenerated outputs, the scalar-curvature sign, two distinct nonlinear boundary tests and the compact-radius limit.")


if __name__=="__main__":verify()
