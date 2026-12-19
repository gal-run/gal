"""Recover the relative barrier from the direction of the scalar coupling and test a competing lab channel."""
import json
from functools import lru_cache
import mpmath as mp
import numpy as np
from phase_matrix import Phase, V
from weak_heavy import save
from weak_texture import orientation, amplitude, radial


def normalized_projector(t, roots):
    a,b,c,d=orientation(t,roots)
    weights=[]
    for i,z in enumerate(roots):
        pp=mp.fprod(z-v for j,v in enumerate(roots) if j!=i)
        weights.append(((z-a)*z-b)/pp)
    assert min(weights)>=0 and abs(sum(weights)-1)<mp.mpf("1e-75")
    recovered=sum(z*w for z,w in zip(roots,weights))
    assert abs(recovered-d)<mp.mpf("1e-75")
    return weights


def main():
    mp.mp.dps=95
    data=json.loads((V/"results/weak-texture.json").read_text())
    m=Phase("inverted")
    masses=list(map(lambda z:mp.mpf(str(z)),data["masses_eV"]))
    obs=list(map(lambda q:mp.mpf(str(q)),abs(m.U[0,:])**2))
    out={}
    for label,case in data["cases"].items():
        D=mp.mpf(str(case["Dirac_mass_eV"]));H=[D**2/z for z in masses]
        scale=max(H);ss=sorted((h-z)/scale for h,z in zip(H,masses))
        eig=[-ss[2],ss[0],ss[1]]
        response=[]
        for target in case["matched_orientations"]:
            t=mp.mpf(target["t"])
            if t>mp.mpf(".5"):t=1-mp.mpf(target["one_minus_t"])
            weights=normalized_projector(t,eig)
            i=max(range(3),key=lambda j:weights[j])
            ratios=[mp.sqrt(w/weights[i]) for j,w in enumerate(weights) if j!=i]
            # The vector (sqrt(w_i)) fixes the rank-one field coupling up to signs and its total magnitude.
            t2=(sum(x*w for x,w in zip(eig,weights))-eig[1])/(eig[2]-eig[1])
            assert abs(t2-t)<mp.mpf("1e-72")
            delta=max(ratios)
            response.append(dict(t=target["t"],one_minus_t=target["one_minus_t"],dominant_eigen_index=i,
                weights=[mp.nstr(x,22) for x in weights],offdiagonal_to_dominant_amplitude=[mp.nstr(x,22) for x in ratios],
                one_sigma_3sigma_vs_exact_alignment=mp.nstr(delta/3,22),
                n_sigma_convention="known zero versus the predicted ratio; absolute error on the largest off-diagonal/diagonal amplitude"))
        # Nuclear momentum is an illustrative spacelike momentum. No nuclear likelihood is defined by this diagnostic.
        probes=[]
        for Q in (50e6,100e6,200e6):
            q=mp.mpf(str(Q))**2
            factors=[h*(h-z)*q/((q+z*z)*(q+h*h)) for z,h in zip(masses,H)]
            w=[a*z*k for a,z,k in zip(obs,masses,factors)]
            probes.append(dict(Q_MeV=Q/1e6,all_phases_envelope_eV=[float(max(0,2*max(w)-sum(w))),float(sum(w))],
                               individual_suppression=[float(k) for k in factors]))
        out[label]=dict(projector=response,ideal_spacelike_kernel=probes)
        print("PROJECTOR",label,[v["one_sigma_3sigma_vs_exact_alignment"] for v in response],probes[1],flush=True)
    save("projector",dict(cases=out,kernel="light and heavy exchange with their measured-state admixtures and opposite intrinsic type-I signs",
         interpretation="Unmeasured scalar coupling ratios; common to any f. Electron phases vary freely in nuclear-kernel envelopes. Momentum-dependent exchange requires a nuclear response for a half-life."))


if __name__=="__main__":
    main()
