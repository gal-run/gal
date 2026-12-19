"""Stationary Casimir radius, curvature and independent scale test. Natural units, energies in eV."""
from math import exp, pi, sqrt
from pathlib import Path
import json
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import zeta
C=3/(64*pi**6)
Z=float(zeta(5))
def spectrum(d21,d31,lightest=0.):
    return [lightest,sqrt(lightest**2+d21),sqrt(lightest**2+d31)]

def winding(x):
    if x==0:return np.array([Z,0.,0.])
    n=np.arange(1,max(2,int(50/x)+2),dtype=float)
    y=n*x;t=np.exp(-y)/n**5
    return np.array([t@(1+y+y*y/3),-t@(y*y+y**3)/3,t@(-2*y*y-2*y**3+y**4)/3])

def terms(R,masses):
    q=np.array([-8*Z,0.,0.])
    for m in masses:q+=4*winding(2*pi*R*m)
    return q

def stationary(R,masses):
    q,dq,d2q=terms(R,masses)
    # Infer the bulk counterterm and density at a stationary radius; tau=0.
    bulk=C*(dq-6*q)/(2*pi*R**5)
    density=C*(dq-5*q)/R**4
    curvature=C*(d2q-11*dq+30*q)/R**6
    return bulk,density,curvature

def potential(R,masses,bulk,tau=0.):
    q,dq,d2q=terms(R,masses)
    b=2*pi*bulk/R;t=tau/R**2;c=C/R**6
    return np.array([b+t+c*q,-b-2*t+c*(dq-6*q),b+4*t+c*(d2q-12*dq+36*q)])

def roots(fn,grid=None):
    if grid is None:grid=np.geomspace(1,400,180)
    vals=[fn(x) for x in grid]
    return [brentq(fn,a,b,xtol=3e-13) for a,b,fa,fb in zip(grid,grid[1:],vals,vals[1:]) if fa*fb<0]

def extrema(masses,L,r2,mp,hc):
    found=[]
    for R in roots(lambda R:potential(R,masses,L)[1]):
        v,d,dd=potential(R,masses,L);lj=R**2*v
        found.append(dict(R=R,radius_um=R*hc*1e6,stationary_type='minimum' if dd>0 else 'barrier',
             published_frame_density_eV4=r2*v,brane_frame_density_eV4=lj,radion_mass_published_frame_eV=sqrt(abs(2*r2*dd/3))/mp,
             mass_squared_over_H2=2*dd/v if v>0 else None,scaled_susceptibility=1+2*v/dd,
             brane_mass_eV=sqrt(abs(2*R**2*dd/3))/mp))
    return found

def matched_radius(masses,target):
    rr=roots(lambda R:stationary(R,masses)[1]-target)
    return [x for x in rr if stationary(x,masses)[2]>0 and stationary(x,masses)[0]>0]

def forecast(masses,target,frac,hc):
    out=[]
    for R in matched_radius(masses,target):
        buk,rho,cu=stationary(R,masses);q,dq,d2q=terms(R,masses)
        slope=C*(d2q-9*dq+20*q)/R**4
        dx=target*frac/abs(slope)
        kksplit=1/R
        out.append(dict(R=R,radius_um=R*hc*1e6,required_bulk_eV5=buk,first_KK_gap_eV=kksplit,
                  rho_log_radius_derivative=slope,logarithmic_sensitivity=slope/target,
                  radius_precision_for_cosmology_one_sigma_nm=dx*R*hc*1e9,
                  delta_bulk_for_cosmology_sigma_at_fixed_reference_eV5=frac*target/(2*pi*R),
                  curvature=cu,radion_mass_over_H=sqrt(2*cu*R**2/target),
                  susceptibility=1+2*target/(R**2*cu)))
    return out

def run(inp):
    hc=inp['constants']['hbar_c_eV_m'];lp=inp['constants']['lP_m']
    planck=inp['planck'];obs=planck['Lambda_lP2']*(hc/lp)**4/(8*pi)
    frac=planck['sigma_Lambda_lP2']/planck['Lambda_lP2']
    Mbar=hc/lp/sqrt(8*pi);p=inp['published'];n=inp['nufit']
    a,da,ua=n['d21_ev2'];b,db,ub=n['d31_ev2']
    spectra={'published':p['masses_eV'],'own_splittings_corrected':spectrum(p['d21_ev2'],p['d21_ev2']+p['d32_ev2']),
             'NuFIT6':spectrum(a,b)}
    bench={};critical={}
    for name,ms in spectra.items():
        bench[name]=[dict(bulk_eV5=L,extrema=extrema(ms,L,p['reference_r2_eVminus2'],Mbar,hc)) for L in p['bulk_benchmarks_eV5']]
        massless=roots(lambda R:stationary(R,ms)[1])[0];fold=minimize_scalar(lambda R:-stationary(R,ms)[0],bounds=(massless,55),method='bounded',
                           options={'xatol':1e-11}).x
        critical[name]=dict(Minkowski_R=massless,Minkowski_bulk_eV5=stationary(massless,ms)[0],
           fold_R=fold,fold_bulk_eV5=stationary(fold,ms)[0],largest_stable_density_eV4=stationary(fold,ms)[1])
    fc=forecast(spectra['NuFIT6'],obs,frac,hc)
    varied={}
    R=fc[0]['R'] if fc else None
    for label,solar,atm in [('solar_low',a-da,b),('solar_high',a+ua,b),('atm_low',a,b-db),('atm_high',a,b+ub)]:
        ms=spectrum(solar,atm);varied[label]=dict(forecast=forecast(ms,obs,frac,hc),
             density_fractional_change_at_fixed_R=stationary(R,ms)[1]/obs-1 if R else None)
    lightest=[]
    for m0 in (0,.0005,.001,.003,.005,.01,.02):
        ms=spectrum(a,b,m0)
        lightest.append(dict(lightest_eV=m0,stable_matching_radii=forecast(ms,obs,frac,hc)))
    # Finite source shifts after a *world-fixed* compactification, with common M5, r and bulk.
    finite=[]
    if R:
        bulk=stationary(R,spectra['NuFIT6'])[0]
        for delta in (-.01,-.001,-.00001,.00001,.001,.01):
            tau=obs*delta
            R1=brentq(lambda x:potential(x,spectra['NuFIT6'],bulk,tau)[1],.94*R,1.06*R)
            v=potential(R1,spectra['NuFIT6'],bulk,tau)[0]
            # Lambda_J=R U/(2 pi M5^3), F_J0=2 pi R0 M5^3.
            finite.append(dict(fraction=delta,R=R1,scaled_response=R*(R1*v-R*obs/R**2)/tau))
        for x in finite:
            if abs(x['fraction'])<.0001:assert abs(x['scaled_response']-fc[0]['susceptibility'])<.00001
    return dict(observed_density_eV4=obs,sigma_density_eV4=frac*obs,neutrinos_eV=spectra,
            published_m3_squared_residual_eV2=p['masses_eV'][2]**2-p['d21_ev2']-p['d32_ev2'],
            benchmark=bench,critical=critical,conditional_radius=fc,neutrino_sensitivity=varied,
            lightest_mass_scan=lightest,finite_brane_response=finite,
            assumptions='reference Einstein frame printed by authors shown separately from brane-clock normalization at minimum; fixed periodic field spectrum; normal ordering; tau=0 for the radius forecast')
if __name__=='__main__':
    print(json.dumps(run(json.loads(Path('inputs/rolling-measurements.json').read_text())),indent=2))
