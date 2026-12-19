"""Figures for the relic-neutrino chapter, generated from the archived measurements and calculations."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"svg.hashsalt":"neutrino-pressure-v1","font.family":"DejaVu Sans","font.size":8.5,
    "axes.spines.right":False,"axes.spines.top":False,"axes.labelcolor":"#233848"})
teal,ochre,ink,light="#147469","#a34d37","#24394b","#c4d0d3"
V=Path(__file__).resolve().parents[1]
def get(name):return json.loads((V/"results"/("neutrino-"+name+".json")).read_text())
def new():return plt.subplots(figsize=(6.2,2.25),layout="constrained")
def finish(f,out,name,title):
    p=out/("neutrino-"+name+".svg")
    f.savefig(p,metadata=dict(Title=title,Date=None),bbox_inches="tight")
    plt.close(f);p.write_text("\n".join(l.rstrip() for l in p.read_text().splitlines())+"\n")

def render(out):
    lab=get("laboratory");log=get("log");pressure=get("pressure");env=get("envelope");trial=get("trial")
    f,ax=new()
    x=np.geomspace(.1,15,300)
    ax.plot(x,x/trial["universal_analytic_minimum_beta_eV"],color=teal,lw=2,label="Any mass-dependent potential, homogeneous minimum")
    ax.plot(x,x/log["endpoint"]["required_empty_beta_eV"],color=ochre,label="Independent stationary logarithmic potentials")
    ax.axhline(1,color=ink,ls="--",lw=.9);ax.text(.108,1.13,"ΛCDM pressure magnitude",fontsize=7)
    ax.axvline(.45,color=ink,ls=":",lw=1);ax.text(.47,.013,"Local β limit, if also valid in vacuum",fontsize=6.8)
    ax.set(xscale="log",yscale="log",xlabel="Assumed upper limit on empty-vacuum electron-flavour mass (eV)",ylabel="Pressure ceiling / reference",ylim=(.007,6))
    ax.legend(frameon=False,fontsize=6.5,loc="upper left");finish(f,out,"budget","Variational pressure ceilings for general and logarithmic potentials")
    f,(a,b)=plt.subplots(1,2,figsize=(6.25,2.20),layout="constrained")
    x=np.array([.002,.1,1,7,100,300,2500]);a.plot(x,pressure["thermal_derivative_ratios"],"o-",color=teal,ms=3)
    a.set(xscale="log",yscale="log",xlabel="Neutrino mass / temperature",ylabel="K / massless thermal ceiling")
    a.axhline(1,color=ink,ls=":",lw=.7)
    x=np.linspace(0,2.1,301);a1=2*x+x*x/2;a2=1+x*x/2
    b.plot(x,np.minimum(a1,a2),color=ochre,lw=1.8,label="Lower homogeneous energy")
    b.plot(x,np.where(x<np.sqrt(2),np.sqrt(2)*x,a2),"--",color=teal,lw=1.6,label="Allow phase coexistence")
    b.axvline(.5,color=ink,lw=.65,ls=":");b.set(xlabel="Density (arbitrary units)",ylabel="Energy density")
    b.legend(frameon=False,fontsize=6.2,loc="upper left");finish(f,out,"pressure","Thermal pressure ceiling and independent phase-coexistence example")
    f,ax=new()
    for key,col,marker in [("normal",teal,"o"),("inverted",ochre,"s")]:
        rows=[r for r in lab["rows"] if r["ordering"]==key]
        x=[r["lightest"] for r in rows];ys=np.array([r["bounds"]["heavy_dln_dln_a"] for r in rows])
        ax.fill_between(x,ys[:,0]*1e4,ys[:,1]*1e4,color=col,alpha=.10)
        ax.plot(x,1e4*ys[:,1],marker+"-",color=col,ms=3,label=key.capitalize()+" ordering")
        ax.plot(x,1e4*ys[:,0],marker+"--",color=col,ms=2.5)
    ax.axhline(0,color=ink,lw=.6);ax.set(xscale="log",xlabel="Assumed lightest neutrino mass today (eV)",ylabel="Mass drift per e-fold (×10⁻⁴)")
    ax.legend(frameon=False,fontsize=7);finish(f,out,"drift","Exact lower and upper drift support for the heaviest mass")
    f,(a,b)=plt.subplots(1,2,figsize=(6.3,2.25),layout="constrained")
    r=env["thresholds"][-1];z1=r["kinetic_threshold_m_over_T"];z2=r["fluid_threshold_m_over_T"]
    a.axvspan(0,z1,color=teal,alpha=.17);a.axvspan(z1,z2,color=ochre,alpha=.22);a.axvspan(z2,5,color=ochre,alpha=.42)
    a.text(.12,.63,"Stable",color=teal);a.text(z1+.07,.48,"Kinetic\nmode",fontsize=7.3);a.text(z2+.09,.60,"Negative fluid\nsound speed",fontsize=7.2)
    a.set(xlim=(0,5),ylim=(0,1),yticks=[],xlabel="Mass / relic temperature",title="Logarithmic minimum")
    for k,c in [(0,ochre),(1,teal)]:
        r=get("expansion")["rows"][k];t=r["trajectory"]
        b.plot(np.log(t["a"]),np.log(t["relative_amplitude"]),color=c,label="mₑff / H₀ = "+str(round(r["meff_over_H"])))
    b.set(xlabel="Expansion ln(a)",ylabel="ln |δm / δm₀|",title="Expanding scalar and particles");b.legend(frameon=False,fontsize=6.5)
    finish(f,out,"growth","Collisionless instability before the fluid threshold and direct growth in expanding backgrounds")
    f,a=new()
    exponent=np.linspace(0,290,350);lnR=exponent*np.log(10)
    for M0,col,label in [(510998.95,teal,"Electron mass"),(2.435e27,ochre,"Reduced Planck mass")]:
        z=log["rows"][-1]["mass"];r=M0/z
        fval=(1+1/r)*(np.log1p(r)-np.logaddexp(0,np.log(r)-lnR))
        a.plot(exponent,fval/(log["minimum_log10_mmax_over_m"]*np.log(10)),c=col,label=label)
    a.plot(exponent,exponent/log["minimum_log10_mmax_over_m"],"--",c=ink,label="Supremum over microscopic scale")
    a.axhline(1,color=ink,lw=.6,ls=":");a.set(xlabel="log₁₀(empty-vacuum mass / cosmic mass)",ylabel="Potential / required value",ylim=(-.045,1.19))
    a.legend(frameon=False,fontsize=6.8,loc="upper left");finish(f,out,"endpoint","Log model potential difference as a function of the empty-vacuum mass ceiling")
    sn=get("supernova");samples=json.loads((V/"inputs/neutrino-supernovae.json").read_text())["rows"]
    f,a=new();r=next(q for q in sn["cases"] if q["reference"]=="flat" and q["pec_km_s"]==300 and q["diff_systematic_mag"]==0)
    for table,col,label in [(10,teal,"Nearby"),(5,ochre,"Distant")]:
        rows=[q for q in samples if q["table"]==table and q["sn"] not in sn["excluded"]];z=np.array([q["z"] for q in rows])
        y=[q["distance_modulus"] for q in rows]-5*np.log10((1+z)*np.log1p(z))-r["near_intercept"]
        a.errorbar(z,y,[q["sigma"] for q in rows],fmt="o",ms=3.2,lw=.65,color=col,label=label)
    a.axhline(0,color=ink,ls=":",lw=.7);a.hlines(r["delta_mag"],.29,1.06,colors=ochre,linewidth=1.4)
    a.set(xscale="log",xlabel="Supernova redshift",ylabel="Coasting residual (mag)");a.legend(frameon=False,fontsize=7)
    finish(f,out,"distances","Published MLCS distances relative to an intercept calibrated only on the nearby sample")
    pauli=get("pauli");f,a=new()
    x=np.linspace(2,10.5,220);b0=pauli["rows"][1]["empty_beta_required_eV"]
    a.fill_between([2.51,3.25],0,1.65,color=teal,alpha=.13,label="Planck CMB-only 95% interval, standard extension")
    a.plot(x,b0*(3/x)**.75,color=ink,lw=2,label="Smallest allowed empty-vacuum β mass")
    a.axhline(.45,color=ochre,ls="--",lw=1.2,label="0.45 eV, if applicable to empty vacuum")
    a.plot([pauli["minimum_relativistic_species_equivalent_at_045_eV"]],[.45],"o",color=ochre,ms=4)
    a.set(xlabel="Comoving radiation in units of one standard relic species",ylabel="Electron-flavour mass (eV)",ylim=(.2,1.62),xlim=(2,10.5))
    a.legend(frameon=False,fontsize=6.7,loc="upper right")
    finish(f,out,"pauli","Fermionic phase-space limit on the negative pressure without thermal occupation")

if __name__=="__main__":render(Path(sys.argv[1]))
