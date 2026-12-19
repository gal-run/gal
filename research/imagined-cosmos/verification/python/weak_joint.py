"""Simultaneous radius and singlet-phase stationary point of the compact determinant."""
import json
import mpmath as mp
import numpy as np
from scipy.special import kv, zeta
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from phase_matrix import V, reference
from weak_heavy import save
from weak_circle import B0,bessel,thermal,HBARC_UM_EV
from weak_texture import orientation,amplitude


def masses_at_phase(t,eig,D,scale,angle):
    a,b2,c2,d=orientation(t,eig)
    R=mp.matrix([[a,mp.sqrt(b2),0],[mp.sqrt(b2),0,mp.sqrt(c2)],[0,mp.sqrt(c2),d*mp.exp(1j*angle)]])
    rs=[mp.sqrt(v)*scale for v in mp.eighe(R*R.H,eigvals_only=True)]
    high=[(mp.sqrt(y*y+4*D**2)+y)/2 for y in rs]
    return sorted([*high,*[D**2/h for h in high]])


def winding_sum(y):
    if y>700:return 0.
    n=np.arange(1,max(4,int(40/y))+1)
    return float(np.sum(kv(1,n*y)/n))


def explicit_modes(L,sq,K,N=256):
    """Direct compact momenta, including a rigorous high-mode bracket from exp(-sum lambda/q)."""
    p=np.array(sq,dtype=float);freq=2*np.pi/L
    def mode(n):
        w=n*freq;s=w if n else 1.
        def f(t):
            q=t*t+(w/s)**2
            return t*t*q**3/np.prod(q+p/s**2)/s**3
        return quad(f,0,np.inf,epsabs=4e-29,epsrel=2e-12)[0]
    summed=mode(0)+2*sum(mode(n) for n in range(1,N+1))
    upper=2*np.pi/16*freq**-3*zeta(3,N+1)
    correction=2*np.pi/32*sum(p)*freq**-5*zeta(5,N+1)
    amplitude=2*float(K)/(4*np.pi**2*L)
    return [amplitude*(summed+upper-correction),amplitude*(summed+upper)]


def test(label,case,light):
    D=mp.mpf(str(case["Dirac_mass_eV"]));Hs=[D**2/m for m in light];scale=max(Hs)
    vals=sorted((h-z)/scale for h,z in zip(Hs,light))
    eig=[-vals[2],*vals[:2]];t=mp.mpf(case["matched_orientations"][0]["t"])
    K=amplitude(t,eig)*scale**6
    roots=masses_at_phase(t,eig,D,scale,mp.pi);sq=[m*m for m in roots]
    # Differentiate P = product(q+lambda) directly at a simple root.
    ds=[K*(-l)**3/mp.fprod(v-l for j,v in enumerate(sq) if i!=j) for i,l in enumerate(sq)]
    vac=-mp.fsum(l*d*(mp.log(l)-1) for l,d in zip(sq,ds))/(16*mp.pi**2)
    m=np.array(roots,dtype=float)
    out={}
    for bosons in (4,5):
        def val(s,kernel):
            L=np.exp(s);z=np.array([kernel(a*L) for a in m])
            return (-bosons*B0+2*sum(z[:,0]))/L**6,6*bosons*B0-2*sum(z[:,1]+2*z[:,0])
        root=brentq(lambda s:val(s,bessel)[1],-3,12)
        L=np.exp(root);u=val(root,bessel)[0]
        checked=minimize_scalar(lambda s:val(s,thermal)[0]/abs(u),bounds=(root-.7,root+.7),method="bounded")
        assert abs(checked.x-root)<3e-6 and abs(checked.fun+1)<2e-10
        metric=0.
        for y in L*m:
            if y>700:continue
            n=np.arange(1,max(4,int(np.ceil(40/y)))+1)
            metric+=2/(2*np.pi**2*L**6)*sum(4*y**3*kv(1,n*y)/n+y**4*kv(0,n*y))
        step=.0001
        check2=(val(root+step,bessel)[0]+val(root-step,bessel)[0]-2*u)/step**2
        assert metric>0 and abs(check2/metric-1)<8e-7
        finite=-mp.fsum(d*z*winding_sum(float(z)*L) for d,z in zip(ds,roots))/(2*mp.pi**2*L)
        minus=-float(vac+finite);assert minus>0 and u<0
        angular=minus/(2*L**2)
        bounds=None
        if label=="one_eV":
            bounds=explicit_modes(L,sq,K)
            assert bounds[0]*(1-2e-12)<=minus<=bounds[1]*(1+2e-12)
            assert (bounds[1]-bounds[0])/minus<2e-5
        out[bosons]=dict(L_inverse_eV=L,circumference_um=L*HBARC_UM_EV,
                 normalized_energy_eV4=u,radial_log_hessian_eV4=metric,
                 radial_curve=[[float(np.exp(u)*HBARC_UM_EV),float(val(u,bessel)[0])] for u in np.linspace(root-.3,root+1.2,85)],
                 angular_hessian_eV4=angular,mixed_hessian=0,radial_finite_difference_ratio=check2/metric,
                 angular_unweighted_over_reference=minus/(2*reference()),explicit_mode_derivative_bracket_eV4=bounds,
                 spectral_derivative_eV4=minus,normalized_relative_angular_to_radial=angular/metric)
    return out


def main():
    mp.mp.dps=95;src=json.loads((V/"results/weak-texture.json").read_text())
    light=list(map(lambda z:mp.mpf(str(z)),src["masses_eV"]))
    cases={key:test(key,v,light) for key,v in src["cases"].items()}
    for key,v in cases.items():
        print("JOINT",key,{k:a for k,a in v[5].items() if k!="radial_curve"},flush=True)
    save("joint",dict(cases=cases,minimum_phase_rad=np.pi,coordinates="log(L/L0) and phase in radians; L0 = 1/eV; U=(L0/L)^2[rho4+rhoC], in eV^4, before canonical kinetic factors.",
      minimum_zero="Noncompact 4D scalar potential set to zero at the same phase minimum. This is an assumed vacuum normalization.",
      boson_content="4: fixed phase, photon and graviton. 5: light, dynamical real phase at leading order in loops; tree-level massless scalar. Charged Wilson lines, other scalar directions and nonperturbative decays untested."))


if __name__=="__main__":
    main()
