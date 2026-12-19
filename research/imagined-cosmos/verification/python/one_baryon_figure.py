"""Plot the released two-point energies and conditional boundary-phase bounds."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main(results,dest):
    def load(name):
        return json.loads((results/f"one-baryon-{name}.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"svg.fonttype":"none",
                         "svg.hashsalt":"imagined-cosmos-one-proton"})
    ink="#1b3340";teal="#006678";rust="#9e4a23";grid="#dbe4e5"
    fig,(left,right)=plt.subplots(1,2,figsize=(8.35,3.15),gridspec_kw={"width_ratios":[1,1.05]})
    fig.subplots_adjust(left=.09,right=.985,bottom=.21,top=.87,wspace=.52)
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.spines[["left","bottom"]].set_color("#809096")
        ax.tick_params(labelsize=7.3,colors=ink)
        ax.set_axisbelow(True)
    left.grid(axis="y",color=grid,linewidth=.65)
    rows=load("correlator")["windows"]
    primary=rows[0];energy=primary["joint_energy_aE"];se=primary["energy_bootstrap_se"]
    left.fill_between([8,12],[energy-se]*2,[energy+se]*2,color="#d6e8e6",label="Joint fit ± 1 SE")
    left.plot([8,12],[energy]*2,color=teal,lw=1.0)
    points={}
    for row in rows[:3]:
        for i,(v,e) in enumerate(zip(row["effective_energy_aE"],row["effective_energy_bootstrap_se"])):
            points.setdefault(row["t_inclusive"][0]+i,(v,e))
    for j,(name,marker,col) in enumerate((("Smeared sink","o",teal),("Point sink","s",rust))):
        t=sorted(points)
        left.errorbar([v+(-.08 if j==0 else .08) for v in t],[points[x][0][j] for x in t],
                      yerr=[points[x][1][j] for x in t],fmt=marker,color=col,ms=3.4,
                      capsize=2,elinewidth=.9,label=name)
    left.set(xlabel="Time separation in lattice units",ylabel="Effective energy in lattice units",xticks=sorted(points))
    left.set_title("A   One proton propagating",loc="left",fontweight="bold",color=ink,fontsize=9)
    left.legend(loc="best",frameon=False,fontsize=6.6)
    geo=load("geometry")["datasets"]
    right.grid(axis="x",color=grid,linewidth=.65)
    right.axvline(0,color="#48545b",lw=1,ls=":",zorder=1)
    for j,(group,y) in enumerate((("cmb_lensing",1.),("cmb_lensing_bao",0.))):
        for p,off,col,marker,name in (("leading",.13,rust,"s","Published leading"),
                                      ("direct",-.13,teal,"o","Integrated null action")):
            stat=geo[group]["prescriptions"][p]["neutrino_assumptions"]["thermal_pressure_only"]["minimum_alpha_given_nonnegative_cold"]
            a,b=stat["equal_tail_95"];m=stat["median"]
            right.errorbar(m,y+off,xerr=[[m-a],[b-m]],fmt=marker,ms=4,capthick=1,
                           capsize=3,elinewidth=1.4,color=col,label=name if j==0 else None)
    right.set(yticks=[0,1],yticklabels=["CMB + legacy BAO","CMB"],ylim=(-.57,1.55),
              xlim=(-.58,1.48),xlabel="Minimum baryon clock phase coefficient")
    right.legend(loc="lower left",bbox_to_anchor=(0,-.01),frameon=False,fontsize=6.5,ncol=1,
                 handlelength=1.25,handletextpad=.45,labelspacing=.18)
    right.set_title("B   Geometry of the past light cone",loc="left",fontweight="bold",color=ink,fontsize=9)
    fig.savefig(dest,format="svg",metadata={"Date":None})
    dest.write_text("\n".join(line.rstrip() for line in dest.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
