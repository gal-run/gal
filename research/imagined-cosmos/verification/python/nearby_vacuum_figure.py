"""Draw the measured-mask noise comparison and the exact finite-curvature inequality."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np


def draw(root):
    results = root/"verification/results"
    planck = json.loads((results/"nearby-lensing-forecast-fine.json").read_text())
    optics = json.loads((results/"nearby-shear-forecast.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.4,"svg.fonttype":"none",
                         "svg.hashsalt":"nearby-vacuum","axes.spines.top":False,
                         "axes.spines.right":False,"axes.edgecolor":"#8298a4","text.color":"#17334b"})
    fig,(left,right)=plt.subplots(1,2,figsize=(8.2,3.45),layout="constrained")
    y=np.arange(3)
    labels=["0.07–0.13", "0.02–0.22", "0.02–0.30"]
    data=[
        ("Planck overlap", [x["expected_Z_shared_fsky_approx"] for x in planck["windows"]], "#386e88"),
        ("Planck full sky", [x["expected_Z_full_sky"] for x in planck["windows"]], "#6a9ca3"),
        ("Optical shape-noise example",[x["expected_Z_shape_noise_only"] for x in optics["windows"]],"#895e9e"),
    ]
    for j,(label,values,color) in enumerate(data):
        left.scatter(values,y+.17*(j-1),color=color,label=label,s=35,zorder=3)
    left.axvline(3,ls="--",lw=1,color="#596978")
    left.set(xlim=(0,3.16),xlabel="Expected separation (standard deviations)",yticks=y,
             yticklabels=labels,ylim=(2.45,-.52))
    left.set_title("Nearby shells at fixed time distortion",loc="left",fontweight="bold")
    left.grid(axis="x",alpha=.21)
    left.legend(loc="lower right",fontsize=6.6,framealpha=.85,edgecolor="none",
                bbox_to_anchor=(1,-.08))

    shift=np.linspace(0,6,400)
    bound=np.piecewise(shift,[shift<=1,shift>1],
                       [lambda q:1+q,lambda q:2*np.sqrt(q)])
    right.plot(shift,1+shift,color="#60818e",ls="--",lw=1.3,label="GR")
    right.plot(shift,bound,color="#8d557b",lw=2,label="Stable metric $f(R)$ lower bound")
    right.fill_between(shift,1,bound,color="#e5d4e4",alpha=.8)
    right.axvline(1,color="#95a3a8",ls=":",lw=1)
    right.set(xlabel="Positive vacuum shift (initial GR units)",ylabel="Final / initial curvature",
              xlim=(0,6),ylim=(1,7))
    right.set_title("Minimum curvature response",loc="left",fontweight="bold")
    right.grid(alpha=.2)
    right.legend(loc="upper left",fontsize=7.6,frameon=False)
    dest=root/"whitepaper/figures/nearby-vacuum.png"
    fig.savefig(dest,bbox_inches="tight",metadata={"Date":None})
    dest.write_text("\n".join(t.rstrip() for t in dest.read_text().splitlines())+"\n")
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    draw(p.parse_args().root)
