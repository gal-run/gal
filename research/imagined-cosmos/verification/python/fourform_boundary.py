"""Vary the local action, then compare vacua at fixed global data."""
import json
import mpmath as mp
import sympy as sp
import numpy as np
from scipy.optimize import least_squares

def vary():
    t=sp.symbols('t',real=True);mu,M=sp.symbols('mu M',positive=True);k,w=sp.symbols('k w',real=True)
    a,N,K,L,A,B=[sp.Function(name)(t) for name in ('a','N','K','Lambda','A','B')]
    s=sp.Function('sigma');sh=sp.Function('hat_sigma')
    dt=lambda x:sp.diff(x,t)
    action=-3*K*a*dt(a)**2/N-3*a*a*dt(a)*dt(K)/N+3*k*K*N*a-N*a**3*(L+w)+s(L/mu**4)*dt(A)+sh(K/M**2)*dt(B)
    EL=lambda f:sp.simplify(sp.diff(action,f)-dt(sp.diff(action,dt(f))))
    R=6*(dt(dt(a))/(a*N**2)-dt(a)*dt(N)/(a*N**3)+dt(a)**2/(a*a*N**2)+k/a**2)
    u=sp.symbols('u');s1=lambda f,x:sp.diff(f(u),u).subs(u,x)
    expected={L:-N*a**3+s1(s,L/mu**4)*dt(A)/mu**4,
              K:R*N*a**3/2+s1(sh,K/M**2)*dt(B)/M**2,
              A:-dt(s(L/mu**4)),B:-dt(sh(K/M**2)),
              N:3*K*a*(dt(a)**2/N**2+k)+3*a*a*dt(a)*dt(K)/N**2-a**3*(L+w)}
    checks={str(f):str(sp.simplify(EL(f)-g)) for f,g in expected.items()}
    assert set(checks.values())=={'0'}
    # Spatial equation in vacuum on a solution with constant K and lapse one.
    spatial=EL(a).subs({K:sp.symbols('K0'),N:1}).doit()
    K0=sp.symbols('K0')
    target=3*(K0*(2*a*dt(dt(a))+dt(a)**2+k)-a**2*(L+w))
    checks['a (constant K, unit lapse)']=str(sp.simplify(spatial-target));assert checks['a (constant K, unit lapse)']=='0'
    return checks

def relaxed(wjump,ref,alpha,beta):
    """In units mu=M=1, X=H^2. Recover the solution from the undivided integrated constraints."""
    m=mp.mpf;X0=m(ref);dw=m(wjump);aa=m(alpha);bb=m(beta);z0=-m('.61');K0=m(1)
    w0=3*K0*X0-z0
    f=lambda u:3*X0*((K0-u/bb)*mp.exp(u)-K0)+2*u/aa-dw
    u=mp.findroot(f,aa*dw/2);X=X0*mp.exp(u);K=K0-u/bb;z=z0-2*u/aa
    vol0=8*mp.pi**2/(3*X0**2);fin=vol0/mp.exp(aa*z0);fhat=-6*X0*vol0
    V=8*mp.pi**2/(3*X**2)
    check=[abs(V/(mp.exp(aa*z)*fin)-1),
           abs((12*X*V)/(-2*mp.exp(bb*(K-K0))*fhat)-1),
           abs(3*K*X-z-w0-dw)]
    def residual(y):
        lu,dz,dK=y
        return [-2*lu-float(aa)*dz,-lu-float(bb)*dK,
              3*float(X0)*((1+dK)*np.exp(lu)-1)-dz-float(dw)]
    b=least_squares(residual,[0.,0.,0.],xtol=1e-14,ftol=1e-14,gtol=1e-14,max_nfev=700)
    assert b.success and max(abs(b.x-np.array([float(u),float(z-z0),float(K-K0)])))<2e-11
    return dict(reference_X=ref,vacuum_shift=wjump,alpha=alpha,beta=beta,X_over_X0=float(X/X0),
        K_over_K0=float(K/K0),G_over_G0=float(K0/K),tidal_ratio=float(X/X0),
        max_equation_error=float(max(check)),fixed_K_and_geometry_first_flux_ratio=float(mp.exp(-aa*dw)),
        independent_residual_norm=float(np.linalg.norm(residual(b.x))))
def slab(T,H,Vi):
    V=Vi*mp.expm1(3*H*T)/(3*H);J=12*H*H*V
    dint=mp.quad(lambda t:Vi*mp.exp(3*H*t),[0,T])
    root=mp.findroot(lambda h:12*h*h*Vi*mp.expm1(3*h*T)/(3*h)-J,(.7*H,1.3*H))
    return dict(T=float(T),Vi=float(Vi),H=float(H),V=float(V),integrated_R=float(J),
        recovered_H=float(root),separate_volume_error=float(abs(dint/V-1)))
def run():
    mp.mp.dps=160
    vals=[relaxed(d,x,1,2) for x in ('0.02','1e-60','1e-120') for d in ('-.20','.04','.70')]
    aff=[];per=[]
    for d in (mp.mpf('.13'),mp.mpf('.7'),2*mp.pi):
        # Vacuum shift and compensating bare coupling keep the local Einstein tensor fixed.
        z=mp.mpf('.44');K=mp.mpf('1.2');base=mp.mpf('.83')
        aff.append(float(abs((base-z)/K-(base+d-(z+d))/K)))
        per.append(dict(shift=float(d),first_flux_ratio=float((1+.2*mp.cos(z-d))/(1+.2*mp.cos(z)))))
    return dict(variations=vary(),relaxed_gravitational_coupling=vals,
        same_metric_affine_max_tidal_difference=max(aff),periodic_slope_response=per,
        finite_lorentzian_slabs=[slab(mp.mpf(t),mp.mpf(h),mp.mpf(v)) for t,h,v in ((1,.2,1),(2,.3,2),(3,.4,1))],
        assumptions='Ordinary matter vacuum, independently fixed action functions, real classical flux convention, positive K. Fixed K and the same metric compare exact shift invariance. Allowing K to move tests radiative stability in a different pair of universes. No metric perturbations or graviton-loop cancellation are assumed.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
