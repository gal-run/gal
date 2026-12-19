"""Plot fixed-budget checks for the two measured cutoff and boundary experiments."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt


ARMS = ("narrow_periodic","narrow_affine","wide_periodic","wide_affine")
LABELS = ("0.182 · periodic","0.182 · gradient","0.240 · periodic","0.240 · gradient")
MARKERS = (
    ("combined","Hidden signal with both effects","o","#1d5e73"),
    ("particle_split","Measured particle split","s","#9d4b32"),
    ("halo_window","Measured halo window","^","#2e7465"),
)


def plot(root):
    d=json.loads((root/"verification/results/window-cutoff-calibration.json").read_text())
    budget=d["signed_accuracy_budget"]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.1,"svg.fonttype":"none",
                         "svg.hashsalt":"flamingo-cutoff-boundary","axes.spines.top":False,
                         "axes.spines.right":False,"axes.edgecolor":"#819ca4","text.color":"#19373d",
                         "axes.labelcolor":"#19373d"})
    fig,axes=plt.subplots(1,2,figsize=(8.35,3.25),sharey=True,layout="constrained")
    xvalues=[row[tag]["upper_abs_approx95"]/budget
             for data in d["phases"].values() for row in data["decisions"].values()
             for tag,*_ in MARKERS if row[tag]["valid"]]
    left=.019
    right=max(12,max(xvalues,default=1)*2.2)
    for panel,(phase,label) in zip(axes,(("independent","FLAMINGO 1 Gpc"),("large","FLAMINGO 2.8 Gpc"))):
        for y,arm in enumerate(ARMS):
            for j,(key,desc,marker,tone) in enumerate(MARKERS):
                row=d["phases"][phase]["decisions"][arm][key]
                yc=y+.20*(j-1)
                if row["valid"]:
                    value=row["upper_abs_approx95"]/budget
                    x=max(.033,value)
                    panel.scatter(x,yc,c=tone,marker=marker,s=29,label=desc if y==0 else None)
                    digits=f"{value:.2f}×" if value>=.033 else "<0.04×"
                    panel.text(x*1.28,yc,digits,color=tone,va="center",fontsize=6.6)
                else:
                    panel.scatter(.033,yc,marker=marker,s=24,facecolors="none",edgecolors=tone,
                                  linewidths=.75,label=desc if y==0 else None)
                    panel.text(.047,yc,"unresolved",color="#657981",va="center",fontsize=6.4)
        panel.axvline(1,color="#53656d",lw=.9,ls=":")
        panel.grid(axis="x",linewidth=.45,alpha=.24)
        panel.set(xscale="log",xlim=(left,right),ylim=(3.5,-.5),yticks=range(4),yticklabels=LABELS,
                  xlabel="Approximate 95% error bound / allowance")
        panel.set_title(label,loc="left",fontweight="bold",fontsize=9.6)
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",fontsize=7.6,ncols=3,frameon=False)
    output=root/"whitepaper/figures/window-cutoff-calibration.png"
    fig.savefig(output,bbox_inches="tight",metadata={"Date":None})
    output.write_text("\n".join(x.rstrip() for x in output.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    plot(p.parse_args().root)
