"""Plot controlled response recovery and the actual independent-phase comparison."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np


def render(root):
    d=json.loads((root/"verification/results/joint-halo-calibration.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.6,"svg.fonttype":"none",
                         "svg.hashsalt":"joint-halo-redshift-two","axes.spines.top":False,"axes.spines.right":False,
                         "axes.edgecolor":"#97a9af","text.color":"#1f383d","axes.labelcolor":"#1f383d"})
    fig,(a,b)=plt.subplots(1,2,figsize=(8.25,3.5),layout="constrained")
    t=d["signed_accuracy_budget"]
    phase=d["phases"]["independent"]["decision"]
    tags=("band","shared","separate")
    cols=("#a25237","#1b5b73","#2d7668")
    names=("Band-limited fit","Shared short waves","Separate short waves")
    cases=(("shared_shortwave","Shared short waves"),("tracer_specific","Extra halo-only waves"))
    values=[]
    for idx,(key,label) in enumerate(cases):
        for j,(m,name,c) in enumerate(zip(tags,names,cols)):
            z=phase[m]["known"][key].get("upper_abs_approx95")
            v=z/t if z is not None else None
            if v is not None:
                values.append(v)
                a.scatter(max(v,.025),idx+(j-1)*.18,c=c,marker=("o","s","^")[j],s=24,
                          label=name if idx==0 else None)
                a.text(max(v,.025)*1.25,idx+(j-1)*.18,f"{v:.2f}×" if v>=.025 else "<0.03×",
                       fontsize=6.7,color=c,va="center")
            else:
                a.text(.032,idx+(j-1)*.18,"unresolved",fontsize=6.7,color=c,va="center")
    a.axvline(1,color="#677478",lw=.9,ls=":")
    a.set(xscale="log",xlim=(.018,max(8,max(values,default=1)*2)),
          ylim=(1.38,-.38),yticks=[0,1],yticklabels=[t[1] for t in cases],
          xlabel="Known-signal error bound / budget")
    a.grid(axis="x",alpha=.25,linewidth=.5)
    a.set_title("A   Independent FLAMINGO geometry",loc="left",weight="bold")
    handles, labels = a.get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=3, frameon=False, fontsize=8)
    checks=d["sahyadri_transfer"]["cases"]
    refined=d["refinement"]["independent"]["pairs"]
    lines=[("Sahyadri through 0.182",checks["measured_cut_field"]["check"]),
           ("Short waves missing from fit",checks["physical_shortwave_left_out"]["check"]),
           ("Extend model through 0.24",checks["physical_shortwave_included"]["check"]),
           ("Real particle-split change",refined["particle_split"]),
           ("Real halo-window change",refined["halo_window"])]
    finite=[]
    for j,(_,r) in enumerate(lines):
        z=r.get("upper_abs_approx95")
        if z is None:
            b.text(.04,j,"unresolved",color="#68777b",fontsize=7.2,va="center")
            continue
        v=z/t
        finite.append(v)
        c=cols[1] if j<3 else cols[0]
        b.scatter(max(v,.025),j,c=c,s=23)
        b.text(max(v,.025)*1.25,j,f"{v:.2f}×" if v>=.025 else "<0.03×",
               fontsize=6.7,color=c,va="center")
    b.axvline(1,color="#677478",lw=.9,ls=":")
    b.set(xscale="log",xlim=(.018,max(8,max(finite,default=1)*2)),
          ylim=(4.4,-.35),yticks=range(5),yticklabels=[r[0] for r in lines],
          xlabel="Calibration error bound / budget")
    b.grid(axis="x",alpha=.25,linewidth=.5)
    b.set_title("B   Measured simulated velocities",loc="left",weight="bold")
    out=root/"whitepaper/figures/joint-halo-calibration.png"
    fig.savefig(out,metadata={"Date":None},bbox_inches="tight")
    plt.close(fig)
    out.write_text("\n".join(x.rstrip() for x in out.read_text().splitlines())+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path)
    render(p.parse_args().root)
