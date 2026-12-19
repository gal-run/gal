"""Compare the continuum collisionless response, symmetric stream spectrum and unsymmetrized evolution."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigvalsh
from scipy.optimize import brentq
from scipy.special import roots_legendre
from neutrino_relic import Relic,masses,result

def dispersion(spec,charges,M,k,gamma):
    weights=np.array([r.dynamic_s(gamma/k) for r in spec])
    return M+(k*k+gamma*gamma)*np.eye(len(M))-charges.T@(weights[:,None]*charges)

def growth(spec,charges,M,k):
    def eigen(g): return eigvalsh(dispersion(spec,charges,M,k,g))
    initial=eigen(0)
    high=2*np.sqrt(max(1.,np.linalg.norm(charges.T@np.diag([r.s for r in spec])@charges,2)))
    return [brentq(lambda z:eigen(z)[i],0,high,xtol=2e-14) for i in range(len(M)) if initial[i]<0]

def stream_data(m,charges,k,order,nang,paired):
    # Direct angular discretization of an individual particle stream.
    mu,wa=roots_legendre(nang)
    if paired: mu,wa=(mu+1)/2,wa/2
    else: wa=wa/2
    speeds=[]; vectors=[]
    for mass,charge in zip(m,charges):
        r=Relic(mass,order=order)
        speeds.extend((k*r.v[:,None]*mu).ravel())
        strength=np.sqrt(r.static_weight[:,None]*wa).ravel()
        vectors.extend(strength[:,None]*charge)
    return np.array(speeds),np.array(vectors)

def symmetric_roots(m,charges,M,k,order=4,nang=6):
    d,V=stream_data(m,charges,k,order,nang,True)
    dim=len(M)
    A=np.diag(np.r_[np.zeros(dim),d*d])
    A[:dim,:dim]=M+k*k*np.eye(dim)
    A[:dim,dim:]=-(d[:,None]*V).T;A[dim:,:dim]=A[:dim,dim:].T
    lambdas=eigvalsh(A,subset_by_index=[0,dim-1],driver="evr")
    return np.sqrt(-lambdas[lambdas < -1e-12]).tolist()

def direct_growth(m,charges,M,k,gamma):
    d,V=stream_data(m,charges,k,6,16,False)
    dim=len(M);v2=M+k*k*np.eye(dim)
    def rhs(t,state):
        field,velocity,h=state[:dim],state[dim:2*dim],state[2*dim:]
        return np.r_[velocity,-v2@field+V.T@h,1j*d*(V@field-h)]
    initial=np.zeros(2*dim+len(d),dtype=complex);initial[:dim]=np.linspace(1,.3,dim)
    times=np.linspace(22/gamma,27/gamma,73)
    sol=solve_ivp(rhs,(0,times[-1]),initial,t_eval=times,method="DOP853",rtol=2e-8,atol=1e-11)
    assert sol.success
    amp=np.linalg.norm(sol.y[:dim].real,axis=0)
    return dict(slope=np.polyfit(times,np.log(amp),1)[0],initial_projection="field displacement and zero velocities and distribution perturbations",
                time_start=times[0],time_end=times[-1],stream_count=len(d))

def main():
    m=masses(.001,"normal");spec=[Relic(z) for z in m]
    s=np.array([r.s for r in spec]);b=np.array([r.b for r in spec]);unit=b/np.sqrt(s)
    relative=np.array([unit[1],-unit[0],0]);relative/=np.linalg.norm(relative)
    M=np.eye(2)
    charges=np.column_stack((2.7*relative,[0,0,.4]))/np.sqrt(s)[:,None]
    common=charges.T@b;u=charges@np.linalg.solve(M,common)
    # A pure compensated mode uses no second scalar; the full example below has two independent fields.
    qc=charges[:,:1];B=float((qc.T@b)[0]);K=sum(r.K for r in spec);h=sum(r.enthalpy for r in spec)
    k=.25
    models={"stable":.2*charges,"compensated":qc,"two_fields":charges,
            "two_unstable":np.column_stack((2.7*relative,[0,0,2.2]))/np.sqrt(s)[:,None]}
    records={}
    for name,q in models.items():
        massmatrix=M[:q.shape[1],:q.shape[1]]
        rates=growth(spec,q,massmatrix,k)
        stream=symmetric_roots(m,q,massmatrix,k)
        refined=symmetric_roots(m,q,massmatrix,k,6,9)
        assert len(rates)==len(stream)==len(refined)
        if rates: assert np.allclose(rates,refined,rtol=.001,atol=1e-9),(name,rates,refined)
        records[name]=dict(rates=rates,stream_coarse=stream,stream_fine=refined,
             static_eigen=eigvalsh(dispersion(spec,q,massmatrix,k,0)).tolist())
    direct=direct_growth(m,qc,M[:1,:1],k,records["compensated"]["rates"][0])
    assert abs(direct["slope"]/records["compensated"]["rates"][0]-1)<.003, (direct,records)
    assert abs(B)<1e-14*np.linalg.norm(unit) and (K-B**2)>0
    rng=np.random.default_rng(5813);residuals=[];signs=[]
    for _ in range(250):
        # Imaginary part of the contracted dispersion in the independent angular representation.
        z=rng.uniform(.01,3)+1j*rng.uniform(.01,2)
        t=10**rng.uniform(-5,2,30);weights=rng.uniform(0,2,30)
        D=1+k*k-z*z-np.sum(weights*t/(t-z*z))
        target=-(z*z).imag*(1+sum(weights*t/abs(t-z*z)**2))
        residuals.append(abs(D.imag-target)/(1+abs(target)));signs.append(D.imag<0)
    assert max(residuals)<1e-14 and all(signs)
    out=dict(k_over_scalar_mass=k,models=records,direct=direct,compensated_sound_squared=(K-B**2)/h,
             compensated_background_source=B,compensated_source_units="thermal b contracted with charge divided by scalar mass",
             relative_source_cancellation=abs(B)/np.linalg.norm(unit),complex_identity_max_relative=max(residuals),
             complex_frequencies_tested=len(signs),two_field_drifts=u.tolist())
    result("kinetic",out);print("KINETIC",out)
if __name__=="__main__": main()
