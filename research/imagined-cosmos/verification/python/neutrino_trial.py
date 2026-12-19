"""Arbitrary homogeneous field configurations. Exact endpoint budget using concavity in mass squared."""
import numpy as np
from scipy.optimize import brentq,minimize
from neutrino_relic import INPUT,T0,Relic,energy_reference,masses,result

def endpoint_energy(limit,weights,spectrum):
    r=Relic(0.);p=r.p;dp=r.density_weight
    def derivative(z):return np.dot(dp,.5/np.sqrt(p*p+z))
    def density(z):return np.dot(dp,np.sqrt(p*p+z))
    top=limit**2/np.min(weights)
    # Dividing out number density keeps the scalar dual variable O(1).
    def mass2(lam,w):
        t=lam*w*r.n
        if derivative(0)<=t:return 0.
        if derivative(top)>=t:return top
        return brentq(lambda z:derivative(z)-t,0,top,xtol=1e-16,rtol=2e-14)
    def at(lam):return np.array([mass2(lam,w) for w in weights])
    lam=brentq(lambda x:weights@at(x)-limit**2,1e-8,2e8,rtol=3e-14,xtol=1e-15)
    z=at(lam)
    z*=min(1.,limit**2/(weights@z))*(1-2e-15)
    slopes=np.array([derivative(x) for x in z])
    lower=sum(density(v) for v in z)
    upper=lower-slopes@z+limit**2*max(slopes/weights)
    # Independent constrained optimizer works on the simplex of flavour-weighted masses squared.
    fn=lambda a:-sum(density(v) for v in np.maximum(0,a)*limit**2/weights)/(limit*r.n)
    sol=minimize(fn,[1/3]*3,bounds=[(0.,1.)]*3,constraints=[dict(type="eq",fun=lambda a:a.sum()-1)],
                 method="SLSQP",options=dict(ftol=1e-13,maxiter=300))
    assert sol.success and abs(-sol.fun*limit*r.n/lower-1)<2e-9
    assert upper>=lower*(1-3e-15) and (upper-lower)/lower<2e-12
    enthalpy=sum(Relic(m).enthalpy for m in spectrum)
    return dict(beta_limit_eV=limit,endpoint_masses_eV=np.sqrt(z).tolist(),maximum_energy_lower=lower,
                maximum_energy_upper=upper,attainable_pressure_budget=lower-enthalpy,
                required_excess_fraction=1-(upper-enthalpy)/energy_reference(),
                constrained_optimizer_relative=abs(-sol.fun*limit*r.n/lower-1),dual_relative_width=max(0,upper/lower-1))

def main():
    s12=INPUT["sin2_theta12"];s13=(1-np.sqrt(1-INPUT["sin2_2theta13"]))/2
    weights=np.array([(1-s12)*(1-s13),s12*(1-s13),s13])
    simple=Relic(0.).n*np.sqrt(sum(1/weights))
    records=[]
    for label,observed in [("all_massless_conservative",np.zeros(3)),("normal_lowest",masses(0,"normal")),
                           ("normal_1_meV",masses(.001,"normal")),("inverted_lowest",masses(0,"inverted"))]:
        q=endpoint_energy(INPUT["beta_limit_eV"],weights,observed)
        crit=brentq(lambda B:endpoint_energy(B,weights,observed)["attainable_pressure_budget"]/energy_reference()-1,.45,12,xtol=1e-11)
        q.update(case=label,target_beta_eV=crit,masses=observed.tolist())
        records.append(q)
    mstar=energy_reference()/simple
    out=dict(records=records,universal_analytic_minimum_beta_eV=mstar,
             simple_fraction_at_lab_limit=INPUT["beta_limit_eV"]/mstar,
             necessary_missing_observation="An independent upper limit on the minimal-potential vacuum electron-flavour beta mass, with the same mixing weights. KATRIN measures its local environment.",
             largest_1sigma_for_045_central_to_exclude_simple_95_one_sided=(mstar-.45)/1.64485362695)
    result("trial",out);print("TRIAL",mstar,[(q["case"],q["target_beta_eV"],q["required_excess_fraction"]) for q in records],out["largest_1sigma_for_045_central_to_exclude_simple_95_one_sided"])
if __name__=="__main__":main()
