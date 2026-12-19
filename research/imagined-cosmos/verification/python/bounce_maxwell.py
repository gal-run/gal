"""Exact free-photon thermodynamics on S^3 with dual spectral sums and integer Fock-state enumeration."""
import json
import math
from fractions import Fraction
import mpmath as mp
import numpy as np
from scipy.optimize import brentq, minimize_scalar

def modes(beta):
    """Direct transverse-vector mode sum. Dimensionless energies have units of hbar*c/R."""
    m=np.arange(2,max(60,math.ceil(89/beta)),dtype=float)
    q=np.exp(-beta*m); degeneracy=2*(m*m-1)
    L=-np.sum(degeneracy*np.log1p(-q))
    U=np.sum(m*degeneracy*q/(1-q))
    return float(L),float(U)

def wind(beta):
    """Expansion in integer thermal windings, with analytic upper bounds on both tails."""
    beta=mp.mpf(beta); cut=max(14,int(mp.ceil(49/beta)))
    q=mp.exp(-beta)
    def f(j):
        v=mp.exp(-beta*j)
        return 2*v*v*(3-v)/((1-v)**3*j),12*v*v/(1-v)**4
    pairs=[f(j) for j in range(1,cut+1)]
    L,U=(mp.fsum(v[i] for v in pairs) for i in (0,1))
    v=q**(cut+1)
    le=6*v*v/((cut+1)*(1-v)**3*(1-q*q))
    ue=12*v*v/((1-v)**4*(1-q*q))
    return L,U,le,ue

def degeneracies(N):
    """Fock counts from occupation factors, and a separate integer recursion from the logarithmic derivative."""
    counts=[1]+[0]*N
    for m in range(2,N+1):
        g=2*(m*m-1); last=counts.copy()
        for multiple in range(1,N//m+1):
            shift=m*multiple; weight=math.comb(g+multiple-1,multiple)
            for k in range(N-shift+1):counts[k+shift]+=weight*last[k]
    b=[0]*(N+1)
    for m in range(2,N+1):
        for j in range(m,N+1,m):b[j]+=2*m*(m*m-1)
    seq=[1]
    for n in range(1,N+1):
        v=sum(b[j]*seq[n-j] for j in range(1,n+1))
        assert v%n==0
        seq.append(v//n)
    assert counts==seq
    return counts

def entropy_ratio(beta,offset,hemisphere=True):
    L,U=modes(beta); full=3*(beta*U+L)/(8*(U+offset))
    return full/2 if hemisphere else full

def main():
    mp.mp.dps=65
    E0=mp.mpf(11)/120
    assert abs((mp.zeta(-3)-mp.zeta(-1))/E0-1)<mp.mpf('1e-59')
    root=brentq(lambda b:modes(b)[0]-b*float(E0),1,3,xtol=1e-14)
    independent=minimize_scalar(lambda b:-entropy_ratio(b,float(E0)),bounds=(.5,4),method='bounded',
                                options={'xatol':1e-13})
    assert abs(root-independent.x)<1e-7 and abs(-independent.fun-3*root/16)<1e-14
    def crossing(b):
        L,U=modes(b)
        return 3*(b*U+L)-16*U
    norm_beta=brentq(crossing,4,7,xtol=1e-14)
    L,U=modes(norm_beta)
    R=math.sqrt(U/(3*math.pi**2))
    scale=3/(2*R**2)
    cuts=[]
    for beta in (.3,.7,root,2,8/3,norm_beta,16/3,8):
        l,u,le,ue=wind(beta);dl,du=modes(beta)
        assert abs(dl/float(l)-1)<2e-14 and abs(du/float(u)-1)<2e-14 and max(le,ue)<mp.mpf('1e-37')
        cuts.append(dict(beta=beta,logZ=float(l),energy=float(u),entropy=float(beta*u+l),
                         absolute_logZ_tail=float(le),absolute_energy_tail=float(ue)))
    counts=degeneracies(160);be=mp.mpf(str(root))
    Z=mp.fsum(n*mp.exp(-be*j) for j,n in enumerate(counts))
    Ufrom=mp.fsum(j*n*mp.exp(-be*j) for j,n in enumerate(counts))/Z
    l,u,_,_=wind(be)
    fock_error=max(abs(mp.log(Z)/l-1),abs(Ufrom/u-1))
    assert fock_error<mp.mpf('1e-42')
    q=Fraction(11,80)
    z_bound=2*q*q*(3-q)/((1-q)**3*(1-q*q))
    exp_lower=sum(Fraction(2**k,math.factorial(k)) for k in range(7))
    assert exp_lower>1/q and z_bound<2*Fraction(11,120)
    sharp=[]
    for den in (3,6,9,12):
        width=10.**(-den); lo=root-width;hi=root+width
        flo=wind(lo);fhi=wind(hi)
        assert flo[0]>lo*E0 and fhi[0]+fhi[2]<hi*E0
        sharp.append([lo,hi])
    thresholds=[]
    for coefficient in (16/3,8/3):
        l,_,_,_=wind(coefficient)
        thresholds.append(dict(beta_for_saturation=coefficient,offset_at_tangent=float(l/coefficient)))
    curve=[dict(beta=float(b),physical_half=entropy_ratio(b,float(E0)),normal_half=entropy_ratio(b,0.),
                continuum_half=b/4) for b in np.geomspace(.10,12,101)]
    print(json.dumps(dict(casimir_E_R=float(E0),dimensionless_beta_peak=root,sharp_half_max=3*root/16,
            sharp_full_max=3*root/8,numerical_peak=independent.x,verified_root_brackets=sharp,
            rational_certificate=dict(q_bound=str(q),exp_two_lower=str(exp_lower),logZ_upper=str(z_bound),
            physical_logZ_at_two=modes(2)[0],twice_casimir=float(2*E0),hemisphere_entropy_ratio_upper=.375),
            normal_ordered=dict(beta=norm_beta,RT=1/norm_beta,energy_R=U,radius_reduced_Planck=R,
                                rho_lambda_over_M4=scale),thresholds=thresholds,cross_checks=cuts,
            fock_counts_first=counts[:11],highest_enumerated_energy=160,fock_relative_error=float(fock_error),curve=curve),indent=2))
if __name__=='__main__':main()
