"""Independent inclusive pion-decay comparison at the laboratory phase of the six-state texture."""
import json
import numpy as np
from phase_matrix import mixing
from holonomy_circle import V,DATA,save


def phase_factor(ml,mn,mp):
    if mn+ml>=mp:return 0.
    a=(ml/mp)**2;b=(mn/mp)**2
    lam=(1-(np.sqrt(a)+np.sqrt(b))**2)*(1-(np.sqrt(a)-np.sqrt(b))**2)
    return np.sqrt(lam)*(a+b-(a-b)**2)


def trace_factor(ml,mn,mp):
    if mn+ml>=mp:return 0.
    i2=np.eye(2);z=np.zeros((2,2));eye=np.eye(4)
    g=[np.diag([1.,1.,-1.,-1.])]
    for pauli in (np.array([[0,1],[1,0]]),np.array([[0,-1j],[1j,0]]),np.diag([1,-1])):
        g.append(np.block([[z,pauli],[-pauli,z]]))
    g5=1j*g[0]@g[1]@g[2]@g[3]
    e=(mp*mp+ml*ml-mn*mn)/(2*mp);en=mp-e
    p=np.sqrt((mp**2-(ml+mn)**2)*(mp**2-(ml-mn)**2))/(2*mp)
    Gn=en*g[0]+p*g[3]+mn*eye
    Gl=e*g[0]-p*g[3]-ml*eye
    current=mp*g[0]@(eye-g5)
    trace=np.trace(Gn@current@Gl@g[0]@current.conj().T@g[0]).real
    return (2*p/mp)*trace/(4*mp**4)


def main():
    source=json.loads((V/"results/weak-texture.json").read_text())
    mass=np.array(source["masses_eV"])
    pmns=np.abs(mixing("inverted")[0])**2
    mp=DATA["pion_charged_MeV"];leptons=[DATA["electron_MeV"],DATA["muon_MeV"]]
    cases={}
    for key,benchmark in source["cases"].items():
        H=np.array(benchmark["sterile_masses_eV"])
        d=benchmark["Dirac_mass_eV"]
        s=mass/(mass+H)
        w=np.c_[pmns*(1-s),pmns*s]
        masses=np.r_[mass,H]
        assert np.allclose(w.sum(axis=1),1)
        assert np.allclose(w@masses**2,d**2,rtol=2e-12)
        rows=[]
        for f,ml in enumerate(leptons):
            kin=np.array([phase_factor(ml,mn/1e6,mp) for mn in masses])/phase_factor(ml,0,mp)
            direct=np.array([trace_factor(ml,mn/1e6,mp) for mn in masses])/trace_factor(ml,0,mp)
            assert np.allclose(kin,direct,rtol=1e-10,atol=4e-11)
            E0=(mp*mp+ml*ml)/(2*mp)
            rows.append(dict(rate_over_massless=float(w[f]@kin),heavy_fractions_of_standard_rate=(w[f,3:]*kin[3:]).tolist(),
                energy_shifts_MeV=(H**2/(2e12*mp)).tolist() if np.all(H/1e6+ml<mp) else None,
                ordinary_total_energy_MeV=E0))
        r=rows[0]["rate_over_massless"]/rows[1]["rate_over_massless"]
        cases[key]=dict(line_masses_MeV=(H/1e6).tolist(),flavour_mixing_squared_heavy=w[:,3:].tolist(),pion_channels=rows,
                        rate_multiplier=r,shift_ppm=(r-1)*1e6)
    # The experimental values enter only after the production rates have been computed.
    obs=json.loads((V/"inputs/holonomy-pion-inputs.json").read_text())
    k=cases["one_keV"];delta=k["rate_multiplier"]-1
    sigma_exp=np.hypot(obs["stat"],obs["syst"])
    error=np.hypot(sigma_exp,obs["SM_sigma"])
    predicted=obs["SM_R"]*k["rate_multiplier"]
    electron=k["pion_channels"][0];line=np.array(electron["energy_shifts_MeV"])
    assert all(electron["ordinary_total_energy_MeV"]-line>obs["cut_MeV"])
    width=obs["detector_reference_MeV"]*obs["calorimeter_relative_FWHM_at_70_MeV"]
    comp=dict(SM_R=obs["SM_R"],measured=obs["PIENU_R"],central_prediction=predicted,experimental_sigma=sigma_exp,
              SM_pull=(obs["PIENU_R"]-obs["SM_R"])/error,candidate_pull=(obs["PIENU_R"]-predicted)/error,
              separation_sigma=abs(delta)*obs["SM_R"]/error,three_sigma_total_relative_precision_ppm=abs(delta)*1e6/3,
              experimental_relative_error_ppm=sigma_exp/obs["SM_R"]*1e6,theory_relative_error_ppm=obs["SM_sigma"]/obs["SM_R"]*1e6,
              line_displacements_over_FWHM=(line/width).tolist(),FWHM_MeV=width,
              full_heavy_electron_rate_ppm=sum(electron["heavy_fractions_of_standard_rate"])*1e6)
    print("PION",k["shift_ppm"],line,comp,flush=True)
    save("pion",dict(cases=cases,comparison=comp,
       caveats="Inclusive two-body exact production multiplied by the SM radiative ratio. Mass-dependent new radiative and detector-tail corrections would matter for a ppm target. All heavy e-lines sit inside the unresolved high-energy group. The current comparison uses the published inclusive measurement, not an event-level recast of the PIENU or Borexino detectors. Majorana charge conjugation gives the CP-conjugate rate for pi-minus; no factor of two is inserted into pi-plus production."))
if __name__=="__main__":main()
