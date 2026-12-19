"""Eight figures generated from archived analytic controls, nonlinear histories and observational inputs."""
import sys,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
V=Path(__file__).resolve().parents[1]
ink,teal,clay,grey="#203e57","#087e78","#b25239","#89939a"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"legend.fontsize":7,"axes.spines.top":False,
 "axes.spines.right":False,"svg.hashsalt":"vacuum-tidal-susceptibility"})
def result(k):return json.loads((V/"results"/("micro-window-"+k+".json")).read_text())
def panels():return plt.subplots(1,2,figsize=(6.1,2.04),layout="constrained")
def done(fig,folder,key,title):
    p=folder/("window-"+key+".svg");fig.savefig(p,bbox_inches="tight",metadata={"Title":title,"Date":None});plt.close(fig)
    p.write_text("\n".join(l.rstrip() for l in p.read_text().splitlines())+"\n")
def main(folder):
    mod=result("moduli");gb=result("gauss");q=gb["controls"]
    fig,(a,b)=panels()
    for r in mod["stable"]:
        a.plot(r["fields"],r["response_tide"],"o",color=teal,ms=3.6);b.plot(r["response_tide"],r["jordan_reminimizations"][-1]["jordan_tide"],"o",color=ink,ms=3.8)
    a.axhline(1,color=clay,ls="--",label="GR response");a.legend(frameon=False)
    a.set(xlabel="Number of relaxing fields",ylabel="Normalized tidal response",xticks=[1,2,3,6])
    b.plot([.9,5.8],[.9,5.8],":",color=grey,zorder=-1);b.set(xlabel="Analytic response",ylabel="Direct Jordan-frame response")
    done(fig,folder,"tides","A constant vacuum shift deforms twelve stable scalar equilibria")
    fig,(a,b)=panels()
    controls=mod["controls"]
    for i,r in enumerate(controls):
        a.plot(i,r["response_tide"],"o",color=teal if i in (0,3) else clay)
    a.axhline(1,color=grey,ls="--");a.axhline(0,color=grey,lw=.5);a.set(xticks=range(4),xticklabels=["Flat","AdS","Saddle","Uncoupled"],ylabel="Normalized response")
    x=np.arange(1,4);z=mod["metric_trace"];b.plot(x,[v["trace_derivative"] for v in z],"o",color=ink,label="Metric trace");b.plot(x,[v["scalar_derivative"] for v in z],"+",ms=9,color=clay,label="Scalar mass")
    b.set(ylabel="Normalized response",xticks=x,xlabel="Three metric actions");b.legend(frameon=False)
    done(fig,folder,"metric","Negative and positive controls and a direct metric-gravity calculation")
    fig,(a,b)=panels();series=q[1:]
    ix=np.arange(len(series));a.bar(ix,[r["predicted_tidal_response"] for r in series],color=teal,width=.52)
    a.axhline(1,color=clay,ls="--");a.set(xticks=ix,xticklabels=["1","2","3","5","Cancel"],xlabel="Fields with curvature couplings",ylabel="Normalized response",ylim=(0,None))
    for i,r in enumerate(series):b.plot([i]*len(r["mass_squared"]),r["mass_squared"],"o",color=ink,ms=3.7)
    b.axhline(0,color=grey,lw=.6);b.set(xticks=ix,xticklabels=["1","2","3","5","Cancel"],xlabel="Same equilibria",ylabel="Homogeneous squared masses")
    done(fig,folder,"mixed","Mixed Ricci and Euler couplings and their homogeneous stability spectra")
    fig,(a,b)=panels();exact=gb["shifting_exact_saddle"];a.plot([v["T"] for v in exact],[v["h"] for v in exact],"o-",color=ink,label="Squared Hubble rate");a.plot([v["T"] for v in exact],[v["field"] for v in exact],"o-",color=clay,label="Field")
    a.set(xlabel="Added vacuum energy (model units)",ylabel="Equilibrium value");a.legend(frameon=False)
    for row,col,label in [(q[0],clay,"Exact screening"),(q[1],teal,"Stable comparison")]:
        v=row["trajectory"];b.semilogy(np.array(v["time"])*np.sqrt(row["h"]),v["relative_field_norm"],color=col,label=label)
    b.set(xlabel="Elapsed Hubble times",ylabel="Displacement / initial value");b.legend(frameon=False)
    done(fig,folder,"saddle","The expansion rate can be exactly insensitive on an unstable equilibrium")
    fig,(a,b)=panels();fam=result("families");cover=result("cover")["results"]
    for row in fam["inverse_fitted"]:
        a.plot(range(6),[v["normalized_projection"] for v in row["sequence"]],color=teal if row["order"]=="normal" else clay,lw=.8)
    a.axhline(0,color=grey,lw=.6);a.set(xticks=range(6),xticklabels=["6","8","16","64","1024","∞"],xlabel="Linear frequency n",ylabel="Cubic obstruction P")
    keys=["normal_fourth","inverted_fourth","normal_even","inverted_even"]
    b.bar(range(4),[sum(cover[key]["leaves"].values()) for key in keys],color=[teal,clay,teal,clay],width=.6)
    b.set(xticks=range(4),xticklabels=["N 4","I 4","N ≥6","I ≥6"],ylabel="Terminal sector decisions",xlabel="Ordering and tested mode")
    done(fig,folder,"modes","All positive even resonances on the measured mass-splitting domain")
    fig,(a,b)=panels();fin=result("finite");caps=result("cap")["rows"]
    for r in fin["cases"]:
        if (r["order"],r["sector"])!=("normal","MMD"):continue
        for sol,col in zip(r["solutions"],[clay,teal]):
            s=np.array(sol["sample"]);tt=s[:,0]/(2*sol["turn_time"]);a.plot(np.r_[tt,1-tt[::-1]],np.r_[s[:,2],s[::-1,2]],color=col,label=f"Initial field {sol['amp']:.3f}")
    a.legend(frameon=False);a.set(xlabel="Fraction of centre-to-centre time",ylabel="Scalar displacement")
    for i,r in enumerate(caps):b.plot(i+1,r["independent"]["time"],"o",color=clay if r["order"]=="inverted" else teal,ms=4)
    b.set(yscale="log",xlabel="Eleven nonlinear histories",ylabel="Distance to trapping",xticks=[1,4,7,11])
    done(fig,folder,"centres","Finite reflected histories and the distance to irreversible Euclidean contraction")
    fig,(a,b)=panels();rd=result("radion");bounds=result("fivecert")["radius"]
    for name,col,lab in [("measured_normal",teal,"Normal"),("measured_inverted",clay,"Inverted")]:
        arr=rd["conditional_geometry"][name]["sampled"];a.plot([v["R_um"] for v in arr],[v["invariant_eV4"]/rd["late_reference"] for v in arr],"o-",color=col,label=lab,ms=2.5)
    a.axhline(1,color=grey,ls=":");a.set(yscale="symlog",ylim=(-130,210),xlim=(1,8),xlabel="Compact radius (µm)",ylabel="Invariant / reference density");a.legend(frameon=False)
    for i,(o,col) in enumerate([("normal",teal),("inverted",clay)]):
        for j,tag in enumerate(["reference","positive"]):
            vals=[bounds[o+"_"+k]["threshold_um"][tag][0] for k in ["min_at_rank_two","max_radius"]];b.vlines(i+.16*j,*vals,color=col,lw=3);b.plot(i+.16*j,np.mean(vals),"o" if j==0 else "s",color=col,ms=4)
    b.set(xlim=(-.4,1.55),xticks=[.08,1.08],xticklabels=["Normal","Inverted"],ylabel="Critical radius (µm)",xlabel="Circle: reference   Square: zero density")
    done(fig,folder,"radius","The Casimir invariant bounds the radius of a stable positive vacuum")
    fig,(a,b)=panels();shift=result("shift");vals=shift["shifted"];rho=shift["rho_eV4"]
    for key,col,label in [("tidal_times_3MP0sq_eV4",teal,"Tidal acceleration"),("matter_rod_eV4",clay,"Density in matter rods")]:
        a.plot([v["delta_T_eV4"]/rho for v in vals],[(v[key]/rho-1) for v in vals],"o-",ms=2,color=col,label=label)
    a.set(xlabel="Added vacuum energy / baseline",ylabel="Fractional change");a.legend(frameon=False)
    a0=rd["cassini"];lo=a0["Cassini_gamma_minus_one"];b.errorbar(lo[0],1,xerr=2*lo[1],fmt="o",color=teal);b.plot(-.5,0,"o",color=clay)
    b.set(yticks=[0,1],yticklabels=["Bare model","Cassini"],xlabel="γ − 1",xlim=(-.56,.06),ylim=(-.45,1.45))
    done(fig,folder,"observer","Re-minimized tidal acceleration and the independent Cassini comparison")


if __name__=="__main__":main(Path(sys.argv[1]))
