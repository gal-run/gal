"""Render the local acceleration and the measured sensitivity to its duration."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matter_clock import functions, s, sp

root=Path(__file__).resolve().parents[1]
result=json.loads((root/"results/matter-clock-transient.json").read_text())
out=Path(sys.argv[1])
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,
    "axes.spines.right":False,"svg.hashsalt":"imagined-cosmos-matter-clocks"})
fig,(a,b)=plt.subplots(1,2,figsize=(8.2,3.15),layout="constrained")
z=np.linspace(0,s,301)
for ep,name,col in [(0,"Accelerating today","#234c69"),(sp.Rational(-9,100),"Decelerating today","#a04d2c")]:
    u,du,_=functions(ep)
    q=-1-(1+z)*du(z/s)/u(z/s)
    a.plot(z,q,color=col,lw=1.8,label=name)
    a.scatter([0],[q[0]],color=col,s=20,clip_on=False)
a.axhline(0,color="0.45",lw=.8,ls="--")
a.set(title="Equal distance and massive phase",xlabel="Redshift",ylabel="Deceleration parameter  q(z)",xlim=(0,s))
a.legend(frameon=False,fontsize=8,loc="lower right")
rows=result["rows"]
x=[v["age_to_width_Myr"] for v in rows];y=[v["pair_distance_sigma"] for v in rows]
b.loglog(x,y,color="#2c6b59",lw=1.8,marker="o",ms=4)
b.axhline(3,color="0.45",lw=.8,ls="--")
b.text(5.0,3.4,"3 standard deviations",fontsize=8,color="0.32")
b.set(title="Sensitivity of the Pantheon+ subset",xlabel="Lookback to density half-rise (Myr)",
      ylabel="Distance from flat ΛCDM (σ)",ylim=(.0015,6))
for ax in (a,b):ax.tick_params(direction="out",length=3,color="#657381")
fig.savefig(out,metadata={"Date":None})
out.write_text("\n".join(l.rstrip() for l in out.read_text().splitlines())+"\n")
plt.close(fig)
