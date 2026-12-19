"""Remove the bulk and brane vacuum terms. Check the scalar-mass relation off the fitted slice."""
import json
from pathlib import Path
from math import pi,sqrt,exp
import mpmath as mp
import numpy as np
from scipy.optimize import brentq
from scipy.special import zeta
from radion_radius import potential,terms,stationary,C

def weight(x):
    if not x:return 20*float(zeta(5))
    n=np.arange(1,max(2,int(52/x)+2),dtype=float);y=n*x
    return float((np.exp(-y)/n**5)@(20+20*y+9*y**2+7*y**3/3+y**4/3))

def sumrule(R,m):
    return C/R**4*(-160*float(zeta(5))+4*sum(weight(2*pi*R*x) for x in m))

def independent(rr,L,t,ms,mp_ev):
    mp.mp.dps=45;R=mp.mpf(rr)
    def U(x):
        v=R*mp.exp(x);q=-8*mp.zeta(5)
        for m in ms:
            if m==0:q+=4*mp.zeta(5);continue
            y=2*mp.pi*v*m
            q+=4*(mp.polylog(5,mp.exp(-y))+y*mp.polylog(4,mp.exp(-y))+y*y/3*mp.polylog(3,mp.exp(-y)))
        return 2*mp.pi*L/v+t/v**2+3*q/(64*mp.pi**6*v**6)
    rho=R**2*U(0);K=R**2*mp.diff(U,0,2)
    return float(rho),float(K),float(R**2*mp.diff(U,0)),float(2*K/(3*mp_ev**2))

def run(inp,d):
    ms=d['neutrinos_eV']['NuFIT6'];rho=d['observed_density_eV4'];s=d['sigma_density_eV4']
    hc=inp['constants']['hbar_c_eV_m'];lp=inp['constants']['lP_m'];M=hc/lp/sqrt(8*pi)
    ru=1e-6/hc;factor=80*C*float(zeta(5));maxr=(factor/(2*rho))**.25
    sharp=brentq(lambda x:sumrule(x,ms)-2*rho,.8,200)
    massbound=sqrt(2*factor/(3*M*M*ru**4))
    table=[]
    for R in [ru,8.,12.,16.,d['conditional_radius'][0]['R'],19.5,sharp*.999,sharp*1.001]:
        b0,p0,curv=stationary(R,ms)
        # Solve the two independent constraints in the matter frame.
        t=p0-rho;L=b0-t/(pi*R)
        ref,K,d1,m2=independent(R,L,t,ms,M)
        rhs=sumrule(R,ms);expected=2*(rhs-2*rho)/(3*M*M)
        assert abs(ref-rho)/rho<2e-10 and abs(d1)/rho<2e-10 and abs(K+2*ref-rhs)/abs(rhs)<5e-10
        assert abs(m2-expected)<1e-9*abs(expected)
        row=dict(R_um=R*hc*1e6,tension_eV4=t,bulk_eV5=L,target_density_eV4=ref,
                 stable=m2>0,mass_squared_eV2=m2,mass_over_vacuum_H_squared=m2*3*M**2/rho,
                 stationarity_residual_over_target=d1/rho,counterterm_free_rhs=rhs,
                 mass_relative_precision_for_one_sigma_density=s/abs(K) if K else None)
        if m2>0:row['compton_Mpc']=hc/sqrt(m2)/inp['constants']['Mpc_m']
        table.append(row)
    offsets=[]
    for shift in (-4.,-1.,0.,1.,4.):
        R=18.2;t=shift*rho;L=stationary(R,ms)[0]-t/(pi*R)
        v,K,_,_=independent(R,L,t,ms,M)
        offsets.append(dict(tension_ratio=shift,rho_ratio=v/rho,curvature_ratio=K/rho,invariant_ratio=(2*v+K)/rho))
    assert np.ptp([v['invariant_ratio'] for v in offsets])<1e-10
    return dict(tower_assumptions='eight massless periodic boson degrees, twelve fermions with nonnegative periodic masses, circle potential, canonical radion; tree-level bulk and brane offsets both free',
           universal_upper_R_um_for_positive_density_and_mass=maxr*hc*1e6,
           mass_specific_upper_R_um_for_positive_density_and_mass=sharp*hc*1e6,
           for_all_R_at_least_one_um=dict(upper_scalar_mass_eV=massbound,lower_Compton_Mpc=hc/massbound/inp['constants']['Mpc_m'],
               upper_10_AU_over_range=10*149597870700.*massbound/hc),
           independent_nonzero_tension_examples=table,fixed_R_degeneracy=offsets)
if __name__=='__main__':
    print(json.dumps(run(json.loads(Path('inputs/rolling-measurements.json').read_text()),
              json.loads(Path('results/rolling-radius.json').read_text())),indent=2))
