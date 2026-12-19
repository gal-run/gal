"""Independently replay the signed window comparisons from committed fit statistics."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from joint_halo_replay import verify_fit
from joint_halo_study import scene
from window_cutoff_geometry import inspect
from large_z2_blind import design_for
from large_z2_independent import quadrature
from sahyadri_replay import compare
from staggered_operator import hash_file


ARMS = ("narrow_periodic","narrow_affine","wide_periodic","wide_affine")
COEFFICIENTS = {
    "cutoff_periodic":(-1,0,1,0),
    "cutoff_affine":(0,-1,0,1),
    "boundary_narrow":(-1,1,0,0),
    "boundary_wide":(0,0,-1,1),
    "interaction":(1,-1,-1,1),
}
ROLES = {
    "full":("all",),
    "particle_split":("first","second"),
    "halo_window":("all","alternate"),
}


def combination(fits, weights, offset=0.):
    if not all(f["valid"] for f in fits):
        return {"valid":False}
    node = np.array([f["node_B"] for f in fits])
    contributions = np.stack([f["block_influence"] for f in fits])
    n=contributions.shape[1]
    block = np.asarray(weights) @ contributions
    se=float(np.sqrt(n)*np.std(block,ddof=1))
    value=float(np.asarray(weights) @ node - offset)
    return dict(valid=True,signed=value,internal_sigma=se,
                upper_abs_approx95=abs(value)+1.96*se,
                approximate95=[value-1.96*se,value+1.96*se])


def encode(r,**formatting):
    return (json.dumps(r,**formatting)+"\n").encode()


def replay(root):
    v=root/"verification"
    load=lambda path: json.loads(path.read_text())
    data=load(v/"results/window-cutoff-calibration.json")
    parent=load(v/"results/joint-halo-calibration.json")
    diag=data["dense_verification"]
    assert diag["signed_moment_absolute_difference"]<1e-7
    assert data["preconditioned_dense_verification"]["preconditioner_halo_rows"]>0
    assert data["preconditioned_dense_verification"]["signed_moment_absolute_difference"]<1e-7
    for phase in diag["exact_aperture_checks"].values():
        for op in phase.values():
            assert op["relative_rms"]<1e-5 and op["adjoint_relative_error"]<3e-12
    truth=data["answer"]
    stamp=load(v/"results/window-cutoff-commitment.json")
    assert stamp==data["commitment"]
    assert sha256(encode(truth,sort_keys=True)).hexdigest()==stamp["answer_sha256"]
    design=design_for(root)
    budget=design["required_external_sigma"]
    assert budget==data["signed_accuracy_budget"]==parent["signed_accuracy_budget"]
    spectrum=data["sahyadri_transverse"]
    parent_power=parent["sahyadri_spectrum"]["measured"]
    for mesh,source in spectrum["meshes"].items():
        prior=parent_power[mesh]
        assert source["sha256"]==prior["sha"]
        measured=list(source["bands"].values())
        np.testing.assert_allclose([r["longitudinal_variance"] for r in measured],
                                   prior["longitudinal_variance"],rtol=5e-12,atol=0)
        for row in measured:
            p,t=row["longitudinal_variance"],row["transverse_variance"]
            np.testing.assert_allclose(np.sqrt(t/p),row["transverse_rms_to_longitudinal"],rtol=5e-13,atol=0)
            np.testing.assert_allclose(t/(p+t),row["transverse_fraction_of_velocity_variance"],rtol=5e-13,atol=0)
    basis,weight=quadrature(design)
    anchor=float(np.log(1+basis@np.array(truth["coefficients"]))@weight)
    np.testing.assert_allclose(anchor,truth["expected_node_B"],atol=3e-14,rtol=0)
    all_flags=[]
    n=0
    for phase,entry in data["phases"].items():
        evidence=entry["evidence"]
        assert sha256(encode(evidence,indent=2,allow_nan=False)).hexdigest()==entry["sealed_sha256"]
        asset=f"joint-halo-{phase}-inputs.npz"
        assert hash_file(v/"assets"/asset)==evidence["source"]["sha256"]==parent["asset_sha256"][asset]
        readback=data["geometry"][phase]
        assert readback["source"]==evidence["source"]
        compare(inspect(scene(v/"assets"/asset)),readback["geometry"])
        board=evidence["fits"]
        chosen=[]
        for arm,test in board.items():
            for role,row in test.items():
                n+=verify_fit(row,basis,weight)
                certificates=row["linear_solves"]+row["profile_solves"]
                assert row["valid"]==bool(row["optimizer_stationary"] and row["profile_identified"]
                                          and all(x["converged"] for x in certificates))
                assert row["ridge"]==evidence["ridge"]
                assert row["disjoint_halo_count"]==evidence["source"]["halo_windows"][2]
                assert row["role_rows"]==board["narrow_periodic"][role]["role_rows"]
            is_expected={"combined":combination((test["combined"],),(1,),anchor)}
            if "benign" in test:
                is_expected["benign"]=combination((test["benign"],),(1,),anchor)
            for role in ("particle_split","halo_window"):
                moment=[test[k] for k in ROLES[role]]
                is_expected[role]=combination(moment,(1,-1))
            grade=max(is_expected[k].get("upper_abs_approx95",float("inf"))
                      for k in ("combined","particle_split","halo_window"))<=budget
            is_expected["qualified"]=grade
            compare(is_expected,entry["decisions"][arm])
            if grade:
                chosen.append(arm)
        for role, moments in ROLES.items():
            scope=entry["factor_effects"][role]
            for effect,q in COEFFICIENTS.items():
                fits, sign = [],[]
                for key,multiplicity in zip(ARMS,q):
                    if multiplicity:
                        fits.extend(board[key][tag] for tag in moments)
                        sign.extend(multiplicity*s for s in (1,-1)[:len(moments)])
                compare(combination(fits,sign),scope[effect])
        all_flags.append(chosen)
    supplemental=data["stationarity_refinement"]
    assert supplemental["phase"]=="large" and supplemental["model"]=="narrow_periodic"
    f=supplemental["fit"]
    assert verify_fit(f,basis,weight)==1 and f["valid"]
    assert f["ridge"]==data["phases"]["large"]["evidence"]["ridge"]
    assert any(m.get("accepted_mixing",False) for m in f["history"])
    compare(combination([f],[1],anchor),supplemental["decision"])
    assert n==42 and len(all_flags)==2
    agreed=[key for key in ARMS if all(key in r for r in all_flags)]
    assert agreed==data["qualified_both_phases"]
    print("WINDOW_REPLAY",n,"registered profiles, one stationarity check, 30 matched-block factor contrasts, and both phase decisions",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    replay(parser.parse_args().root)
