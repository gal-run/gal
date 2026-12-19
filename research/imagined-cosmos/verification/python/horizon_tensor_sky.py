"""Propagate a regular unit tensor through radiation and matter, then measure its large-angle temperature transfer."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp, simpson
from scipy.special import spherical_jn
from horizon_primordial import Late
from horizon_inventory import LIGHT

def radial(x):
    small=abs(x)<.08;xsmall=x[small]
    ans=np.empty_like(x)
    ans[small]=1/15-xsmall**2/210+xsmall**4/7560-xsmall**6/498960
    ans[~small]=spherical_jn(2,x[~small])/x[~small]**2
    return ans
def mode(late,k):
    H = 100*late.h/LIGHT
    kap=k/H;n0=np.log(1e-7);initial=-np.exp(2*n0)/(6*late.r)
    def rhs(n,y):
        E,eps,chi=late.values(n);inv=(np.exp(-n)/E)**2
        return [y[1],-(3-eps)*y[1]-inv*(1+kap**2*y[0])]
    ns=np.linspace(-np.log(1091),0,401)
    sol=solve_ivp(rhs,(n0,0),[initial,2*initial],method='DOP853',rtol=8e-10,atol=3e-13,t_eval=ns)
    assert sol.success
    _,_,chi=late.values(ns)
    unity=-np.sqrt(24)/2*simpson(sol.y[1]*radial(k*chi),x=ns)
    return float(kap**2*unity)

def boltzmann(late):
    import camb
    p=camb.CAMBparams()
    p.set_cosmology(H0=100*late.h,ombh2=.02233,omch2=late.m*late.h**2-.02233,
       mnu=0.,nnu=3.045,YHe=.247,tau=.054,TCMB=2.7255,omk=0)
    ns=np.linspace(-17,0,320);a=np.exp(ns);o=late.sol.sol(ns)[0]
    w=-1/3-2*np.sqrt(np.maximum(o,0))/(3*late.c)
    p.set_dark_energy_w_a(a,w,dark_energy_model='ppf')
    p.InitPower.set_params(As=2.1e-9,ns=.965,r=.01,nt=0.)
    p.WantTensors=True;p.DoLensing=False;p.Want_CMB_lensing=False
    p.set_for_lmax(50,lens_potential_accuracy=0)
    p.max_l_tensor=60;p.max_eta_k_tensor=230;p.max_eta_k=5000
    t=camb.get_transfer_functions(p).get_cmb_transfer_data(tp='tensor')
    ell=int(np.where(t.L==2)[0][0]);k=t.q;source=t.delta_p_l_k[0,ell,:]
    ix=np.flatnonzero((k*late.chistar<.48)&(abs(source)>0))
    # CAMB's native grid starts around k eta_0=0.1. Compare a finite low-k range directly.
    if len(ix)<4:ix=np.flatnonzero(abs(source)>0)[:6]
    ix=ix[:18];ks=k[ix];delta=source[ix]
    slope=np.polyfit(np.log(ks),np.log(np.abs(delta)),1)[0]
    return dict(version=camb.__version__,n_q=len(k),native_k_Mpc=ks.tolist(),
       native_transfer=delta.tolist(),log_slope=float(slope),fractional_range_delta_over_k2=float(np.ptp(delta/ks**2)/np.mean(np.abs(delta/ks**2))),
       assumptions='CAMB tensor temperature transfer, no lensing, massless free-streaming neutrinos, reionization included. Tensor kinetic equation standard, smooth dark energy via a tabulated background. Absolute transfer conventions differ from the transparent calculation.')
def hierarchy_check(late,matched):
    """Read today's photon tensor quadrupole from the total-angular-momentum hierarchy in CLASS."""
    import classy
    from classy import Class
    p=Class();k=np.geomspace(1e-7,1e-5,9)
    pars=dict(output='tCl,pCl',hierarchy='tam',modes='t',r=.01,n_t=0.,h=late.h,
         omega_b=.02233,omega_cdm=late.m*late.h**2-.02233,tau_reio=.054,
         l_max_tensors=45,k_output_values=','.join(map(str,k)),k_min_tau0=.0001)
    if matched:
        o=late.o
        w0=-1/3-2*np.sqrt(o)/(3*late.c)
        wa=np.sqrt(o)*(1-o)*(1+2*np.sqrt(o)/late.c+late.r/(late.r+late.m))/(3*late.c)
        pars.update(Omega_Lambda=0.,w0_fld=w0,wa_fld=wa)
    p.set(pars);p.compute()
    d=p.get_perturbations()['tensor']
    assert len(d)==len(k) and all(abs(x['a'][-1]-1)<1e-12 for x in d)
    theta=np.array([x['Theta_2'][-1] for x in d]);hd=np.array([x['Hdot (gwdot)'][-1] for x in d])
    p.struct_cleanup();p.empty()
    return dict(version=classy.__version__,k_Mpc=k.tolist(),Theta_2=theta.tolist(),gwdot=hd.tolist(),
       low_k_log_slope=float(np.polyfit(np.log(k),np.log(abs(theta)),1)[0]),parameters=pars)

def run():
    d=json.loads(Path('results/inventory-fit.json').read_text())['fits']['event']['raw_anchors'];late=Late(d['Omega_m'],d['h'])
    k=np.geomspace(1e-9,8e-5,18);D=np.array([mode(late,x) for x in k]);tilt=np.polyfit(np.log(k[:6]),np.log(abs(D[:6])),1)[0]
    calc=boltzmann(late)
    calc['passes_original_independent_slope_check']=bool(1.92<calc['log_slope']<2.05)
    cls=hierarchy_check(late,True);control=hierarchy_check(late,False)
    assert 1.99999<tilt<2.00001 and all(1.995<x['low_k_log_slope']<2.005 for x in (cls,control))

    return dict(transparent_k_Mpc=k.tolist(),transparent_quadrupole=D.tolist(),transparent_log_slope=tilt,
         low_k_delta_over_k2_Mpc2=float(D[0]/k[0]**2),boltzmann=calc,CLASS_matched_today=cls,CLASS_constant_vacuum_control=control,
         assumptions='First transfer uses instantaneous recombination at z=1090, free propagation, no anisotropic stress or reionization. It measures an infrared power, not an observed tensor amplitude. CLASS independently propagates and reads the photon quadrupole at today, with scattering and neutrinos. CLASS matches w and its first derivative at today in one run and uses a constant vacuum in its control. The CAMB native table is retained including its finite-grid slope discrepancy.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
