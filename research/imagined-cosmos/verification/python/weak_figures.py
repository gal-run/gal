"""Figures for the manuscript, regenerated from the committed numerical records."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import ticker

V=Path(__file__).resolve().parents[1]
ink="#263e53";blue="#16756f";orange="#a34c37";gold="#aa843b"
plt.rcParams.update({"svg.hashsalt":"cosmos-weak-vacuum","font.family":"DejaVu Sans","font.size":8.5,
                     "axes.spines.right":False,"axes.spines.top":False,"legend.fontsize":7.3})


def data(k):return json.loads((V/"results"/f"weak-{k}.json").read_text())
def axes(two=False):return plt.subplots(1,2 if two else 1,figsize=(6.06,2.18),layout="constrained")
def output(fig,d,key,title):
    p=d/f"weak-{key}.svg"
    fig.savefig(p,bbox_inches="tight",metadata=dict(Title=title,Date=None))
    plt.close(fig)
    p.write_text("\n".join(s.rstrip() for s in p.read_text().splitlines())+"\n")


def main(d):
    d.mkdir(exist_ok=True,parents=True)
    heavy=data("heavy");flavour=data("flavour")
    fig,(a,b)=axes(True)
    for alpha,k,c in [(0,"Flat",ink),(1,"Unmodified",blue),(2,"Doubled",orange)]:
        rows=[r for r in heavy["scales"]["1e9"]["trajectory"] if r["alpha"]==alpha]
        x=np.array([r["x"] for r in rows]);y=np.array([float(r["total_relative_eV4"]) for r in rows])/heavy["reference_eV4"]
        a.plot(x,y-y[-1],label=k,color=c,lw=1.7)
    a.axvline(heavy["lab_x"],color="#888888",ls=":",lw=.8)
    a.set(xlabel="Cosine of neutrino phase",ylabel="Energy above minimum / reference");a.legend(frameon=False)
    cases=heavy["scales"]
    b.plot([float(k) for k in cases],[float(r["cancel_reference"]["max_abs_fractional_mass_drift"]) for r in cases.values()],"o",color=orange)
    s=np.logspace(0,12);b.plot(s,2.04838e-8/s**4,lw=1,color=ink)
    b.set(xscale="log",yscale="log",xlabel="Singlet mass scale (eV)",ylabel="Largest fractional mass change")
    b.set_xticks([1,1e4,1e8,1e12]);b.set_yticks([1e-8,1e-24,1e-40,1e-56])
    output(fig,d,"completion","One-loop energies at fixed particle calibration and the mass drift that cancels the benchmark")
    ma=data("majorana");fig,(a,b)=axes(True)
    ax=np.arange(3);lo=ma["attained_min"];hi=ma["attained_max"]
    for v,marker,co,label in [(lo,"o",blue,"Small invariant"),(hi,"s",orange,"Large invariant")]:
        a.plot(ax,v["diagonal_eV"],marker=marker,lw=1.3,color=co,label=label)
    a.set(xticks=ax,xticklabels=["ee","μμ","ττ"],ylabel="Diagonal Majorana mass (eV)",xlabel="Flavour channel",ylim=(0,.19));a.legend(frameon=False)
    for i,v in enumerate([lo,hi]):b.barh(i,v["value"],height=.38,color=[blue,orange][i])
    b.set(xlabel="Weighted invariant (eV²)",yticks=[0,1],yticklabels=["Small","Large"],xlim=(0,.028))
    output(fig,d,"majorana","Two mass matrices with the same effective electron mass and different invariant energies")
    tex=data("texture")["cases"]
    fig,(a,b)=axes(True)
    for tag,col,lab in [("one_eV",gold,"1 eV"),("one_keV",blue,"1 keV"),("electron_yukawa",orange,"Electron mass")]:
        row=tex[tag]
        a.plot([x["t"] for x in row["profile"]],[x["K_over_max"] for x in row["profile"]],color=col,lw=1.5,label=lab,ls={"one_eV":"--","one_keV":":","electron_yukawa":"-"}[tag])
    a.set(xlabel="Singlet orientation t",ylabel="Determinant change / maximum")
    keys=["one_eV","one_keV","electron_yukawa"];labels=["1 eV","1 keV","Electron mass"]
    b.bar(np.arange(3),[np.log10(tex[k]["maximum_over_reference"]) for k in keys],color=[gold,blue,orange],width=.55)
    b.set(xticks=range(3),xticklabels=labels,ylabel="log₁₀(maximum gap / reference)",xlabel="Dirac mass benchmark")
    output(fig,d,"texture","Continuous ambiguity even with a common laboratory mass matrix and a single moving entry")
    fig,ax=axes()
    proj=data("projector")["cases"]
    for i,k in enumerate(keys):
        vals=proj[k]["projector"]
        ax.plot([float(a["one_sigma_3sigma_vs_exact_alignment"])*3 for a in vals],[i-.075,i+.075],"o",c=[gold,blue,orange][i],ms=5)
    ax.set(yscale="linear",xscale="log",yticks=range(3),yticklabels=labels,xlabel="Largest off-diagonal / dominant diagonal scalar coupling",ylim=(-.4,2.4))
    ax.set_xticks([1e-25,1e-20,1e-15,1e-10,1e-5,1]);ax.grid(axis="x",alpha=.18)
    output(fig,d,"projector","Field-coupling direction required to obtain the reference energy at two otherwise indistinguishable orientations")
    nuclear=data("xenon");fig,ax=axes()
    for i,k in enumerate(keys):
        vals=nuclear["cases"][k][1]["half_life_envelope_years"]
        ax.plot(vals,[i,i],lw=5,solid_capstyle="butt",c=[gold,blue,orange][i])
    ax.axvline(nuclear["KZ_T90_years"],color=ink,ls="--",lw=1.1,label="KamLAND-Zen 90% lower limit")
    ax.set(xscale="log",xlabel="Xenon-136 half-life (yr), central nuclear calculation",yticks=range(3),yticklabels=labels,ylim=(-.5,2.55))
    ax.legend(frameon=False,loc="lower right");ax.grid(axis="x",alpha=.16)
    output(fig,d,"xenon","Phase envelope of six-state xenon-136 half-lives against the experimentally measured bound")
    threshold=data("threshold")["orders"]["inverted"];fig,(a,b)=axes(True)
    rows=threshold["rows"];h=[r["h_rad"] for r in rows]
    for i,name,col in [(0,"One massless mode",blue),(1,"Add massive modes",orange),(2,"All masses positive",ink),(3,"Bosonic cancellation",gold)]:
        a.plot(h,[r["ratios"][i] for r in rows],lw=1.35,color=col,ls=["-","--",":","-."][i],label=name)
    a.set(xscale="log",xlabel="Phase resolution h (rad)",ylabel="Residual / massless prediction",ylim=(-.08,1.3));a.legend(frameon=False,fontsize=6.3)
    b.loglog(h,[r["three_sigma_independent_energy_sigma_eV4"] for r in rows],color=orange)
    b.set(xlabel="Phase resolution h (rad)",ylabel="Per-state 1σ for 3σ test (eV⁴)")
    output(fig,d,"threshold","Protected logarithm at a massless mode and ideal energy precision for resolving it")

    circle=data("circle");limits=data("boundary");extra=data("light")
    fig,(a,b)=axes(True)
    for order,col in [("normal",blue),("inverted",orange)]:
        for counts,style,lab in [(2,"-","Majorana"),(4,"--","Dirac")]:
            rows=[r for r in circle["cases"][order] if r["degrees_per_mass"]==counts and r["lightest_eV"]>0]
            a.loglog([1e3*r["lightest_eV"] for r in rows],[r["rho_crit_eV4"]/limits["reference_eV4"] for r in rows],
                     style,marker=".",color=col,lw=1.2,label=order[0].upper()+" / "+lab)
    a.axhline(1,color=ink,lw=.8,ls=":")
    a.set(xlabel="Lightest active mass (meV)",ylabel="Minimum density / reference")
    a.legend(frameon=False,fontsize=6.2,ncol=2,loc="upper left")
    es=extra["massless_cases"];b.bar([r["extra_periodic_degrees"] for r in es[:4]],[np.log10(r["threshold_over_reference"]) for r in es[:4]],width=.55,color=blue)
    b.scatter([4],[0],marker="v",s=26,color=orange)
    b.annotate("Zero floor",(4,0),xytext=(3.95,.7),ha="center",fontsize=7)
    b.set(xticks=range(5),xlabel="Added massless periodic helicities",ylabel="log₁₀(minimum / reference)",ylim=(-.23,6.1))
    output(fig,d,"circle","Circle-compactification stability criterion by ordering, fermion type and missing light species")

    fig,ax=axes()
    mass=np.array(extra["extra_mass_curve"])
    ax.loglog(1e3*mass[:,0],mass[:,1],color=blue,lw=1.8)
    ax.axhline(1,color=ink,lw=.85,ls="--",label="Four-dimensional reference density")
    bound=extra["largest_extra_Dirac_mass_eV"]*1e3
    ax.scatter([bound],[1],s=31,color=orange,zorder=4)
    ax.annotate(f"{bound:.3f} meV",(bound,1),xytext=(8,-16),textcoords="offset points",fontsize=8)
    ax.set(xlabel="Mass of an additional periodic Dirac fermion (meV)",ylabel="Minimum density / reference")
    ax.legend(frameon=False,loc="upper left")
    output(fig,d,"light","An extra periodic Dirac fermion restores the fixed-background criterion only below the marked mass")
    j=data("joint")["cases"]["electron_yukawa"]
    fig,(a,b)=axes(True)
    for n,c,name in [("4",blue,"External phase"),("5",orange,"Dynamical phase")]:
        row=j[n];curve=np.array(row["radial_curve"])
        a.plot(curve[:,0],curve[:,1]*1e6,color=c,lw=1.4,label=name)
        a.scatter([row["circumference_um"]],[row["normalized_energy_eV4"]*1e6],s=16,c=c)
    a.axhline(0,color=ink,ls=":",lw=.8);a.set(xlabel="Circumference (μm)",ylabel="Normalized energy (10⁻⁶ eV⁴)",ylim=(-2.45,2.2));a.legend(frameon=False)
    row=j["5"];b.bar([0,1],[row["radial_log_hessian_eV4"],row["angular_hessian_eV4"]],width=.48,color=[blue,orange])
    b.set(yscale="log",xticks=[0,1],xticklabels=["log radius","Phase (rad)"],ylabel="Second derivative (eV⁴)",ylim=(1e-14,1e-4))
    output(fig,d,"joint","Stationary compact vacuum and its Hessian in the logarithmic radius and angular phase")


if __name__=="__main__":
    main(Path(sys.argv[1]))
