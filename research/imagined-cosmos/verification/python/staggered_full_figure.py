"""Display measured full-volume field agreement and comparison with the hidden response."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np


def render(root):
    p=root/"verification/results/staggered-z2-full-volume.json"
    doc=json.loads(p.read_text())
    q=doc["diagnostics"]
    v=doc["comparison"]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.6,"svg.fonttype":"none",
                         "svg.hashsalt":"full-staggered-z2-cosmos","axes.spines.top":False,"axes.spines.right":False,
                         "axes.edgecolor":"#92a7aa","text.color":"#213b42","axes.labelcolor":"#213b42"})
    fig,(a,b)=plt.subplots(1,2,figsize=(7.7,2.8),layout="constrained",gridspec_kw={"width_ratios":[1,1.15]})
    colors=["#9e4d34","#1c6276"]
    keys=("ideal_center","spline_aperture")
    labels=("Ideal cell centers","Measured particle apertures")
    for key,label,pick,c in zip(keys,labels,("o","s"),colors):
        y=[x[1] for x in q["split_coherence"][key]]
        a.plot([.04,.06,.0775,.0925],y,c=c,marker=pick,lw=1.15,ms=4,label=label)
    a.grid(axis="y",alpha=.25,linewidth=.55)
    a.set(xlabel="Wavenumber (h/Mpc)",ylabel="Correlation between full-volume splits",
          xlim=(.030,.100),ylim=(-.1,1.03))
    a.set_title("A   Real FLAMINGO velocities",loc="left",weight="bold")
    a.legend(frameon=False,fontsize=7.1)
    choices=(("known","band_limited","Known in-band field"),("known","unresolved","Known field with shorter waves"),
             ("physical","disjoint_split","Real split difference"),("physical","halo_window","Real halo-window change"),
             ("physical","mesh","Real mesh change"))
    target=v[keys[0]]["target"]
    rows=[]
    for collection,key,_ in choices:
        values=[]
        for m in keys:
            q=v[m][collection][key]
            if collection=="known":q=q[0]
            x=q.get("upper_abs_approx95")
            values.append(x/target if x is not None else None)
        rows.append(values)
    intended=[q for row in rows for q in row if q is not None]
    top=max(3.,max(intended,default=1)*2)
    b.axvline(1,color="#4b5d62",ls=":",lw=1)
    levels=np.arange(len(choices))[::-1]
    b.set(yticks=levels,yticklabels=[p[-1] for p in choices],xscale="log",
          xlim=(.028,top),ylim=(-.64,len(choices)-.36),xlabel="Error bound / full budget")
    b.set_title("B   Which checks meet the budget?",loc="left",weight="bold")
    for level,row in zip(levels,rows):
        for color,shift,x in zip(colors,(.14,-.14),row):
            if x is None:
                b.text(.041,level+shift,"unidentified",color=color,fontsize=6.3,va="center")
            else:
                b.scatter([max(x,.04)],[level+shift],color=color,s=19,zorder=3)
                b.text(max(x,.04)*1.2,level+shift,f"{x:.1f}×" if x>=.05 else "<0.05×",color=color,fontsize=6.7,va="center")
    b.grid(axis="x",alpha=.25,linewidth=.55)
    out=root/"whitepaper/figures/staggered-z2-full-volume.png"
    fig.savefig(out,metadata={"Date":None},bbox_inches="tight")
    plt.close(fig)
    out.write_text("\n".join(s.rstrip() for s in out.read_text().splitlines())+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    render(p.parse_args().root)
