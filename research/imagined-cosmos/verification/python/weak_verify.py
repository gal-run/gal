"""Verify stored results after cold restoration. Invoke from any checkout using the standard library."""
from hashlib import sha256
import json,re
from pathlib import Path


def verify(v):
    def get(name):
        return json.loads((v/"results"/f"weak-{name}.json").read_text())
    names=set(re.findall(r"^theorem (\w+)",(v/"lean/WeakVacuum.lean").read_text(),re.M))
    proof=(v/"results/weak-lean-audit.txt").read_text()
    assert names==set(re.findall(r"^'WeakVacuum\.(\w+)' ",proof,re.M)) and len(names)==60
    assert not any(t in proof for t in ["sorryAx","warning:","error:","ofReduceBool","trustCompiler"])
    assert not re.search(r"\b(sorry|admit|axiom)\b",(v/"lean/WeakVacuum.lean").read_text())
    replay=get("replay")["replayed"]
    assert set(replay)==set("heavy flavour majorana threshold texture projector xenon circle boundary light joint".split())
    for name,digest in replay.items():
        assert digest==sha256((v/"results"/f"weak-{name}.json").read_bytes()).hexdigest(),name
    heavy=get("heavy");f=heavy["scales"]["1e9"]["cancel_reference"]
    assert 2.048e-44<float(f["max_abs_fractional_mass_drift"])<2.049e-44
    assert max(float(s["max_integral_residual_in_reference_units"]) for s in heavy["scales"].values())<1e-40
    m=get("majorana");assert m["checked_subintervals"]>3000
    assert m["certified_outer_eV2"][0]<m["attained_min"]["value"]<.000154
    assert m["certified_outer_eV2"][1]>m["attained_max"]["value"]>.02585
    t=get("texture")["cases"]["electron_yukawa"];assert 2.44e49<t["maximum_over_reference"]<2.46e49
    assert 1e-50<float(t["matched_orientations"][0]["t"])<1.1e-50
    x=get("xenon");ine=x["cases"]["electron_yukawa"][1]
    assert not ine["any_phase_survives"] and .550<ine["uniform_amplitude_factor_for_all_phase_exclusion"]<.551
    assert x["cases"]["one_keV"][1]["all_phases_survive"] and x["cases"]["one_eV"][1]["all_phases_survive"]
    assert len(json.loads((v/"inputs/weak-xenon.json").read_text())["states"])==60
    assert 58<x["linear_slope_inverse_MeV"]<59 and x["max_relative_loop_identity_error"]<1e-40
    assert .0076<get("boundary")["cases"]["normal"]["4"]["upper_lightest_eV_under_radion_nonnegativity"]<.0077
    assert .00086<get("light")["largest_extra_Dirac_mass_eV"]<.00088
    j=get("joint")["cases"];result=j["electron_yukawa"]["5"]
    assert 1.028<result["circumference_um"]<1.030 and result["normalized_energy_eV4"]<0
    assert result["radial_log_hessian_eV4"]>0 and result["angular_hessian_eV4"]>0 and result["mixed_hessian"]==0
    b=j["one_eV"]["5"]["explicit_mode_derivative_bracket_eV4"]
    assert b[0]<=j["one_eV"]["5"]["spectral_derivative_eV4"]<=b[1]
    assert len(get("sources")["articles"])==16
    return len(names)


if __name__=="__main__":
    print("Verified statements and scientific artifacts",verify(Path(__file__).resolve().parents[1]))
