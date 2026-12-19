"""Manuscript figures generated from the archived phase experiments and measured contours."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams.update({"svg.hashsalt":"neutrino-phase-v1","font.family":"DejaVu Sans","font.size":8.5,
                     "axes.spines.right":False,"axes.spines.top":False,"legend.fontsize":7})
V=Path(__file__).resolve().parents[1]
teal,red,ink,gold="#147469","#a34d37","#24394b","#b5812e"
def get(name):return json.loads((V/"results"/("phase-"+name+".json")).read_text())
def single():return plt.subplots(figsize=(6.1,2.12),layout="constrained")
def pair():return plt.subplots(1,2,figsize=(6.1,2.18),layout="constrained")
def finish(f,d,n,title):
    p=d/("phase-"+n+".svg");f.savefig(p,metadata=dict(Title=title,Date=None),bbox_inches="tight");plt.close(f)
    p.write_text("\n".join(l.rstrip() for l in p.read_text().splitlines())+"\n")
def render(d):
    cases=get("spectrum")["cases"];f,axes=pair()
    for ax,k in zip(axes,cases):
        rows=k["grid"];m=[r["lightest_eV"] for r in rows]
        ax.plot(m,[r["local_ratio"] for r in rows],"o-",ms=3,c=teal,label="Measured phase")
        ax.plot(m,[r["barrier_ratio"] for r in rows],"s--",ms=3,c=red,label="Full barrier")
        ax.axhline(1,c=ink,lw=.8,ls=":");ax.set(xscale="log",yscale="log",xlabel="Lightest mass (eV)",title=k["order"].capitalize()+" ordering")
    axes[0].set_ylabel("Energy gap / reference");axes[0].legend(frameon=False)
    finish(f,d,"potential","Full barrier and measured-phase energy above the minimum")
    f,axes=pair();cont=json.loads((V/"inputs/phase-contours.json").read_text())["contours"]
    for o,ax,shades in zip(("normal","inverted"),axes,[("#18777d","#73b5b8","#cae2e3"),("#a34731","#d79777","#ecd6c8")]):
        for level in (3,2,1):
            for group in cont[o][str(level)]:
                for p in group:ax.add_patch(Polygon(np.array(p),facecolor=shades[level-1],edgecolor="none"))
        ax.set(xlim=(-1,1),ylim=(.4,.62),xlabel="CP phase / π",title=o.capitalize()+" ordering")
    axes[0].set_ylabel("sin² θ₂₃")
    finish(f,d,"contours","Joint T2K and NOvA two-dimensional credible regions by mass ordering")
    f,ax=single();base=get("mass")["conditional"]["inverted"];v=base["2"]["double_beta_range_eV"]
    beta=[p[-1] for p in get("region")["conditional_slices"]["inverted"]["3"]["ranges"]["majorana_beta"]]
    nme=get("mass")["kamland"]["mass_upper_eV_range"]
    for y,lo,hi,col,lab in [(2,*v,teal,"Light Majorana exchange"),(1,*nme,red,"KamLAND-Zen upper limit, nuclear range"),(0,*beta,ink,"Beta endpoint, inverted slice")]:
        ax.plot([lo,hi],[y,y],c=col,lw=6,solid_capstyle="butt");ax.text(.245,y,lab,va="center",fontsize=7.4)
    ax.set(xlim=(0,.55),ylim=(-.5,2.55),yticks=[],xlabel="Mass (eV)")
    finish(f,d,"masses","Laboratory mass tests of the scale-matched inverted Majorana case")
    f,axes=pair()
    for ax,k in zip(axes,cases):
        r=k["clock_curve"];a=np.array([p["d21"] for p in r])*1e4;b=np.array([p["d32"] for p in r])*1e3
        ax.plot(a,b,c=teal,lw=1.9);ax.scatter([.75],[2.43 if k["order"]=="normal" else -2.48],s=24,c=red,zorder=4)
        ax.set(xlabel="Solar splitting (10⁻⁴ eV²)",title=k["order"].capitalize()+" ordering")
    axes[0].set_ylabel("Atmospheric splitting (10⁻³ eV²)")
    finish(f,d,"clocks","The exact two-splitting orbit and present terrestrial reference")
    f,ax=single();res=get("rival");labels=["Normal, threshold","Inverted, threshold","Inverted, matched"]
    R=[res[o]["design"][k] for o,k in [("normal","threshold"),("inverted","threshold"),("inverted","matched")]]
    x=np.arange(3)
    ax.scatter(x-.06,[p["whole"]["sigma_independent_ratio"] for p in R],c=teal,s=33,label="Full circle")
    ax.scatter(x+.06,[p["near_lab"]["sigma_independent_ratio"] for p in R],c=red,marker="s",s=25,label="Local span")
    ax.set(yscale="log",ylabel="One-state precision / reference",xticks=x,xticklabels=labels,xlim=(-.55,2.6));ax.legend(frameon=False,ncol=2)
    finish(f,d,"chord","Sensitivity required for the three-state test at ideal and restricted phase coverage")
    f,axes=pair();h=get("harmonics")
    for o,col in [("normal",teal),("inverted",red)]:
        for ax,key in zip(axes,("threshold","gapped")):
            r=h[o][key]["scaled_sequence"];ax.plot([x[0] for x in r],[abs(x[1]-1) for x in r],"o-",ms=3,c=col,label=o.capitalize())
    for ax,t in zip(axes,["At the massless threshold","With a positive mass gap"]):ax.set(xscale="log",yscale="log",xlabel="Harmonic number",title=t)
    axes[0].set_ylabel("Fractional tail error");axes[0].legend(frameon=False)
    finish(f,d,"threshold","Approach to the derived Fourier asymptote on each side of the mass threshold")
    f,axes=pair();rows=get("lift")["normal"];t=np.linspace(0,2*np.pi,301)
    for ax,r in zip(axes,rows):
        p,q=r["p_eV"],r["q_eV"]
        for u,v,col,style in [(p,q,teal,"-"),(q,p,red,"--")]:
            z=(u+v*np.exp(1j*t))/(p+q);ax.plot(z.real,z.imag,style,c=col,lw=1.7)
        ax.scatter([0],[0],c=ink,s=10);ax.set(aspect="equal",xlabel="Real part",title=r["branch"].capitalize(),xlim=(-1.1,1.1),ylim=(-1.08,1.08))
    axes[0].set_ylabel("Imaginary part")
    finish(f,d,"lift","Two analytic mass determinants with identical modulus")
    f,ax=single()
    for (fkey,r),c in zip(sorted(get("dynamics")["models"].items(),key=lambda x:float(x[0])),(red,gold,teal,ink)):
        tr=np.array(r["trajectory"]);ax.plot(tr[:,0],tr[:,3],c=c,lw=1.4,label="f / M̄ = "+fkey)
    ax.axhline(0,c=ink,ls=":",lw=.8);ax.set(xlabel="Future elapsed time (H₀⁻¹)",ylabel="Deceleration parameter q",ylim=(-1.2,2.2));ax.legend(frameon=False,ncol=2)
    finish(f,d,"evolution","Future expansion histories from identical present masses and scalar potential")
if __name__=="__main__":render(Path(sys.argv[1]))
