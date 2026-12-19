"""Compare a compact holonomy's canonical momentum with the independently evaluated winding sum."""
import json,math
from pathlib import Path
import mpmath as mp
import numpy as np
from scipy.linalg import expm

def run():
    mp.mp.dps=80
    cases=[]
    for width in (.7,2.,6.,20.):
        a=mp.mpf(str(width))
        for theta in ('0','.07','.43','.98','1.13'):
            t=mp.mpf(theta)
            direct=mp.fsum(mp.exp(-n*n/(2*a*a))*mp.cos(2*mp.pi*n*t) for n in range(-int(20*width)-8,int(20*width)+9))
            dual=mp.sqrt(2*mp.pi)*a*mp.fsum(mp.exp(-2*mp.pi**2*a*a*(t-j)**2) for j in range(-9,11))
            err=abs(direct-dual)/(mp.sqrt(2*mp.pi)*a);assert err<mp.mpf('1e-70')
            cases.append(dict(width=width,theta=theta,winding=float(direct),canonical=float(dual),absolute_normalized_error=float(err)))
    coh=[]
    ns=np.array([1,4,9]);amps=np.sqrt([.2,.5,.3]);rho=amps[:,None]*amps[None,:]
    for shift in (0.,.125,1/3,.5,1.):
        U=expm(2j*np.pi*shift*np.diag(ns));rr=U@rho@U.conj().T
        fidelity=float(np.real(amps@rr@amps));ind=abs(sum(amps**2*np.exp(2j*np.pi*ns*shift)))**2
        assert abs(fidelity-ind)<2e-15 and np.max(abs(np.diag(rr)-np.diag(rho)))<1e-14
        pair=abs(.5*(np.exp(2j*np.pi*shift)+np.exp(8j*np.pi*shift)))**2
        coh.append(dict(vacuum_phase_shift=shift,two_sector_return_probability=float(pair),three_sector_return_probability=float(ind),
            density_matrix_probability_error=abs(fidelity-ind),
            max_diagonal_change=float(np.max(abs(np.diag(rr)-np.diag(rho))))))
    obs=mp.mpf(str(json.loads(Path('inputs/fourform/parent-scales.json').read_text())['rho_eV4']))
    # EW scale determined independently by muon decay (CODATA/PDG Fermi constant).
    GF=mp.mpf('1.1663787e-5');v=1/mp.sqrt(mp.sqrt(2)*GF)*1e9
    M=mp.mpf('2.435e27')
    table=[]
    for name,mu in [('electroweak',v),('reduced_Planck',M),('one_milli_eV',mp.mpf('.001'))]:
        step=mu**4
        table.append(dict(reference_scale=name,mu_eV=float(mu),log10_step_over_observed_if_unit_ratio=float(mp.log10(step/obs)),minimum_slope_over_charge_for_uniform_observed_tolerance=float(step/(2*obs))))
    return dict(dual_sums=cases,coherent_cases=coh,periodic_gcd=int(np.gcd.reduce(np.diff(ns))),
        canonical_mesh=table,maximum_mu_for_unit_ratio_meV=float((2*obs)**mp.mpf('.25')*1000),
        assumptions='The classical spacetime four-cycle winding and the canonical momentum on a compact spatial three-cycle are different constructions. A periodic one-coordinate rotor has integer momentum up to a fixed theta offset. Winding amplitudes use an illustrative Gaussian regulator and a coherent projection. No membrane transition or direct flux measurement is assumed. Diagonal observables alone are insensitive to the relative phase.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
