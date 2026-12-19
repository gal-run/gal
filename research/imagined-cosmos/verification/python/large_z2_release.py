"""Package measured reconstruction evidence and evaluate the registered numerical criterion."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

def load(p):
    return json.loads(Path(p).read_text())

def payload(folder,n,kind):
    return load(folder/f"{kind}-{n}.json")

def assess(real,blind,inverse,empirical):
    target=real["full_B_accuracy_target"]
    assessments={}
    for key,cases in real["cases"].items():
        for estimator in ("combined","cross_reference"):
            base=cases[0]
            fit=base["fits"][estimator]
            compare=base["split_comparison"]
            if estimator=="cross_reference" and not base["cross_vs_combined"].get("valid"):
                compare={"valid":False}
            tests={}
            tests["real_disjoint_split"]=compare.get("upper_abs_approx95")
            if estimator=="cross_reference":
                tests["real_cross_reference_vs_combined"]=base["cross_vs_combined"].get("upper_abs_approx95")
            if key=="cic_96":
                d=real["comparison_vs_cic_96"].get("cic_128",[{}])[0]
                tests["real_mesh_change"]=d.get(estimator,{}).get("upper_abs_approx95")
            else:
                key_compare=real["comparison_vs_cic_96"].get(key,[{}])[0]
                tests["real_method_change"]=key_compare.get(estimator,{}).get("upper_abs_approx95")
            for case in ("restricted_spectrum","aliased"):
                q=blind["recovered"][f"{case}_{key}"][0][estimator]["error_vs_dense"]
                tests[f"hidden_truth_{case}"]=q.get("upper_abs_approx95")
            if key=="distance_96":
                patches=empirical["patches"]
                for name,p in patches.items():
                    tests[f"dense_{name}"]=(p.get("errors_vs_dense",[{}])[0].get(estimator,{}).get("upper_abs_approx95") if p.get("valid") else None)
            numerical_ok=all(q["solver"] is None or q["solver"]["converged"]
                             for q in real["field_diagnostics"][key]["fields"])
            allowed=fit.get("valid") and numerical_ok and all(x is not None and x<=target for x in tests.values())
            assessments[f"{key}_{estimator}"]=dict(passed=bool(allowed),converged=numerical_ok,checks=tests)
    for key in ("mesh_96","mesh_128"):
        checks={"real_disjoint_split":inverse["stats"]["real"]["cases"][key][0]["split_comparison"].get("upper_abs_approx95"),
                "real_mesh_change":inverse["stats"]["real"]["compare_meshes"]["0"].get("upper_abs_approx95")}
        for label in ("restricted","aliased"):
            checks[f"hidden_truth_{label}"]=inverse["stats"][label]["cases"][key][0]["combined"].get("approx95_abs_error")
        allowed=all(x is not None and x<=target for x in checks.values())
        assessments[f"inverse_{key}"]=dict(passed=allowed,checks=checks)
    return dict(accuracy_target=target,passed_candidates=[name for name,row in assessments.items() if row["passed"]],
                results=assessments,decision="Compare signed z=2-node errors using the fixed interpolation support. The check uses magnitude plus 1.96 times internal paired error where available. Every candidate is evaluated against hidden truth and real changes. Across-phase effects and other redshifts are outside the internal error calculation.")

def run(root,folder,rounds):
    result=root/"verification/results"
    assets=root/"verification/assets"
    assets.mkdir(parents=True,exist_ok=True)
    base=payload(folder,rounds,"real")
    blind=payload(folder,rounds,"blind")
    inverse=payload(folder,rounds,"inverse")
    empir=payload(folder,rounds,"empirical")
    decision=assess(base,blind,inverse,empir)
    pilot=f"blind-{rounds}.json"
    assert (folder/pilot).is_file()
    assert blind["round_pairs"]==base["round_pairs"]==rounds
    report=dict(observed=base,blind=blind,inverse=inverse,empirical=empir,decision=decision,rank=load(folder/"rank.json"))
    info={}
    for label in ("real","blind","inverse","empirical"):
        p=folder/f"{label}-{rounds}-stats.npz"
        with np.load(p,allow_pickle=False) as s:
            info.update({f"{label}__{k}":s[k] for k in s.files})
    report["supplementary"]={}
    for label in ("halo-window","finer-halo"):
        src=folder/f"{label}.json"
        if src.exists():
            report["supplementary"][label]=load(src)
            with np.load(folder/f"{label}-stats.npz",allow_pickle=False) as s:
                info.update({f"{label}__{k}":s[k] for k in s.files})
    for label in ("sampling-design","aperture"):
        src=folder/f"{label}.json"
        if src.is_file():
            report["supplementary"][label]=load(src)
    for label in ("downsample-benchmark","downsample-scattered"):
        src=folder.parent/f"{label}.json"
        if src.exists():
            report["supplementary"][label]=load(src)
    early={}
    for k in (1,2,3):
        p=folder/f"real-{k}-stats.npz"
        summary=folder/f"real-{k}.json"
        if k==rounds or not p.exists() or not summary.exists():
            continue
        early[str(k)]=load(summary)
        with np.load(p,allow_pickle=False) as x:
            info.update({f"early_{k}__{q}":x[q] for q in x.files})
    report["early"]=early
    report["pilot"]={}
    if rounds!=1:
        for label in ("blind","inverse","empirical"):
            q=folder/f"{label}-1.json"
            stats=folder/f"{label}-1-stats.npz"
            if q.exists() and stats.exists():
                report["pilot"][label]=load(q)
                with np.load(stats,allow_pickle=False) as src:
                    info.update({f"pilot_{label}__{k}":src[k] for k in src.files})
    np.savez_compressed(assets/"large-z2-modes.npz",**info)
    with (assets/"large-z2-modes.npz").open("rb") as f:
        report["compact_asset_sha256"]=file_digest(f,"sha256").hexdigest()
    (result/"large-z2-reconstruction.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("DECISION",json.dumps(decision),flush=True)
    print("PANEL",rounds,base["mode_pairs"],base["halo_sampling"],flush=True)
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("data",type=Path);p.add_argument("rounds",type=int)
    a=p.parse_args();run(a.root,a.data,a.rounds)
