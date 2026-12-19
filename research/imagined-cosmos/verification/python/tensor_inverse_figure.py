"""Generate the two-panel tensor observability figure from the released inputs."""
from pathlib import Path
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1])
model = json.loads((root/"results/tensor-inverse.json").read_text())
data = np.loadtxt(root/"inputs/BK18_r_likelihood_20210607.txt.gz")
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9, "axes.spines.top":False,
                      "axes.spines.right":False, "svg.hashsalt":"imagined-cosmos-tensor-inverse"})
fig,(a,b) = plt.subplots(1,2,figsize=(8,3.0),layout="constrained")
for row,e,color in zip(model["backgrounds"][:3],(0,.02,.04),("#204d6e","#a75330","#306b58")):
    x = [v["h"]**2*1000 for v in row["screens"]]
    y = [v["recovered"] for v in row["screens"]]
    a.plot([0]+x[::-1],[row["central_squared_rate"]]+y[::-1],color=color,lw=1.3)
    a.scatter(x,y,color=color,s=15,label=f"E = {e:.2f}")
    a.scatter([0],[row["central_squared_rate"]],facecolors="white",edgecolors=color,s=35,zorder=3)
a.set(title="Four epochs in the simulation",xlabel=r"Squared volume spacing  $10^3 (\Delta x)^2$",
      ylabel=r"Reconstructed $H^2$  (model units)")
a.legend(frameon=False,fontsize=8)
b.plot(data[:,0],data[:,1],lw=2.1,color="#204d6e",label="Published BK18 likelihood")
b.scatter(data[::6,0],data[::6,1],s=17,facecolors="white",edgecolors="#a75330",
          linewidths=1.1,zorder=3,label="Common final tensor template")
b.set(title="One observed tensor likelihood",xlabel=r"Tensor-to-scalar ratio  $r_{0.05}$",
      ylabel="Relative likelihood",ylim=(0,1.08))
b.legend(frameon=False,fontsize=8,loc="upper right")
for ax in (a,b): ax.tick_params(direction="out",length=3,color="#66717a")
fig.savefig(out,metadata={"Date":None})
out.write_text("\n".join(line.rstrip() for line in out.read_text().splitlines())+"\n")
plt.close(fig)
