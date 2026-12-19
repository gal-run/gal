"""Tadpole-free rolling dark energy. Stable range, conserved releases and sharp radiation extremal."""
from pathlib import Path
from math import exp,sqrt,log,log10
import json
from fractions import Fraction as F
import numpy as np
from scipy.special import hyp0f1,jv
from scipy.integrate import solve_ivp,quad
from scipy.optimize import brentq,minimize_scalar
V=Path(__file__).resolve().parents[1]


def series(b,x,k=22):
    term=F(1);total=term
    for i in range(1,k+1):
        term*= -x/(i*(b+i-1));total+=term
    after=total-term*x/((k+1)*(b+k))
    return min(total,after),max(total,after)


def root_bracket():
    lo,hi=F(1),F(3)
    for _ in range(74):
        mid=(lo+hi)/2;low,high=series(F(1,4),mid/8)
        if low>0:lo=mid
        elif high<0:hi=mid
        else:raise ArithmeticError("insufficient series order")
    assert series(F(1,4),lo/8)[0]>0 and series(F(1,4),hi/8)[1]<0
    return lo,hi


def constant_clock(lam,J0,L,m0=0):
    # X0 is a field unit; x=log(X/X0). T decreases by L as radiation increases by L.
    h0=1+J0;x0=0.
    total0=h0*h0-2*lam*(h0-1);T=total0-L-m0
    def fluid(N):
        m=m0*np.exp(-3*N);r=L*np.exp(-4*N)
        return T+m+r,3*m+4*r
    def flow(N,state):
        h,x=state;S,W=fluid(N);z=(h-lam)*(h-1)
        xp=(-W+6*z)/(z-lam)
        return [(h-1)*(xp/2-3),xp]
    ns=np.linspace(0,3,91)
    sol=solve_ivp(flow,(0,3),[h0,x0],method="DOP853",rtol=4e-12,atol=5e-13,t_eval=ns)
    assert sol.success
    results=[];checks=[];entr=[]
    for N,h,x in zip(ns,*sol.y):
        S,W=fluid(N);j=J0*np.exp(-3*N)
        # Invert in x independently: the charge fixes h as a function of x.
        def constr(z):
            a=1+j*np.exp(z/2)
            return a*a-2*lam*(a-1)-S-lam*z
        x_ind=brentq(constr,-2,5,xtol=9e-15);h_ind=1+j*np.exp(x_ind/2)
        hp,xp=flow(N,[h,x]);kin=3*lam*(1-h+lam)/(h-lam)**2
        grad=(lam*(h-lam)-h*hp-W/2)/(h-lam)**2
        # Independent EFT numerator, constant tensor gravitational coupling.
        B=2*lam/h;dB=-B*hp/h;D=6*lam*(1-h)/(h*h)+1.5*B*B
        cs=((2-B)*(-hp/h+B/2)+dB-W/(h*h))/D
        checks.append(max(abs(h-h_ind),abs(x-x_ind),abs(cs-grad/kin)));entr.append(grad)
        results.append([N,h,x,kin,grad,cs])
    assert max(checks)<2e-8
    return dict(lambda_value=lam,charge=J0,radiation_step=L,matter=m0,rows=results,
               min_gradient=min(entr),max_independent_error=max(checks))


def main():
    lo,hi=root_bracket();L=float((lo+hi)/2)
    k=brentq(lambda k:jv(-.75,k),.7,1.2);assert abs(2*k*k-L)<4e-12
    # Independent initial-value solution of u''+u'+2L exp(-4N)u=0.
    # At large N, u+u' is the asymptotic constant up to O(exp(-4N)).
    def tail(energy):
        sol=solve_ivp(lambda n,y:[y[1],-y[1]-2*energy*np.exp(-4*n)*y[0]],
                      (0,12),[1,0],method="DOP853",rtol=2e-13,atol=1e-14)
        assert sol.success
        return sum(sol.y[:,-1])
    independent=brentq(tail,1,3,xtol=2e-14);assert abs(independent-L)<2e-11
    def zcrit(n):
        t=L*np.exp(-4*n)/8
        return hyp0f1(.25,-t)/hyp0f1(1.25,-t)
    def zp(n):
        t=L*np.exp(-4*n)/8
        S=hyp0f1(.25,-t);D=hyp0f1(1.25,-t)
        return 4*t*(4*hyp0f1(1.25,-t)*D-S*hyp0f1(2.25,-t)/1.25)/D**2
    samples=np.linspace(0,5,151);zz=zcrit(samples)
    assert max(abs(zp(samples)+zz*(1-zz)-2*L*np.exp(-4*samples)))<2e-14
    profiles=[]
    for alpha in [.1,.5,.9,.99,.9999]:
        d=.5;release=alpha*L
        def z(n):return (1-alpha)*d+alpha*zcrit(n)
        def dx(n):return 4*release*np.exp(-4*n)/z(n)
        xx=solve_ivp(lambda n,x:[dx(n),4*release*np.exp(-4*n-x[0]/2)/(3*np.sqrt(2))],(0,5),[0.,0.],rtol=1e-11,atol=1e-12,method="DOP853",t_eval=samples,dense_output=True)
        assert xx.success
        reconstructed=quad(dx,0,5,epsabs=2e-11,epsrel=2e-12)[0]
        assert abs(xx.y[0,-1]-reconstructed)<8e-10
        stable=z(samples)*(1-z(samples))+alpha*zp(samples)-2*release*np.exp(-4*samples)
        lower=(1-alpha)*d*(1-d);assert min(stable)>lower-2e-14
        kis=3*z(samples)**2/(1-z(samples))**2
        css=stable/(3*z(samples)**2)
        errors=[]
        # Reconstruct G and K along the kinetic interval. Take derivatives from
        # stored dense trajectories, independently of the algebra for K_X,G_X.
        for n in (.05,.25,.75,1.25):
            e=1e-4
            def cross(t):
                x,g=xx.sol(t)
                return np.array([np.exp(x),g,release*(np.exp(-4*t)-1),2*z(t)])
            D=(cross(n-2*e)-8*cross(n-e)+8*cross(n+e)-cross(n+2*e))/(12*e)
            X=cross(n)[0];kx=D[2]/D[0];gx=D[1]/D[0];zf=-X*kx
            ef=((2-2*zf)*zf+D[3]-4*release*np.exp(-4*n))/(6*zf*zf)
            cf=(z(n)*(1-z(n))+alpha*zp(n)-2*release*np.exp(-4*n))/(3*z(n)**2)
            errors.append(max(abs(kx+3*np.sqrt(2*X)*gx)/abs(kx),abs(ef-cf)/max(1.,abs(cf)),abs(zf-z(n))))
        assert max(errors)<4e-6,(alpha,errors)
        profiles.append(dict(reconstructed_action_error=max(errors),fraction=alpha,release=release,log_X_range=reconstructed,
             minimum_gradient_numerator=min(stable),analytic_floor=lower,max_sound_squared=max(css),
             minimum_kinetic=min(kis),sample=np.c_[samples,xx.y[0],z(samples),css][::5].tolist()))
    lambda0=.5;controls=[constant_clock(lambda0,j,y,m) for j,y,m in [(0,.05,0),(0,.125,0),(0,.5,0),(.01,.05,.06),(-.01,.05,.06),(.01,.5,.05)]]
    simple=minimize_scalar(lambda N:(N/2+2)/(-np.expm1(-4*N)),bounds=(.01,3),method="bounded")
    subk=brentq(lambda a:2*a*jv(-.75,a)-.25*jv(.25,a),.5,1.15)
    ref=json.loads((V/'results/holonomy-response.json').read_text())['reference_eV4']
    scales={str(energy):energy/(ref*log(10)) for energy in [1.,1e32,1e44]}
    out=dict(reference_eV4=ref,analytic_radiation_supremum=L,rational_bracket=[str(lo),str(hi)],
             direct_ivp_supremum=independent,bessel_supremum=2*k*k,positive_vacuum_subluminal_radius=2*subk*subk,
             coarse_integrated_upper=simple.fun,coarse_efolds=simple.x,profiles=profiles,constant_clock_controls=controls,
             minimum_decades_in_X=scales,constant_clock_vacuum=dict(z=.5,Q_over_M2=3.,cs2=1/3),
             status="Model-space calculation. The sharp radiation supremum covers minimally coupled radiation on the exact conserved zero-current branch with regular 0<z<1 across the sampled kinetic interval, and linear scalar hyperbolicity. Subluminality and a UV cutoff are additional conditions. The Hubble scale remains a Lagrangian input.")
    (V/"results/rolling-range.json").write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print("ROLLING",L,independent,2*subk*subk,simple.fun,scales,[(r['fraction'],r['log_X_range'],r['minimum_gradient_numerator']) for r in profiles],flush=True)


if __name__=="__main__":main()
