"""Plot the per-band ACT precision and the projected low-redshift signal."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]/"results"
act=json.loads((root/"octic-act.json").read_text());low=json.loads((root/"octic-annuli.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,
                     "svg.hashsalt":"imagined-cosmos-octic-pressure"})
fig,(ax,bx)=plt.subplots(1,2,figsize=(8.15,3.15),layout="constrained")
centers=act["effective_multipoles"];ref=np.array(act["cases"]["cal_s0"]["bandpowers"])
ax.semilogy(centers,100*np.array(act["marginal_errors"])/ref,"o-",color="#374c62",lw=1.5,ms=3.2,label="ACT band error")
ax.semilogy(centers,100*abs(np.array(act["pairs"]["calibrated"]["fractional_shift"])),"o-",color="#b55029",lw=1.5,ms=3.2,label="Predicted separation")
ax.set(title="Microwave lensing",xlabel="Lensing multipole",ylabel="Fraction of canonical power (%)")
ax.legend(frameon=False,fontsize=8,loc="center right")
for row,color in zip(low["rows"][::-1],["#ac4e29","#23766c","#30465e"]):
    bx.plot(low["R_hinv_Mpc"],1000*np.array(row["delta"]),"o-",color=color,lw=1.6,ms=3.5,label=f'z = {row["z"]:.3g}')
bx.set(title="Lensing and galaxy velocities",xlabel="Annulus radius (h⁻¹ Mpc)",ylabel="Predicted change in E_G (× 10⁻³)",ylim=(0,8.2))
bx.legend(frameon=False,fontsize=8,ncol=1,loc="center right")
for a in (ax,bx):a.tick_params(direction="out",length=3);a.grid(axis="y",alpha=.17,lw=.5)
dst=Path(sys.argv[1]);fig.savefig(dst,metadata={"Date":None})
dst.write_text("\n".join(l.rstrip() for l in dst.read_text().splitlines())+"\n");plt.close(fig)
