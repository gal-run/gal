"""Sharp occupation bound at fixed comoving relativistic energy and beta mass.
The independent linear programs use exact cell integrals and a common fixed energy.
"""
import numpy as np
from scipy.optimize import linprog
from neutrino_relic import INPUT,T0,C,Relic,radiation_pressure,energy_reference,result

def spectral_dual(mass,rho):
    quartic=C*np.sum(mass**4)
    lam=(quartic/(4*rho))**.25
    pf=mass/lam
    number=C*pf**3/3
    energy=C*sum(pf**4)/4
    upper=lam*rho+quartic/(12*lam**3)
    lower=number@mass
    assert abs(energy/rho-1)<1e-13 and abs(lower/upper-1)<1e-13
    return upper,pf

def independent(m,E,N):
    # Bounded linear program on piecewise-constant occupancies. No threshold structure imposed.
    bound,pf=spectral_dual(m,E)
    knots=np.linspace(0,1.35*max(pf),N+1)
    number=C*np.diff(knots**3)/3
    energy=C*np.diff(knots**4)/4
    objective=-np.kron(m,number)/bound
    A=np.tile(energy,len(m))[None,:]/E
    sol=linprog(objective,A_eq=A,b_eq=[1.],bounds=(0,1),method="highs",
                options=dict(dual_feasibility_tolerance=1e-9,primal_feasibility_tolerance=1e-9))
    assert sol.success
    return -sol.fun

def main():
    s13=(1-np.sqrt(1-INPUT["sin2_2theta13"]))/2;s12=INPUT["sin2_theta12"]
    w=np.array([(1-s12)*(1-s13),s12*(1-s13),s13]);rho1=3*radiation_pressure(T0,1);R=energy_reference()
    shapes=[];B=INPUT["beta_limit_eV"]
    for raw in [[1,.7,2],[.4,1,0],[0,0,1],[2,2,2]]:
        m=np.array(raw,dtype=float);m*=B/np.sqrt(w@(m*m))
        limit,pf=spectral_dual(m,3*rho1)
        coarse=independent(m,3*rho1,80);fine=independent(m,3*rho1,500)
        assert .99998<fine<=1+1e-9
        shapes.append(dict(endpoint=m.tolist(),fermi_momenta=pf.tolist(),limit_eV4=limit,
                           LP_fraction_80=coarse,LP_fraction_500=fine))
    rows=[]
    for N in [2.5,3.,3.044,3.5,4.,6.,10.]:
        scale=(4*N*rho1)**.75*C**.25/(3*np.sqrt(min(w)))
        rows.append(dict(relativistic_species_equivalent=N,empty_beta_required_eV=R/scale,
                         max_pressure_fraction_at_045_eV=B*scale/R,minimum_excess_fraction=max(0,1-B*scale/R)))
    Nmin=3*(rows[1]["empty_beta_required_eV"]/B)**(4/3)
    out=dict(rows=rows,fixed_mass_tests=shapes,energy_unit_one_species_eV4=rho1,
             minimum_relativistic_species_equivalent_at_045_eV=Nmin,
             max_thermal_number_for_comparison=Relic(0.).n,
             assumptions="Bound uses comoving momentum and per-state Pauli occupation, fixed total comoving relativistic energy, three active species with shared fixed endpoint flavour weights. It bounds the mass-weighted number exactly and gives a conservative pressure ceiling.")
    result("pauli",out);print("PAULI",rows[1],rows[4],Nmin,[r["LP_fraction_500"] for r in shapes])
if __name__=="__main__":main()
