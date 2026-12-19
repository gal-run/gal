"""Does a scalarized de Sitter equilibrium without a constant vacuum term survive perturbations?"""
from math import sqrt
import json
import numpy as np
import sympy as s
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq

def invariant(k1,k2):
    # dS2 x S2 has Riemann^2=4(k1^2+k2^2), Ricci^2=2(k1^2+k2^2), R=2(k1+k2).
    return 4*(k1*k1+k2*k2)-8*(k1*k1+k2*k2)+4*(k1+k2)**2

def symbolic():
    F,h,g,g2,Vp,Vpp=s.symbols('F H g g2 Vp Vpp',nonzero=True)
    x,y,z=s.symbols('x y z')
    dh=4*h**2*g*(h*x-y)/F
    ddh=4*h**2*g*(h*y-z)/F
    eq=z+3*h*y+(Vpp-24*h**4*g2)*x-g*(96*h**3*dh+24*h**2*ddh)
    kinetic=1+96*h**4*g*g/F
    K=Vpp-24*h**4*g2-384*h**6*g*g/F
    assert s.factor(eq-(kinetic*(z+3*h*y)+K*x))==0
    return str(s.factor(kinetic)),str(s.factor(K))

def scalarized(zero,eta=1.,quartic=1.,m2=.1):
    def rho(L):return L-16*eta**2*L**4/(9*quartic)+m2**2/(4*quartic)
    crit=(9*quartic/(64*eta**2))**(1/3);threshold=sqrt(3*m2/(8*eta))
    intervals=[interval for interval in [(threshold,crit),(crit,2*max(1,crit))]
               if (rho(interval[0])-zero)*(rho(interval[1])-zero)<0]
    rows=[]
    for a,b in intervals:
        L=brentq(lambda q:rho(q)-zero,a,b,xtol=1e-15)
        phi=sqrt(((8/3)*eta*L*L-m2)/quartic);h=sqrt(L/3)
        def V(x):return zero+.5*m2*x*x+.25*quartic*x**4
        def vp(x):return m2*x+quartic*x**3
        def C(H,x,v):return 3*H**2-.5*v*v-V(x)+24*H**3*eta*x*v
        K=2*quartic*phi**2*(1-64*eta**2*L**3/(9*quartic))
        kinetic=1+96*h**4*(eta*phi)**2
        mat=np.array([[0,1],[-K/kinetic,-3*h]])
        roots=np.linalg.eigvals(mat)
        dL=1/(1-64*eta**2*L**3/(9*quartic));dv=1e-6
        finite=(brentq(lambda q:rho(q)-zero-dv,a,b,xtol=1e-15)-
                brentq(lambda q:rho(q)-zero+dv,a,b,xtol=1e-15))/(2*dv)
        assert abs(finite-dL)<1e-8
        def flow(t,q):
            H,x,v=q;g=eta*x
            lhs=np.array([[6*H+72*H**2*g*v,-v+24*H**3*g],[-24*g*H**2,1.]])
            rhs=np.array([(vp(x)-24*H**3*eta*v)*v,-3*H*v-vp(x)+24*g*H**4])
            dH,acc=np.linalg.solve(lhs,rhs)
            return [dH,v,acc]
        eps=2e-7
        Hstart=brentq(lambda H:C(H,phi+eps,0),h*.99,h*1.01)
        tend=min(8/h,4/max(max(roots.real),.0001))
        times=np.linspace(0,tend,121)
        sol=solve_ivp(flow,(0,tend),[Hstart,phi+eps,0],t_eval=times,method='DOP853',atol=1e-14,rtol=3e-13)
        assert sol.success
        H,X,v=sol.y
        act=np.array([(X-phi)/eps,v/eps]).T
        pred=np.array([expm(mat*t)[:,0] for t in times])
        err=np.max(abs(act-pred))/np.max(abs(pred))
        cres=max(abs(C(H,X,v)))
        assert err<.001 and cres<5e-12
        rows.append(dict(vacuum_offset=zero,Lambda=L,field=phi,H=h,K=K,kinetic=kinetic,
                         dLambda_doffset=dL,independent_finite_difference=finite,
                         exponents_over_H=[[float(p.real/h),float(p.imag/h)] for p in roots],
                         stable_homogeneous=bool(max(roots.real)<0),
                         nonlinear_to_linear_trajectory_relative_error=float(err),
                         full_Friedmann_max_residual=float(cres),elapsed_Hubble_times=tend*h,
                         final_scalar_perturbation_over_initial=float(act[-1,0])))
    return rows

def run():
    kinetic,restoring=symbolic()
    out=scalarized(0)+scalarized(.30)
    assert len(out)==3 and not out[0]['stable_homogeneous'] and out[0]['dLambda_doffset']<0
    assert any(q['stable_homogeneous'] and q['dLambda_doffset']>1 for q in out)
    assert any(q['vacuum_offset'] and q['dLambda_doffset']<0 for q in out)
    # Illustrative equal-Lambda geometries, not curvature inferred from data.
    eta=.5;m2=2;L=1
    m4=m2-eta*8*L*L/3;mN=m2-eta*invariant(L,L)
    assert m4>0>mN
    growth=(-sqrt(L)+sqrt(L-4*mN))/2
    return dict(action='F R/2 - (gradient phi)^2/2 - V0 - m^2 phi^2/2 - lambda phi^4/4 + eta phi^2 GB/2',
                stationary_examples=dict(F=1,eta=1,quartic=1,mass_squared=.1,units='illustrative internal units'),
                branches=out, kinetic=kinetic,restoring=restoring,
                threshold_example=dict(Lambda_value=L,eta=eta,m_squared=m2,dS4_effective_mass_squared=m4,
                                       Nariai_effective_mass_squared=mN,Nariai_growing_exponent=growth),
                absolute_observed_scale_predicted=False)
if __name__=='__main__':print(json.dumps(run(),indent=2))
