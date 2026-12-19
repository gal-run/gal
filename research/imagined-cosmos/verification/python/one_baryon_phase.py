"""Projected propagation, changes of endpoint basis, and a physically applied clock phase."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import expm


def unitary(rng, n):
    a=rng.normal(size=(n,n))+1j*rng.normal(size=(n,n))
    q,r=np.linalg.qr(a)
    return q@np.diag(np.exp(-1j*np.angle(np.diag(r))))


def spectral(rng):
    # A manufactured interacting one-particle sector, in units of the ground-state mass.
    # Its internal basis is deliberately different from its mass eigenbasis.
    n=4
    rotation=unitary(rng,n)
    energies=np.array([1.,1.8,2.3,4.2])
    vacuum=4.3
    h=rotation@np.diag(vacuum+energies)@rotation.conj().T
    psi=rotation[:,0]
    ops=np.array([1,2,3,4])/np.sqrt(30)
    preparation=rotation@ops
    real_times=np.array([.21,.31,.13,.27])
    shapes=np.array([0.,1.3,.4,0.])
    arbitrary=[unitary(rng,n) for _ in range(len(real_times)+1)]
    def propagator(eps, rebased=False):
        links=real_times*(1+eps*shapes)
        v=arbitrary[0].conj().T@psi if rebased else psi.copy()
        for j,step in enumerate(links):
            mat=expm(-1j*h*step)
            if rebased:mat=arbitrary[j+1].conj().T@mat@arbitrary[j]
            v=mat@v
        final=arbitrary[-1].conj().T@psi if rebased else psi
        return np.vdot(final,v)/np.exp(-1j*vacuum*sum(links))
    eps=1e-4
    z=propagator(0)
    same=propagator(0,True)
    def derivative(rebased):
        return np.angle(propagator(eps,rebased)/propagator(-eps,rebased))/(2*eps)
    expected=-float(real_times@shapes)
    assert abs(z-same)<5e-14 and abs(derivative(True)-expected)<1e-10
    # Euclidean vacuum ratio evaluated after removing the vacuum energy exactly.
    def C(t):
        return float(np.vdot(preparation,expm(-(h-vacuum*np.eye(n))*t)@preparation).real)
    slopes=[]
    for t in (0.,2.,5.,10.,24.):
        e=np.log(C(t)/C(t+1))
        other=np.log((ops**2@np.exp(-energies*t))/(ops**2@np.exp(-energies*(t+1))))
        assert abs(e-other)<3e-13
        slopes.append([t,e])
    assert abs(slopes[-1][-1]-1)<2e-8 and slopes[0][-1]>1.8
    return {"method":"manufactured finite-sector control, not a QCD lattice simulation",
            "normalized_lapse_integral":-expected,"compact_phase_derivative":derivative(False),
            "rebased_derivative":derivative(True),"rephase_amplitude_error":float(abs(z-same)),
            "ground_state_overlap_squared":float(ops[0]**2),"finite_Euclidean_time_slopes":slopes}


def coherent():
    # Two clock-labelled geometry branches, both carrying one baryon. All phases are dimensionless.
    q=np.diag([1.,1.]); x=np.array([[0.,1.],[1.,0.]])
    incoming=np.array([1,1],dtype=complex)/np.sqrt(2)
    times=np.array([.6,1.9])
    phase0=np.array([.31,-.22])
    bare=np.diag(np.exp(1j*phase0))
    rho=np.outer(incoming,incoming.conj())
    results=[]
    for alpha in (0.,.25,.5,1.):
        face=np.diag(np.exp(1j*alpha*times))
        joint=face@bare
        after=joint@rho@joint.conj().T
        expectation=float(np.trace(x@after).real)
        predicted=np.cos(phase0[1]-phase0[0]+alpha*(times[1]-times[0]))
        assert abs(expectation-predicted)<1e-14
        # Passive frame change transforms measurement and state together.
        old=bare@rho@bare.conj().T
        passive=float(np.trace((face@x@face.conj().T)@after).real)
        assert abs(passive-np.trace(x@old).real)<1e-14
        # A true same-clock interferometer sees only a scalar endpoint factor.
        control=np.exp(1j*alpha*.75)*bare
        assert np.linalg.norm(control@rho@control.conj().T-old)<1e-14
        vacuum=np.exp(1j*alpha*0*times)
        glued=np.exp(1j*alpha*(times-1.2))*np.exp(1j*alpha*(1.2-.32))
        assert np.max(abs(glued-np.exp(1j*alpha*(times-.32))))<1e-15
        assert np.linalg.norm(joint.conj().T@q@joint-q)<1e-14 and np.all(vacuum==1)
        assert abs(np.trace(after)-1)<1e-14 and abs(np.trace(x@np.diag(np.diag(after))))<1e-14
        results.append({"alpha":alpha,"coherent_X":expectation,"passive_relabel_X":passive,
                        "inclusive_trace":float(np.trace(after).real),"incoherent_X":0})
    return results


def inclusive_matter():
    """Sum over final states before taking the relative-metric derivative."""
    rng=np.random.default_rng(174)
    energies=np.array([1.,1.45,2.1])
    basis=unitary(rng,3)
    h=basis@np.diag(energies)@basis.conj().T
    common=unitary(rng,3)
    rows=[]
    for weights in (np.array([1.,0,0]),np.array([.6,.3,.1])):
        rho=basis@np.diag(weights)@basis.conj().T
        energy=float(weights@energies)
        variance=float(weights@((energies-energy)**2))
        def influence(delta,alpha=0):
            tp,tm=.81+delta/2,.81-delta/2
            plus=common@expm(-1j*h*tp)*np.exp(1j*alpha*tp)
            minus=common@expm(-1j*h*tm)*np.exp(1j*alpha*tm)
            return np.trace(plus@rho@minus.conj().T)
        step=.0002
        for delta in (-.34,0,.27):
            analytic=weights@np.exp(-1j*energies*delta)
            assert abs(influence(delta)-analytic)<3e-15
        def slope(alpha):
            small=np.angle(influence(step,alpha)/influence(-step,alpha))/(2*step)
            large=np.angle(influence(2*step,alpha)/influence(-2*step,alpha))/(4*step)
            return float((4*small-large)/3)
        spread=2*(1-abs(influence(step)))/step**2
        assert abs(slope(0)+energy)<1e-10 and abs(slope(.25)+energy-.25)<1e-10
        assert abs(spread-variance)<1e-7
        rows.append({"weights":weights.tolist(),"energy_in_ground_mass_units":energy,
                     "energy_variance":variance,"diagonal_trace":float(influence(0).real),
                     "relative_time_phase_slope":slope(0),"slope_with_applied_alpha_025":slope(.25),
                     "overlap_visibility_curvature":float(spread)})
    return rows


def main(dest):
    controls=[spectral(np.random.default_rng(seed)) for seed in (27,53,260,4051)]
    rows=coherent()
    assert abs(rows[1]["coherent_X"]-rows[0]["coherent_X"])>.05
    result={"monopole_zeta_for_fixed_state":1,"inclusive_histories":inclusive_matter(),"phase_controls":controls,"coherence":rows,
            "assumptions":"Stable nonrelativistic particle, leading soft-metric order, vacuum divided out. The joint boundary control specifies an additional clock-dependent preparation/readout. Equal endpoint data fix the same response.",
            "clock_shift":"B = alpha m integral_boundary tau J.dSigma; zeta_b=1-alpha for calibrated comoving clocks that follow the history."}
    Path(dest).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("PHASE",[(r["alpha"],r["coherent_X"],r["passive_relabel_X"]) for r in rows],
          "lapse",controls[0]["compact_phase_derivative"],"long-time slope",controls[0]["finite_Euclidean_time_slopes"][-1])


if __name__=="__main__":
    main(sys.argv[1])
