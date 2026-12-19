"""External flat-cosmology comparison, plateau bounds and independent particle targets."""
from math import sqrt,pi
from flint import arb
from micro_thermal import read,save,GF,SM
from micro_neutrino import osc
from micro_inverse import sectors
from micro_neutrino import masses
import numpy as np


def main():
    lab=read("inputs","micro-local-data");late=osc["comparison_only"];qref=read("results","holonomy-response")["reference_eV4"]
    def density(H,Om):
        return 3*(late["Mbar_eV"]*late["hbar_eVs"]*H/late["Mpc_km"])**2*(1-Om)
    h0,dh=lab["local_H0"],lab["sigma_H0"];om,do=lab["SN_Omega_m"],lab["sigma_Omega_m"]
    cosmic=dict(central=density(h0,om),rectangle_1=[density(h0-dh,om+do),density(h0+dh,om-do)],
                rectangle_3=[density(h0-3*dh,om+3*do),density(h0+3*dh,om-3*do)])
    assert 2e-11<cosmic["rectangle_3"][0]<cosmic["rectangle_3"][1]<3.5e-11
    spin=read("results","micro-spin");bounds=read("results","micro-corners")["sectors"]
    corrected=read("results","micro-thermal")["pressure_cases"][6]
    rows=[];pred=[]
    for o,rs in spin["orderings"].items():
        atm=abs(osc[o]["d32"]);m=masses(o,osc["solar"]["d21"],atm)
        for z in rs:
            for physical in z["massless_fifth"]:
                rho=physical["rho_eV4"];key=o+"_"+z["sector"]
                rr=bounds[key];h=physical["h_eV"]
                low,high=rr["lower"],rr["upper"]
                hmin=sqrt(rho/density(1,0));expectedH=sqrt(rho/density(1,om))
                f,d,dd=sectors(m,np.array(z["spin"]),h)
                w=(4*dd+(sectors(m,np.array(z["spin"]),h*np.exp(1e-4))[2]-sectors(m,np.array(z["spin"]),h*np.exp(-1e-4))[2])/2e-4)
                g=(8*d+6*dd+w)/(np.sqrt(2)*d)
                rows.append(dict(order=o,sector=z["sector"],rho_eV4=rho,rho_over_cmb_reference=rho/qref,
                    density_interval=[low,high],local_density_ratio=rho/cosmic["central"],H0_min_if_positive_matter=hmin,H0_at_SN_central=expectedH,
                    omegaLambda_at_local_H0=rho/density(h0,0),q0_at_local_H0=.5-1.5*rho/density(h0,0),
                    overlaps_local_1sigma_rectangle=(low<=cosmic["rectangle_1"][1] and high>=cosmic["rectangle_1"][0]),
                    overlaps_local_3sigma_rectangle=(low<=cosmic["rectangle_3"][1] and high>=cosmic["rectangle_3"][0]),
                    cubic=g,fixed_density_quadratic_residue=-pi*g/500))
            for fit in z["fitted"]:
                cs=fit["corner_sensitivity"]
                pred.append(dict(order=o,sector=z["sector"],m_beta_eV=fit["m_beta_eV"],
                    sampled_beta=[min(r["m_beta_eV"] for r in cs),max(r["m_beta_eV"] for r in cs)],
                    sampled_mbb=[min(r["light_exchange_mbb_eV"][0] for r in cs),max(r["light_exchange_mbb_eV"][1] for r in cs)],
                    mbb_eV=fit["light_exchange_mbb_eV"],m0_eV=fit["m0_eV"],sum_eV=fit["sum_eV"],
                    second_order=fit["second_order_residue"],turnaround_Gyr=fit["open_patch_comoving_turnaround_Gyr"]))
    # Bound every radius in [1,10^4] eV for the five-boson benchmark spectrum,
    # including the symmetric weak contact. Heavier fields have y>=50.
    Q=arb;b0=Q.pi()**2/90
    BB=8*(-Q(25)).exp()/(Q.pi()**2*(1-(-Q(50)).exp()))
    c=b0-6*Q(".20")**2/24-17*BB
    d=4*c-17*50*BB
    assert c>Q(".09") and d>Q(".30")
    # |S|/h³ <= zeta(3)/π² < .13; |DS|/h³ <=3 zeta(3)/π²<.37.
    # Sum of the three normalized Majorana mixing differences and charged-lepton
    # terms lies comfortably below these envelopes in the full window.
    weak_F=80*GF*1e8;weak_DF=500*GF*1e8
    assert weak_F<1e-12 and weak_DF<1e-12
    out=dict(late_universe=cosmic,fixed_spectra=rows,inverse_targets=pred,
        plateau=dict(C_lower=str(c),DF_over_h4_lower=str(d),weak_F_over_h4_upper=weak_F,weak_DF_over_h4_upper=weak_DF,range_eV=[1,10000]),
        smallest_absolute_normal_beta=min(r["sampled_beta"][0] for r in pred if r["order"]=="normal"),
        smallest_absolute_inverted_beta=min(r["sampled_beta"][0] for r in pred if r["order"]=="inverted"),
        assumptions="Flat GR, matter plus a constant vacuum density. The H0 and SN shape estimates share supernovae; rectangular error ranges are robustness comparisons, not a joint significance. The light-exchange mass range depends on Majorana phases and neglects other double-beta mechanisms. Direct mass limit figures use the published experiments; no reserved observations enter.")
    save("observe",out)
    print("LATE",cosmic,"FIXED",[(r["order"],r["sector"],r["rho_over_cmb_reference"],r["overlaps_local_3sigma_rectangle"]) for r in rows],
        "BETA",out["smallest_absolute_normal_beta"],out["smallest_absolute_inverted_beta"],flush=True)


if __name__=="__main__":main()
