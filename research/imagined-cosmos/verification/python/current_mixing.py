"""Propagate the positive low-energy mode of a locally matched two-tensor kinetic model."""
import json
from pathlib import Path
import numpy as np
import mpmath as mp
from scipy.linalg import eigh
from current_flight import CFG,MPC_KM
def run():
    data=CFG["source"];z=data["cosmological_z"];dz=data["z_error"]
    def ceiling(z,hh,om,lag,intrinsic):
        mp.mp.dps=55;z,h,o,t,L=[mp.mpf(str(x)) for x in (z,hh,om,lag,intrinsic)];h/=mp.mpf(str(MPC_KM))
        E=lambda u:mp.sqrt(o*(1+u)**3+1-o)
        tau=lambda x,y:mp.quad(lambda u:1/((1+u)*E(u)),[x,y])
        a=mp.findroot(lambda u:tau(0,u)-h*t,h*t);e=mp.findroot(lambda u:tau(z,u)-h*L,z+h*L)
        d=mp.quad(lambda u:1/E(u),[0,z])
        # Rationalized small-eta residual avoids cancellation of the signal.
        base=mp.quad(lambda u:1/E(u),[a,e])-d
        def residual(eta):
            return base+mp.quad(lambda u:eta*((1+u)**4-1)/((mp.sqrt(1+eta*((1+u)**4-1))+1)*E(u)),[a,e])
        eta=mp.findroot(residual,(mp.mpf(0),mp.mpf("1e-12")))
        return float(eta)
    # Check the normal-mode limit directly with a well-conditioned basis. The
    # null and heavy mass eigenvectors are normalized before adding gradients.
    tests=[]
    for eps in (.1,.4,1.):
        f=eps*eps/(1+eps*eps);R=np.array([[1,-eps],[eps,1.]])/np.sqrt(1+eps*eps)
        for z1 in (.01,.1,.5):
            speeds=np.array([(1+z1)**-4,1.]);K=R.T@np.diag(speeds)@R
            pred=K[0,0]
            for k in (.01,.03):
                lam=eigh(k*k*K+np.diag([0.,1+eps*eps]),eigvals_only=True)[0]
                # Schur-complement coefficient is the first finite-frequency correction.
                estimate=pred-k*k*K[0,1]**2/(1+eps*eps)
                tests.append(dict(eps=eps,z=z1,k_over_M=k,exact_phase_squared=lam/k**2,
                    low_energy=pred,corrected=estimate,corrected_error=abs(estimate-lam/k**2)))
            assert abs(pred/speeds[0]-(1+f*((1+z1)**4-1)))<1e-13
    t=data["lag_s"]+2*data["lag_sigma_s"]
    grid=[ceiling(zz,h,o,t,0) for zz in (z-2*dz,z,z+2*dz) for h in (67,74) for o in (.25,.35)]
    nominal=ceiling(z,70,.30,t,0)
    relaxed=ceiling(z,70,.30,t,-10)
    return dict(model="Two normalized tensor helicity amplitudes, mass potential M²(H−epsilon h)²/2, locally equal cone speeds, one metric cone and one fixed rod cone, k_phys below heavy threshold along path.",
        maximum_positive_mixing_fraction=nominal,upper_bound_eps_sqrt_ZH_over_Zh=np.sqrt(nominal/(1-nominal)),
        lag_2sigma_geometry_grid_upper_limit_range=[min(grid),max(grid)],allow_gamma_lead_10s_limit=relaxed,
        finite_frequency_examples=tests,largest_corrected_phase_speed_squared_error=max(x["corrected_error"] for x in tests))
if __name__=="__main__":print(json.dumps(run(),indent=2))
