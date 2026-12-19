"""Compute ACT lensing and low-redshift velocity predictions at fixed, common backgrounds."""
import json
from math import exp
from pathlib import Path
import numpy as np
import camb

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/"inputs/octic-fluid.json").read_text())
LMAX=2998
ZS=[2.,1.48,.698,.38,.067,0.]
KS=np.array([.001,.003,.01,.03,.1])  # physical Mpc^-1

def compute(fit,cs,mnu,nonlinear=True,epsilon=1e-6,refined=False):
    p=camb.CAMBparams()
    p.set_cosmology(H0=fit["H0"],ombh2=fit["omega_b"],omch2=fit["omega_bc"]-fit["omega_b"],
                    mnu=mnu,nnu=3.044,omk=0,tau=CFG["tau"])
    p.InitPower.set_params(As=1e-10*exp(CFG["ln_1e10_As"]),ns=CFG["n_s"])
    frac=fit["octic_fraction_today"]
    if frac:
        de=camb.dark_energy.DarkEnergyFluid()
        de.cs2=cs
        a=np.geomspace(1e-5,1.,3600 if refined else 2400)
        x=frac*a**3
        de.set_w_a_table(a,-1+epsilon+x/(1-x))
        p.DarkEnergy=de
    p.set_for_lmax(LMAX+50,lens_potential_accuracy=1)
    p.set_matter_power(redshifts=ZS,kmax=6.,nonlinear=nonlinear,silent=True)
    p.NonLinear=camb.model.NonLinear_both if nonlinear else camb.model.NonLinear_none
    if nonlinear:p.NonLinearModel.set_params(halofit_version="mead2020")
    if refined:p.set_accuracy(AccuracyBoost=1.22,lAccuracyBoost=1.15,lSampleBoost=1.15)
    r=camb.get_results(p)
    ell=np.arange(LMAX+1)
    raw=r.get_lens_potential_cls(lmax=LMAX,raw_cl=True)[:,0]
    cl=raw*(ell*(ell+1.))**2/4
    regular=r.get_lens_potential_cls(lmax=LMAX,raw_cl=False)[:,0]*np.pi/2
    assert np.max(abs(regular[2:]/cl[2:]-1))<1e-12
    # Nonlinear lensing inserts internal transfer redshifts before the requested
    # matter output. Evaluate each requested redshift and k by name explicitly.
    evolution=r.get_redshift_evolution(KS,ZS,vars=["delta_cdm","Weyl"],lAccuracyBoost=3)
    cdm,weyl=evolution[:,:,0].T,evolution[:,:,1].T
    assert cdm.shape==(len(ZS),len(KS)) and np.all(cdm[-1]>cdm[0])
    return cl,dict(H0=fit["H0"],fraction=frac,sound_squared=cs,neutrino_mass=mnu,
        nonlinear=nonlinear,early_w_offset=epsilon if frac else 0,redshifts=ZS,
        f_sigma8=r.get_fsigma8().tolist(),H_km_s_Mpc=[r.hubble_parameter(z) for z in ZS],
        k_Mpc=KS.tolist(),cdm_transfer=cdm.tolist(),
        weyl_transfer=weyl.tolist(),sigma8_0=r.get_sigma8_0())

def run():
    cases={};arrays={"ell":np.arange(LMAX+1)}
    for label,fit,mnu in (("cal",CFG["calibration"]["octic"],CFG["calibrated_neutrino_mass"]),
                          ("bench",CFG["benchmark"],CFG["benchmark_neutrino_mass"])):
        for i,cs in enumerate(CFG["sound_squared"]):
            key=f"{label}_s{i}"
            arrays[key],cases[key]=compute(fit,cs,mnu)
        lcdm=CFG["calibration"]["constant"] if label=="cal" else {**fit,"octic_fraction_today":0.}
        key=label+"_lambda"
        arrays[key],cases[key]=compute(lcdm,1.,mnu)
    for i in (0,3):
        cs=CFG["sound_squared"][i];fit=CFG["calibration"]["octic"]
        k=f"cal_linear_s{i}"
        arrays[k],cases[k]=compute(fit,cs,.06,nonlinear=False)
        k=f"cal_refined_s{i}"
        arrays[k],cases[k]=compute(fit,cs,.06,epsilon=1e-8,refined=True)
    for label in ("cal","bench"):
        assert all(cases[f"{label}_s{i}"]["H_km_s_Mpc"]==cases[f"{label}_s0"]["H_km_s_Mpc"] for i in (1,2,3))
    np.savez_compressed(ROOT/"results/octic-boltzmann.npz",**arrays)
    return dict(camb_version=camb.__version__,convergence_spectra="dimensionless raw C_L^kappa,kappa",cases=cases)
if __name__=="__main__":print(json.dumps(run(),indent=2))
