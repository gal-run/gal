"""Retarded difference for two equal Gaussian masses moved from a common past.
Equation (7.11) of Arkani-Hamed et al., leading weak-field Newtonian limit.
Only new differential response since preparation appears in this observable.
"""
from pathlib import Path
import math,json
import numpy as np
from scipy.special import erf,spherical_jn,roots_legendre
from scipy.integrate import quad
ROOT=Path(__file__).resolve().parents[1]
def measure(days=1.,interval=3600.):
    jeans=json.loads((ROOT/'results/local-horizon-jeans.json').read_text())['benchmarks']
    shear=json.loads((ROOT/'results/local-horizon-shear.json').read_text())['electroweak']
    par=json.loads((ROOT/'inputs/local-horizon-physical.json').read_text())
    # kJ and Gamma in inverse metres and inverse seconds respectively.
    kj=100/jeans['inverse_wavenumber_cm']
    rate=jeans['g_at_ten_percent']*shear['target_H_eV']/par['hbar_eV_s']
    D,S,amp=.10,.03,.015
    duration=days*86400.;tau=rate*duration
    cycles=duration/interval
    F=erf(D/(math.sqrt(2)*S))-math.sqrt(2/math.pi)*(D/S)*math.exp(-D**2/(2*S*S))
    newton=F/(D*D)
    # <2 in Fourier space for two equally bounded histories. Integrating
    # the absolute projected Gaussian source retains the |cos(theta)| factor.
    bound=(16/(math.pi*kj**2*S**4*newton))*(2*math.sinh(tau/2)**2)
    def temporal(u):return amp*(1-np.cos(2*math.pi*cycles*u))/2
    # Compare Fourier and real-space calculations after dividing by tau².
    def fourier(nx,nt):
        x,w=roots_legendre(nx);k=(x+1)*8/S;w=w*8/S
        t,wt=roots_legendre(nt);t=(t+1)/2;wt=wt/2
        p=k/kj
        w2=4*tau*tau*p*p*(p*p-1)
        args=np.sqrt(np.abs(w2))[:,None]*(1-t)[None,:]
        g=np.sinc(args/np.pi)
        negative=w2<0
        small=args[negative]
        g[negative]=1+small**2/6+small**4/120 if np.max(small)<1e-4 else np.sinh(small)/small
        delta=spherical_jn(1,k[:,None]*(D+temporal(t)))-spherical_jn(1,k[:,None]*(D-temporal(t)))
        kernel=(g*delta)@((1-t)*wt)
        return float(8/(math.pi*kj**2*newton)*np.sum(w*k**3*np.exp(-.5*(S*k)**2)*kernel))
    def independent(t):
        h=temporal(t)
        def term(d):return d*math.exp(-d*d/(2*S*S))/S**5
        return (1-t)*(term(D+h)-term(D-h))
    # The omitted retardation term is O((Gamma T)^2) after this rescaling;
    # wave numbers beyond the Fourier integration domain have Gaussian tail e^-128.
    number=8/(math.sqrt(2*math.pi)*kj**2*newton)
    real=number*sum(quad(independent,i/cycles,(i+1)/cycles,epsabs=1e-11,epsrel=5e-13)[0] for i in range(round(cycles)))
    coarse,fine=fourier(150,580),fourier(230,850)
    assert abs(fine/real-1)<1e-9 and abs(coarse/fine-1)<2e-8
    result=dict(Gamma_inverse_seconds=rate,elapsed_seconds=duration,cycles=cycles,
        combined_gaussian_sigma_metres=S,central_separation_metres=D,one_arm_excursion_metres=amp,
        gamma_T=tau,absolute_response_bound_over_static_Newtonian=bound,signed_response_over_static_Newtonian=fine*tau*tau,
        required_fractional_1sigma_for_three_sigma=abs(fine*tau*tau)/3,Fourier_coarse_over_fine_error=abs(coarse/fine-1),
        independent_normalized_real_space_error=abs(real/fine-1),normalized_response_without_Gamma_T_squared=fine)
    assert abs(result['signed_response_over_static_Newtonian'])<bound
    return result
if __name__=='__main__':
    result=measure()
    (ROOT/'results/local-horizon-force.json').write_text(json.dumps(result,indent=2)+'\n')
    print('FORCE',json.dumps(result))
