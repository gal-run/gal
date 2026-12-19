"""Complete fixed-charge composition across an intermediate oscillator surface.

This analytic control followed the finite-cone measurements. Both halves use a
positive free Hamiltonian. A metric perturbation of two prescribed scale factors
is a laboratory transfer calculation, not a new Friedmann history.
"""
from math import comb, log
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import eigh_tridiagonal


def segment(a,m,dt):
    t=m*a*dt;c=np.cos(t);s=np.sin(t)
    return np.array([[c,s/a**3],[-a**3*s,c]])


def squeeze(g):
    return np.diag([g,1/g])


def mode(S):
    a,b,c,d=S.ravel()
    return (a+d+1j*(c-b))/2,(a-d+1j*(c+b))/2


def ladder(n,size):
    return np.diag(np.sqrt(np.arange(1,size)*(n+np.arange(1,size))),k=-1)


def fock_step(a,m,dt,n,raise_pair):
    k=np.arange(len(raise_pair))
    f=m/a**2;g=m*a**4
    energies,vectors=eigh_tridiagonal((f+g)/2*(2*k+n+1),(g-f)/2*np.diag(raise_pair,k=-1))
    return (vectors*np.exp(-1j*dt*energies))@vectors.T


def squeeze_unitary(g,R):
    # The Hermitian generator i(R-R.T) becomes real symmetric after a fixed phase rotation.
    phases=(1j)**np.arange(len(R))
    values,vectors=eigh_tridiagonal(np.zeros(len(R)),np.diag(R,k=-1))
    complex_vectors=phases[:,None]*vectors
    return (complex_vectors*np.exp(-1j*log(g)*values))@complex_vectors.conj().T


def exact_return(S,n):
    u,_=mode(S)
    return np.conjugate(u)**(-n-1)


def estimate(lam,detector):
    left=segment(.91+.30*lam,2.3,.71); right=segment(1.14+.65*lam,2.3,.89)
    return exact_return(squeeze(detector)@right@left,1)/exact_return(squeeze(detector)@right@left,0)


def main(dest):
    print("Evaluating charge-sector composition",flush=True)
    m=2.3; a=.91; b=1.14; left=segment(a,m,.71);right=segment(b,m,.89)
    rows=[]; errors=[];truncation=[]
    for final in (1.,1.22):
        D=squeeze(final)
        full=D@right@left
        by_n={}
        for n in (0,1,2):
            last=None
            for size in (32,64):
                R=ladder(n,size)
                Uleft=fock_step(a,m,.71,n,R)
                Uright=fock_step(b,m,.89,n,R)
                UD=squeeze_unitary(final,R)
                amp=(UD@Uright@Uleft)[0,0]
                errors.append(abs(amp-exact_return(full,n)))
                if last is not None:truncation.append(abs(amp-last))
                last=amp
            by_n[n]=last
        differences=[]
        for g in (.65,1.,1.45):
            C=squeeze(g);u1,v1=mode(C@left);u2,v2=mode(D@right@np.linalg.inv(C))
            pair=-np.conjugate(v2*np.conjugate(v1)/(u2*u1))
            if abs(pair)>=1:raise ValueError("pair expansion does not converge")
            summed=[]
            for n in (0,1,2):
                partial=sum(comb(k+n,n)*pair**k for k in range(256))/np.conjugate(u2*u1)**(n+1)
                summed.append(partial)
                errors.append(abs(partial-by_n[n]))
            single=1/np.conjugate(u2*u1)
            all_states=summed[1]/summed[0]
            wrong=float(abs(single-all_states))
            rows.append(dict(final_chart=final,intermediate_chart=g,pair_series_abs_ratio=float(abs(pair)),
                             complete_relative_amplitude=[float(all_states.real),float(all_states.imag)],
                             intermediate_single_occupation_error=wrong))
            differences.append(wrong)
        assert max(differences)>.02
    derivatives=[]
    for g in (1.,1.22):
        vals=[np.angle(estimate(h/2,g)/estimate(-h/2,g))/h for h in (2e-4,1e-4)]
        assert abs(vals[1]-vals[0])<2e-7
        derivatives.append(float(vals[1]))
    assert max(errors)<3e-11 and max(truncation)<3e-11
    # Preserve the original 0.01 effect-size criterion as a scientific outcome.
    separation=abs(derivatives[0]-derivatives[1])
    doc={"cases":rows,"number_sectors":[0,1,2],"Fock_basis_sizes":[32,64],"pair_terms":256,
         "laboratory_history":{"scale_factors":[a,b],"mass":m,"conformal_durations":[.71,.89],"scale_derivatives":[.30,.65]},
         "max_complete_sum_vs_Fock_error":float(max(errors)),"max_Fock_truncation_change":float(max(truncation)),
         "final_chart_scales":[1.,1.22],"normalized_return_phase_gradients":derivatives,
         "gradient_separation":separation,"effect_size_threshold":.01,
         "effect_exceeds_threshold":separation>.01,
         "meaning":"A complete intermediate sum removes the arbitrary intermediate chart. Every chosen final detector obeys composition; their return-phase gradients can differ."}
    dest.write_text(json.dumps(doc,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("GLUING",json.dumps({k:v for k,v in doc.items() if k not in ("cases","meaning","laboratory_history")}))


if __name__=="__main__":main(Path(sys.argv[1]))
