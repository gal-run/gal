"""Seven vector figures generated from the archived particle and gravitational calculations."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
V=Path(__file__).resolve().parents[1]
ink,green,rust,gray="#243e50","#14776e","#ad5135","#8a9093"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"legend.fontsize":7,"svg.hashsalt":"periodic-moments","axes.spines.right":False,"axes.spines.top":False})


def read(name):
    return json.loads((V/"results"/("micro-"+name+".json")).read_text())


def axes():
    return plt.subplots(1,2,figsize=(6.1,2.04),layout="constrained")


def save(fig,folder,key,title):
    p=folder/("micro-"+key+".svg")
    fig.savefig(p,bbox_inches="tight",metadata={"Title":title,"Date":None})
    plt.close(fig)
    p.write_text("\n".join(line.rstrip() for line in p.read_text().splitlines())+"\n")


def main(folder):
    from scipy.integrate import cumulative_trapezoid
    moment=read("moment");fits=moment["fitted_branches"];rows=moment["massless_branches"]
    t=np.linspace(0,np.pi,1401);n=5
    fig,(a,b)=axes()
    for nn,col in [(3,green),(5,ink)]:
        a.plot(t/np.pi,np.sin(nn*t)/nn,color=col,label=f"n = {nn}")
    a.set(xlabel="Proper time / π (curvature units)",ylabel="Linear regularized field");a.legend(frameon=False)
    r=fits[0];q=np.divide(np.sin(n*t),n*np.sin(t),out=np.ones_like(t),where=np.abs(np.sin(t))>1e-10);f=-r["cubic"]*np.sin(t)*q*q/2
    xc=cumulative_trapezoid(f*np.cos(n*t),t,initial=0);xs=cumulative_trapezoid(f*np.sin(n*t),t,initial=0)
    b.plot(t/np.pi,(np.sin(n*t)*xc-np.cos(n*t)*xs)/n,color=rust);b.plot([1],[r["endpoint"]],"o",color=rust,ms=4)
    b.axhline(0,color=gray,lw=.6);b.set(xlabel="Proper time / π (curvature units)",ylabel="Quadratic regularized field")
    save(fig,folder,"mode","A regular linear fifth mode and its incompatible second-order endpoint")

    fig,(a,b)=axes();ns=np.array([3,5,7,9])
    for nn in ns:
        vals=[x["endpoint"] for x in rows if x["n"]==nn];a.plot([nn]*len(vals),vals,"o",ms=3,color=green,alpha=.7)
    a.plot(ns,-np.pi*12*(ns*ns-3)/(4*np.sqrt(2)*ns**3),"--",color=ink,label="Upper bound")
    a.set(xlabel="Odd frequency n",ylabel="Second-order endpoint",xticks=ns);a.legend(frameon=False)
    for i,r in enumerate(fits):b.plot(i+1,r["endpoint"],"o",color=green if r["order"]=="normal" else rust,ms=4)
    b.axhline(moment["fifth_bound"],ls="--",color=ink);b.set(xlabel="Ten fitted fifth-mode cases",ylabel="Second-order endpoint",xticks=[1,4,7,10])
    save(fig,folder,"residue","Every odd resonance fails the quadratic endpoint test")

    ob=read("observe");ref=read("spin")["reference_eV4"];fixed=ob["fixed_spectra"]
    fig,(a,b)=axes()
    for ax,order in [(a,"normal"),(b,"inverted")]:
        z=[r for r in fixed if r["order"]==order]
        for i,r in enumerate(z):
            lo,hi=r["density_interval"];ax.vlines(i,lo/ref,hi/ref,color=green,lw=3);ax.plot(i,r["rho_over_cmb_reference"],"o",color=ink,ms=3)
        ax.axhline(1,color=rust,ls="--",lw=1);ax.set(yscale="log",ylim=(.07,250),xticks=range(len(z)),xticklabels=[r["sector"] for r in z],xlabel=order.capitalize()+" ordering",ylabel="Density / CMB reference")
    save(fig,folder,"rank","Fixed rank-two spin spectra and their fifth-mode density intervals")

    fig,(a,b)=axes();iv=read("inverse")["majorana"];cert=read("certificate")["coverage"]
    for o,color in [("normal",green),("inverted",rust)]:
        arr=np.array(iv[o]["fixed_density_frequency"]);a.plot(arr[:,0]*1e3,arr[:,2],color=color,label=o.title())
        lo,hi=cert[o]["frequency_hull"];j=0 if o=="normal" else 1;b.vlines(j,lo,hi,color=color,lw=4);b.plot([j,j],[lo,hi],"_",color=color,ms=10)
    for ax in [a,b]:
        for n in [4,5]:ax.axhline(n,color=gray,lw=.7,ls=":")
        ax.set(ylabel="Linear frequency",ylim=(3.94,5.08))
    a.set(xscale="symlog",xlim=(0,450),xlabel="Lightest mass (meV)");a.legend(frameon=False)
    b.set(xlim=(-.65,1.65),xticks=[0,1],xticklabels=["Normal","Inverted"],xlabel="Certified full parameter domain")
    save(fig,folder,"mass","Absolute-mass scan and uniform frequency enclosures")

    fig,(a,b)=axes();z=next(r for r in fixed if r["sector"]=="MMD" and r["order"]=="normal")
    cosmic=ob["late_universe"]
    for i,(r,co) in enumerate([(cosmic["rectangle_3"],gray),(cosmic["rectangle_1"],ink),(z["density_interval"],green)]):
        a.plot(np.array(r)*1e11,[i,i],color=co,lw=4,solid_capstyle="butt")
    a.set(xlabel="Vacuum density (10⁻¹¹ eV⁴)",yticks=[0,1,2],yticklabels=["3 errors","1 error","MMD"],ylim=(-.6,2.6))
    for r in ob["inverse_targets"]:
        j=0 if r["order"]=="normal" else 1;b.plot(r["m_beta_eV"]*1e3,j,"o",ms=5,color=[green,rust][j],alpha=.65)
    b.set(xlabel="Effective beta-decay mass (meV)",yticks=[0,1],yticklabels=["Normal","Inverted"],ylim=(-.55,1.55))
    save(fig,folder,"late","Local distance calibration and laboratory targets for fitted spectra")

    fig,(a,b)=axes();w=read("wick")["massive_leptonic"]
    for field,col,label in [("neutral_contact_eV4",green,"Weak contact"),("photon_eighth_eV4",ink,"Photons"),("Z_derivative_eV4",rust,"Z derivative")]:
        z=[r for r in w if 1<=r["h_eV"]<=1e4 and abs(r[field])>0]
        a.loglog([r["h_eV"] for r in z],[abs(r[field]) for r in z],"o-",color=col,ms=3,label=label)
    a.set(xlabel="Inverse circumference (eV)",ylabel="|Energy density| (eV⁴)");a.legend(frameon=False)
    z=[r for r in read("thermal")["pressure_cases"] if 1<=r["h_eV"]<=1e4];hs=np.array([r["h_eV"] for r in z])
    b.semilogx(hs,[r["free"]/r["h_eV"]**4 for r in z],"o-",color=green,ms=3);b.axhline(0,color=gray,lw=.7);b.set(ylim=(-.02,.16),xlabel="Inverse circumference (eV)",ylabel="Free density / h⁴")
    save(fig,folder,"weak","Weak and electromagnetic corrections on the free-pressure plateau")

    fig,(a,b)=axes();ex=read("exact")["lorentzian"]
    for r,col in [(ex[2],green),(ex[4],ink),(ex[-1],rust)]:
        t=np.array(r["sample"]);a.plot(t[:,0]/np.pi,t[:,2],color=col,label=f"n = {r['n']}")
    a.set(xlabel="Fraction of proper lifetime",ylabel="Canonical field");a.legend(frameon=False)
    mix=moment["even_weighted_measure"];b.plot([100*r["heavy_moment_fraction"] for r in mix],[r["projection_combination"] for r in mix],"o-",color=rust,ms=4);b.axhline(0,color=gray,lw=.7)
    b.set(xlabel="Heavy moment fraction (%)",ylabel="Fourth-mode cubic projection factor")
    save(fig,folder,"controls","Exact regular Lorentzian solutions and the even-mode sign change")


if __name__=="__main__":main(Path(sys.argv[1]))
