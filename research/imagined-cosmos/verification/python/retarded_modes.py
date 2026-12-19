"""Real-time mode and finite-state checks independent of the invariant-family derivative."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp,quad
from scipy.special import hankel1,h1vp,digamma
import mpmath as mp
from retarded_spectrum import subtracted

def mode(p,k,T,D):
    nu=1.5-D;eff=D*(3-D);start=k*np.exp(T)
    def u(x):return np.sqrt(np.pi*x/2)*hankel1(nu,x)
    u0=u(start);du0=u0/(2*start)+np.sqrt(np.pi*start/2)*h1vp(nu,start)
    def evolved(eps):
        def fun(x,y):
            freq=1+(eff-2+eps*(k/x)**p)/x**2
            return (y[1],-freq*y[0])
        s=solve_ivp(fun,(start,k),(u0,du0),method='DOP853',rtol=9e-12,atol=1e-13)
        assert s.success
        return s.y[0,-1],s.y[1,-1]
    def tangent(x,y):
        omega=1+(eff-2)/x**2
        return (y[1],-omega*y[0],y[3],-omega*y[2]-(k/x)**p*y[0]/x**2)
    sol=solve_ivp(tangent,(start,k),(u0,du0,0j,0j),method='DOP853',rtol=9e-12,atol=1e-13);assert sol.success
    now,v=sol.y[0,-1],sol.y[2,-1];green=u(k)
    def integral(x):
        b=u(x);return np.real(green.conjugate()*b)*np.imag(green*b.conjugate())*(k/x)**p/x**2
    q=quad(integral,k,start,epsabs=1e-11,epsrel=2e-11,limit=600)[0]
    exact=np.real(now.conjugate()*v);eps=2e-5
    plus,plusv=evolved(eps);minus,minusv=evolved(-eps)
    diff=(abs(plus)**2-abs(minus)**2)/(4*eps)
    # Evolve |u|², Re(u* u'), |u'|² and their mass-source tangent as a real covariance system.
    U=abs(u0)**2;P=np.real(u0.conjugate()*du0);K=abs(du0)**2
    def covariance(x,y):
        U,P,K,A,B,C=y;q0=1+(eff-2)/x**2;src=(k/x)**p/x**2
        return (2*P,K-q0*U,-2*q0*P,2*B,C-q0*A-src*U,-2*q0*B-2*src*P)
    cov=solve_ivp(covariance,(start,k),(U,P,K,0.,0.,0.),method='DOP853',rtol=9e-12,atol=2e-13)
    assert cov.success;cov_v=cov.y[3,-1]/2
    checks=[abs(exact-q),abs(cov_v-q),abs(diff-q)]
    assert max(checks)<3e-6*(1+abs(q)),(p,k,T,D,q,checks)
    return dict(k=k,p=p,T=T,scaling_dimension=D,retarded_green=float(q),mode_tangent=float(exact),
                two_nonlinear_runs=float(diff),covariance_tangent=float(cov_v),covariance_kinetic_tangent=float(cov.y[5,-1]),
                wronskian_error=float(abs(np.imag(plus.conjugate()*plusv)-1)),maximum_difference=float(max(checks)))

def truncated_fraction(p,a,T):
    b=3-a
    q=lambda x:-mp.expm1(-(p+x)*T)/(p+x)
    return (q(a)-q(b))/(b-a)*(p+a)*(p+b)

def run():
    rows=[mode(p,k,T,D) for D in (.15,1.) for p in (.4,.8) for k in (.03,.6,2.) for T in (2.,4.)]
    mp.mp.dps=50;conformal=[]
    for pp in ('.125','.4','.791287847','.884','1','2','3.5'):
        p=mp.mpf(pp);L=p*(p+3)
        # Integrating the exact conformal plane-wave retarded commutator gives this subtracted mass response.
        exact=(mp.digamma(2)-mp.digamma(p+2))/(8*mp.pi**2)
        spectral=subtracted(L,mp.mpf(1))
        difference=abs(exact-spectral);assert difference<mp.mpf('3e-13')
        conformal.append(dict(p=pp,L=float(L),time_integral=float(exact),spectral=float(spectral),absolute_difference=float(difference)))
    v=Path(__file__).resolve().parents[1];prior=json.loads((v/'results/massive-pole.json').read_text())['late_scale_comparison']
    with mp.workdps(185):
        d=mp.mpf(prior['delta']);D=d/(mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-d));a=2*D
        memory=[]
        for T in (1,4,10,60):
            memory.append(dict(past_efolds=T,slow_atom_static_fraction=mp.nstr(truncated_fraction(0,a,T),12),
                               slow_atom_fraction_at_growth=mp.nstr(truncated_fraction(mp.mpf('.79128784747792'),a,T),12),
                               variance_prepared_from_empty_IR_band=mp.nstr(-mp.expm1(-2*D*T),12)))
    return dict(modes=rows,conformal_noninteger=conformal,late_comparison_finite_history=memory,
                scope='Finite individual free modes use a mass insertion. A previously prepared invariant covariance and a state prepared over T e-folds have different infrared amplitudes.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();s=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(s)
    else:print(s,end='')
