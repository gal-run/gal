"""Independent beta, double-beta and mass-sum tests of the conditional inverted-ordering mass."""
import numpy as np
from scipy.optimize import differential_evolution
from phase_matrix import Phase,INPUT,reference,save

def bounds(m,weights):
    terms=np.asarray(m)*np.asarray(weights)
    return max(0.,2*max(terms)-sum(terms)),float(sum(terms))

def one(order,spin,**kw):
    model=Phase(order,**kw);s=model.match(model.cos,spin)
    if s is None:return None
    weights=abs(model.U[0])**2;m=np.sqrt(model.offset+s);lo,hi=bounds(m,weights)
    scan=np.array([sum(np.sqrt(model.eigen(x,s))) for x in np.linspace(0,np.pi,151)])
    endpoints=[sum(np.sqrt(model.eigen(x,s))) for x in (np.pi,0.)]
    np.testing.assert_allclose([min(scan),max(scan)],endpoints,rtol=3e-15)
    assert np.all(np.diff(scan)<0)
    T=sum(m*m);S=sum(m[i]**2*m[j]**2 for i,j in [(0,1),(1,2),(2,0)])
    for x in [.1,1.34,2.5]:
        root=np.sqrt(model.eigen(x,s));L=sum(root)
        np.testing.assert_allclose((L**2-T)**2-4*S,8*L*np.prod(root),rtol=5e-14)
    phase_check=differential_evolution(lambda ab: abs(weights[0]*m[0]+weights[1]*m[1]*np.exp(1j*ab[0])+weights[2]*m[2]*np.exp(1j*ab[1])),
                                       [(0,2*np.pi)]*2,seed=3817,tol=2e-12)
    np.testing.assert_allclose(phase_check.fun,lo,atol=2e-12)
    return dict(lightest_eV=np.sqrt(s),beta_eV=model.beta(s),sum_range_eV=endpoints,lab_sum_eV=sum(m),
                double_beta_range_eV=[lo,hi] if spin==2 else None,
                conservative_xenon_half_life_yr=3.8e26*(.122/lo)**2 if spin==2 and lo>0 else None,
                phases_checked=spin==2)

def main():
    rows={o:{str(g):one(o,g) for g in (2,4)} for o in ("normal","inverted")}
    perturbed=[]
    d=INPUT["solar"]
    for k in (-2,-1,0,1,2):
        r=one("inverted",2,s12=d["s12"]+k*d["s12_sigma"])
        perturbed.append([k,r["beta_eV"],r["double_beta_range_eV"],r["conservative_xenon_half_life_yr"]])
    print("MASS",rows,"SOLAR",perturbed)
    save("mass",dict(conditional=rows,solar_sensitivity=perturbed,
         kamland=dict(half_life_yr=3.8e26,CL=.90,mass_upper_eV_range=[.028,.122],doi="10.1103/jkf6-48j8"),
         cmb=dict(sum_eV=.26,CL=.95,selection="TT,TE,EE+lowE, constant mass LCDM extension, no BAO",doi=INPUT["comparison_only"]["doi"]),
         meaning="Light Majorana exchange with nuclear-model uncertainty; no Dirac double-beta inference. Planck shares calibration data and assumes a cosmology."))
if __name__=="__main__":main()
