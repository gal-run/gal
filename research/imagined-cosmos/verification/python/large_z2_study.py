"""Measure field reconstruction stability on the real FLAMINGO snapshot."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

from flamingo_modes import lattice
from large_z2_modes import MASS_BINS, analyze, by_block, compare_shapes, cuts, gather, projection, reconstruct, summarize_templates

METHODS=("first","second","combined","cross_reference")
CONFIGS=(("cic",96),("cic",128),("distance",96),("fourier_low",96),("fourier_high",96))

def stable_hash(file):
    with file.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()

def sources(directory,rounds):
    with np.load(directory/"matter-plan.npz",allow_pickle=False) as p:
        L=float(p["box"])
        ncell=len(p["cells"])
        z=float(p["redshift"])
        selected=p["cell_map"][:rounds*2]
    tiles=json.loads((directory/"halo-receipt.json").read_text())
    locations=[]
    for j in range(2*rounds):
        doc=json.loads((directory/f"matter-{j:02d}.json").read_text())
        locations.append(doc)
    return dict(
        matter="FLAMINGO/L2p8_m9/L2p8_m9_DMO/snapshots/flamingo_0038/flamingo_0038.hdf5",
        hmpc=L,redshift=z,native_cells=ncell,selections=locations,sampled_sites=int(selected.size),
        halo=tiles,matter_plan_sha256=stable_hash(directory/"matter-plan.npz"))

def coverage(haloes,L):
    result=[]
    for lo,hi in MASS_BINS:
        inside=(haloes[:,6]>=lo)&(haloes[:,6]<hi)
        loc=haloes[inside,:3]%L
        ix=(loc/ L *16).astype(int)
        block_count=np.bincount((ix[:,0]*16+ix[:,1])*16+ix[:,2],minlength=16**3)
        result.append(dict(resolved_haloes=int(inside.sum()),empty_macro_cells=int((block_count==0).sum()),
            macro_count_quantiles=np.percentile(block_count,[0,5,25,50,75,95,100]).tolist(),
            macro_multiplicity_ratio=float(block_count.std()/block_count.mean())))
    return result

def summarize(blocks,design):
    weights=projection(design)
    out={}
    solutions={}
    for tag,stats in blocks.items():
        values=[]
        for i,p in enumerate(stats):
            cases={m:analyze(s,weights) for m,s in zip(METHODS,p)}
            values.append(dict(fits={m:case[0] for m,case in cases.items()},
                           split_comparison=compare_shapes(cases["first"],cases["second"]),
                           cross_vs_combined=compare_shapes(cases["cross_reference"],cases["combined"])))
            solutions[tag,i]=cases
        out[tag]=values
    pivot="cic_96"
    checks={}
    for tag in blocks:
        if tag==pivot:
            continue
        checks[tag]=[{m:compare_shapes(solutions[tag,i][m],solutions[pivot,i][m]) for m in METHODS}
                      for i in (0,1)]
    return dict(cases=out,comparison_vs_cic_96=checks,interpolation_epochs=weights[-1].tolist(),
                finite_node_weight_maximum=float(np.max(abs(weights[1]))),
                node_linear_weight_quadratic_quartic=weights[2].tolist(),
                full_B_accuracy_target=design["required_external_sigma"])

def run(root,data,out,rounds,configs=CONFIGS):
    design=json.loads((root/"verification/results/common-joint.json").read_text())["design"]
    L,half=gather(data,rounds)
    halo,doc=cuts(data)
    geom=coverage(halo,L)
    modes=lattice(L)
    diag={}
    modes_out={}
    for kind,mesh in configs:
        name=f"{kind}_{mesh}"
        fields,info=reconstruct(half,mesh,L,kind)
        data_fields,matter=summarize_templates(fields,halo,L,modes)
        blocks,coherence=by_block(modes,data_fields,matter,L)
        modes_out[name]=blocks
        diag[name]=dict(fields=info,matter_coherence=coherence,
            spectral_bands_hmpc_inverse=[[.03,.05],[.05,.07],[.07,.085],[.085,.10]])
        del data_fields,fields,matter
        print("FIELD_ESTIMATED",rounds,name,info,coherence,flush=True)
    result=summarize(modes_out,design)
    result.update(dict(round_pairs=rounds,source=sources(data,rounds),mode_pairs=len(modes),
                   halo_sampling=geom,field_diagnostics=diag,
                   interpretation="The signed B contribution assumes the specified interpolation nodes with only the redshift-2 transfer perturbed. Internal angular-deletion errors and split comparisons condition on one simulation volume. The cross-reference estimator is an errors-in-variables control, with no presumption it removes common sampling bias."))
    np.savez_compressed(out/f"real-{rounds}-stats.npz",**modes_out)
    (out/f"real-{rounds}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for method,values in result["cases"].items():
        print("REAL",method,"lower-mass",values[0],flush=True)
    print("HALO_COVERAGE",geom,flush=True)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("data",type=Path);p.add_argument("output",type=Path)
    p.add_argument("round_pairs",type=int);p.add_argument("--pilot",action="store_true")
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    run(a.root,a.data,a.output,a.round_pairs,CONFIGS[:1] if a.pilot else CONFIGS)
