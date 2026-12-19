"""Fixed-density stationarity, vacuum-offset challenge and endpoint mass bound for the log acceleron."""
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from neutrino_kinetic import growth
from neutrino_relic import INPUT,T0,Relic,masses,radiation_pressure,energy_reference,result

def stationary(m,m0,T=T0):
    r=Relic(m,T)
    L=r.J*m*(1+m/m0)
    Mmm=L*(1/m**2-1/(m+m0)**2)+r.Jmm
    return L,Mmm,r

def branch_record(m,m0,otherpress):
    L,M,r=stationary(m,m0)
    u=r.b/M
    C0=L*np.log1p(m0/m)
    q=np.array([[1/np.sqrt(M)]])
    threshold=np.sqrt(max(0,r.s/M-1))
    def rate(logk):
        poles=growth([r],q,np.ones((1,1)),np.exp(logk))
        return poles[0] if poles else 0.
    if threshold>0:
        sol=minimize_scalar(lambda z:-rate(z),bounds=(np.log(threshold*1e-6),np.log(threshold*(1-1e-9))),method="bounded")
        fast=-sol.fun;peak=np.exp(sol.x)
    else: fast=0.;peak=None
    return dict(mass=m,m0=m0,L_eV4=L,Hessian_mass_coordinates_eV2=M,unshifted_V_eV4=C0,
             net_negative_pressure_fraction=(C0-r.P-otherpress)/energy_reference(),stationary_dlnm_dlna=3*u/m,
             static_ratio=r.s/M,upper_unstable_k_over_meff=threshold,peak_growth_over_meff=fast,k_peak_over_meff=peak,
             one_species_adiabatic_sound_squared=(r.K-r.b**2/M)/r.enthalpy)

def endpoint():
    s13=(1-np.sqrt(1-INPUT["sin2_2theta13"]))/2;s12=INPUT["sin2_theta12"]
    w=np.array([(1-s13)*(1-s12),(1-s13)*s12,s13])
    n=Relic(.05).n
    gain=n*np.sqrt(sum(1/w))/np.e
    maximum=INPUT["beta_limit_eV"]*gain;required=energy_reference()/gain
    # Equality in the deliberately generous bound m log(M/m) <= M/e and weighted CS.
    end=INPUT["beta_limit_eV"]/(w*np.sqrt(sum(1/w)))
    witness=n*np.sum(end/np.e*np.log(end/(end/np.e)))
    assert np.isclose(witness/maximum,1,rtol=1e-13)
    m=masses(.001,"normal")
    m0s=[.1,1.,1e3,510998.95,2.435e27]
    samples=[]
    for z in m:
        for x in m0s:
            L,M,r=stationary(z,x)
            for R in [1.01,4.,20.,500.,1e12,1e29]:
                V=L*(np.log1p(x/z)-np.log1p(x/(R*z)))
                cap=r.J*z*np.log(R)
                assert 0<V<=cap*(1+1e-11)
                samples.append(V/cap)
    return dict(electron_flavour_weights=w.tolist(),number_per_eigenstate_eV3=n,
               required_empty_beta_eV=required,pressure_budget_at_045_eV=maximum,
               budget_fraction=maximum/energy_reference(),bound_witness=bool(np.isclose(witness/maximum,1.)),
               verified_ratios=len(samples),max_ratio=max(samples),scope="3 independent stationary mass coordinates or one varying state; a measured endpoint beta mass would be required")
def main():
    rows=[];fed=masses(.001,"normal")
    for i in [0,2]:
        m=fed[i];otherP=sum(Relic(z).P for j,z in enumerate(fed) if j!=i)
        for m0 in [m,1000*m,510998.95,2.435e27]:
            item=branch_record(m,m0,otherP)
            item["eigenstate"]=i+1;rows.append(item)
    heavy=Relic(fed[2]);target=energy_reference()+sum(Relic(z).P for z in fed)
    a=heavy.J*fed[2]
    # Stable evaluation in log space, even when m0/m exceeds float64.
    logratio=brentq(lambda z:a*(1+np.exp(-z))*np.logaddexp(0,z)-target,1e-7,1e5)
    z=rows[-1];kappa=energy_reference()
    shift=dict(added_C_eV4=kappa,unshifted_pressure_eV4=sum(Relic(m).P for m in fed)-z["unshifted_V_eV4"],
               delta_H_squared_eV2=kappa/(3*INPUT["normalization"]["Mbar_eV"]**2),
               delta_acceleration_eV2=kappa/(3*INPUT["normalization"]["Mbar_eV"]**2))
    exp=endpoint()
    payload=dict(rows=rows,minimum_log10_mmax_over_m=target/(a*np.log(10)),
                 unlimited_endpoint_log10_m0_over_m=logratio/np.log(10),endpoint=exp,shift=shift)
    result("log",payload);print("LOG",rows[0],rows[3],rows[-1],payload["minimum_log10_mmax_over_m"],exp,shift)
if __name__=="__main__":main()
