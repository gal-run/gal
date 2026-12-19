"""Signature of the lapse-reduced real Euclidean radial functional along the matched trajectory."""
import json
import math
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.linalg import eigvalsh
from numpy.polynomial.legendre import leggauss
from holonomy_circle import V, DATA, save
from holonomy_decay import Radion, SQ2
from holonomy_shoot import shoot


def sample(rad, res, db):
    # Use the constrained proper-time solution; invert b(r) on the selected monotone patch.
    out, sol=shoot(rad,res["R_center"],res["central_linear_seed_eps"],res["rtol"],target=rad.xf+res["matching_displacement"],detail=True)
    assert out["event"]=="crossed"
    def state(t):
        x,p,z=sol.sol(t)
        b=np.exp(t+z);v,vx=rad.pot(x); y=np.exp(z)*p
        Q=1-b*b*v;D=np.sqrt(Q+y*y/2)
        return x,b,y,v,vx,Q,D
    def Q(t):return state(t)[5]
    ts=np.linspace(sol.t[0],sol.t[-1],900)
    zeros=[brentq(Q,l,r) for l,r in zip(ts,ts[1:]) if Q(l)*Q(r)<0]
    assert len(zeros)==2
    tp=minimize_scalar(Q,bounds=tuple(zeros),method="bounded",options={"xatol":1e-12}).x
    def logb(t):return t+sol.sol(t)[2]
    t0,t1=zeros
    # Interval central in log b on which eliminating the lapse is nonsingular.
    l0,l1=map(logb,zeros); width=l1-l0
    ll=l0+.16*width;rr=l0+.84*width
    u,wt=leggauss(db)
    f=(1+u)/2;weights=wt*.5*(rr-ll)
    freq=np.array([4,7,10,13,16,19])
    matrix=np.zeros((len(freq),len(freq))); norm=np.zeros_like(matrix)
    for t,w in zip(f,weights):
        l=ll+t*(rr-ll)
        loc=brentq(lambda v:logb(v)-l,t0,t1)
        x,b,y,v,vx,q,D=state(loc)
        assert q<0
        wave=np.exp(4-1/(t*(1-t)))
        dw=wave*(1-2*t)/(t*(1-t))**2
        modes=wave*np.sin(2*np.pi*freq*t)
        dm=(dw*np.sin(2*np.pi*freq*t)+wave*2*np.pi*freq*np.cos(2*np.pi*freq*t))/(rr-ll)
        A=b*D**3/q
        cross=-b**3*y*vx/(2*q)
        C=b**3*rad.second(x)/D+b**5*vx**2/(2*D*q)
        matrix+=w*(A*np.outer(dm,dm)+cross*(np.outer(dm,modes)+np.outer(modes,dm))+C*np.outer(modes,modes))
        norm+=w*np.outer(modes,modes)
    eig=eigvalsh(matrix,norm)
    return dict(zero_log_b=[l0,l1],min_Q=Q(tp),min_Q_inverse_length_eV=float(rad.hb*np.exp(state(tp)[0]/SQ2)),
                log_b_test_interval=[ll,rr],normalized_variation_eigenvalues=eig.tolist(),
                all_six_negative=bool(eig[-1]<0),quadrature_nodes=db)


def main():
    j=json.loads((V/"results/holonomy-bounce.json").read_text())["cases"][0]
    rad=Radion("one_keV",j["mesh"])
    a=sample(rad,j,160);b=sample(rad,j,260)
    assert a["all_six_negative"] and b["all_six_negative"]
    assert np.allclose(a["normalized_variation_eigenvalues"],b["normalized_variation_eigenvalues"],rtol=2e-6)
    ht=rad.hb*np.exp(rad.true/SQ2)
    me=DATA["electron_MeV"]*1e6;mpi=DATA["pion_charged_MeV"]*1e6
    # Thermal first angular derivative: electron >= first integral / 4;
    # charged boson <= first integral / (1-exp(-m_pi L))^2.
    charged_ratio=(2*(mpi/me)**2*np.exp(-(mpi-me)/ht)/(1-np.exp(-mpi/ht))**2)
    assert 0<charged_ratio<1
    save("modes",dict(radial_real_gauge=[a,b],charged_pion_to_electron_derivative_uniform_upper=charged_ratio,
        statement="Six negative directions in the real O(3) areal-gauge reduced functional on a patch with Q<0, away from its zeros. These do not settle the constrained gravitational contour or a decay rate. The charged Wilson angle is a minimum for the retained particles throughout the tested path."))
    print("MODES",json.dumps(a),charged_ratio)


if __name__=="__main__":main()
