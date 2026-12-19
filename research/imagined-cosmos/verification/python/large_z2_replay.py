"""Reproduce the released velocity-transfer fits, the blinded comparison and the decision."""
import argparse
from hashlib import file_digest,sha256
import json
from pathlib import Path

import numpy as np

from large_z2_blind import design_for
from large_z2_inverse import summarize as check_inverse
from large_z2_modes import analyze, compare_shapes, projection
from large_z2_rank import run as rank_count
from large_z2_sampling_design import analyze as sampling_design
from large_z2_release import assess
from large_z2_study import METHODS, summarize
from sahyadri_replay import compare

def subarchive(arrays,prefix):
    key=prefix+"__"
    return {k[len(key):]:arrays[k] for k in arrays.files if k.startswith(key)}

def halo_window_check(stats, weights, true_B):
    fits=check_inverse(stats,weights)
    for rows in fits["cases"].values():
        for case in rows:
            a=case["combined"]
            if a["valid"]:
                bias=a["node_B"]-true_B
                a["signed_bias"]=bias
                a["upper_abs_error_approx95"]=abs(bias)+1.96*a["sigma_node_B"]
    return fits

def replay(root):
    folder=root/"verification"
    evidence=json.loads((folder/"results/large-z2-reconstruction.json").read_text())
    design=design_for(root)
    wt=projection(design)
    modefile=folder/"assets/large-z2-modes.npz"
    with modefile.open("rb") as f:
        assert file_digest(f,"sha256").hexdigest()==evidence["compact_asset_sha256"]
    with np.load(modefile,allow_pickle=False) as source:
        real=summarize(subarchive(source,"real"),design)
        compare(real,{k:evidence["observed"][k] for k in real})
        for k,v in evidence["early"].items():
            r=summarize(subarchive(source,"early_"+k),design)
            compare(r,{n:v[n] for n in r})
        b=evidence["blind"]
        expected=b["truth"]
        commitment=b["commitment"]["answer_sha256"]
        raw=(json.dumps(expected,sort_keys=True)+"\n").encode()
        assert sha256(raw).hexdigest()==commitment
        archived_commit=json.loads((folder/"results/large-z2-final-blind-commitment.json").read_text())["answer_sha256"]
        assert commitment==archived_commit
        stat=subarchive(source,"blind")
        for key,record in b["recovered"].items():
            tag="restricted_spectrum" if key.startswith("restricted") else "aliased"
            dense=stat[tag+"_dense"]
            table=stat[key]
            for i,p in enumerate(record):
                truth=analyze(dense[i,2],wt)
                np.testing.assert_allclose(truth[0]["transfer_coefficients"],expected["coefficients"],atol=2.5e-9)
                for method,method_idx in zip(METHODS,range(4)):
                    observed=analyze(table[i,method_idx],wt)
                    compare(observed[0],p[method]["estimate"])
                    compare(compare_shapes(observed,truth),p[method]["error_vs_dense"])
        empirical=evidence["empirical"]
        stat=subarchive(source,"empirical")
        compare(analyze(stat["dense"][0,2],wt)[0],empirical["dense_recovered"])
        for name,p in empirical["patches"].items():
            if not p["valid"]:
                assert name not in stat
                continue
            for j,bx in enumerate(stat[name]):
                actual={m:compare_shapes(analyze(s,wt),analyze(stat["dense"][j,2],wt)) for m,s in zip(METHODS,bx)}
                compare(actual,p["errors_vs_dense"][j])
        inv=evidence["inverse"]["stats"]
        stat=subarchive(source,"inverse")
        for stage,record in inv.items():
            local={k.split("__",1)[1]:v for k,v in stat.items() if k.startswith(stage+"__")}
            result=check_inverse(local,wt)
            for k,rows in result["cases"].items():
                for j,p in enumerate(rows):
                    if stage in ("restricted","aliased") and p["combined"]["valid"]:
                        x=p["combined"]
                        delta=x["node_B"]-expected["expected_node_B"]
                        x["error_vs_hidden_truth"]=delta
                        x["approx95_abs_error"]=abs(delta)+1.96*x["sigma_node_B"]
                    compare(p,record["cases"][k][j])
            compare(result["compare_meshes"],record["compare_meshes"])
        supplementary=evidence["supplementary"]
        if "halo-window" in supplementary:
            window=supplementary["halo-window"]
            for label in ("measured_geometry","uniform_geometry"):
                rows=subarchive(source,"halo-window__"+label)
                compare(halo_window_check(rows,wt,window["truth_node_B"]),window[label]["estimate"])
        if "finer-halo" in supplementary:
            window=supplementary["finer-halo"]
            for label in ("coarse","fine"):
                measured=subarchive(source,"finer-halo__"+label+"__observed")
                known=subarchive(source,"finer-halo__"+label+"__injected")
                compare(check_inverse(measured,wt),window[label]["measured"])
                compare(halo_window_check(known,wt,window["true_node_B"]),window[label]["known_response"])
        if "aperture" in supplementary:
            paired=supplementary["aperture"]["results"]["256"]
            coherence=evidence["early"]["2"]["field_diagnostics"]["cic_96"]["matter_coherence"]
            compare(paired["split_correlation_by_band"],[b[1] for b in coherence])
    rank=rank_count(root,evidence["observed"]["source"]["hmpc"])
    compare(rank,evidence["rank"])
    supplemental=evidence["supplementary"].get("sampling-design")
    if supplemental is not None:
        candidate=sampling_design(rank["box_hmpc"],rank["necessary_cutoff_for_forecast_D3"]["required_minimum_k_hmpc_inverse"])
        compare(json.loads(json.dumps(candidate)),supplemental)
    compare(assess(evidence["observed"],evidence["blind"],evidence["inverse"],evidence["empirical"]),evidence["decision"])
    print("Verified all measured, injected, empirical-reference and inverse velocity reconstructions and the numerical decision.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path)
    a=p.parse_args();replay(a.root)
