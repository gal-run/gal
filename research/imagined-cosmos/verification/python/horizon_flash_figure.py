"""Draw the photon distance, Hubble radius and event horizon of the exact accelerating model."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
v=Path(__file__).resolve().parents[1]
def render(p):
    rows=np.array(json.loads((v/"results/horizon-flash.json").read_text())["trajectory"]).T
    t,d,r,e,_=rows
    plt.rcParams.update({"svg.hashsalt":"cosmos-horizon-flash-1","font.family":"DejaVu Sans","font.size":7.8,
                         "axes.spines.top":False,"axes.spines.right":False})
    f,ax=plt.subplots(figsize=(6.15,1.75),layout="constrained")
    ax.plot(t,e,"--",color="#ad6b3a",lw=1.3,label="Event horizon")
    ax.plot(t,r,":",color="#435368",lw=1.5,label="Hubble radius")
    ax.plot(t,d,color="#127267",lw=2,label="Incoming flash")
    ax.scatter([0,2,6],[1.5,2,0],s=14,color="#127267",zorder=3)
    ax.set(xlim=(-.12,6.24),ylim=(-.25,8.4),xlabel="Time after emission (H₀⁻¹)",ylabel="Proper distance (c/H₀)")
    ax.legend(loc="upper left",frameon=False,ncol=3,fontsize=6.7,handlelength=2)
    p=Path(p);f.savefig(p,metadata=dict(Title="Incoming light from a source receding at 1.5 times the speed of light",Date=None));plt.close(f)
    p.write_text("\n".join(x.rstrip() for x in p.read_text().splitlines())+"\n")
if __name__=="__main__":render(sys.argv[1])
