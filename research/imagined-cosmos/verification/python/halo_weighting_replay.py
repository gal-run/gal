"""Independently replay sampling, fit scores, cross-residuals and the potential closure."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from halo_weighting_study import CASES, SEEDS, blocks, choose, membership, sources
from joint_halo_replay import verify_fit
from large_z2_blind import design_for
from large_z2_independent import quadrature
from sahyadri_replay import compare
from staggered_operator import hash_file
from window_cutoff_replay import combination, encode


WEIGHTS={"equal":0,"floor":32}
PAIRS={"full":("all",),"particle_split":("first","second"),"halo_window":("all","alternate")}


def audit_windows(data, main, alt, measured):
    grid=blocks(data)
    membership_index=main.astype(int)+2*alt
    expected=np.column_stack([np.bincount(grid[membership_index==x],minlength=64) for x in (1,2,3)])
    np.testing.assert_array_equal(expected,measured["paired_memberships"])
    assert sha256(np.stack((main,alt)).tobytes()).hexdigest()==measured["masks_sha256"]
    assert not ((main | alt) & data["held"]).any()
    for key,n in (("main",expected[:,0]+expected[:,2]),("alternate",expected[:,1]+expected[:,2])):
        values=measured["windows"][key]
        np.testing.assert_array_equal(n,values["by_block"])
        assert n.sum()==values["count"] and np.count_nonzero(n)==values["occupied"]
        n=n[n>0]
        for name,floor in WEIGHTS.items():
            reciprocal=1/np.maximum(n,floor)
            totals=n@reciprocal
            ess=float(totals**2/(n@reciprocal**2))
            weight=float(reciprocal.max()/totals)
            compare(dict(effective_count=ess,highest_fraction=weight),values["weights"][name])


def contrast(after,before):
    result={}
    for label,roles in PAIRS.items():
        a=[fit[tag] for fit in (after,before) for tag in roles]
        factors=(1,-1) if len(roles)==1 else (1,-1,-1,1)
        result[label]=combination(a,factors)
    return result


def residual_check(doc):
    n=len(doc["common_macrocell_ids"])
    for test in doc["tests"].values():
        if not all(q["valid"] for q in test["matter_solves"]):
            assert not test["mass_contrast"]["valid"]
            continue
        betas,paths=[],[]
        for fit in test["mass_bins"].values():
            s=fit["statistics"]
            grams=np.array(s["gram"])
            rhs=np.array(s["rhs"])
            assert len(grams)==len(rhs)==n
            G,g=grams.mean(axis=0),rhs.mean(axis=0)
            def eig(M,v):
                scale=np.sqrt(np.maximum(M.diagonal(),0))
                if np.any(scale==0):
                    return None
                eigen,vec=np.linalg.eigh(M/np.outer(scale,scale))
                if eigen[0]<=1e-8:
                    return None
                return (vec@((vec.T@(v/scale))/eigen))/scale
            beta=eig(G,g)
            prev=fit["summary"]
            if beta is not None:
                np.testing.assert_allclose(beta,prev["coefficients"],atol=3e-10,rtol=1e-8)
            else:
                assert prev["coefficients"] is None
            predictions=[eig(n*G-a,n*g-b) for a,b in zip(grams,rhs)]
            jk=[] if any(q is None for q in predictions) else np.asarray(predictions)[:,-3:]
            np.testing.assert_allclose(jk,prev["delete_one"],atol=3e-10,rtol=1e-8)
            np.testing.assert_allclose(np.mean(s["cross_residual_power"]),prev["cross_residual_km2_s2"])
            np.testing.assert_allclose(np.mean(s["mean_prediction_residual_power"]),prev["mean_prediction_residual_rms_km_s"]**2)
            betas.append(beta)
            paths.append(jk)
        row=test["mass_contrast"]
        valid=len(paths[0])==len(paths[1])==n and all(x is not None for x in betas)
        assert valid==row["valid"]
        if valid:
            shift=betas[1][-3:]-betas[0][-3:]
            se=np.sqrt(n-1)*np.std(paths[1]-paths[0],axis=0)
            np.testing.assert_allclose(shift,row["high_minus_low"],atol=3e-10,rtol=1e-8)
            np.testing.assert_allclose(se,row["internal_sigma"],atol=3e-10,rtol=1e-8)
            np.testing.assert_allclose(np.column_stack((shift-1.96*se,shift+1.96*se)),row["approximate95"],atol=3e-10,rtol=1e-8)


def replay(root):
    path=root/"verification/results"
    p=json.loads((path/"halo-weighting-calibration.json").read_text())
    stamp=json.loads((path/"halo-weighting-commitment.json").read_text())
    assert stamp==p["commitment"]
    assert sha256(encode(p["answer"],sort_keys=True)).hexdigest()==stamp["answer_sha256"]
    design=design_for(root)
    budget=design["required_external_sigma"]
    basis,weight=quadrature(design)
    value=float(np.log(1+basis@np.asarray(p["answer"]["coefficients"]))@weight)
    np.testing.assert_allclose(value,p["answer"]["expected_node_B"],atol=3e-14,rtol=0)
    assert budget==p["signed_accuracy_budget"]
    raw,sources_atomic=sources(root)
    s=raw["large"]
    class_rows=membership(blocks(s),s["main"],s["alternate"])
    prior=path/"window-cutoff-calibration.json"
    prior_rows=json.loads(prior.read_text())["phases"]["independent"]["evidence"]["fits"]["narrow_periodic"]
    n=0
    flags={}
    for case in CASES:
        run=p["runs"][case]
        r=run["evidence"]
        assert sha256(encode(r,indent=2,allow_nan=False)).hexdigest()==run["sealed_sha256"]
        phase="large" if case=="large" else "independent"
        assert r["source"]==sources_atomic[phase]
        data=raw[phase]
        main,alt=(data["main"],data["alternate"]) if case not in SEEDS else choose(data,class_rows,case)
        audit_windows(data,main,alt,r["geometry"])
        if case in SEEDS:
            rows=np.asarray(r["geometry"]["paired_memberships"])
            np.testing.assert_array_equal(rows.sum(axis=0),class_rows.sum(axis=0))
            if case.startswith("matched"):
                np.testing.assert_array_equal(rows,class_rows)
        equal,floor=[r["fit"][key] for key in WEIGHTS]
        if r["same_weight_vectors"]:
            assert equal==floor
        if case=="dense":
            assert hash_file(prior)==r["prior_reference_sha256"]
            assert all(equal[k]==prior_rows[k] for k in PAIRS["particle_split"]+PAIRS["halo_window"])
        flags[case]=[]
        for name,rows in r["fit"].items():
            for role,fit in rows.items():
                n+=verify_fit(fit,basis,weight)
                track=fit["linear_solves"]+fit["profile_solves"]
                assert fit["valid"]==bool(fit["optimizer_stationary"] and fit["profile_identified"]
                                          and all(x["converged"] for x in track))
                assert fit["role_rows"][1] == int((alt if role=="alternate" else main).sum())
            check={"injection":combination([rows["injection"]],[1],value)}
            for term,tags in PAIRS.items():
                if term!="full":
                    check[term]=combination([rows[tag] for tag in tags],[1,-1])
            check["qualified"]=all(v.get("upper_abs_approx95",float("inf"))<=budget for v in check.values())
            compare(check,run["fit_decisions"][name])
            if check["qualified"]:
                flags[case].append(name)
        compare(contrast(floor,equal),run["weight_effect"])
    expected=[key for key in WEIGHTS if key in flags["large"] and key in flags["dense"]]
    assert expected==p["qualified_both_original_phases"]
    for case,record in p["within_dense_sampling_effects"].items():
        a,b=[p["runs"][q]["evidence"]["fit"] for q in (case,record["reference"])]
        for name in WEIGHTS:
            compare(contrast(a[name],b[name]),record["by_rule"][name])
    for phase,r in p["independent_matter_residual"].items():
        asset=root/"verification/assets"/f"joint-halo-{phase}-upper-inputs.npz"
        assert r["source"]==sources_atomic[phase] and r["upper_sha256"]==hash_file(asset)
        residual_check(r)
    lean=p["lean_potential_proof"]
    assert lean["file"]=="verification/lean/PotentialClosure.lean"
    assert hash_file(root/lean["file"])==lean["sha256"]
    assert (root/"verification/lean/lean-toolchain").read_text().strip()==lean["toolchain"]
    assert set(lean["checked_theorems"])=={"logarithmic_contrast","largest_deviation_bound",
                                           "bound_is_sharp","both_nulls_fix_acceleration"}
    assert all(set(values)=={"propext","Classical.choice","Quot.sound"} for values in lean["checked_theorems"].values())
    stamp=p["potential_closure"]
    assert stamp["source_sha256"]==hash_file(path/"gravity-bench.json") and len(stamp["nodes"])==24
    for a in stamp["nodes"]:
        mu,W,R=[a[k] for k in ("mu","sigma","potential_ratio")]
        bound=abs(np.log(mu))/2
        np.testing.assert_allclose(W-mu*R,0,atol=5e-15,rtol=0)
        np.testing.assert_allclose(a["unavoidable_max_abs_log_deviation"],bound,atol=5e-15,rtol=0)
        np.testing.assert_allclose(a["reconstructed_mu"],mu,atol=2e-7,rtol=0)
        assert max(abs(np.log(W)),abs(np.log(R)))>=bound
        np.testing.assert_allclose(a["force_mimicked_by_gr_tracer"],mu,atol=2e-7,rtol=0)
        np.testing.assert_allclose(a["gr_tracer_slope_if_ratio_unity_here"]*a["gr_slope_multiplier"],mu-1,atol=5e-15,rtol=0)
        if a["z"]==stamp["tracer_ratio_unity_anchor_z"]:
            assert a["gr_tracer_velocity_ratio_mimicking_force"]==1.
    assert n==50
    print("WEIGHT_REPLAY",n,"fit slots, 33 matched contrasts, two matter-residual phase checks, and 24 theory nodes",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path)
    replay(p.parse_args().root)
