"""Plot observed binned magnitudes and show how far the lattice running is extrapolated."""
from pathlib import Path
import sys,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import quad
from gravity_running import A,K,Y0,ROOT
l=json.loads((ROOT/"results/volume-gravity-lattice.json").read_text())["euclidean"]
sn=json.loads((ROOT/"results/volume-gravity-supernova.json").read_text())
mod=sn["full"]["models"];z=np.array(sn["z"]);base=np.array(sn["zero_model"])+mod["running_zero"]["M"]
fig,(ax,bx)=plt.subplots(1,2,figsize=(8.2,3.12),layout="constrained")
plt.rcParams.update({"svg.hashsalt":"volume-gravity","font.size":8})
ax.errorbar(z,np.array(sn["magnitude"])-base,sn["diagonal_total_sigma"],fmt="o",ms=2.5,lw=.65,color="#314b60",label="Pantheon bins")
zz=np.geomspace(z.min(),z.max(),180);om=mod["lambda_fit"]["omega_fit"]
def distance(z):return (1+z)*quad(lambda t:(1+om*((1+t)**3-1))**-.5,0,z)[0]
res=mod["lambda_fit"]["M"]-mod["running_zero"]["M"]+5*np.log10(np.array([distance(t) for t in zz])/((1+zz)*2*(1-1/np.sqrt(1+zz))))
ax.plot(zz,res,color="#a74423",lw=1.7,label="Fitted constant vacuum")
ax.axhline(0,color="#46796b",ls="--",lw=1.3,label="Running vacuum, zero intercept")
ax.set(xscale="log",xlabel="Supernova redshift",ylabel="Magnitude relative to zero-intercept fit",title="The zero-intercept distance law")
xx=np.linspace(-124,-.15,400);bx.plot(xx,A/(np.log(K)-xx*np.log(10)),color="#a74423",lw=1.8,label="Published logarithmic form")
ye=(.51099895/1.22089e22)**2;bx.plot(xx,A/(np.log(K)-np.log(10**xx+ye)),color="#477967",ls="--",lw=1.5,label="Illustrative threshold")
bx.plot(np.log10(Y0),A/np.log(K/Y0),"o",color="#314b60",ms=4)
bx.annotate("Today",xy=(np.log10(Y0),A/np.log(K/Y0)),xytext=(-108,.0008),fontsize=7,arrowprops={"arrowstyle":"-","lw":.6})
mask=np.asarray(l["selected"],bool);x=np.asarray(l["x"])[mask];n=np.asarray(l["nu"])[mask]
bx.scatter(np.log10(np.sqrt(24)*np.pi*.604/x),n,s=8,c="#314b60",zorder=3,label="Selected lattice volumes")
bx.set(yscale="log",xlabel=r"$\log_{10}(\mu^2/M_{\rm Pl}^2)$",ylabel=r"Running coefficient $\nu$",ylim=(3.4e-4,1),title="From simulated volumes to today")
for p in (ax,bx):
    p.tick_params(labelsize=7);p.xaxis.label.set_size(8);p.yaxis.label.set_size(8);p.title.set_size(10)
    p.spines[["top","right"]].set_visible(False);p.grid(alpha=.13);p.legend(frameon=False,fontsize=6.5,loc="best")
dst=Path(sys.argv[1]);fig.savefig(dst,metadata={"Date":None});dst.write_text("\n".join(s.rstrip() for s in dst.read_text().splitlines())+"\n")
