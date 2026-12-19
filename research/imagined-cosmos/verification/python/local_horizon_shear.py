"""Trace and determinant actions in a local chart, checked from unreduced actions."""
from pathlib import Path
import json
import mpmath as mp
import numpy as np
from scipy.linalg import expm

ROOT=Path(__file__).resolve().parents[1]
def threshold(par):
    X=lambda x:mp.mpf(str(par[x]))
    mh=X('higgs_pole_mass_GeV');gf=X('fermi_constant_GeV_minus2')
    v=1/mp.sqrt(mp.sqrt(2)*gf);rho=mh**2*v**2/8
    b=rho/(3*X('reduced_Planck_mass_GeV_rounded')**2)*mp.mpf('1e18')
    h=X('fixed_reference_H_km_s_Mpc')/X('Mpc_km')*X('hbar_eV_s');c=6*(1+b/h**2)
    bound=X('GWTC3_mass_eV_90pct');x=c*h**2/3
    dt=2*bound**2/x
    m=mp.sqrt((4*c-5)*h**2/6)
    # Fixed point control: a determinant interaction has no transverse mass.
    return {k:float(z) for k,z in dict(higgs_v_GeV=v,threshold_magnitude_GeV4=rho,
        negative_vacuum_abs_H2_eV2=b,target_H_eV=h,required_c=c,susceptibility_abs=1/(c/6-1),
        tensor_mass_eV_for_beta_5=m,LVK_90pct_eV=bound,one_sided_width_betac=dt,
        relative_width_for_ratio_4=dt/4,mass_ratio=m/bound,
        threshold_relative_1sigma=mp.sqrt((2*X('higgs_measurement_sigma_GeV')/mh)**2+
                                      (X('fermi_sigma_GeV_minus2')/gf)**2)).items()}
def direct_symbol(K,c,u,ell):
    # Fixed label momentum, same action and oriented chart in every calculation.
    A=2*K*(c+ell)/(3*u)
    def L(x,j,l):
        F=mp.root(j*j/x,3)
        return -K*((c+l)*F-l*x)+A*j
    j=u**2
    # Eliminate multiplier and J by the constrained Hessian Schur complement.
    def dij(i,jj):
        args=[u,j,ell];ns=[0,0,0];ns[i]+=1;ns[jj]+=1
        return mp.diff(L,tuple(args),tuple(ns))
    Hess=mp.matrix([[dij(a,b) for b in [1,2]] for a in [1,2]])
    mix=mp.matrix([dij(0,i) for i in [1,2]])
    Puu=dij(0,0)-(mix.T*mp.inverse(Hess)*mix)[0]
    Pu=mp.diff(lambda x:L(x,j,ell),u)
    kinetic=Pu+2*u*Puu
    assert abs(Pu-(2*A*u-K*c))<mp.mpf('1e-75')
    assert abs(Puu-2*A)<mp.mpf('1e-75')
    return Pu,kinetic
def transverse(c,beta,l):
    d=-beta/2-c
    def mass_trace(t):
        z=[mp.exp(-t)/3,mp.exp(t)/3,mp.mpf(1)/3];tr=sum(z)
        shear=sum((a-3*a*a/tr)**2 for a in z)
        return (c+l)*tr+3*d*shear/(8*tr)
    def volume(t):
        return (c+l)*mp.root(mp.exp(t)*mp.exp(-t),3)
    # Two derivatives of the potential and normalization of the TT kinetic term.
    tt=2*mp.diff(mass_trace,0,2);det=2*mp.diff(volume,0,2)
    target=(4*(c+l)+d)/3
    assert abs(tt-target)<mp.mpf('1e-74') and abs(det)<mp.mpf('1e-70')
    return tt,det
def rotations():
    rng=np.random.default_rng(129842);worst=0
    for _ in range(120):
        m=rng.normal(size=(3,3));m=m@m.T+np.eye(3)
        f=rng.normal(size=(3,3));f-=np.eye(3)*np.trace(f)/3
        f=expm(.4*f)
        actual=np.linalg.det(f@m@f.T)**(1/3)
        worst=max(worst,abs(actual/np.linalg.det(m)**(1/3)-1))
    return worst
def run():
    mp.mp.dps=95;num=lambda z:mp.mpf(str(z))
    physical=json.loads((ROOT/'inputs/local-horizon-physical.json').read_text());rows=[]
    for c_ in [6,12.25,18,60]:
        for y_ in [-.01,-1e-6,0,1e-6,.01]:
            c=num(c_);y=num(y_);x=c/3
            # Crossing R=R*=1, so from the Einstein equation the inertial
            # density is -2 Hdot = 8y+4y² in reduced Planck units.
            enthalpy=8*y+4*y*y;l=(3*enthalpy/2-c)/4
            Pu,kin=direct_symbol(mp.mpf(1),c,mp.mpf(1),l)
            tt,det=transverse(c,num(5),l)
            assert abs(2*Pu-enthalpy)<num('1e-75') and kin>0
            rows.append(dict(c=c_,velocity=y_,enthalpy=float(enthalpy),kinetic=float(kin),scalar_gradient=float(Pu),
                             scalar_speed_squared=float(Pu/kin),lin_tensor_mass_squared=float(tt),volume_tensor_mass_squared=float(det)))
    w=rotations();assert w<2e-13
    result=dict(observational_scope='LVK bounds constant positive mass dispersion over the observed paths, used as a conditional transfer. No event-level refit or constraint on an arbitrary future-only mass.',electroweak=threshold(physical),volume_preserving_matrix_checks=120,matrix_error=w,tests=rows)
    (ROOT/'results/local-horizon-shear.json').write_text(json.dumps(result,indent=2)+'\n')
    print('TENSOR',json.dumps(result['electroweak']));print('VOLUME',len(rows),w)
if __name__=='__main__':
    run()
