"""Plot the measured curvature pushforward and the null-boundary benchmark."""
from pathlib import Path
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def render(source,destination):
    data=json.loads(source.read_text())["datasets"]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.labelsize":8.6,
                         "axes.titlesize":10,"svg.fonttype":"none","svg.hashsalt":"cosmos-boundary-20261127"})
    navy="#182938"
    blue="#055B78"
    orange="#A24618"
    gray="#60727B"
    fig,(left,right)=plt.subplots(1,2,figsize=(8.25,3.05))
    fig.subplots_adjust(left=.083,right=.977,top=.875,bottom=.21,wspace=.40)
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.spines[["bottom","left"]].set_color(gray)
        ax.tick_params(color=gray,labelcolor=navy,labelsize=7.5,length=3)
        ax.yaxis.grid(True,color="#DCE3E3",linewidth=.65)
        ax.set_axisbelow(True)
    left.axvspan(.35,.65,color="#EDCEAB",alpha=.65,label="Chiral-bag estimate",linewidth=0)
    for tag,label,color in (("cmb_lensing","CMB + lensing",gray),("cmb_lensing_bao","CMB + lensing + BAO",blue)):
        distribution=data[tag]["figure_density"]
        edges=np.asarray(distribution["edges"])
        heights=np.array(distribution["bin_probability"])/np.diff(edges)
        left.stairs(heights,edges,color=color,linewidth=1.55,label=label)
    left.set(xlim=(-.75,1.65),ylim=(0,3.75),xlabel=r"Required baryon coefficient  $\zeta_b$",ylabel="Posterior density")
    left.set_title("What spatial curvature permits",loc="left",fontweight="bold",color=navy,pad=8)
    left.legend(frameon=False,loc="upper right",fontsize=6.75,handlelength=1.35)
    t=np.linspace(0,1,220)
    r=1-t
    old=t**2*(2*r**3/3+t*r**2)
    direct=t**2*(r**3/6+t*r**2/2)
    right.fill_between(t,direct,old,color="#EBC8AC",alpha=.75,linewidth=0,label="Area contribution")
    right.plot(t,old,color=orange,linewidth=2,label="Published reduction")
    right.plot(t,direct,color=blue,linewidth=2,label="Direct null action")
    right.set(xlim=(0,1),ylim=(0,.0675),xlabel=r"Conformal time  $\eta/T$",ylabel="Linear curvature response density")
    right.set_title("Where the two actions differ",loc="left",fontweight="bold",color=navy,pad=8)
    right.legend(frameon=False,loc="upper right",fontsize=6.7,handlelength=1.3)
    fig.savefig(destination,format="svg",metadata={"Date":None})
    out=destination.read_text().splitlines()
    destination.write_text("\n".join(s.rstrip() for s in out)+"\n")
    plt.close(fig)


if __name__=="__main__":
    render(*map(Path,sys.argv[1:]))
