"""Six signed mass eigenstates folded through the mass-dependent 136Xe chi-EFT response, JHEP 09 (2024) 201."""
from functools import lru_cache
from dataclasses import dataclass
import json
import mpmath as mp
import numpy as np
from phase_matrix import V, Phase
from weak_heavy import save
X=json.loads((V/"inputs/weak-xenon.json").read_text())
mp.mp.dps=60
P={k:mp.mpf(str(v)) for k,v in X["constants"].items()}
states=[tuple(map(mp.mpf,row)) for row in X["states"]]
RA=P["radius_fm_prefactor"]*mp.root(136,3)/P["hbarc_MeV_fm"]
electron=P["me_MeV"]+P["Q_MeV"]/2


def f(m,E,mu):
    if not m:return -2*E*(1+mp.log(mu/(2*E)))
    if m>E:
        y=mp.sqrt(m*m-E*E)
        return -2*(E*(1+mp.log(mu/m))+y*mp.atan(y/E))
    y=mp.sqrt(E*E-m*m)
    return -2*(E*(1+mp.log(mu/m))-y*mp.log((E+y)/m))


@lru_cache(maxsize=None)
def soft_difference_integral(light,heavy,E):
    def kernel(k):
        w=mp.sqrt(k*k+light*light);W=mp.sqrt(k*k+heavy*heavy)
        return k*k*(heavy**2-light**2)*(1+E/(w+W))/(w*(w+E)*W*(W+E))
    return 2*mp.quad(kernel,sorted(set([0,light,heavy,E,mp.inf])))


def qcd(m):
    def al(x,n):return 2*mp.pi/((11-mp.mpf(2)*n/3)*mp.log(x/P[f"Lam{n}_MeV"]))
    out=mp.mpf(1);bot=P["bottom_MeV"];top=P["top_MeV"]
    for n,a,b,num,den in [(4,P["mu0_MeV"],min(m,bot),6,25),(5,bot,min(m,top),6,23),(6,top,m,2,7)]:
        if b>a:out*=(al(b,n)/al(a,n))**(mp.mpf(num)/den)
    return out


def parts(m,soft_scale=1):
    A=P["gA"];mpi=P["mpi_MeV"];mu=mpi*soft_scale
    if m>=P["mu0_MeV"]:
        gnn=(1+3*A*A)/4
        v=mp.mpf(5)/6*P["g1pipi"]*(P["MGTsdPP"]+P["MTsdPP"])+P["g1piN"]*(P["MGTsdAP"]+P["MTsdAP"])-2*gnn/A**2*P["MFsd"]
        return [0,0,0,-2*qcd(m)*mpi**2/m**2*v]
    M=P["Mzero"]/(1+m/P["ma_MeV"]+(m/P["mb_MeV"])**2)
    pot=-M
    us=0
    if m<100:
        pot-=m*P["Mzero"]/P["ma_MeV"]
        us=-RA/mp.pi*sum(u*v*f(m,E+electron,mu) for E,u,v in states)
    g=P["gnu_fm2"]/P["hbarc_MeV_fm"]**2
    g*=(1+(m/P["mc_MeV"])**2)/(1+(m/P["mc_MeV"])**2*(m/P["md_MeV"])**2)
    hard=-2*g*mpi**2*P["MFsd"]/A**2
    return [pot,hard,us,0]


def half_life(bound):
    return (P["me_MeV"]*1e6/bound)**2/(P["gA"]**4*P["G01_per_yr"]*P["Vud"]**4)


def main():
    tex=json.loads((V/"results/weak-texture.json").read_text())
    m=Phase("inverted");mass=list(map(lambda z:mp.mpf(str(z)),tex["masses_eV"]))
    w=list(map(lambda z:mp.mpf(str(z)),abs(m.U[0,:])**2))
    response_error=0;out={}
    for label,case in tex["cases"].items():
        d=mp.mpf(str(case["Dirac_mass_eV"]));rows=[]
        for scale in (mp.mpf(".5"),mp.mpf(1),mp.mpf(2)):
            weights=[];individual=[]
            for mix,z in zip(w,mass):
                h=d**2/z;L=z/1e6;H=h/1e6
                left=parts(L,scale);right=parts(H,scale)
                diff=[a-b for a,b in zip(left,right)]
                weights.append(abs(mix*z*h/(h+z)*sum(diff)))
                if scale==1 and H<100:
                    # An independent convergent continuum integral for representative lowest, middle and highest nuclear states.
                    for row in (states[0],states[30],states[-1]):
                        E=row[0]+electron
                        q=soft_difference_integral(L,H,E)
                        analytic=f(L,E,P["mpi_MeV"])-f(H,E,P["mpi_MeV"])
                        response_error=max(response_error,float(abs(q/analytic-1)))
                    dsoft=-RA/mp.pi*sum(u*v*(f(L,E+electron,2*P["mpi_MeV"])-f(H,E+electron,2*P["mpi_MeV"])) for E,u,v in states)
                    assert abs(dsoft-diff[2])<mp.mpf("1e-50")
                individual.append(dict(light_eV=float(z),heavy_eV=float(h),dimensionless_response_difference=list(map(float,diff))))
            amin=max(0,2*max(weights)-sum(weights));amax=sum(weights)
            assert amin>0
            fast=half_life(amax);slow=half_life(amin)
            rows.append(dict(ultrasoft_scale_over_mpi=float(scale),response_weighted_mass_eV=list(map(float,[amin,amax])),
               half_life_envelope_years=[float(fast),float(slow)],
               uniform_amplitude_factor_for_all_phase_exclusion=float(mp.sqrt(slow/P["KamLAND_Zen_T90_yr"])),
               any_phase_survives=bool(slow>=P["KamLAND_Zen_T90_yr"]),all_phases_survive=bool(fast>=P["KamLAND_Zen_T90_yr"]),pairs=individual))
        out[label]=rows
        print("XENON",label,rows[1]["half_life_envelope_years"],rows[1]["uniform_amplitude_factor_for_all_phase_exclusion"],rows[1]["all_phases_survive"],rows[1]["any_phase_survives"],flush=True)
    slope=RA*sum(u*v for _,u,v in states)
    assert abs(1/slope-58)<2 and response_error<1e-40
    save("xenon",dict(cases=out,KZ_T90_years=float(P["KamLAND_Zen_T90_yr"]),linear_slope_inverse_MeV=float(1/slope),
         max_relative_loop_identity_error=response_error,chiEFT_components=["potential","hard","ultrasoft","dimension nine"],
         zero_mass_parts=list(map(float,parts(0))),qcd_running_at_100GeV=float(qcd(100_000)),qcd_running_at_1TeV=float(qcd(1_000_000)),
         calibration="Central published shell model, choice of unknown couplings and equal electron energies. Nuclear responses are theoretical. Varying the subtraction scale is a diagnostic, not a confidence interval."))


if __name__=="__main__":
    main()
