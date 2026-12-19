"""Figurative comparison of measured field agreement and known-truth velocity errors."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

def run(root):
    data=json.loads((root/"verification/results/large-z2-reconstruction.json").read_text())
    obs=data["observed"]
    result=data["decision"]
    limit=result["accuracy_target"]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.3,"svg.fonttype":"none",
                        "svg.hashsalt":"large-z2-cosmos","axes.spines.top":False,"axes.spines.right":False,
                        "axes.edgecolor":"#91a6ad","text.color":"#1c343e","axes.labelcolor":"#1c343e"})
    fig,(l,r)=plt.subplots(1,2,figsize=(8.6,3.26),layout="constrained",gridspec_kw={"width_ratios":[1,1.12]})
    colors=["#a4553c","#145a73","#267c73"]
    diagnostics=obs["field_diagnostics"]
    series=[]
    if "1" in data["early"]:
        e=data["early"]["1"]
        series.append((f"CIC, {4096*e['round_pairs']:,} sites per split","o",colors[0],e["field_diagnostics"]["cic_96"]))
    series.extend([(f"CIC, {4096*obs['round_pairs']:,} sites per split","s",colors[1],diagnostics["cic_96"]),
                   (f"Fourier fit, {4096*obs['round_pairs']:,} sites per split","^",colors[2],diagnostics["fourier_high_96"])])
    for label,marker,col,f in series:
        x=np.array(f["spectral_bands_hmpc_inverse"])
        y=np.array(f["matter_coherence"])[:,1]
        l.errorbar(x.mean(axis=1),y,xerr=np.diff(x,axis=1).ravel()/2,ls="-",lw=1.05,fmt=marker,
                   capsize=2,ms=4,color=col,label=label)
    l.set(xlabel="Wavenumber k (h/Mpc)",ylabel="Correlation between particle splits",ylim=(-.07,1.02),xlim=(.028,.103))
    l.set_title("A   Do the two matter fields agree?",loc="left",weight="bold",size=9.9)
    l.legend(loc="upper right",frameon=False,fontsize=6.7)
    choices=[("cic_96_combined","CIC"),
             ("distance_96_combined","Distance weighting"),
             ("fourier_low_96_combined","Fourier fit, weaker prior"),
             ("fourier_high_96_combined","Fourier fit, stronger prior"),
             ("cic_96_cross_reference","Cross-reference CIC"),
             ("inverse_mesh_96","Direct fit at particle sites")]
    vals=[]
    for name,label in choices:
        q=result["results"][name]["checks"]
        key="hidden_truth_aliased"
        v=q.get(key)
        vals.append(v/limit if v is not None else None)
    y=np.arange(len(choices))[::-1]
    finite=[v for v in vals if v is not None]
    right=max(3.,max(finite,default=10.)*1.9)
    r.axvline(1,color="#535f65",ls=":",lw=1.1)
    for i,v in zip(y,vals):
        if v is None:
            r.text(1.4,i,"Unidentified",va="center",color="#7c5c51",fontsize=7.2)
            continue
        r.plot([.37,max(v,.37)],[i,i],lw=1.2,color="#bccace")
        r.scatter([max(v,.37)],[i],s=24,color=colors[1] if v<=1 else colors[0],zorder=3)
        r.text(max(v,1.05)*1.12,i,f"{v:.1f}×",va="center",fontsize=7.2)
    r.set_xscale("log")
    r.set(xlim=(.35,right),ylim=(-.6,len(y)-.4),yticks=y,yticklabels=[b for a,b in choices],
          xlabel="Known-truth error bound / full calibration budget")
    r.set_title("B   Can the reconstruction recover the signal?",loc="left",weight="bold",size=9.9)
    l.grid(axis="y",alpha=.26,linewidth=.45)
    r.grid(axis="x",alpha=.22,linewidth=.45)
    file=root/"whitepaper/figures/large-z2-reconstruction.png"
    fig.savefig(file,metadata={"Date":None},bbox_inches="tight")
    plt.close(fig)
    file.write_text("\n".join(s.rstrip() for s in file.read_text().splitlines())+"\n")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path)
    run(p.parse_args().root)
