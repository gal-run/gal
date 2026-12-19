"""Transfer real FLAMINGO site geometry to a dense Sahyadri reference."""
import argparse
import json
from pathlib import Path

import numpy as np

from flamingo_modes import lattice
from large_z2_modes import (
    analyze, by_block, compare_shapes, gather, projection, reconstruct,
    sample_grid, summarize_templates, templates,
)
from large_z2_study import METHODS
from large_z2_blind import design_for

ORIGINS=np.array([[100,100,100],[700,700,700],[1300,1300,1300]],float)
TARGET_BOX=200.
SNAPSHOT=25

def coords_for(field,large_box,halves,origin):
    output=[]
    for points,_,ids,radii in halves:
        xyz=(points-origin)%large_box
        interior=np.all(xyz<TARGET_BOX,axis=1)
        x=xyz[interior]
        v=sample_grid(field,x,TARGET_BOX)
        output.append((x,v,ids[interior],radii[interior]))
    return output

def run(root,flamingo,sahyadri,out,hidden,rounds):
    truth=json.loads((hidden/"answer.json").read_text())
    c=np.array(truth["coefficients"])
    d=design_for(root)
    wt=projection(d)
    L,halves=gather(flamingo,rounds)
    z=json.loads((sahyadri/"epochs.json").read_text())[str(SNAPSHOT)]
    src=sahyadri/f"field-{SNAPSHOT}-96.npy"
    dense=np.moveaxis(np.load(src),0,-1)
    with np.load(sahyadri/f"haloes-{SNAPSHOT}.npz",allow_pickle=False) as arc:
        h=arc["tracers"]
    # This known-truth control uses the same virial-mass sample at fixed locations.
    mass=h[:,6]
    use=(h[:,8]==1)&(mass>=5e11)&(mass<2e12)
    h=h[use,:7]
    cut=float(np.percentile(h[:,6],75))
    bins=((5e11,1e12),(cut,1e12))
    temp=templates(dense,h[:,:3]%TARGET_BOX,TARGET_BOX)
    h[:,3:6]=temp[:,0]+np.einsum("i,pid->pd",c,temp[:,1:])
    modes=lattice(TARGET_BOX)
    full,phase=summarize_templates([dense,dense,dense],h,TARGET_BOX,modes,bins)
    bases,_=by_block(modes,full,phase,TARGET_BOX)
    reference=[analyze(a[2],wt) for a in bases]
    np.testing.assert_allclose(reference[0][0]["transfer_coefficients"],c,atol=1e-9)
    records={}
    compact={"dense":bases}
    for index,origin in enumerate(ORIGINS):
        g=coords_for(dense,L,halves,origin)
        n=[len(f[0]) for f in g]
        key=f"patch_{index}"
        if min(n)<8:
            records[key]=dict(sites=n,valid=False)
            continue
        field,diag=reconstruct(g,96,TARGET_BOX,"distance")
        arr,p=summarize_templates(field,h,TARGET_BOX,modes,bins)
        block,coherence=by_block(modes,arr,p,TARGET_BOX)
        compact[key]=block
        fits=[]
        for j,b in enumerate(block):
            fits.append({m:compare_shapes(analyze(bb,wt),reference[j]) for m,bb in zip(METHODS,b)})
        records[key]=dict(sites=n,valid=True,origin_hmpc=origin.tolist(),matrix=diag,
                          matter_coherence=coherence,errors_vs_dense=fits)
        print("EMPIRICAL_PATCH",key,records[key]["sites"],fits[0],flush=True)
    np.savez_compressed(out/f"empirical-{rounds}-stats.npz",**compact)
    result=dict(sahyadri_redshift=z,control_box_hmpc=200,round_pairs=rounds,patches=records,
        dense_recovered=reference[0][0],errors_projected_at_redshift=2,
        interpretation="The known polynomial acts on the dense measured Sahyadri field. Real FLAMINGO block-centre coordinates select samples at the same physical spacing in 200 h^-1 Mpc patches. These controls share the one Sahyadri field and are not independent cosmological phases.")
    (out/f"empirical-{rounds}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("flamingo",type=Path);p.add_argument("sahyadri",type=Path)
    p.add_argument("output",type=Path);p.add_argument("hidden",type=Path);p.add_argument("rounds",type=int)
    a=p.parse_args();run(a.root,a.flamingo,a.sahyadri,a.output,a.hidden,a.rounds)
