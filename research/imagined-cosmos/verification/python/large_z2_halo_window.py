"""Isolate the archived catalogue's spatial window at fixed halo and particle counts."""
import argparse
import json
from pathlib import Path

import numpy as np

from large_z2_blind import design_for, sample_applied_field, synthetic
from large_z2_inverse import reduce, summarize
from large_z2_modes import cuts, gather, projection, templates
from large_z2_study import coverage

def run(root,data,out,hidden):
    L,halves=gather(data,1)
    real,doc=cuts(data)
    answer=json.loads((hidden/"answer.json").read_text())
    coeff=np.array(answer["coefficients"])
    field=synthetic(128,L,answer["dense_field_seed"],True)
    sampled=sample_applied_field(data,1,halves,field,L)
    result={}
    objective=projection(design_for(root))
    stats={}
    for label in ("measured_geometry","uniform_geometry"):
        halo=real.copy()
        if label=="uniform_geometry":
            halo[:,:3]=np.random.default_rng(548011).uniform(0,L,halo[:,:3].shape)
        truth=templates(field,halo[:,:3]%L,L)
        halo[:,3:6]=truth[:,0]+np.einsum("pjd,j->pd",truth[:,1:],coeff)
        b,diag=reduce(halo,sampled,L)
        stats.update({label+"__"+k:val for k,val in b.items()})
        response=summarize(b,objective)
        for cases in response["cases"].values():
            for sample in cases:
                if sample["combined"]["valid"]:
                    value=sample["combined"]
                    delta=value["node_B"]-answer["expected_node_B"]
                    value["signed_bias"]=delta
                    value["upper_abs_error_approx95"]=abs(delta)+1.96*value["sigma_node_B"]
        result[label]=dict(halo_geometry=coverage(halo,L),estimate=response,empty_mesh=diag)
        print("WINDOW_CONTROL",label,result[label]["halo_geometry"][0],response["cases"]["mesh_96"][0]["combined"],flush=True)
    np.savez_compressed(out/"halo-window-stats.npz",**stats)
    result["truth_node_B"]=answer["expected_node_B"]
    result["interpretation"]="Exploratory known-truth control with the first two disjoint particle samples. Only the synthetic halo locations change. It isolates a catalogue sampling effect at fixed object count."
    (out/"halo-window.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("data",type=Path);p.add_argument("output",type=Path);p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.data,a.output,a.hidden)
