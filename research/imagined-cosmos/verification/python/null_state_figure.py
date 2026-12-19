"""Plot the vacuum derivative and the two independently calculated particle saddles."""

import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main(inputs, destination):
    data=json.loads(inputs.read_text())
    plt.rcParams.update({"font.size":8,"font.family":"DejaVu Sans","svg.fonttype":"none",
                         "svg.hashsalt":"imagined-cosmos-normalized-null-state"})
    fig,(left,right)=plt.subplots(1,2,figsize=(8.35,2.9))
    fig.subplots_adjust(left=.09,right=.982,bottom=.23,top=.86,wspace=.36)
    ink="#172C3D"; ocean="#005C77"; rust="#A74723"; gray="#495564"
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.spines[["left","bottom"]].set_color("#88949B")
        ax.yaxis.grid(True,color="#DFE5E6",linewidth=.65)
        ax.set_axisbelow(True)
        ax.axhline(0,color="#75818A",linewidth=.8)
        ax.tick_params(labelsize=7.5,length=3,color=gray)
    def series(ax,rows,x,y,**style):
        ax.plot([r[x] for r in rows],[1e5*r[y] for r in rows],**style)
    rad=data["figure"]["radiation_curve"]
    for key,label,color,line in (("positive","k = +0.05",ocean,"-"),
               ("flat","k = 0",gray,"--"),("negative","k = −0.05",rust,"-.")):
        series(left,rad,"vacuum",key,color=color,linestyle=line,linewidth=1.8,label=label)
    left.set(xlabel="Dimensionless vacuum density  λ",ylabel="Vacuum derivative of action  × 10⁵",
             xlim=(-.62,.82))
    left.set_title("Fixed radiation charge",loc="left",color=ink,fontweight="bold")
    left.legend(frameon=False,fontsize=7,loc="upper center",ncol=3,handlelength=1.3,
                columnspacing=.65,bbox_to_anchor=(.5,-.28),borderaxespad=0)
    dust=data["figure"]["dust_curve"]
    for key,label,color,line in (("direct","Direct surface",ocean,"-"),
                                 ("leading","Leading source formula",rust,"--")):
        series(right,dust,"k_over_d",key,color=color,linestyle=line,linewidth=1.8,label=label)
    inverse=data["synthetic_inverse"]
    points=inverse["checks"]
    right.scatter([r["k"]/inverse["held_d"] for r in points],[r["unreduced"]*1e5 for r in points],
                  s=20,edgecolors=ink,zorder=4,facecolors="white",linewidth=.95,label="Full action")
    right.set(xlabel="Curvature per unit dust content  k/d",xlim=(.32,3.98))
    right.set_title("Add conserved massive particles",loc="left",color=ink,fontweight="bold")
    right.legend(frameon=False,fontsize=6.6,loc="upper left",handlelength=1.4)
    fig.savefig(destination,format="svg",metadata={"Date":None},bbox_inches="tight",pad_inches=.06)
    destination.write_text("\n".join(s.rstrip() for s in destination.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
