"""Test the Euler-operator resonance identity against exact and microscopic compact pressures."""
from math import pi,sqrt
import numpy as np
from mpmath import mp
from scipy.optimize import brentq
from solar_counts import load_json,write_result
from solar_cone import Fjet
mp.dps=70


def main():
    controls=[]
    for ap,bp in [("1","2"),("0.003","17"),("120","0.002")]:
        a,b=map(mp.mpf,(ap,bp));h=mp.sqrt(3*a/(4*b))
        V=lambda x:-(a*(h*mp.exp(x/mp.sqrt(2)))**6)+b*(h*mp.exp(x/mp.sqrt(2)))**8
        w2=1+mp.diff(V,0,2)/abs(V(0));g=mp.diff(V,0,3)/abs(V(0))
        assert abs(w2-25)<mp.mpf("1e-60") and abs(g-168*mp.sqrt(2))<mp.mpf("1e-57")
        controls.append(dict(a=ap,b=bp,h=float(h),omega2=float(w2),cubic=float(g)))
    tests=[]
    for t in [-.05,-.01,.001,.07]:
        # a=b=1 in the synthetic test. Solve the fifth mode directly eliminating rho.
        f=lambda h,k:-4**k*h**4+6**k*h**6+t*8**k*h**8
        h=brentq(lambda h:f(h,2)-22*f(h,1),.6,1.1)
        rho=-f(h,0)-f(h,1)/2;prediction=-t*h**8/3
        assert abs(rho-prediction)<2e-12,(rho,prediction)
        tests.append(dict(eighth_coefficient=t,h=h,rho=rho,predicted=prediction))
    c=load_json("results","solar-cone");h=c["zero_density_stationary"]["h_MeV"]
    f,d,dd=[Fjet(h,k) for k in range(3)]
    residual=dd-10*d+24*f
    assert abs(residual/d-(c["linear"]["omega"]**2-25))<1e-10
    ref=c["reference_eV4"]
    alpha=1/137.035999177
    me=load_json("inputs","solar-inputs")["electron_MeV"]*1e6
    c8=-22*pi**4*alpha**2/(3**5*5**3*me**4)
    parent=1/load_json("results","holonomy-circle")["cases"]["one_keV"]["Lf"]
    comparison=-c8*parent**8/3
    hypothetical=(3*ref/(-c8))**.125
    out=dict(two_powers=controls,eighth_power=tests,actual_residual_MeV4=residual,actual_gap_squared=residual/d,
        fifth_order_quadratic_residue=-pi*(168*sqrt(2))/(4*5**3),electron_photon_gas_C8_eVminus4=c8,
        parent_h_eV=parent,parent_eighth_term_only_density_eV4=comparison,parent_eighth_over_reference=comparison/ref,
        inverse_length_eV_required_by_eighth_term_only=hypothetical,reference_eV4=ref,
        source="G. Barton, Annals of Physics 205, 49 (1991), eq. (1.1) and pressure correction 3 delta-kappa/2. A periodic photon gas at h << m_e inherits the bulk free energy; the phase of a wrapping electron contributes terms exponentially small in m_e/h.",
        scope="The photon contribution in isolation is a known eighth-power term. An independent negative fourth-power and stabilizing sixth-power sector would be required for the toy vacuum. Massive neutrinos and other thresholds enter the full residual; the inverse length inferred by equating one term to the measured density is diagnostic only.")
    write_result("solar-scaling",out)
    print("SCALING",residual,residual/d,comparison,comparison/ref,hypothetical,out["fifth_order_quadratic_residue"],flush=True)


if __name__=="__main__":main()
