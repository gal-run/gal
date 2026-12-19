"""Competing spin structure and the minimal missing periodic light field at a specified four-dimensional density."""
import json
import numpy as np
from scipy.optimize import brentq
from phase_matrix import V,reference
from weak_circle import B0,HBARC_UM_EV,bessel,critical,thermal
from weak_heavy import save


def main():
    cases=json.loads((V/"results/weak-texture.json").read_text())
    masses=np.array(cases["masses_eV"]+cases["cases"]["electron_yukawa"]["sterile_masses_eV"])
    ref=reference()
    massless=[]
    for dof in range(5):
        res=critical(np.r_[masses,0.],np.r_[[2]*6,dof])
        massless.append(dict(extra_periodic_degrees=dof,threshold_over_reference=res["rho_crit_eV4"]/ref))
    assert [r["threshold_over_reference"]<=1 for r in massless]==[False,False,False,False,True]
    def threshold(x,recheck=False):return critical(np.r_[masses,x],np.r_[[2]*6,4],recheck)
    bound=brentq(lambda mu:threshold(mu)["rho_crit_eV4"]/ref-1,0,.03,xtol=2e-15)
    edge=threshold(bound,True)
    assert abs(edge["rho_crit_eV4"]/ref-1)<1e-9
    # With antiperiodic fermions B_AP(y) = B(2y)/8-B(y), strictly negative.
    # The independent Fermi-Dirac thermal kernel gives the same sign and number.
    from scipy.integrate import quad
    def fermi(y):
        return -quad(lambda z:z*z*np.log1p(np.exp(-np.hypot(z,y))),0,np.inf,epsabs=1e-14)[0]/(2*np.pi**2)
    sampled=[]
    for L in (.5,2.,5.,10.,30.,70.):
        y=L*masses
        apt=np.array([bessel(2*v)[0]/8-bessel(v)[0] for v in y])
        alt=np.array([fermi(v) for v in y])
        assert max(abs(apt-alt))<1e-12
        sampled.append(dict(L_in_inverse_eV=L,circumference_um=L*HBARC_UM_EV,
                    boundary_AP_total_over_reference=1+(-4*B0+2*sum(apt))/L**4/ref))
    curve=[[float(x),float(threshold(x)["rho_crit_eV4"]/ref)] for x in np.geomspace(0.00015,0.006,29)]
    save("light",dict(extra_mass_curve=curve,massless_cases=massless,largest_extra_Dirac_mass_eV=float(bound),
        critical_circumference_um=edge["circumference_um"],antiperiodic=sampled,
        inference="The additional field is a hypothetical periodic vacuum degree of freedom. Its cosmic abundance and interaction rate have not been assumed."))
    print("LIGHT",massless,bound,edge["circumference_um"],sampled[3],flush=True)


if __name__=="__main__":
    main()
