"""Plot measured split coherence, ideal alias loss, and controlled signed calibration bounds."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def run(root):
    file=root/"verification/results/staggered-z2-calibration.json"
    r=json.loads(file.read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.3,"svg.fonttype":"none",
                         "svg.hashsalt":"staggered-z2-cosmos","axes.spines.top":False,"axes.spines.right":False,
                         "axes.edgecolor":"#92a7aa","text.color":"#213b42","axes.labelcolor":"#213b42"})
    fig,axes=plt.subplots(1,3,figsize=(9.3,3.10),layout="constrained")
    blue="#195b76"
    rust="#a05236"
    teal="#24766d"
    p,alt=(r[k]["diagnostics"]["methods"] for k in ("physical","downsample"))
    ax=axes[0]
    xs=np.mean([[.03,.05],[.05,.07],[.07,.085],[.085,.10]],axis=1)
    lines=((p["ideal_center"],rust,"o","Ideal centers"),
           (p["exact_aperture"],blue,"s","Measured particle apertures"),
           (alt["exact_aperture"],teal,"^","1% snapshot apertures"))
    for v,c,m,label in lines:
        ax.plot(xs,np.asarray(v["physical_mode_coherence_by_band"])[:,1],marker=m,lw=1.2,ms=4,color=c,label=label)
    ax.set(xlabel="Wavenumber (h/Mpc)",ylabel="Measured split correlation",xticks=[.03,.05,.07,.09],ylim=(.0,1.00))
    ax.set_title("A   Actual FLAMINGO subcube",loc="left",weight="bold")
    ax.legend(frameon=False,fontsize=6.3,loc="lower left")
    ax=axes[1]
    d=r["alias"]["controls"]
    for key,c,m,label in (("first",rust,"o","One staggered split"),("joint",blue,"s","Both splits together")):
        ax.plot([a["high_limit_hmpc_inverse"] for a in d],
                [100*(1-a["comparison"][key]["science_shape_weight_in_null_space"]) for a in d],
                marker=m,ms=4,lw=1.2,color=c,label=label)
    ax.set(xlabel="Highest unresolved wavenumber (h/Mpc)",ylabel="Low-mode shape weight retained (%)",
           xticks=[.10,.12,.14,.16,.18],ylim=(-3,104))
    ax.set_title("B   Ideal full-box sampling",loc="left",weight="bold")
    ax.legend(frameon=False,fontsize=6.5,loc="lower left")
    ax=axes[2]
    span=r["shortwave_sweep"]
    target=span["threshold_budget"]
    x=np.asarray([0,3,6,9,12])
    for key,c,m,label in (("standard",rust,"o","Joint fit"),("projected",blue,"s","Project high modes")):
        rows=np.array([a[key]["bounds_at_0_3_6_9_12pct"] for a in span["phase_results"].values()],dtype=float)/target
        rows=np.maximum(rows,.05)
        ax.plot(x,rows[0],color=c,marker=m,ms=3.5,lw=1.15,label=label)
        ax.plot(x,rows[1],color=c,marker=m,ms=3.5,lw=.9,linestyle="--")
        ax.fill_between(x,np.minimum(*rows),np.maximum(*rows),color=c,alpha=.10)
    ax.axhline(1.0,color="#4d575a",lw=1,ls=":",label="Full error budget")
    ax.set(xlabel="Unresolved velocity rms (%)",ylabel="Known-signal error / budget",yscale="log",
           xticks=x,ylim=(.039,13.5))
    ax.set_title("C   Injected halo response",loc="left",weight="bold")
    ax.legend(frameon=False,fontsize=6.3,loc="upper left")
    for ax in axes:
        ax.grid(axis="y",alpha=.27,linewidth=.55)
    path=root/"whitepaper/figures/staggered-z2-calibration.png"
    fig.savefig(path,metadata={"Date":None},bbox_inches="tight")
    plt.close(fig)
    path.write_text("\n".join(s.rstrip() for s in path.read_text().splitlines())+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    run(p.parse_args().root)
