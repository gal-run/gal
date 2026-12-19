"""An oscillation-only rank-two rival, evaluated before using the cosmological reference."""
from functools import lru_cache
from math import pi
import numpy as np
from scipy.optimize import brentq
from micro_thermal import B0,kernels,read,save

osc=read("inputs","phase-inputs")
def masses(order,d21,atm,m0=0.):
    if order=="normal":return np.sqrt(m0*m0+np.array([0,d21,d21+atm]))
    return np.sqrt(m0*m0+np.array([atm-d21,atm,0]))


def jet(h,m,bos=4,g=2):
    cs=-bos*B0;l1=l2=0.
    for mass in m:
        b,dl,ddl=kernels(mass/h,0)[:3] if mass!=0 else (B0,0.,0.)
        cs+=g*b;l1+=g*dl;l2+=g*ddl
    return np.array([cs,4*cs+l1,16*cs+8*l1+l2,l2-2*l1])


def inventory(m,bos=4,g=2,all_modes=False):
    xs=np.geomspace(.00005,.6,310)
    mat=np.array([jet(h,m,bos,g) for h in xs])
    def extract(c):
        vals=mat[:,:3]@c
        hits=[]
        for i in np.where((vals[1:]*vals[:-1]<0)&(abs(vals[1:])+abs(vals[:-1])>1e-13))[0]:
            h=np.exp(brentq(lambda l:jet(np.exp(l),m,bos,g)[:3]@c,np.log(xs[i]),np.log(xs[i+1]),xtol=6e-15))
            f,d,dd,r=jet(h,m,bos,g);rho=-(f+d/2)*h**4
            hits.append(dict(h_eV=h,source_eV4=rho,AdS=bool(d>1e-11),D_F_over_h4=d,frequency2=3+dd/d if d>1e-10 else None))
        return hits
    rows={str(n):extract([0,3-n*n,1]) for n in (range(2,21) if all_modes else [5])}
    return dict(masses_eV=m.tolist(),bosons=bos,polarizations_per_mass=g,modes=rows,
                zeros=extract([2,1,0]),minkowski=extract([0,1,0]))


def main():
    report={};bands={};dirac={};extra={};d21=osc["solar"]["d21"];de=osc["solar"]["d21_sigma"]
    for order in ["normal","inverted"]:
        atm=abs(osc[order]["d32"]);m=masses(order,d21,atm)
        report[order]=inventory(m,all_modes=True)
        extra[order]=inventory(m,5);dirac[order]=inventory(m,4,4)
        scan=[]
        for s in [-1,0,1]:
            for j,delta in enumerate([-.00003,0,.00004]):
                x=inventory(masses(order,d21+s*de,atm+delta))
                valid=[r for r in x["modes"]["5"] if r["AdS"]]
                scan.append(dict(solar_eV2=d21+s*de,atm_abs_eV2=atm+delta,roots=valid))
        bands[order]=scan
    # Frozen primary prediction before all comparisons with the earlier cosmological record.
    ref=read("results","holonomy-response")["reference_eV4"]
    comparison={}
    for order,r in report.items():
        valid=[dict(mode=int(n),**row) for n,vals in r["modes"].items() for row in vals if row["AdS"] and row["source_eV4"]>0]
        nearest=min(valid,key=lambda q:abs(np.log(q["source_eV4"]/ref))) if valid else None
        levels=[row for row in r["modes"]["5"] if row["AdS"]]
        env=[v["source_eV4"] for sample in bands[order] for v in sample["roots"]]
        comparison[order]=dict(fifth_over_reference=[z["source_eV4"]/ref for z in levels],sampled_fifth_range=[min(env),max(env)] if env else None,
            closest_scanned_positive=nearest,closest_scanned_ratio=nearest["source_eV4"]/ref if nearest else None)
    save("neutrino",dict(fixed_rank_two=report,splitting_variations=bands,four_component_dirac=dirac,fifth_boson=extra,
        comparison=comparison,scope="Three active masses fixed by oscillations and rank two at tree level; heavy singlets decoupled, no extra light phase field. 3x3 variation of published one-dimensional standard-error endpoints is a sensitivity check, not a joint confidence region. Independently targeted mode n=5. A posteriori closest other integer is explicitly exploratory. Includes only scales far below the electron threshold."))
    print("RANK-TWO",comparison,flush=True)
    for o in report:print(o,"MINK",report[o]["minkowski"],"ZERO",report[o]["zeros"],"FIFTH",report[o]["modes"]["5"],"DIRAC",dirac[o]["modes"]["5"],"EXTRA",extra[o]["modes"]["5"],flush=True)


if __name__=="__main__":main()
