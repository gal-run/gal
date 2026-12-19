"""Open the committed response and compare the four cutoff and boundary variants."""
import argparse
import json
from pathlib import Path

import numpy as np

from joint_halo_fit import conditional_sigma, transfer
from joint_halo_study import as_json
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import hash_file
from window_cutoff_study import ARM, PHASE_SEED, REPORT, lineage


CONTRASTS = {
    "cutoff_periodic":{"wide_periodic":1,"narrow_periodic":-1},
    "cutoff_affine":{"wide_affine":1,"narrow_affine":-1},
    "boundary_narrow":{"narrow_affine":1,"narrow_periodic":-1},
    "boundary_wide":{"wide_affine":1,"wide_periodic":-1},
    "interaction":{"wide_affine":1,"wide_periodic":-1,"narrow_affine":-1,"narrow_periodic":1},
}
PHYSICAL = {"full":{"all":1}, "particle_split":{"first":1,"second":-1},
            "halo_window":{"all":1,"alternate":-1}}


def summarize(weighted, offset=0.):
    rows = list(weighted)
    if not all(r["valid"] for _,r in rows):
        return {"valid":False}
    signed = sum(c*r["node_B"] for c,r in rows)-offset
    influence = sum(c*np.array(r["block_influence"]) for c,r in rows)
    uncertainty = conditional_sigma(influence)
    return dict(valid=True,signed=signed,internal_sigma=uncertainty,
                upper_abs_approx95=abs(signed)+1.96*uncertainty,
                approximate95=[signed-1.96*uncertainty,signed+1.96*uncertainty])


def case_results(rows, truth, budget):
    rc = {k:summarize([(1,rows[k])],truth) for k in ("benign","combined") if k in rows}
    rc.update({k:summarize((coeff,rows[role]) for role,coeff in terms.items())
               for k,terms in PHYSICAL.items() if k!="full"})
    limits = [rc[k].get("upper_abs_approx95",float("inf")) for k in ("combined","particle_split","halo_window")]
    rc["qualified"] = max(limits) <= budget
    return rc


def effects(cases):
    result = {}
    for role,bits in PHYSICAL.items():
        result[role] = {}
        for name, variations in CONTRASTS.items():
            result[role][name] = summarize((factor*sub, cases[arm][fit])
                for arm,factor in variations.items() for fit,sub in bits.items())
    return result


def run(root, out, hidden):
    answer = json.loads((hidden/"answer.json").read_text())
    stamp = json.loads((root/"verification/results/window-cutoff-commitment.json").read_text())
    assert hash_file(hidden/"answer.json")==stamp["answer_sha256"]
    design = design_for(root)
    budget = design["required_external_sigma"]
    truth = transfer(np.array(answer["coefficients"]),projection(design))[0]
    np.testing.assert_allclose(truth,answer["expected_node_B"],atol=3e-14,rtol=0)
    phases={}
    for phase in PHASE_SEED:
        receipt=out/REPORT.format(phase)
        frozen=receipt.with_suffix(".sha256").read_text().strip()
        assert hash_file(receipt)==frozen
        row=json.loads(receipt.read_text())
        _,provenance=lineage(root,phase)
        assert row["source"]==provenance
        fits=row["fits"]
        decisions={arm: case_results(fits[arm],truth,budget) for arm in ARM}
        phases[phase]=dict(sealed_sha256=frozen,evidence=row,decisions=decisions,factor_effects=effects(fits))
        for arm, info in decisions.items():
            print("WINDOW_DECISION",phase,arm,
                  [info[tag].get("upper_abs_approx95") for tag in ("combined","particle_split","halo_window")],
                  info["qualified"],flush=True)
        print("WINDOW_EFFECTS",phase,phases[phase]["factor_effects"]["full"],flush=True)
    good=[arm for arm in ARM if all(p["decisions"][arm]["qualified"] for p in phases.values())]
    fit=json.loads((out/"mix-trial.json").read_text())
    main=phases["large"]["evidence"]["fits"]["narrow_periodic"]["combined"]
    assert not main["valid"] and len(main["history"])==24
    assert fit["valid"] and any(x.get("accepted_mixing",False) for x in fit["history"])
    refinement=dict(phase="large", model="narrow_periodic", case="combined",
                    fit=fit, decision=summarize([(1,fit)],truth),
                    primary_step_count=len(main["history"]),
                    scope="Same objective, weights, ridge and tolerance. Monotone mixing affects optimizer steps only. The registered certificate remains in the main results.")
    proof=json.loads((out/"dense-proof.json").read_text())
    accelerated=json.loads((out/"precondition-proof.json").read_text())
    assert accelerated["preconditioner_halo_rows"]>0
    geometry=json.loads((out/"window-geometry.json").read_text())
    velocity_spectrum=json.loads((out/"sahyadri-transverse.json").read_text())
    for phase in PHASE_SEED:
        assert geometry[phase]["source"]==phases[phase]["evidence"]["source"]
    data=dict(signed_accuracy_budget=budget,answer=answer,commitment=stamp,phases=phases,
        dense_verification=proof,preconditioned_dense_verification=accelerated,
        geometry=geometry,sahyadri_transverse=velocity_spectrum,stationarity_refinement=refinement,
        qualified_both_phases=good,
        scope="Conditional on the shared longitudinal field, same measured apertures and windows, and the frozen uniform ridge. The boundary contrast is a common affine velocity gradient.")
    result=root/"verification/results/window-cutoff-calibration.json"
    as_json(result,data)
    summary=f"{len(good)} of four cutoff and boundary variants met the {100*budget:.6f}% criterion in both physical phases."
    print("SUMMARY",summary,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.out,a.hidden)
