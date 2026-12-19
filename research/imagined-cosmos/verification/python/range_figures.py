"""Directly plot the scalar stability, optimal radiation histories, and the SDSS geometry test."""
from pathlib import Path
import sys,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
V=Path(__file__).resolve().parents[1]
def read(name):return json.loads((V/"results"/(name+".json")).read_text())
teal,ink,rust="#087e78","#203e57","#b25239"
plt.rcParams.update({"font.size":8,"legend.fontsize":7,"svg.hashsalt":"rolling-range","axes.spines.top":False,"axes.spines.right":False})
def fig():return plt.subplots(1,2,figsize=(6.05,2.18),layout="constrained")
def save(f,p,key,title):
    dest=p/("range-"+key+".svg");f.savefig(dest,bbox_inches="tight",metadata={"Date":None,"Title":title});plt.close(f)
    dest.write_text("\n".join(l.rstrip() for l in dest.read_text().splitlines())+"\n")
def main(p):
    q=read("rolling-range");ap=read("rolling-ap")
    f,(a,b)=fig();z=np.linspace(.09,.97,100)
    a.plot(z,(1-z)/(3*z),color=teal);a.axhline(1,color=ink,ls=":");a.set(xlabel="Vacuum slope z",ylabel="Sound speed squared")
    for v,col in [(.25,ink),(.5,teal),(.9,rust)]:b.plot([0,10],[0,10*v],color=col,label=f"z = {v}")
    b.set(xlabel="Change in log kinetic density",ylabel="Absorbed energy / reference");b.legend(frameon=False)
    save(f,p,"capacity","Screening at fixed curvature requires a large kinetic-density range")
    f,(a,b)=fig()
    for r,col in zip(q["constant_clock_controls"][:3],[teal,ink,rust]):
        y=np.array(r["rows"]);a.plot(y[:,0],y[:,2],color=col,label=f"L = {r['radiation_step']}");b.plot(y[:,0],y[:,5],color=col)
    a.set(xlabel="Expansion in e-folds",ylabel="Change in log kinetic density");a.legend(frameon=False)
    b.axhline(0,color=ink,ls=":");b.set(xlabel="Expansion after release",ylabel="Scalar sound speed squared")
    save(f,p,"release","Conserved vacuum-to-radiation transfers on the exactly screened branch")
    f,(a,b)=fig()
    for r,col in zip([q["profiles"][i] for i in (0,1,2,4)],[ink,teal,rust,"#855686"]):
        y=np.array(r["sample"]);a.plot(y[:,0],y[:,2],color=col,label=f"{r['fraction']:.4g}");b.plot(y[:,0],y[:,1],color=col)
    a.set(xlim=(0,3),xlabel="Expansion in e-folds",ylabel="Kinetic slope z");a.legend(frameon=False,title="L / supremum")
    b.set(xlim=(0,3),xlabel="Expansion in e-folds",ylabel="Change in log kinetic density")
    save(f,p,"extremal","Four strictly stable profiles below the sharp radiation threshold")
    f,(a,b)=fig()
    for ax,scan in zip((a,b),ap["contours"]):
        u=np.array(scan["x"]);v=np.array(scan["y"]);z=np.array(scan["dchi"])
        for lim,col in [(11.83,"#9cb7c6"),(6.18,teal),(2.30,ink)]:
            ax.contour(u,v,z.T,levels=[lim],colors=[col],linewidths=1)
        h=np.linspace(min(v),max(v),100);ax.plot(2.33*h,h,color=rust,label="Constant H")
        ax.set(xlabel="Transverse distance / sound horizon",ylabel="Radial distance / sound horizon",title=scan["label"])
    a.legend(frameon=False)
    save(f,p,"distances","Measured likelihood surfaces and the scale-independent constant-H line")

if __name__=="__main__":main(Path(sys.argv[1]))
