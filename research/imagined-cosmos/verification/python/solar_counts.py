"""Boron-8 production, in-flight survival, and visible three-body decays of three Majorana neutrinos."""
from pathlib import Path
import json
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import cumulative_trapezoid, quad
from scipy.special import ndtr

V=Path(__file__).resolve().parents[1]


def load_json(sub,name):
    return json.loads((V/sub/(name+".json")).read_text())


def write_result(name,data):
    (V/"results"/(name+".json")).write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")


DATA=load_json("inputs","solar-inputs")
SOURCE=load_json("inputs","solar-primary")
MASS=load_json("results","holonomy-pion")["cases"]["one_keV"]
WINDOW=DATA["fit_window_MeV"]


def spectral_terms(s,r):
    beta=np.sqrt(np.maximum(0,1-4*r/s))
    common=(1-s)**2*beta
    same=3*common*((1+s)-(1-s)*beta**2/3)
    mixed=24*common*r
    return same,mixed


def shape(shift):
    rows=np.array([[0,0,0],*SOURCE["table_IV"]])
    grid,values,errors=rows.T
    raw=values+shift*errors
    assert raw.min()>=0
    return grid,raw/np.trapezoid(raw,grid)


def quadrature(n,lo,hi):
    x,w=leggauss(n)
    return lo+(hi-lo)*(x+1)/2, w*(hi-lo)/2


def eweights(m,shift,order):
    energy,pdf=shape(shift)
    edges=np.r_[m,energy[energy>m]]
    left,right=edges[:-1,None],edges[1:,None]
    E,W=quadrature(order,left,right)
    return E.ravel(),W.ravel()*np.interp(E.ravel(),energy,pdf)


def inverse_energy_check(m,shift):
    edges,prob=shape(shift)
    total=0.
    for a,b,fa,fb in zip(edges[:-1],edges[1:],prob[:-1],prob[1:]):
        if b<=m:continue
        lo=max(a,m)
        slope=(fb-fa)/(b-a);offset=fa-slope*a
        total+=m*(slope*(b-lo)+offset*np.log(b/lo))
    return total


def pair_grid(m,weights,n):
    r=(DATA["electron_MeV"]/m)**2
    t,w=quadrature(n,0,1)
    s=4*r+(1-4*r)*t**2
    same,mixed=spectral_terms(s,r)
    gr=DATA["sin2_thetaW"]
    gl=np.array([.5+gr,-.5+gr,-.5+gr])
    density=same*(weights@(gl**2+gr**2))+mixed*(weights@(gl*gr))
    return s,w*(2*(1-4*r)*t)*density


def angle_acceptance(lo,hi,resolution):
    if not resolution:
        return np.maximum(0,np.minimum(hi,WINDOW[1])-np.maximum(lo,WINDOW[0]))/(hi-lo)
    x=np.linspace(.001,17,24001)
    sigma=resolution*np.sqrt(x)
    p=ndtr((WINDOW[1]-x)/sigma)-ndtr((WINDOW[0]-x)/sigma)
    primitive=cumulative_trapezoid(p,x,initial=0)
    return (np.interp(hi,x,primitive)-np.interp(lo,x,primitive))/(hi-lo)


def calculate(m,u,charges=2,shift=0.,order=48):
    E,wE=eweights(m,shift,8)
    s,wd=pair_grid(m,u,order)
    unit=DATA["GF_MeVm2"]**2*m**5/(192*np.pi**3*DATA["hbar_MeV_s"])
    visible=unit*charges*wd.sum()
    total=visible+unit*charges*u.sum()
    c=DATA["c_cm_s"];beta=np.sqrt(1-(m/E)**2)
    survival=np.exp(-DATA["solar_distance_cm"]/c*total*m/(E*beta))
    weighted=wE*m/E*survival
    integral=weighted.sum();no_decay=inverse_energy_check(m,shift)
    assert abs(no_decay-(wE*m/E).sum())<2e-13
    effect=DATA["days"]*86400*4*np.pi*DATA["fiducial_radius_cm"]**3/3*DATA["active_flux_cm2_s"]*u[0]/c
    counts=effect*visible*integral
    # The two light helicities of a Majorana parent give an isotropic direction
    # for the charge-unresolved pair at fixed invariant mass after angle integration.
    z=(1-s)[None,:]/2
    lo=E[:,None]*(1-z*(1+beta[:,None]));hi=E[:,None]*(1-z*(1-beta[:,None]))
    accepted={}
    for key,resp in (("true",0),("gaussian",DATA["resolution_MeV_sqrtE"])):
        efficiency=angle_acceptance(lo,hi,resp)@(wd/wd.sum())
        accepted[key]=float(effect*visible*(weighted@efficiency))
    upper=effect*visible
    larger=(DATA["vessel_radius_cm"]/DATA["fiducial_radius_cm"])**3
    independent_flux=np.hypot(DATA["flux_stat"],DATA["flux_systematic_up"])
    max_flux=1+3*independent_flux/DATA["active_flux_cm2_s"]
    return dict(mass_MeV=m,electron_mixing=u[0],total_mixing=u.sum(),partial_s=visible,total_s=total,
                lifetime_s=1/total,source_boost_integral=integral,unsuppressed_integral=no_decay,
                total_fiducial=counts,window=accepted,full_vessel_all_parents_bound=larger*upper,
                vessel_plus_3sigma_flux_bound=larger*upper*max_flux,shape_error_unit=shift)


def direct_boost(m,rate):
    energy,f=shape(0);edges=np.r_[m,energy[energy>m]]
    # In momentum coordinates beta cancels the threshold Jacobian smoothly.
    p=np.sqrt(np.maximum(0,edges**2-m*m));D=DATA["solar_distance_cm"]/DATA["c_cm_s"]
    def integrand(k):
        E=np.hypot(m,k)
        return np.interp(E,energy,f)*m*k/E**2*np.exp(-D*rate*m/k)
    return sum(quad(integrand,l,h,epsabs=8e-15)[0] for l,h in zip(p[:-1],p[1:]))


def published_window(m):
    energy,values=np.array(SOURCE["figure_3"][str(m)]).T
    x=np.r_[WINDOW[0],energy[(energy>WINDOW[0])&(energy<WINDOW[1])],WINDOW[1]]
    return np.trapezoid(np.interp(x,energy,values),x)/.1*DATA["days"]/1000


def main():
    masses=MASS["line_masses_MeV"];weights=np.array(MASS["flavour_mixing_squared_heavy"]).T
    central=[calculate(m,u) for m,u in zip(masses,weights)]
    stress={str(t):[calculate(m,u,shift=t)["window"]["gaussian"] for m,u in zip(masses,weights)] for t in (-1,1)}
    limits=np.array(SOURCE["figure_5_lower_90"]).T
    for i,row in enumerate(central):
        row["alternative_momentum_integral"]=direct_boost(row["mass_MeV"],row["total_s"])
        assert abs(row["alternative_momentum_integral"]-row["source_boost_integral"])<3e-7
        refined=calculate(masses[i],weights[i],order=96)
        assert abs(refined["window"]["gaussian"]/row["window"]["gaussian"]-1)<3e-5
        row["single_electron_state_published_limit"]=10**np.interp(masses[i],limits[0],np.log10(limits[1]))
    control={}
    for m in [4,8,10,12]:
        row=calculate(m,np.array([1e-5,0.,0.]),charges=1,order=96)
        true=row["window"]["gaussian"];br=row["partial_s"]/row["total_s"];given=published_window(m)
        control[str(m)]=dict(published=given,one_charge_isotropic_kinematics=true,visible_branch=br,
                             extra_branch_normalization=true*br,ratio=given/true,
                             scope="Uses the one-charge width in the collaboration's Eq. (2). Isotropizing directions is a diagnostic; the full polarized Dirac angular prediction is computed separately.")
    sums=dict(all_fiducial=sum(r["total_fiducial"] for r in central),
              fit_window_gaussian=sum(r["window"]["gaussian"] for r in central),
              fit_window_true=sum(r["window"]["true"] for r in central),
              all_vessel_bound=sum(r["full_vessel_all_parents_bound"] for r in central),
              upper_flux_vessel_bound=sum(r["vessel_plus_3sigma_flux_bound"] for r in central))
    sums["years_one_ideal_fiducial_decay"]=DATA["days"]/365.25/sums["all_fiducial"]
    sums["probability_at_least_one_window"]=-np.expm1(-sums["fit_window_gaussian"])
    write_result("solar-counts",dict(modes=central,sums=sums,correlated_shape=stress,calibration=control,
                  assumptions="Weak visible decay; incoherent mass eigenstates; common source flux. Majorana-conjugate channels summed; tree Wilson couplings. Full-vessel bound allows unit survival and acceptance, m/E<=1. It covers reconstructed events sourced inside the scintillator."))
    print("SOLAR",json.dumps(sums),[(m,round(k["ratio"],3)) for m,k in control.items()],flush=True)


if __name__=="__main__":
    main()
