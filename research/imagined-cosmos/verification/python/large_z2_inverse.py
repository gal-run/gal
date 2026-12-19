"""Fit a compact inverse transfer directly at the independently sampled particle sites."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from flamingo_modes import divide_and_fill
from large_z2_blind import design_for, sample_applied_field, synthetic
from large_z2_modes import (
    MASS_BINS, analyze, compare_shapes, cuts, deposit_points, gather, projection,
    templates,
)

def equations(field,halves,L):
    terms=[]
    for x,velocity,ids,radius in halves:
        xyz=(x/L*4).astype(int)
        group=(xyz[:,0]*4+xyz[:,1])*4+xyz[:,2]
        assert group.min()>=0 and group.max()<64
        raw=templates(field,x,L)
        obs=velocity-raw[:,0]
        normal=[]
        for j in range(64):
            fit=group==j
            t=np.moveaxis(raw[fit,1:],1,2).reshape(-1,3)
            y=obs[fit].reshape(-1)
            normal.append(np.vstack((t.T@t,t.T@y)))
        terms.append(normal)
    return np.array(terms)

def summarize(stats,weights):
    cases={}
    for k,measure in stats.items():
        fits=[]
        for a in measure:
            first=analyze(a[0],weights,inverse=True)
            second=analyze(a[1],weights,inverse=True)
            combined=analyze(a.sum(axis=0),weights,inverse=True)
            fits.append(dict(first=first[0],second=second[0],combined=combined[0],
                             split_comparison=compare_shapes(first,second)))
        cases[k]=fits
    differences={}
    if "mesh_96" in stats and "mesh_128" in stats:
        key=["mesh_128","mesh_96"]
        for j in range(2):
            left,right=[analyze(stats[k][j].sum(axis=0),weights,inverse=True) for k in key]
            differences[str(j)]=compare_shapes(left,right)
    return dict(cases=cases,compare_meshes=differences)

def reduce(rows, halves,L):
    results={}
    diagnostics={}
    for n in (96,128):
        fits=[]
        diags=[]
        for a,b in MASS_BINS:
            mask=(rows[:,6]>=a)&(rows[:,6]<b)
            assert mask.sum()>100
            g=deposit_points(rows[mask,:3]%L,rows[mask,3:6],n,L)
            field,empty=divide_and_fill(g)
            fits.append(equations(field,halves,L))
            diags.append(float(empty))
        key=f"mesh_{n}"
        results[key]=np.asarray(fits)
        diagnostics[key]=diags
    return results,diagnostics

def run(root,data,out,hidden,rounds):
    L,halves=gather(data,rounds)
    rows,doc=cuts(data)
    stages={"real":reduce(rows,halves,L)}
    answer=json.loads((hidden/"answer.json").read_text())
    coeff=np.array(answer["coefficients"])
    for alias,key in [(False,"restricted"),(True,"aliased")]:
        field=synthetic(128,L,answer["dense_field_seed"],alias)
        t=templates(field,rows[:,:3]%L,L)
        mock=rows.copy()
        mock[:,3:6]=t[:,0]+np.einsum("pjd,j->pd",t[:,1:],coeff)
        particles=sample_applied_field(data,rounds,halves,field,L)
        stages[key]=reduce(mock,particles,L)
    flattened={f"{name}__{key}":v for name,(sources,_) in stages.items() for key,v in sources.items()}
    block_file=out/f"inverse-{rounds}-stats.npz"
    np.savez_compressed(block_file,**flattened)
    decision={}
    weights=projection(design_for(root))
    for name,(b,flags) in stages.items():
        summary=summarize(b,weights)
        summary["unfilled_halo_mesh_fraction"]=flags
        decision[name]=summary
    # The fit is recorded before the signed error is evaluated against the commitment.
    sealed=out/f"inverse-{rounds}-sealed.json"
    sealed.write_text(json.dumps(decision,indent=2,allow_nan=False)+"\n")
    print("INVERSE_SEALED",sha256(block_file.read_bytes()).hexdigest(),flush=True)
    b_true=answer["expected_node_B"]
    for name in ["restricted","aliased"]:
        for k,b in decision[name]["cases"].items():
            for i,stat in enumerate(b):
                a=stat["combined"]
                if a["valid"]:
                    delta=a["node_B"]-b_true
                    a["error_vs_hidden_truth"]=delta
                    a["approx95_abs_error"]=abs(delta)+1.96*a["sigma_node_B"]
    result=dict(round_pairs=rounds,stats=decision,interpretation="The measured matter vectors are regressed at the sparse particle sites against the halo mesh. Reported B values are projected from the log of the inverse transfer. View the hidden-velocity tests before inferring physical robustness.")
    (out/f"inverse-{rounds}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for name,q in decision.items():
        print("INVERSE",name,q["cases"]["mesh_96"][0],flush=True)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("data",type=Path);p.add_argument("output",type=Path);p.add_argument("hidden",type=Path);p.add_argument("rounds",type=int)
    a=p.parse_args();run(a.root,a.data,a.output,a.hidden,a.rounds)
