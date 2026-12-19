"""Five-dimensional radion benchmark, two local vacuum operators, and their observable sum rule."""
from math import pi,sqrt,comb
from pathlib import Path
import json
import numpy as np
from numpy.polynomial import Polynomial
from scipy.integrate import quad
from scipy.optimize import brentq,minimize_scalar
from scipy.special import zeta
from micro_thermal import read,save
from micro_neutrino import masses,osc
BASE=read("inputs","window-inputs")
MP=BASE["normalization"]["reduced_planck_eV"];HC=BASE["normalization"]["hbarc_eV_um"]
Z5=float(zeta(5))
P=[Polynomial([3.,3.,1.])]
for i in range(4):
    last=P[-1];P.append(Polynomial([0.,1.])*(last.deriv()-last)-5*last)
CONST=1/(4*pi*pi*(2*pi)**5)


def jet(R,ms,rank=4):
    values=np.array([(-8)*3*Z5*(-5)**j for j in range(rank+1)],dtype=float)
    for mass in ms:
        if mass==0:
            values+=np.array([12*Z5*(-5)**j for j in range(rank+1)])
            continue
        y=2*pi*mass*R
        if y>120:continue
        n=np.arange(1,max(2,int(np.ceil(65/y)))+1,dtype=float)
        t=n*y;w=4*np.exp(-t)/n**5
        for j in range(rank+1):values[j]+=np.dot(w,P[j](t))
    return CONST*values/R**5


def potential(R,ms,bulk,r,T=0.,rank=2):
    j=jet(R,ms,rank)
    # The D=R d/dR derivatives include the Weyl factor 1/R.
    return np.array([2*pi*r**2/R*((-1)**n*bulk+sum(comb(n,k)*(-1)**(n-k)*j[k] for k in range(n+1)))+
                     T*(r/R)**2*(-2)**n for n in range(rank+1)])


def stationary_parameters(R,ms,rho):
    f,df,ddf,_=jet(R,ms,3)
    tension=2*pi*R*df-rho
    bulk=df-f-tension/(pi*R)
    obs=pi*R*(ddf+df)
    mass_squared=(4/3)*(obs-rho)/MP**2
    v=potential(R,ms,bulk,R,tension)
    assert abs(v[0]-rho)<3e-12*max(abs(rho),abs(2*pi*R*f),abs(tension))
    assert abs(v[1])<4e-13*max(abs(rho),abs(2*pi*R*f),abs(tension))
    assert abs(v[2]*(2/3)-MP**2*mass_squared)<2e-12*max(abs(rho),abs(obs))
    return dict(R_eVminus1=R,R_um=R*HC,bulk_eV5=bulk,tension_eV4=tension,invariant_eV4=obs,
                scalar_mass_squared_eV2=mass_squared,scalar_mass_eV=sqrt(mass_squared) if mass_squared>=0 else None)


def solve(fn,lo=1.,hi=200.,count=200):
    rr=np.geomspace(lo,hi,count);vv=[fn(r) for r in rr]
    return [brentq(fn,a,b,xtol=1e-13) for a,b,x,y in zip(rr,rr[1:],vv,vv[1:]) if x*y<0]


def effective_density(R,ms,b,r):
    return 2*potential(R,ms,b,r,rank=1)[1]/sqrt(r/R)


def continuum(R,ms):
    def one(y):
        def fun(k):
            E=np.hypot(k,y)
            return k**3*np.log(-np.expm1(-E)) if E<.7 else k**3*np.log1p(-np.exp(-E))
        return sum(quad(fun,lo,hi,epsabs=2e-14,epsrel=4e-14)[0] for lo,hi in zip([0,1,4,12,35],[1,4,12,35,100]))
    L=2*pi*R
    return (8*one(0.)-4*sum(one(L*m) for m in ms))/(8*pi**2*L**5)


def main():
    pub=BASE["journal"];r=sqrt(pub["printed_r2_eVminus2"]);ref=read("results","holonomy-response")["reference_eV4"]
    ms0=np.array(pub["printed_masses_eV"]);ds,atm=pub["printed_splittings_eV2"]
    spectra={"printed":ms0,"printed_squared_differences":np.sqrt([0,ds,ds+atm]),
             "measured_normal":masses("normal",osc["solar"]["d21"],abs(osc["normal"]["d32"])),
             "measured_inverted":masses("inverted",osc["solar"]["d21"],abs(osc["inverted"]["d32"]))}
    cases={};controls=[];choices={};limits={}
    for label,ms in spectra.items():
        runs=[]
        for bulk in pub["bulk_eV5"]:
            roots=solve(lambda R:potential(R,ms,bulk,r,rank=1)[1])
            rows=[]
            for R in roots:
                v=potential(R,ms,bulk,r);local=potential(R,ms,bulk,R)
                rows.append(dict(R=R,R_um=R*HC,quoted_frame_density=v[0],rod_frame_density=local[0],rod_ratio=local[0]/ref,
                    published_frame_mrad_eV=sqrt(2*v[2]/3)/MP if v[2]>0 else None,
                    rod_frame_mrad_eV=sqrt(2*local[2]/3)/MP if local[2]>0 else None,
                    minimum=bool(v[2]>0),KK_gap_eV=1/R))
            peak=minimize_scalar(lambda rr:-effective_density(rr,ms,bulk,r),bounds=(7,45),method="bounded",options={"xatol":1e-12})
            runs.append(dict(bulk_eV5=bulk,extrema=rows,critical_matter_eV4=max(0.,-peak.fun),critical_R=peak.x))
        cases[label]=dict(masses=ms.tolist(),bulk_scan=runs)
        for R in [5.,13.,16.8,22.,49.]:
            f=jet(R,ms,0)[0];independent=continuum(R,ms)
            controls.append(abs(independent-f)/max(abs(f),CONST/R**5))
        # Eliminate the local terms. Pointwise target is subsequently compared to the observed density.
        def invariant(R):
            f=jet(R,ms,2);return pi*R*(f[1]+f[2])
        upper=solve(lambda R:invariant(R)-ref,.8,150)
        radius_jet=lambda R:2*pi*R*jet(R,ms,1)[1]
        no_t=solve(lambda R:radius_jet(R)-ref,.8,150)
        choices[label]=dict(stability_bound_roots=upper,tensionless_radii=[stationary_parameters(R,ms,ref) for R in no_t],
             sampled=[stationary_parameters(R,ms,ref) for R in [5.,10.,14.,16.8,18.,20.,25.,29.,40.,80.]])
        if upper:
            R=upper[0];f=jet(R,ms,3)
            sensitivity=pi*R*(f[1]+2*f[2]+f[3])
            limits[label]=dict(critical_R_eVinverse=R,critical_R_um=R*HC,
                dI_dlogR_eV4=sensitivity,one_tenth_density_fractional_radius_precision=.1*ref/abs(sensitivity))
    assert max(controls)<2e-13,controls
    # At a nondegenerate extremum partial derivatives of the energy w.r.t. the
    # two local terms equal their explicit coefficients at fixed Einstein reference r.
    R=cases["printed"]["bulk_scan"][1]["extrema"][0]["R"];b=3e-12
    def value(db,dt):
        rr=brentq(lambda rr:potential(rr,ms0,b+db,r,dt,1)[1],R*.96,R*1.04)
        return potential(rr,ms0,b+db,r,dt,0)[0]
    derivb=(value(1e-16,0)-value(-1e-16,0))/(2e-16)
    derivt=(value(0,1e-15)-value(0,-1e-15))/(2e-15)
    assert abs(derivb/(2*pi*r*r/R)-1)<3e-9 and abs(derivt/(r/R)**2-1)<3e-9
    cassini=BASE["cassini"];gamma=.5
    low=cassini["gamma_minus_one"]-2*cassini["one_sigma"]
    # With bare A=(r/R)^1/2 the canonical matter coupling squared is 1/6.
    # The long-range PPN prediction uses 2 beta^2 and the two-error lower endpoint.
    alpha2_upper=-low/(2+low);fraction=3*alpha2_upper
    check=dict(gamma_unscreened=gamma,Cassini_gamma_minus_one=[cassini["gamma_minus_one"],cassini["one_sigma"]],
               maximum_force_fraction_relative_to_bare=fraction,
               unscreened_compton_m=HC*1e-6/cases["printed"]["bulk_scan"][1]["extrema"][0]["published_frame_mrad_eV"])
    save("window-radion",dict(cases=cases,independent_momentum_max_error=max(controls),on_shell_derivatives=[derivb,derivt],
             conditional_geometry=choices,radius_precision=limits,late_reference=ref,cassini=check))
    for k,runs in cases.items():print("RADION",k,[(b["bulk_eV5"],[(round(r["R"],5),r["quoted_frame_density"],r["rod_frame_density"],r["published_frame_mrad_eV"]) for r in b["extrema"]],b["critical_matter_eV4"]) for b in runs["bulk_scan"]],flush=True)
    print("INVARIANT",limits,"SCREEN",check,flush=True)


if __name__=="__main__":main()
