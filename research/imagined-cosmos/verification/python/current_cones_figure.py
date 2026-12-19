"""Show the measured burst and the normalization each source redshift requires."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import cumulative_trapezoid
root=Path(__file__).resolve().parents[1]/"results"
g=json.loads((root/"current-cones-gamma.json").read_text());f=json.loads((root/"current-cones-flight.json").read_text())
h=g["histogram"];edges=np.array(h["edges"])+g["geocenter_trigger_minus_gw_s"]
mid=(edges[1:]+edges[:-1])/2
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"svg.hashsalt":"imagined-cosmos-current-cones"})
fig,(ax,bx)=plt.subplots(1,2,figsize=(8.2,3.15),layout="constrained")
ax.stairs(h["count"],edges,color="#7c8f9c",lw=.85,label="Fermi photon counts")
ax.plot(mid,h["model"],color="#a84820",lw=1.9,label="Fitted pulse and background")
ax.axvline(0,lw=1.2,color="#355168",ls="--")
ax.axvspan(1.69,1.79,color="#d79347",alpha=.22)
ax.set(xlim=(-.18,3.3),ylim=(max(0,min(np.array(h["count"])[(mid>-.2)&(mid<3.4)])-8),max(h["count"])+3),
       title="GW170817 and its gamma-ray burst",xlabel="Seconds after gravitational coalescence",ylabel="Photons per 32 ms")
ax.legend(loc="upper left",fontsize=6.7,frameon=False)
z=np.linspace(0,.105,801);E=np.sqrt(.3*(1+z)**3+.7)
ratio=cumulative_trapezoid(1/E,z)/cumulative_trapezoid((1+z)**2/E,z)
bx.plot(z[1:],ratio,color="#294f73",lw=2,label="Fixed rod speed, matched at source")
bx.axhline(1,color="#227163",lw=1.5,ls="--",label="Wave follows metric light cone")
bx.plot([.0098],[f["nominal"]["matched_C"]],"o",color="#b35329",ms=5)
bx.annotate("NGC 4993",(.0098,f["nominal"]["matched_C"]),(.023,.993),fontsize=7,arrowprops={"arrowstyle":"-","lw":.7,"color":"#777"})
bx.set(xlim=(0,.103),ylim=(.897,1.01),xlabel="Source redshift",ylabel="Required present wave speed / light speed",title="One timing match at each redshift")
bx.legend(loc="lower left",frameon=False,fontsize=6.8)
for a in (ax,bx):a.grid(axis="y",alpha=.14,lw=.5)
dst=Path(sys.argv[1]);fig.savefig(dst,metadata={"Date":None});dst.write_text("\n".join(x.rstrip() for x in dst.read_text().splitlines())+"\n");plt.close(fig)
