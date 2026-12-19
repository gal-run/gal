"""Seven paired figures for the compact light-cone test, using the released calculations."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
V=Path(__file__).resolve().parents[1]
INK="#253d52";GREEN="#13756d";RUST="#a3452a";GRAY="#7f898d";GOLD="#a98436"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.2,"legend.fontsize":7.4,
                     "svg.hashsalt":"solar-boundary-physics","axes.spines.right":False,"axes.spines.top":False})


def read(key):
    return json.loads((V/"results"/("solar-"+key+".json")).read_text())


def axes():
    return plt.subplots(1,2,figsize=(6.12,2.18),layout="constrained")


def save(fig,folder,key,title):
    p=folder/("solar-"+key+".svg")
    fig.savefig(p,bbox_inches="tight",metadata={"Title":title,"Date":None})
    plt.close(fig)
    p.write_text("\n".join(line.rstrip() for line in p.read_text().splitlines())+"\n")


def main(folder):
    folder.mkdir(exist_ok=True,parents=True)
    fig,(a,b)=axes();c=read("cone");w=c["linear"]["omega"];t=np.linspace(.001,.993,350)
    for freq,col,name in [(w,RUST,"Benchmark"),(5,GREEN,"Fifth mode")]:
        a.plot(t,np.sin(np.pi*t*freq)/freq,color=col,label=name)
    a.axhline(0,color=GRAY,lw=.6);a.set(xlabel="Proper time / π (curvature units)",ylabel="Regularized field  sin(u) y");a.legend(frameon=False)
    tr=np.array(read("interior")["rows"][-1]["track"])
    b.plot(tr[:,0]/np.log(10),-tr[:,1],color=INK)
    b.set(yscale="log",xlabel="−log₁₀(radius / curvature radius)",ylabel="−R / κ²")
    save(fig,folder,"cone","Linear field at the second cone and curvature during contraction")

    fig,(a,b)=axes();tw=read("tower");rows=tw["cases"];n=[r["n"] for r in rows]
    a.plot(n,[r["rho_MeV4"] for r in rows],"o-",color=GREEN,ms=3);a.axhline(tw["rho_c_MeV4"],color=INK,ls=":",label="Minkowski limit")
    a.set(xscale="log",xlabel="Integer frequency",ylabel="Vacuum density (MeV⁴)");a.legend(frameon=False)
    b.loglog(n,[r["density_gap"] for r in rows],"o",color=RUST,ms=4,label="Numerical levels")
    b.loglog(n,[r["leading"] for r in rows],"-",color=INK,label="Leading analytic term")
    b.set(xlabel="Integer frequency",ylabel="Gap to limiting density (MeV⁴)");b.legend(frameon=False)
    save(fig,folder,"tower","Distinct resonances accumulate at zero compact AdS depth")

    fig,(a,b)=axes();ms=read("matching")["cases"]
    for ax,k,col in [(a,4,GREEN),(b,5,RUST)]:
        rr=[q for q in ms if q["n"]==k];amp=np.array([q["initial_amplitude"] for q in rr]);shift=[q["shift_MeV4"] for q in rr]
        scale=1e6 if k==4 else 1e3
        ax.scatter(amp*1e3,np.array(shift)*scale,color=col,zorder=4,label="Two-centre solve")
        tt=np.linspace(amp.min(),amp.max(),101);coef=tw["nonlinear"][k-4]["source_retuning_coefficient"]
        ax.plot(tt*1e3,coef*tt**(2 if k==4 else 1)*scale,color=INK,label="Perturbation theory")
        ax.set(xlabel="Central field shift × 10³",ylabel="Density shift × 10"+("⁶" if k==4 else "³")+" (MeV⁴)",title=f"Mode {k}");ax.legend(frameon=False)
    save(fig,folder,"nonlinear","Fixed-source obstructions tested by two smooth centres")

    fig,(a,b)=axes();sp=read("spectrum");tu=read("tuned")
    for bos,col in [(4,INK),(5,GREEN)]:
        rr=[q for q in sp["sterile_variations"] if q["bosons"]==bos]
        a.plot([np.sqrt(q["sterile_mass_factor"]) for q in rr],[q["omega"] for q in rr],"o-",ms=3,color=col,label=f"{bos} bosonic modes")
    a.axhline(5,color=GRAY,ls=":");a.scatter([tu["dirac_mass_keV"]],[5],marker="*",s=55,color=RUST,zorder=5)
    a.set(xlabel="Dirac mass (keV)",ylabel="Zero-density frequency");a.legend(frameon=False)
    pred=tu["cases"][-1]["density_over_reference"]
    b.barh([0,1],[1,pred],color=[INK,RUST],height=.42);b.set(xscale="log",xlim=(.6,2e8),yticks=[0,1],yticklabels=["Cosmic reference","Tuned fifth mode"],xlabel="Density / observed reference")
    save(fig,folder,"tuned","Tuned sterile mass and the conditional nonlinear density")

    fig,(a,b)=axes();sc=read("scaling");qq=sc["eighth_power"];t=np.linspace(2.8,9,120)
    a.plot(t,(t-4)*(t-6),color=GREEN);a.axhline(0,color=GRAY,lw=.7);a.scatter([4,6,8],[0,0,8],color=[INK,INK,RUST],zorder=3)
    a.set(xlabel="Power r of an energy term",ylabel="Euler-operator weight (r−4)(r−6)")
    x=[r["predicted"] for r in qq];y=[r["rho"] for r in qq]
    b.plot([min(x),max(x)],[min(x),max(x)],color=INK,lw=1);b.scatter(x,y,color=RUST)
    b.set(xlabel="−C₈ h⁸ / 3 (model units)",ylabel="Density from numerical roots")
    save(fig,folder,"scaling","A fifth-mode identity cancels two powers and isolates the others")

    fig,(a,b)=axes();la=read("lapse");rows=[r for r in la["checks"] if abs(r["angle_degrees"]-30)<.01]
    for k,col,name in [(0,GREEN,"Real"),(1,RUST,"Imaginary")]:
        a.plot([r["lambda_input"] for r in rows],[r["green"][k] for r in rows],"o-",color=col,label=name,ms=3)
    a.set(xlabel="Input Λ in model units",ylabel="Positive-lapse Green function");a.legend(frameon=False)
    for q in la["saddles"]:
        z=q["n"];b.scatter(*z,color=RUST if q["height"]>0 else GREEN,marker="x" if q["height"]>0 else "o")
    b.axhline(0,color=GRAY,lw=.7);b.axvline(0,color=GRAY,lw=.7)
    b.set(xlabel="Real lapse",ylabel="Imaginary lapse");save(fig,folder,"lapse","An exact lapse control resolves sensitivity at four input densities")

    fig,(a,b)=axes();co=read("counts");s=co["sums"];ctrl=read("spin")["control"]
    a.barh([0,1,2],[s["fit_window_gaussian"],s["all_fiducial"],s["upper_flux_vessel_bound"]],height=.48,color=[GREEN,INK,RUST])
    a.set(yticks=[0,1,2],yticklabels=["Fit window","Full fiducial","Vessel ceiling"],xscale="log",xlim=(1e-5,5e-4),xlabel="Expected decays in 446.2 days")
    mass=sorted(map(int,ctrl));b.plot(mass,[ctrl[str(k)]["ratio"] for k in mass],"o-",color=RUST)
    b.axhline(1,color=INK,ls=":");b.set(xlabel="Published control mass (MeV)",ylabel="Published / calculated counts",ylim=(0,7))
    save(fig,folder,"solar","Solar-decay yield and measured response-control discrepancy")


if __name__=="__main__":main(Path(sys.argv[1]))
