"""Vacuum-subtracted region entropy of a conformally coupled real scalar on an Einstein three-sphere."""
import json
import math
import numpy as np
from scipy.integrate import quad
from scipy.linalg import cholesky, eigvalsh, eigh_tridiagonal
from scipy.special import xlogy

def coefficients(theta):
    s,c=math.sin(theta),math.cos(theta)
    integral=s**3/3-c*(theta/2-math.sin(2*theta)/4)
    numerical=quad(lambda t:math.sin(t)**2*(math.cos(t)-c),0,theta,epsabs=1e-14)[0]
    assert abs(integral-numerical)<1e-13
    return 4*integral/s,2*s*s/3

def thermal_energies(beta):
    n=np.arange(1,64,dtype=float)
    q=np.exp(-beta*n)
    return float((n**3)@(q/(1-q))),float(n@(q/(1-q)))

def entropy(X,P):
    L=cholesky(X,lower=True,check_finite=False)
    squared=eigvalsh(L.T@P@L,check_finite=False)
    assert squared.min()>.249999999
    occupation=np.maximum(np.sqrt(squared)-.5,0)
    return float(np.sum((1+occupation)*np.log1p(occupation)-xlogy(occupation,occupation)))

def grid_result(N,ell_max,betas):
    h=math.pi/(N+1); chi=np.arange(1,N+1)*h
    cuts=sorted({int(np.floor((N+1)*frac)) for frac in (1/3,.5,2/3)})
    keys=[(cut,b) for cut in cuts for b in betas]
    sums={key:0. for key in keys}
    omega_checks=[];angular_tail={key:0. for key in keys}
    for ell in range(ell_max+1):
        diagonal=2/h**2+ell*(ell+1)/np.sin(chi)**2
        values,V=eigh_tridiagonal(diagonal,np.full(N-1,-1/h**2),check_finite=False)
        omega=np.sqrt(values)
        omega_checks.append(float(abs(omega[0]/(ell+1)-1)))
        for cut in cuts:
            v=V[:cut,:];xt=v/(2*omega);pt=v*(omega/2)
            X=xt@v.T;P=pt@v.T;S0=entropy(X,P)
            for b in betas:
                boltz=np.exp(-b*omega);delta=2*boltz/(1-boltz)
                dS=entropy(X+(xt*delta)@v.T,P+(pt*delta)@v.T)-S0
                sums[cut,b]+=(2*ell+1)*dS
                if ell>ell_max-3:angular_tail[cut,b]+=(2*ell+1)*dS
    rows=[]
    for (cut,b),dS in sums.items():
        theta=(cut+.5)*h
        bulk,edge=coefficients(theta);E,E2=thermal_energies(b)
        Kbulk,Kedge=bulk*E,edge*E2
        horizon=8*(E+1/240)*math.sin(theta)**2/3
        rows.append(dict(theta=theta,beta=b,entropy_change=dS,bulk=Kbulk,edge=Kedge,
                         excess_over_bulk=dS-Kbulk,corrected_relative_entropy=Kbulk+Kedge-dS,
                         ratio_to_horizon=dS/horizon,relative_to_first_law=dS/(Kbulk+Kedge),
                         last_three_angular_contribution=angular_tail[cut,b]))
    return dict(radial_sites=N,ell_max=ell_max,max_lowest_mode_relative_error=max(omega_checks),rows=rows)

def main():
    betas=(2.,4.,6.,8.)
    study=[grid_result(n,14,betas) for n in (48,96,192)]
    # Independent angular convergence; the vacuum divergence was subtracted at equal cutoff for each l.
    check=grid_result(96,19,(2.,8.))
    angular=max(abs(next(r['entropy_change'] for r in study[1]['rows'] if r['theta']==s['theta'] and r['beta']==s['beta'])-
                    s['entropy_change']) for s in check['rows'])
    def half(x,b):return next(r for r in x['rows'] if abs(r['theta']-math.pi/2)<1e-10 and r['beta']==b)
    at8=half(study[-1],8.);at2=half(study[-1],2.)
    assert angular<2e-6 and at8['excess_over_bulk']>0 and .92<at8['relative_to_first_law']<1.015
    assert all(row['corrected_relative_entropy']>-2e-5 for row in study[-1]['rows'])
    assert all(row['ratio_to_horizon']<.75 for row in study[-1]['rows'] if row['theta']<=math.pi/2+1e-10)
    radial={str(b):[half(x,b)['entropy_change'] for x in study] for b in betas}
    print(json.dumps(dict(geometry='unit Einstein three-sphere',subsystem='radial oscillator sites inside a spherical cap',
        casimir_scalar_energy_R=1/240,grids=study,independent_angular_cutoff_error=angular,
        radial_hemisphere_convergence=radial,hemisphere_cold=at8,hemisphere_warm=at2),indent=2))
if __name__=='__main__':main()
