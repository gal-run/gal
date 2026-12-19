"""Independently reconstruct signed B, projected errors and the decision from the released fit statistics."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from large_z2_blind import design_for
from large_z2_independent import quadrature
from sahyadri_replay import compare
from staggered_operator import hash_file


def verify_fit(f,basis,weight):
    beta=np.array(f["beta"])
    response=1+basis@beta
    assert np.min(response)>0
    value=np.log(response)@weight
    np.testing.assert_allclose(value,f["node_B"],atol=4e-13,rtol=0)
    if f.get("profile_identified"):
        gradient=basis.T@(weight/response)
        cov=np.array(f["projected_curvature"])
        ev,vec=np.linalg.eigh(cov)
        assert np.min(ev)>0
        coeff=vec@((vec.T@gradient)/ev)
        score=np.array(f["block_scores"])
        data=score@coeff
        np.testing.assert_allclose(data,f["block_influence"],rtol=4e-9,atol=2e-11)
        # Explicitly expand the centering identity as an independent covariance check.
        se=np.sqrt(np.sum((data-data.mean())**2)*len(data)/(len(data)-1))
        np.testing.assert_allclose(se,f["internal_sigma"],atol=2e-11,rtol=4e-9)
    return 1



def encoded(record):
    return (json.dumps(record, indent=2, allow_nan=False)+"\n").encode()


def observed_pair(first, second):
    if not (first["valid"] and second["valid"]):
        return {"valid": False}
    shift = first["node_B"] - second["node_B"]
    scores = np.subtract(first["block_influence"], second["block_influence"])
    error = float(np.std(scores, ddof=1) * np.sqrt(len(scores)))
    return dict(valid=True, node_shift=shift, internal_paired_sigma=error,
                upper_abs_approx95=abs(shift) + 1.96*error)


def independent_decision(evidence, target, budget):
    decisions = {}
    cases = ("band_limited", "shared_shortwave", "tracer_specific")
    for label, rows in evidence["known_fields"].items():
        outcomes = {}
        for case in cases:
            row = rows[case]
            delta = row["node_B"] - target
            record = dict(valid=row["valid"], node_error=delta)
            if row["valid"]:
                error = row["internal_sigma"]
                record.update(internal_sigma=error, upper_abs_approx95=abs(delta) + 1.96*error)
            outcomes[case] = record
        real = evidence["fitted"][label]
        pairs = dict(particle_split=observed_pair(real["first"], real["second"]),
                     halo_window=observed_pair(real["all"], real["alternate"]))
        limits = [*outcomes.values(), *pairs.values()]
        passed = all(row.get("upper_abs_approx95", float("inf")) <= budget for row in limits)
        decisions[label] = dict(known=outcomes, physical=pairs, passed=passed)
    return decisions


def verify(root):
    v=root/"verification"
    doc=json.loads((v/"results/joint-halo-calibration.json").read_text())
    answer=doc["known_response"]
    commitment=json.loads((v/"results/joint-halo-velocity-commitment.json").read_text())
    assert doc["commitment"]==commitment
    raw=(json.dumps(answer,sort_keys=True)+"\n").encode()
    assert sha256(raw).hexdigest()==commitment["answer_sha256"]
    design=design_for(root)
    basis,weight=quadrature(design)
    truth=float(np.log(1+basis@np.asarray(answer["coefficients"]))@weight)
    np.testing.assert_allclose(truth,answer["expected_node_B"],atol=3e-14)
    for rel,digest in doc["asset_sha256"].items():
        assert hash_file(v/"assets"/rel)==digest
    n=0
    for phase,val in doc["phases"].items():
        board=val["evidence"]
        assert sha256(encoded(board)).hexdigest()==val["sealed_sha256"]
        for case in ("fitted","known_fields"):
            for rows in board[case].values():
                for item in rows.values():
                    n+=verify_fit(item,basis,weight)
        decision=independent_decision(board,truth,doc["signed_accuracy_budget"])
        compare(decision,val["decision"])
    for phase,val in doc["refinement"].items():
        for block in ("fitted","known"):
            for item in val[block].values():
                n+=verify_fit(item,basis,weight)
        f=val["fitted"]
        if phase=="independent":
            compare({"particle_split":observed_pair(f["first"],f["second"]),"halo_window":observed_pair(f["all"],f["alternate"])},val["pairs"])
        for key,item in val["known"].items():
            d=item["node_B"]-truth
            want=val["known_checks"][key]
            np.testing.assert_allclose(d,want["node_error"],atol=1e-12)
    for val in doc["higher_mass"].values():
        for key in ("known","physical"):
            n+=verify_fit(val[key],basis,weight)
    for item in doc["sahyadri_transfer"]["cases"].values():
        f=item["fit"]
        n+=verify_fit(f,basis,weight)
        delta=f["node_B"]-truth
        np.testing.assert_allclose(delta,item["check"]["signed_error"],atol=1e-12)
        if f["valid"]:
            np.testing.assert_allclose(abs(delta)+1.96*f["internal_sigma"],item["check"]["upper_abs_approx95"],atol=1e-12)
    assert all(doc["phase_audit"]["disjoint_octree_regions_by_axis"])
    assert doc["dense_check"]["two_shell_negative_control_rank"]==2
    expected=[k for k in ("band","shared","separate") if all(p["decision"][k]["passed"] for p in doc["phases"].values())]
    assert expected==doc["passed_both"]
    print("JOINT_REPLAY",n,"weighted response fits and their curvature, two raw-phase receipts, all decisions",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path)
    verify(p.parse_args().root)
