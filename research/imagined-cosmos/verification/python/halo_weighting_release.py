"""Open the committed response and assemble the paired halo-weight and sampling effects."""
import argparse
import json
from pathlib import Path

import numpy as np

from halo_weighting_study import CASES, POLICIES, ROLES, blocks, choose, membership, population, sources
from joint_halo_fit import transfer
from joint_halo_study import as_json
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import hash_file
from window_cutoff_release import PHYSICAL, summarize


def compare_fit(fit, truth, budget):
    out={"injection":summarize([(1,fit["injection"])],truth)}
    for measure,terms in PHYSICAL.items():
        if measure!="full":
            out[measure]=summarize((co,fit[role]) for role,co in terms.items())
    out["qualified"]=all(row.get("upper_abs_approx95",float("inf"))<=budget for row in out.values())
    return out


def compare_arm(after,before):
    return {measure:summarize((choice*co,r[role]) for choice,r in ((1,after),(-1,before))
                              for role,co in terms.items())
            for measure,terms in PHYSICAL.items()}


def run(root, out, hidden):
    ref_path=root/"verification/results/halo-weighting-commitment.json"
    stamp=json.loads(ref_path.read_text())
    assert stamp["answer_sha256"]==hash_file(hidden/"answer.json")
    response=json.loads((hidden/"answer.json").read_text())
    spec=design_for(root)
    budget=spec["required_external_sigma"]
    truth=transfer(np.array(response["coefficients"]),projection(spec))[0]
    np.testing.assert_allclose(truth,response["expected_node_B"],atol=3e-14,rtol=0)
    base,receipts=sources(root)
    large=base["large"]
    template=membership(blocks(large),large["main"],large["alternate"])
    runs={}
    for k in CASES:
        path=out/f"halo-weight-{k}-sealed.json"
        sealed=path.with_suffix(".sha256").read_text().strip()
        assert sealed==hash_file(path)
        report=json.loads(path.read_text())
        phase="large" if k=="large" else "independent"
        assert report["source"]==receipts[phase] and report["case"]==k
        d=base[phase]
        mask=(d["main"],d["alternate"]) if k in ("large","dense") else choose(d,template,k)
        assert population(d,*mask)==report["geometry"]
        models=report["fit"]
        result={name:compare_fit(rows,truth,budget) for name,rows in models.items()}
        effect=compare_arm(models["floor"],models["equal"])
        runs[k]=dict(evidence=report,sealed_sha256=sealed,fit_decisions=result,weight_effect=effect)
        for q,m in result.items():
            print("WEIGHT_BOUND",k,q,[m[t].get("upper_abs_approx95") for t in ("injection","particle_split","halo_window")],
                  sum(v["valid"] for v in models[q].values()),flush=True)
    coverage={}
    for case,ref in (("uniform","dense"),("matched_1","uniform"),("matched_2","uniform")):
        a,b=[runs[tag]["evidence"]["fit"] for tag in (case,ref)]
        coverage[case]=dict(reference=ref,by_rule={rule:compare_arm(a[rule],b[rule]) for rule in POLICIES})
    candidates=[name for name in POLICIES if all(runs[k]["fit_decisions"][name]["qualified"] for k in ("large","dense"))]
    result=dict(commitment=stamp,answer=response,signed_accuracy_budget=budget,qualified_both_original_phases=candidates,
                runs=runs,within_dense_sampling_effects=coverage,
                exact_weighted_solver_check=json.loads((out/"weight-proof.json").read_text()),
                independent_matter_residual=json.loads((out/"halo-velocity-residual.json").read_text()),
                potential_closure=json.loads((out/"potential-closure.json").read_text()),
                lean_potential_proof=json.loads((out/"potential-lean.json").read_text()))
    path=root/"verification/results/halo-weighting-calibration.json"
    as_json(path,result)
    sparse=runs["large"]
    w=sparse["evidence"]["geometry"]["windows"]["main"]["weights"]
    print("SUMMARY",f"0 of two estimators have passed both original phases." if not candidates else
          f"{len(candidates)} of two estimators passed both original phases.",
          f"The same sparse halo window has effective counts {w['equal']['effective_count']:.1f} and {w['floor']['effective_count']:.1f}.",
          f"The fixed threshold is {100*budget:.6f}%.",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.out,a.hidden)
