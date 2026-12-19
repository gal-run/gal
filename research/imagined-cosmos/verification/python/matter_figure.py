"""Two quantitatively distinct ways quantum matter senses global and tidal geometry."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def read(n):return json.loads((ROOT/"results"/("matter-"+n+".json")).read_text())
plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,
                    "svg.fonttype":"none","svg.hashsalt":"imagined-cosmos-matter-measure","axes.titlelocation":"left"})
sh=read("shapes");a=read("anomaly");h=read("horizon")
fig,(left,right)=plt.subplots(1,2,figsize=(7.35,2.8),layout="constrained")
rows=sh["masses"];m=np.array([p["m2"] for p in rows]);y=np.array([p["log_odds"] for p in rows])
left.loglog(m,y,"o-",color="#377a72",lw=1.55,ms=4,label="Exact two-geometry result")
left.loglog(m,sh["leading_log_odds_coefficient"]/(5+m)**sh["first_different_closed_walk"],"--",color="#99613c",lw=1.15,label="First unequal closed walk")
left.set(xlabel="Squared scalar mass in lattice units",ylabel="Matter-induced log odds",title="A scalar distinguishes matched shapes")
left.grid(axis="y",alpha=.19);left.legend(loc="lower left",fontsize=6,frameon=False)
cross=a["crossover_at_3rg"]["mass_solar"]
lm=np.linspace(-12,11,320)
right.plot(lm,-4*(lm-np.log10(cross)),c="#406d83",lw=1.75)
right.axhline(0,c="#929594",ls="--",lw=.8)
right.plot(np.log10(cross),0,"o",color="#b15736",ms=4)
right.annotate("Equal curvature amplitudes",(np.log10(cross),0),xytext=(3,6),textcoords="offset points",fontsize=6)
for hole,obs in zip(h["holes"],a["Schwarzschild_contribution"]):
    pos=np.log10(hole["mass_solar"]);val=np.log10(obs["amplitude_over_background_Ricci"])
    right.plot(pos,val,"o",color="#263e50",ms=3.5)
    right.annotate(hole["name"],(pos,val),xytext=(-3,6),textcoords="offset points",ha="right",fontsize=6)
right.set(xlabel="log₁₀ black-hole mass in solar masses",ylabel="log₁₀ curvature ratio",title="Quantum trace at three gravitational radii")
right.grid(axis="y",alpha=.19)
fig.savefig(sys.argv[1],format="svg",metadata={"Date":None})
# Matplotlib emits spaces at path line breaks. SVG treats the line break itself as whitespace.
output=Path(sys.argv[1])
output.write_text("\n".join(line.rstrip() for line in output.read_text().splitlines())+"\n")
