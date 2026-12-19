"""Render conditional spatial scatter and the nonlinear equal-age patch distributions."""
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parents[1]/"results"
sp=json.loads((root/"transient-spatial.json").read_text())["rows"][1:]
pa=json.loads((root/"transient-patches.json").read_text())["rows"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,
    "axes.spines.right":False,"svg.hashsalt":"imagined-cosmos-clock-spread"})
fig,(ax,bx)=plt.subplots(1,2,figsize=(8.2,3.15),layout="constrained")
cc=["#244f72","#ac4f28","#25705e"]
for R,c in zip((100,300,1000),cc):
    ax.loglog([r["width"] for r in sp],[r["spatial"][str(R)]["rms_delta_q"] for r in sp],
              "o-",lw=1.6,ms=3.5,color=c,label=str(R))
ax.axhline(.1,color="#525252",ls="--",lw=1)
ax.invert_xaxis()
ax.set(title="Variation at a common cosmic age",xlabel="Transition width  d",ylabel="RMS fluctuation in local q")
ax.legend(title="Smoothing radius (h⁻¹ Mpc)",loc="lower right",frameon=False,fontsize=8,title_fontsize=8)
for i,R in enumerate((100,300,1000)):
    a=next(r for r in pa if r["d"]==.0003 and r["xi"]==10 and r["R_hinv_Mpc"]==R)
    p=a["ensembles"][0]["percentiles"]
    bx.plot([i,i],[p[0],p[4]],lw=1.3,color=cc[i])
    bx.plot([i,i],[p[1],p[3]],lw=6.5,color=cc[i],solid_capstyle="butt")
    bx.scatter([i],[p[2]],s=22,facecolor="white",edgecolor=cc[i],zorder=4)
bx.axhline(0,color="#454545",ls="--",lw=1)
bx.axhline(.1,color="#717171",lw=.8,ls=":")
bx.set(title="Local nonlinear evolution at d = 0.0003",xlabel="Smoothing radius (h⁻¹ Mpc)",ylabel="Local deceleration parameter",
       xticks=[0,1,2],xticklabels=['100','300','1,000'],xlim=(-.55,2.55))
for a in (ax,bx):a.tick_params(direction="out",length=3)
out=Path(sys.argv[1]);fig.savefig(out,metadata={"Date":None})
out.write_text("\n".join(s.rstrip() for s in out.read_text().splitlines())+"\n")
plt.close(fig)
