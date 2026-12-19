"""Prespecified shorter observation times and a static circular-mode calculation."""
import json
from math import sqrt
from pathlib import Path
import sys

import mpmath as mp
from cold_charge_field import native


def exact_checks():
    mp.mp.dps=70
    def closed(x):
        return 1-9/x**2+9*mp.sin(x)**2/x**4
    def integrated(x):
        return 12*mp.quad(lambda t:(1-t)**2*(t-3*mp.sin(2*x*t)/(2*x)),[0,1])
    xs=list(map(mp.mpf,["0.003","0.3","1","2","2.7","3","4","8","15"]))
    errors=[abs(closed(x)-integrated(x)) for x in xs]
    root=mp.findroot(closed,(2,3))
    def direct(x,a):
        def shell(t):
            X=mp.cos(x*a*t)+1j*a**-3*mp.sin(x*a*t)
            return (1-t)**2*mp.im(mp.log(X/mp.exp(1j*x*t)))
        return 12*mp.quad(shell,[0,1])/x
    err=abs(mp.diff(lambda a:direct(mp.mpf("2.7"),a),1)-closed(mp.mpf("2.7")))
    assert max(errors)<mp.mpf("1e-55") and err<mp.mpf("1e-55") and 2<root<3
    return {"static_root_mass_radians":float(root),"root_divided_by_full_period":float(root/(2*mp.pi)),
            "static_shell_quadrature_error":float(max(errors)),"direct_static_phase_error":float(err),
            "closed_values":[[float(x),float(closed(x))] for x in xs]}


def main(inputs,binary,target):
    c=json.loads(inputs.read_text())["background"];cut=.35;theta=[.3,1.,2.,2.7,3.,4.,8.];rows=[]
    for l in c["vacua"]:
        h=sqrt(c["radiation"]/cut**4+(c["cold"]+c["baryons"])/cut**3-c["curvature"]/cut**2+l)
        for ratio in (36,108):
            m=h*ratio
            for x in theta:
                fine=native(binary,m,0,l,cut,c,2048,True,window=x)
                coarse=native(binary,m,0,l,cut,c,1024,True,window=x)
                keys=["angular_face","face"]
                val=lambda r,k:r[k]/r["world_tangent"]
                err=max(abs(val(fine,k)-val(coarse,k)) for k in keys)
                grad=fine["world_tangent"]
                raw=fine["clock_tangent"]/grad
                assert abs(raw-val(fine,"angular_face"))<3e-7 and err<2e-6
                rows.append({"vacuum":l,"mass_per_initial_H":ratio,"mass":m,"initial_frequency_times_conformal_depth":x,
                             "conformal_depth":fine["depth"],"end_scale":fine["a"],"initial_scale":cut,
                             "net_charge":val(fine,"angular_face"),"inclusive":val(fine,"face"),
                             "mesh_change":err,"dust_reference_gradient":grad})
    info=exact_checks()
    for x in (0.3,8.0):
        group=[r for r in rows if r["initial_frequency_times_conformal_depth"]==x]
        assert all((r["inclusive"]<0 if x==.3 else r["inclusive"]>0) for r in group)
    info.update(cases=rows,count=len(rows),maximum_mesh_change=max(x["mesh_change"] for x in rows))
    target.write_text(json.dumps(info,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("WINDOW",json.dumps({k:v for k,v in info.items() if k not in ("cases","closed_values")}))
    for x in theta:
        print(x,[(round(r['net_charge'],6),round(r['inclusive'],6)) for r in rows if r['initial_frequency_times_conformal_depth']==x])


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
