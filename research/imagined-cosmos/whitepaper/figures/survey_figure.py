"""Render the two independent statistical questions in the survey-prediction paper."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[2]
source = root/"verification/results"
survey=json.loads((source/"survey-prediction.json").read_text())
growth=json.loads((source/"survey-growth-forecast.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"svg.fonttype":"path","svg.hashsalt":"imagined-cosmos-survey-study",
                     "axes.spines.top":False,"axes.spines.right":False})
fig, (a,b)=plt.subplots(1,2,figsize=(8.35,3.0),layout="constrained")
folds=survey["variants"]["0.5"]
delta=folds["delta"];z=[row["z"] for row in folds["folds"]]
a.axhline(0,color="#707780",linewidth=.8)
a.bar(np.arange(7),delta,color=["#206f79" if v>0 else "#936835" for v in delta],width=.64)
a.set_xticks(range(7),[f"{q:.2f}" for q in z],rotation=40,ha="right")
a.set_ylim(-1.0,1.0);a.set_ylabel("Octic minus constant log score");a.set_xlabel("Omitted DESI redshift")
a.set_title("A    Measured distance prediction",loc="left",fontsize=10,fontweight="bold")
d=growth["variants"]["0.5"]
for key,label,color,marker in [("bits_1pct","1% precision","#235e74","o"),("bits_2pct","2% precision","#88603c","s")]:
    b.plot([r["z"] for r in d],[r[key] for r in d],color=color,marker=marker,ms=4,lw=1.35,label=label)
b.legend(frameon=False,fontsize=8);b.set_ylim(bottom=0);b.set_xlabel("Candidate growth redshift")
b.set_ylabel("Expected information (bits)");b.set_title("B    Independent growth forecast",loc="left",fontsize=10,fontweight="bold")
for ax in (a,b): ax.grid(axis="y",color="#dce0e3",lw=.45);ax.set_axisbelow(True)
target = root/"whitepaper/figures/survey-prediction.png"
fig.savefig(target, metadata={"Date":None})
target.write_text("\n".join(line.rstrip() for line in target.read_text().splitlines())+"\n")
