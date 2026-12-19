"""Map the exact stable support to laboratory observables and finite growth rates."""
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from neutrino_relic import (INPUT, T0, Relic, beta_mass, directions, drift_ellipsoid,
                             energy_reference, masses, radiation_pressure, result, support)

def interval(m,T=T0):
    s,b = drift_ellipsoid(m,T)
    return {k:support(s,b,l).tolist() for k,l in directions(m).items()}

def finite_support(m,scale,rate):
    species = [Relic(z) for z in m]
    b = np.array([r.b for r in species])
    l = directions(m)["heavy_dln_dln_a"]
    def upper(logk):
        k = np.exp(logk)
        s = np.array([r.dynamic_s(rate/k) for r in species])
        return support(s,b,l,1+(k*k+rate*rate)/scale**2)[1]
    sol = minimize_scalar(upper,bounds=(np.log(1.),np.log(scale*1e4+1e4)),method="bounded")
    return dict(m_min_over_H=scale, gamma_over_H=rate, k_over_H=float(np.exp(sol.x)),
                necessary_upper=float(sol.fun))

def main():
    rows=[]
    for ordering in ["normal","inverted"]:
        for light in INPUT["lightest_grid_eV"]:
            m = masses(light,ordering)
            rows.append(dict(ordering=ordering,lightest=light,masses=m.tolist(),beta=beta_mass(m),bounds=interval(m)))
    limits={o:brentq(lambda x:beta_mass(masses(x,o))-INPUT["beta_limit_eV"],0,.45)
            for o in ["normal","inverted"]}
    m = masses(.001,"normal")
    ref = interval(m)["heavy_dln_dln_a"][1]
    variation={}
    for label,delta in [("T",INPUT["photon_T_error_K"]/INPUT["photon_T_K"]),
                        ("solar",INPUT["solar_error_eV2"]),("atmospheric",INPUT["atmospheric_error_eV2"])]:
        vals=[]
        for sign in [-1,1]:
            solar=INPUT["solar_dmsq_eV2"]+(sign*delta if label=="solar" else 0)
            atmos=INPUT["atmospheric_32_eV2"]["normal"]+(sign*delta if label=="atmospheric" else 0)
            t=T0*(1+sign*delta) if label=="T" else T0
            vals.append(interval(masses(.001,"normal",solar,atmos),t)["heavy_dln_dln_a"][1]/ref-1)
        variation[label]=vals
    R=radiation_pressure(T0)
    finite=[finite_support(m,scale,g) for scale in [10.,100.,1000.,10000.,1e6] for g in [1.,10.]]
    payload=dict(T_eV=T0, radiation_pressure_eV4=R,reference_rho_eV4=energy_reference(),
                 budget_fraction=R/energy_reference(),ideal_relic=True,rows=rows,
                 beta_90pct_lightest_max=limits,one_at_a_time_input_fractional_changes=variation,
                 finite=finite, finite_meaning="Upper support minimized over single-k necessary ellipsoids. Joint support may be smaller.")
    assert all(min(r["bounds"]["heavy_dln_dln_a"])<0<max(r["bounds"]["heavy_dln_dln_a"]) for r in rows)
    result("laboratory",payload)
    print("LAB",R,energy_reference(),R/energy_reference(),interval(m),finite)
if __name__=="__main__":
    main()
