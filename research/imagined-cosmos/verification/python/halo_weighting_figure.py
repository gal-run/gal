"""Plot halo-weight sensitivity, matched sampling and the theoretical potential ratio."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt


CASES=("dense","uniform","matched_1","matched_2","large")
LABELS=("Full 1 Gpc sample","Same count, uniform coverage","Matched coverage, draw 1",
        "Matched coverage, draw 2","Original sparse 2.8 Gpc")
COLORS={"equal":"#9d4b32","floor":"#21756e"}


def finish(fig,path):
    fig.savefig(path,metadata={"Date":None},bbox_inches="tight")
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
    plt.close(fig)


def plot(root):
    record=json.loads((root/"verification/results/halo-weighting-calibration.json").read_text())
    d=record["runs"]
    target=record["signed_accuracy_budget"]
    dest=root/"whitepaper/figures"
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.3,"svg.fonttype":"none",
                         "svg.hashsalt":"halo-sampling-z2","axes.spines.top":False,
                         "axes.spines.right":False,"axes.edgecolor":"#87a0a7","text.color":"#19373d",
                         "axes.labelcolor":"#19373d"})
    fig,(a,b)=plt.subplots(1,2,figsize=(8.2,3.25),sharey=True,layout="constrained")
    values=[]
    for i,key in enumerate(CASES):
        for j,(method,label) in enumerate((("equal","Equal total weight per cell"),("floor","Limit the weight of individual halos"))):
            color=COLORS[method]
            y=i+.16*(2*j-1)
            limit=d[key]["fit_decisions"][method]["particle_split"].get("upper_abs_approx95")
            ess=d[key]["evidence"]["geometry"]["windows"]["main"]["weights"][method]["effective_count"]
            dot="o" if method=="equal" else "s"
            a.scatter(ess,y,c=color,marker=dot,s=26,label=label if i==0 else None)
            if limit is None:
                b.scatter(.10,y,facecolors="none",edgecolors=color,marker=dot,s=24)
                b.text(.15,y,"unresolved",color=color,fontsize=6.6,va="center")
            else:
                x=limit/target
                values.append(x)
                b.scatter(x,y,c=color,marker=dot,s=26)
                b.text(x*1.12,y,f"{x:.1f}×",color=color,fontsize=6.6,va="center")
    a.set(yticks=range(len(CASES)),yticklabels=LABELS,ylim=(4.55,-.55),
          xlabel="Weight-based effective halo count",xscale="log",xlim=(480,24000))
    b.set(xlabel="Particle-split error bound / allowance",xscale="log",
          xlim=(.075,max(12,max(values,default=1)*2.1)))
    b.axvline(1,color="#53656d",lw=.9,ls=":")
    for p,title in ((a,"How much weight is concentrated?"),(b,"Does the measured response stabilize?")):
        p.set_title(title,loc="left",fontweight="bold",fontsize=9.1)
        p.grid(axis="x",alpha=.24,linewidth=.5)
    handles,labels=a.get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",ncols=2,frameon=False)
    finish(fig,dest/"halo-weighting-calibration.svg")

    fig,p=plt.subplots(figsize=(6.7,3.0),layout="constrained")
    q=record["potential_closure"]["nodes"]
    for k,color in ((.03,"#965331"),(.05,"#496f93"),(.08,"#359387"),(.10,"#163d59")):
        rows=[x for x in q if x["k_hmpc"]==k]
        p.plot([x["z"] for x in rows],[x["potential_ratio"] for x in rows],
               color=color,label=f"{k:.2f} h/Mpc",marker="o",markersize=3,lw=1.4)
    p.axhline(1,color="#50646d",ls=":",lw=1.1,label="Smooth GR")
    p.set(xlabel="Redshift",ylabel="Lensing divided by twice the motion potential",ylim=(.81,1.019))
    p.grid(alpha=.22,linewidth=.45)
    p.set_title("Linear prediction for the archived gravity rival",loc="left",fontweight="bold")
    handles,labels=p.get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",ncols=5,frameon=False,fontsize=7.3)
    finish(fig,dest/"potential-closure.svg")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    plot(p.parse_args().root)
