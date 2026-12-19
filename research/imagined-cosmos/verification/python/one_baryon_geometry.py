"""Minimum joint-clock response for canonical baryons on the released Planck geometry chains."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from causal_past import History
from matter_boundary_planck import RADIATION, quantiles, tail_blocks, transform
from one_baryon_sky import density_required


def report(data, equivalent_baryons):
    chain,w,b,c=data[:,:4].T
    minimum_alpha=1-equivalent_baryons
    required_cold=-minimum_alpha*b/c
    def quant(v):
        bounds=quantiles(v,w,[.025,.5,.975])
        return {"equal_tail_95":[float(bounds[0]),float(bounds[2])],"median":float(bounds[1]),
                "range_in_retained_draws":[float(min(v)),float(max(v))]}
    # Pointwise: alpha >= minimum_alpha whenever the independent cold coefficient is nonnegative.
    return {"minimum_alpha_given_nonnegative_cold":quant(minimum_alpha),
            "required_cold_if_alpha_zero":quant(required_cold),
            "alpha_zero_allows_nonnegative_cold":tail_blocks(required_cold,w,chain,0),
            "members_per_chain_allowing_alpha_zero":{str(int(i)):int(np.sum(required_cold[chain==i]>=0))
                                                      for i in np.unique(chain)}}


def main(folder, dest):
    manifest=json.loads((folder/"provenance.json").read_text())
    out={}
    for group,info in manifest["datasets"].items():
        p=folder/(group+".txt.gz")
        assert sha256(p.read_bytes()).hexdigest()==info["selected_columns_sha256"]
        data=np.loadtxt(p)
        assert np.all(data[:,1:4]>0) and len(data)==sum(x["rows"] for x in info["members"])
        result={"source_sha256":info["selected_columns_sha256"],"rows":len(data),
                "sum_of_weights":float(np.sum(data[:,1])),"prescriptions":{}}
        for geometry,kernel in (("leading","published"),("direct","explicit_face")):
            a=transform(data,513,kernel)
            b=transform(data,257,kernel)
            error=float(np.max(abs(a[:,:4]-b[:,:4])))
            controls=[]
            for i in np.linspace(0,len(a)-1,9,dtype=int):
                row=data[i]
                h2=(row[5]/100)**2
                history=History(row[8],RADIATION,-row[4]*h2,row[6]*h2)
                delta=abs(density_required(history,geometry)/row[2]-a[i,0])
                controls.append([int(i),float(delta)])
            assert max(x[1] for x in controls)<3e-6 and error<3e-5
            modes={name:report(data,a[:,j]) for j,name in enumerate(
                ("simple_dust_radiation","thermal_background_only","thermal_pressure_only","thermal_worldlines"))}
            result["prescriptions"][geometry]={"primary":"thermal_pressure_only","neutrino_assumptions":modes,
                                               "max_absolute_257_vs_513":error,"independent_dust_controls":controls}
            mainrow=modes["thermal_pressure_only"]
            print(group,geometry,len(data),json.dumps(mainrow),flush=True)
        out[group]=result
    final={"source":"Planck 2018 VI public nonflat chains, with and without legacy BAO. Previously inspected geometries, independent of microscopic calibration; a posterior transformation within the stated model, not model odds.",
           "assumptions":"homogeneous comoving pressureless baryons and cold matter with constant coefficients; mapped at a=1",
           "bound":"alpha_b >= 1 - zeta_effective (for zeta_c >= 0); no chosen prior on alpha or cold response",
           "datasets":out}
    dest.write_text(json.dumps(final,sort_keys=True,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
