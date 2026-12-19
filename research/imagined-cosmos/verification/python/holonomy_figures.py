"""Figures for the compact vacuum and its Euclidean radial trajectory."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import ticker
V=Path(__file__).resolve().parents[1]
INK="#263e53";GREEN="#13756d";RUST="#a3452a";GRAY="#8a9192";GOLD="#ae8233"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.3,"legend.fontsize":7.2,
                     "svg.hashsalt":"compact-holonomy-physics","axes.spines.right":False,"axes.spines.top":False})


def read(k):return json.loads((V/"results"/("holonomy-"+k+".json")).read_text())
def axes():return plt.subplots(1,2,figsize=(6.08,2.18),layout="constrained")
def export(fig,folder,key,title):
    file=folder/("holonomy-"+key+".svg")
    fig.savefig(file,bbox_inches="tight",metadata={"Title":title,"Date":None});plt.close(fig)
    file.write_text("\n".join(line.rstrip() for line in file.read_text().splitlines())+"\n")


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    fig,(a,b)=axes()
    t=np.linspace(0,2,301);a.plot(t,1+np.cos(np.pi*t),color=GREEN,lw=1.9)
    a.scatter([0,1,2],[2,0,2],s=17,color=INK,zorder=3)
    a.set(xlabel="Electromagnetic angle / π",ylabel="Energy above minimum / first harmonic",xlim=(0,2),ylim=(-.13,2.15))
    spin=read("spin")["quotient_classes"];x=np.arange(4)
    for col,k,name,dx in [(INK,"fixed_color_period_in_electron_turns","Fixed colour",-.15),(GOLD,"center_compensated_period_in_electron_turns","Colour centre allowed",.15)]:
        b.bar(x+dx,[q[k] for q in spin],width=.28,label=name,color=col)
    b.set(xticks=x,xticklabels=[str(q["quotient_order"]) for q in spin],yticks=[0,2,4,6],ylabel="Period in electron turns",xlabel="Order of the gauge quotient",ylim=(0,8.4))
    b.legend(frameon=False,loc="upper right")
    export(fig,folder,"angle","Electron-selected angle and allowed Standard Model periods")

    fig,(a,b)=axes();c=read("circle")["cases"]
    labels=[("one_eV","1 eV",GREEN),("one_keV","1 keV",RUST),("electron_yukawa","Electron mass",INK)]
    for key,name,col in labels:
        ar=np.asarray(c[key]["figure"]);keep=ar[:,0]>.016
        a.plot(ar[keep,0],ar[keep,1],color=col,label=name)
    a.axhline(0,color=GRAY,lw=.7);a.set(xscale="log",xlabel="Inverse circumference (MeV)",ylabel="Casimir coefficient / (π²/90)",xlim=(.02,5));a.legend(frameon=False,loc="lower left")
    for key,name,ls in [("pi","π","-"),("zero","0","--")]:
        ar=np.asarray(c["one_keV"]["figure"]);keep=ar[:,0]>.016
        b.plot(ar[keep,0],ar[keep,1 if key=="pi" else 2],label="Angle "+name,ls=ls,color=RUST if key=="pi" else INK)
    b.axhline(0,color=GRAY,lw=.7);b.set(xscale="log",xlabel="Inverse circumference (MeV)",ylabel="1 keV case, same units",xlim=(.02,5));b.legend(frameon=False)
    export(fig,folder,"threshold","Three neutral spectra encounter the measured electron mass")

    fig,(a,b)=axes();qed=read("qed")["orders"];thr=read("threshold")
    ticks=np.arange(3)
    for n,name,col in [("5","With phase field",RUST),("4","Fixed phase",GREEN)]:
        shift=[0]+[qed[o]["critical_sterile"][n]["change_from_one_loop_eV"]/1e3 for o in ("2","3")]
        a.plot(ticks,shift,"o-",label=name,color=col)
    a.set(xticks=ticks,xticklabels=["Free","Exchange","+ Ring"],ylabel="Change in critical mass (keV)");a.legend(frameon=False)
    m=thr["critical_degenerate_sterile_masses"]["5"]["integral"]
    x=[.98,1,1.02];y=[m["counts_at_factors"][0][1],0,m["counts_at_factors"][1][1]]
    b.plot(x,y,"o-",color=INK);b.axhline(0,color=GRAY,lw=.8)
    b.set(xlabel="Sterile mass / critical mass",ylabel="Minimum coefficient / (π²/90)",xticks=x)
    export(fig,folder,"radiative","Numerical threshold and shifts from the electron-photon interaction")

    fig,(a,b)=axes();row=read("center")["cases"][-1];tr=np.asarray(row["trajectory"]);bound=read("bounce")["cases"]
    a.semilogy(tr[:,0]/np.log(10),tr[:,1],color=GREEN,lw=1.8);a.axhline(1.93437,color=GRAY,lw=.7,ls=":");a.axhline(1.91807e-7,color=GRAY,lw=.7,ls=":")
    a.set(xlabel="log₁₀ areal radius in barrier units",ylabel="Inverse circumference (MeV)")
    scans=read("scan")["cases"]["one_keV"]["regular_shoots"]
    for ev,mark,col,description in [("turned","o",RUST,"Turns back"),("crossed","v",GREEN,"Crosses false vacuum")]:
        sel=[r for r in scans if r["event"]==ev]
        b.scatter([-r["log10_center_displacement"] for r in sel],[r["x"] for r in sel],marker=mark,color=col,s=28,label=description)
    b.axhline(-19.139,color=INK,lw=.7);b.set(xlabel="−log₁₀ central displacement",ylabel="Field at stopping point");b.legend(frameon=False)
    export(fig,folder,"saddle","A regular central trajectory reaches the normalizable AdS exterior")

    fig,(a,b)=axes();m=read("modes")["radial_real_gauge"][-1]
    a.plot(tr[:,0]/np.log(10),tr[:,2],color=INK,lw=1.6);a.set_yscale("symlog",linthresh=1)
    for z in m["zero_log_b"]:a.axvline(z/np.log(10),ls=":",color=RUST,lw=.8)
    a.set(xlim=(3.7,7.4),xlabel="log₁₀ areal radius in barrier units",ylabel="Lapse coefficient Q")
    eig=np.array(m["normalized_variation_eigenvalues"])/1e18
    b.bar(np.arange(1,7),eig,color=RUST,width=.65);b.axhline(0,color=INK,lw=.7)
    b.set(xticks=range(1,7),xlabel="Eigenvalue in the trial space",ylabel="Real second variation / 10¹⁸")
    export(fig,folder,"signature","Signature of the real lapse-reduced action through the wall")

    fig,(a,b)=axes();j=read("jacobi")["checks"][-1];ar=np.asarray(j["conjugate_field"])
    a.plot(ar[:,0]/np.log(10),ar[:,1],color=GREEN,lw=1.6)
    for z in j["crossings"]:a.axvline(z["log_b"]/np.log(10),ls=":",color=RUST,lw=.8)
    a.set(xlabel="log₁₀ areal radius in barrier units",ylabel="Field response to log₁₀ centre offset")
    for v,marker,color in zip(read("response")["cases"],["o","x"],[INK,GOLD]):
        z=v["inputs"]
        b.plot([-1,0,1],[z[str(float(k))]["fractional_action_shift"]*1e8 for k in (-1,0,1)],marker=marker,color=color,label=str(v["mesh"])+" nodes",lw=1.05)
    b.axhline(0,color=GRAY,lw=.6);b.set(xlabel="4D density / reference density",ylabel="Action change / baseline (×10⁻⁸)",xticks=[-1,0,1]);b.legend(frameon=False)
    export(fig,folder,"boundary","Canonical variations and response to an independently varied vacuum term")

    fig,(a,b)=axes();rec=read("pion");p=rec["cases"]["one_keV"]["pion_channels"][0]
    for i,(x,y) in enumerate(zip(p["energy_shifts_MeV"],p["heavy_fractions_of_standard_rate"])):
        a.vlines(x*1e3,0,y*1e6,color=[INK,RUST,GREEN][i],lw=2)
        a.scatter(x*1e3,y*1e6,s=22,color=[INK,RUST,GREEN][i])
    a.set(xlim=(92,100),ylim=(0,3.1),xlabel="Positron displacement (keV)",ylabel="Rate per light electronic rate (ppm)")
    pp=rec["comparison"];values=[pp["three_sigma_total_relative_precision_ppm"],pp["theory_relative_error_ppm"],pp["experimental_relative_error_ppm"]]
    b.scatter(values,[0,1,2],color=[GREEN,GOLD,INK],s=32,zorder=3);b.set_xscale("log")
    b.set(yticks=[0,1,2],yticklabels=["3σ target","SM theory","PIENU"],xlabel="Relative uncertainty (ppm)",ylim=(-.6,2.6),xlim=(.7,4000))
    b.grid(axis="x",alpha=.18)
    export(fig,folder,"pion","Pion production at the laboratory phase of the compact-vacuum benchmark")



if __name__=="__main__":main(Path(sys.argv[1]))
