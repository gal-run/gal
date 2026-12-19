"""Locate extrema and fifth-mode densities before comparing with the cosmological reference."""
from math import pi
import numpy as np
from scipy.optimize import brentq
from micro_thermal import read,save,kernels,therm,contact,SM,C8,GF


def roots(grid,fn):
    vals=[fn(h) for h in grid]
    return [np.exp(brentq(lambda z:fn(np.exp(z)),np.log(a),np.log(b),xtol=5e-15))
            for a,b,v,w in zip(grid,grid[1:],vals,vals[1:]) if v*w<0]


def case(h,origin):
    f,d,dd,res=therm(h)
    rho=-(f+d/2)*h**4
    return dict(h_eV=h,source_eV4=rho,source_independent_condition=origin,
                negative_compact_vacuum=bool(d>0),omega_squared=3+dd/d,
                residual_eV4=h**4*res,weak_F_eV4=contact(h)["value"])


def main():
    grid=np.geomspace(1e-4,5e6,1501)
    # Interpolation grid is used for bracketing only. Density and local curvature
    # are recomputed by thermal pressure integration at the refined roots.
    fj=np.array([therm(h) for h in grid])
    def solve(index):
        if index=="fifth":
            vals=fj[:,2]-22*fj[:,1];fn=lambda q:(lambda v:v[2]-22*v[1])(therm(q))
        else:vals=2*fj[:,0]+fj[:,1];fn=lambda q:(lambda v:2*v[0]+v[1])(therm(q))
        return [np.exp(brentq(lambda z:fn(np.exp(z)),np.log(grid[i]),np.log(grid[i+1]),xtol=5e-15))
                for i in np.where(vals[1:]*vals[:-1]<0)[0]]
    fifth=[case(h,"D²F−22 DF=0") for h in solve("fifth")]
    zero=[case(h,"2F+DF=0") for h in solve("zero")]
    levels={}
    for n in range(2,15):
        v=fj[:,2]+(3-n*n)*fj[:,1];rows=[]
        for i in np.where(v[1:]*v[:-1]<0)[0]:
            def eq(q):
                j=therm(q)
                return j[2]+(3-n*n)*j[1]
            h=np.exp(brentq(lambda l:eq(np.exp(l)),np.log(grid[i]),np.log(grid[i+1]),xtol=5e-15))
            rec=case(h,"linear frequency "+str(n))
            if rec["negative_compact_vacuum"]:rows.append(rec)
        levels[str(n)]=rows
    # An exactly finite, fixed-mass one-loop theory. These primary roots were
    # obtained without a cosmic-density target or any tuning of the spectrum.
    closest=min([dict(n=int(n),**r) for n,rows in levels.items() for r in rows],key=lambda x:abs(x["source_eV4"]))
    # Only now compare with the already measured reference.
    ref=read("results","holonomy-response")["reference_eV4"]
    hinferred=(3*ref/abs(C8))**.125
    f,d,dd,rest=therm(hinferred)
    eff=contact(hinferred)
    rows=[]
    for h in [.1,.19,1,10,hinferred,1e4,1e6]:
        f,d,dd,r=therm(h)
        rows.append(dict(h_eV=h,stationarity_at_zero=(2*f+d)*h**4,operator_residual=r*h**4,
                 massless_quartic=f*h**4,weak_F=contact(h)["value"],isolated_photon_eighth=C8*h**8))
    nearest_pos=min([r for r in fifth if r["negative_compact_vacuum"] and r["source_eV4"]>0],key=lambda x:x["source_eV4"])
    result=dict(fifth=fifth,zero_density=zero,frequency_levels=levels,closest_registered_levels=closest,
                closest_over_reference=closest["source_eV4"]/ref,lowest_positive_fifth_ratio=nearest_pos["source_eV4"]/ref,
                illustrative_radii=rows,photon_inverted_h_eV=hinferred,reference_eV4=ref,
                hierarchy=dict(free_over_reference=(therm(hinferred)[3]*hinferred**4)/ref,weak_over_reference=eff["value"]/ref,
                               photon_over_reference=C8*hinferred**8/ref),
                scope="One-loop thermodynamic integral for all declared massive species plus additive external source. All roots found on an explicit logarithmic mesh within 0.0001 eV to 5 MeV. The separate interval artifact rigorously covers its stated windows. h inferred from the photon term is a diagnostic only.")
    save("roots",result)
    print("FIFTH",[(r["h_eV"],r["source_eV4"],r["negative_compact_vacuum"]) for r in fifth],flush=True)
    print("ZERO",[(r["h_eV"],r["omega_squared"]) for r in zero],"CLOSEST",closest,result["closest_over_reference"],"HIERARCHY",result["hierarchy"],flush=True)


if __name__=="__main__":main()
