"""Work backward from joint geometry and isolate the boundary response."""
import json
from pathlib import Path
import sys

import numpy as np

from causal_past import History, symmetric_derivative
from matter_boundary import clock_tangent, integrate
from matter_boundary_audit import radial
from matter_boundary_planck import quantiles, summarize, transform, weighted_mean


def physical_action_check(history):
    end=integrate(lambda a:1/np.sqrt(history.friedmann(a)),0,1)
    k=history.curvature
    def weights_at(t):
        r=end-t
        s,c,V,_=radial(r,k)
        _,_,_,nu=radial(2*t-end,k)
        return r,s,c,V,nu
    def raw(v):
        h=History(history.matter,history.radiation,k,v)
        clock,_=clock_tangent(h,end)
        def density(t):
            a=clock(t)[0]
            f=h.friedmann(a)
            ap=np.sqrt(f)
            app=(h.matter-2*k*a+4*v*a**3)/2
            r,s,c,V,nu=weights_at(t)
            bulk=(f+a*app+2*k*a*a)*V
            face=a*a*(2*s*c+s*s*nu)-3*a*ap*s*s
            return bulk+face
        return integrate(density,0,end)
    clock,_=clock_tangent(history,end)
    def response(t,mode):
        a,b,_=clock(t)
        r,s,c,V,nu=weights_at(t)
        if mode=="exact":
            w=2*k*V+s*s*nu
        elif mode=="primitive_linear":
            w=k*(r**3/6+t*r*r/2)
        elif mode=="published":
            w=k*(2*r**3/3+t*r*r)
        elif mode=="area":
            w=k*end*r*r/2
        return 2*a*b*w
    d={n:integrate(lambda u:response(u,n),0,end) for n in ("exact","primitive_linear","published","area")}
    finite=symmetric_derivative(raw,history.vacuum,0.0004)
    assert abs((finite-d["exact"])/d["exact"])<3e-6
    assert abs(d["published"]-d["primitive_linear"]-d["area"])<3e-12*abs(d["published"])
    assert d["area"]*k>0
    return {"K":k,"L":history.vacuum,"fixed_T":end,"raw_vacuum_derivative":finite,
            "relative_finite_difference_error":abs(finite/d["exact"]-1),**d}


def main(inputs,folder,destination):
    cfg=json.loads(inputs.read_text())
    results={}
    for path in sorted(folder.glob("*.txt.gz")):
        data=np.loadtxt(path)
        w=data[:,1]
        cids=data[:,0]
        reports={}
        for mode in ("published","explicit_face","explicit_face_plus_area"):
            v=transform(data,513,mode)[:,2]
            reports[mode]=summarize(v,w,cids,full=True)
            if mode=="published":
                dark={}
                for zb in [0.35,0.5,1.0]:
                    needed=(v-zb)*data[:,2]/data[:,3]
                    q=quantiles(needed,w,[.025,.5,.975])
                    dark[str(zb)]={"median":q[1],"equal_tail_95":[q[0],q[2]],
                                   "weight_at_nonnegative_coefficient":weighted_mean(needed>=0,w)}
                reports["compensating_cold_dark_matter_coefficient_at_fixed_baryons"]=dark
        results[path.name.removesuffix(".txt.gz")]=reports
    h=[History(cfg["matter"],cfg["radiation"],b["curvature"],b["vacuum"]) for b in cfg["benchmarks"] if b["curvature"]!=0]
    destination.write_text(json.dumps({"functional_comparison":results,"fixed_vacuum_derivative_checks":[physical_action_check(x) for x in h],
        "statement":"The area term is the exact difference of the two first-order kernels. The added curved-area continuation is an explicit sensitivity, with its physical boundary origin unresolved."},indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
