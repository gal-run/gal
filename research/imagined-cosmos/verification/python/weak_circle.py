"""Periodic compactification of four-dimensional particle physics. All energies are per four-dimensional volume."""
from functools import lru_cache
import json
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import kv
from phase_matrix import Phase, V
from weak_heavy import save
B0=np.pi**2/90
HBARC_UM_EV=.1973269804


@lru_cache(maxsize=2500)
def thermal(y):
    if y==0:return B0,4*B0
    if y>700:return 0.,0.
    def integrand(t,derivative):
        E=np.hypot(t,y)
        if E>700:return 0.
        if derivative:return t*t*y*y/(E*np.expm1(E))
        return -t*t*(np.log1p(-np.exp(-E)) if E>1 else np.log(-np.expm1(-E)))
    b=quad(integrand,0,np.inf,args=(False,),epsabs=2e-15,epsrel=3e-12,limit=200)[0]/(2*np.pi**2)
    v=quad(integrand,0,np.inf,args=(True,),epsabs=2e-15,epsrel=3e-12,limit=200)[0]/(2*np.pi**2)
    return b,4*b+v


@lru_cache(maxsize=5200)
def bessel(y):
    if y==0:return B0,4*B0
    if y>700:return 0.,0.
    if y<.004:return thermal(y)
    n=np.arange(1,max(4,int(np.ceil(40/y)))+1)
    b=y*y/(2*np.pi**2)*np.sum(kv(2,n*y)/n**2)
    c=4*b+y**3/(2*np.pi**2)*np.sum(kv(1,n*y)/n)
    return b,c


def evaluate(log_L,masses,g,method):
    L=np.exp(log_L)
    pairs=np.array([method(L*m) for m in masses])
    return (-4*B0+np.sum(g*pairs[:,0]))/L**4, 16*B0-np.sum(g*pairs[:,1])


def critical(masses,g,recheck=True):
    if np.sum(np.broadcast_to(g,(len(masses),))[np.array(masses)==0])>=4:
        return dict(rho_crit_eV4=0.,circumference_um=None,attained_at_finite_L=False)
    fun=lambda v:evaluate(v,masses,g,bessel)
    # The active masses set the long-distance bracket even in the six-state examples.
    root=brentq(lambda v:fun(v)[1],-4.,18.,xtol=3e-14)
    rho=-fun(root)[0];length=np.exp(root)
    assert rho>0
    out=dict(rho_crit_eV4=float(rho),circumference_um=float(length*HBARC_UM_EV),attained_at_finite_L=True)
    if recheck:
        numeric=minimize_scalar(lambda v:evaluate(v,masses,g,thermal)[0]/rho,
            bounds=(root-1,root+1),method="bounded",options={"xatol":3e-12})
        assert abs(numeric.x-root)<3e-7 and abs(numeric.fun+1)<1e-10
        vals=np.array([fun(u)[1] for u in np.linspace(root-2,root+2,45)])
        assert np.all(np.diff(vals)>0)
        out.update(thermal_fractional_energy_residual=abs(float(numeric.fun)+1),thermal_log_length_residual=abs(float(numeric.x)-root),
             auxiliary_curve=[[float(np.exp(u-root)),float(fun(u)[0]/rho)] for u in np.linspace(root-1.3,root+1.9,90)])
    return out


def main():
    phases={order:Phase(order) for order in ("normal","inverted")}
    results={}
    for order,m in phases.items():
        arr=[]
        for low in [0.,.002,.005,.01,.05,.19016921440838327]:
            mass=np.sqrt(low**2+m.offset)
            for g in (2,4):
                arr.append(dict(lightest_eV=low,degrees_per_mass=g,**critical(mass,g)))
        results[order]=arr
    texture=json.loads((V/"results/weak-texture.json").read_text())
    six={k:critical(np.array([*texture["masses_eV"],*c["sterile_masses_eV"]]),2) for k,c in texture["cases"].items()}
    save("circle",dict(cases=results,six_state_periodic=six,massless_kernel=B0,physical_bosons=4,
       convention="Periodic helicities, three noncompact dimensions in Einstein frame. Negativity indicates a radial AdS minimum under fixed other fields. A stable nonsupersymmetric AdS prohibition is conjectural."))
    print("CIRCLE before comparison",[(k,[(r["degrees_per_mass"],r["rho_crit_eV4"]) for r in a if r["lightest_eV"]==0]) for k,a in results.items()],flush=True)


if __name__=="__main__":
    main()
