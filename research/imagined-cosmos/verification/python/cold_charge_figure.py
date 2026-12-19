"""Figure for the finite-window and phase-selection results."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main(results,dest):
    def read(name):return json.loads((results/f"cold-charge-{name}.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"svg.fonttype":"none","svg.hashsalt":"cosmos-cold-signed-time"})
    ink="#17353e";teal="#006879";rust="#a34326";gold="#ac7519";grid="#dce5e7"
    fig,(a,b)=plt.subplots(1,2,figsize=(8.45,3.05))
    fig.subplots_adjust(left=.08,right=.985,top=.86,bottom=.19,wspace=.40)
    for ax in (a,b):
        ax.spines[["top","right"]].set_visible(False)
        ax.spines[["left","bottom"]].set_color("#83939a")
        ax.tick_params(labelsize=7,colors=ink)
        ax.set_axisbelow(True);ax.grid(axis="y",lw=.55,color=grid)
    w=read("window");x=np.linspace(.035,8.15,620)
    D=1-9/x**2+9*np.sin(x)**2/x**4
    a.axhline(0,linestyle=":",color=ink,lw=.85);a.plot(x,D,color=ink,lw=1.4,label="Static circular field")
    sel=[r for r in w["cases"] if r["mass_per_initial_H"]==36 and r["vacuum"]==.04]
    xx=[r["initial_frequency_times_conformal_depth"] for r in sel]
    for field,mark,color,label in (("inclusive","o",teal,"Expanding, inclusive"),("net_charge","s",rust,"Expanding, net charge")):
        a.scatter(xx,[r[field] for r in sel],marker=mark,s=18,facecolor="white",edgecolor=color,lw=1.1,label=label,zorder=3)
    a.set(xlabel="Initial mass frequency × cone duration",ylabel="Response / unit dust response",xlim=(-.12,8.2),ylim=(-2.16,1.13),xticks=[0,2,4,6,8])
    a.set_title("A   A transient sign reversal",color=ink,loc="left",fontweight="bold",fontsize=9.1)
    a.legend(frameon=False,fontsize=6.8,loc="lower right",handlelength=1.5)
    k=read("kernel");mix=read("mixing")["limiting_critical_weight_ratio"]
    for e,field,label,color,style,mark in ((0,"inclusive","Circular, inclusive",teal,"-","o"),
        (1/3,"net_charge","Mixed, net charge",gold,"--","s"),(1/3,"inclusive","Mixed, inclusive",rust,"-","D")):
        sel=sorted((r for r in k["cases"] if r["vacuum"]==.04 and r["initial_counterrotation_ratio"]==e),key=lambda r:r["mass_per_initial_H"])
        b.plot([r["mass_per_initial_H"] for r in sel],[r["results"][field]["critical_max_over_min_weight"] for r in sel],
               style,marker=mark,color=color,markersize=3.2,lw=1.1,label=label)
    b.axhline(mix,color=rust,linestyle=":",lw=.9)
    b.set(xscale="log",yscale="log",xlabel="Mass / initial expansion rate",ylabel="Critical weight ratio",xlim=(3.4,135),ylim=(1.9,4e8))
    b.set_xticks([4,12,36,108],["4","12","36","108"]);b.set_yticks([10,1e3,1e5,1e7],["10","1,000","100,000","10 million"]);b.minorticks_off()
    b.set_title("B   What would overturn the sign?",color=ink,loc="left",fontweight="bold",fontsize=9.1)
    b.legend(frameon=False,fontsize=6.6,loc="upper left",handlelength=1.6)
    fig.savefig(dest,format="svg",metadata={"Date":None})
    dest.write_text("\n".join(v.rstrip() for v in dest.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
