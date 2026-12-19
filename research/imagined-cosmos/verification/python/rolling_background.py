"""Appleby–Linder rolling solution under conserved radiation release and material histories."""
from math import exp, sqrt, log
import json
import numpy as np
from scipy.integrate import solve_ivp

def derivatives(h,u,W,mu,k=1.,c1=1.):
    b=c1/(9*k*k)
    det=2*mu*h+b*(u-1)**2
    hp=(3*b*(u-1)*u*(k-h)*(k+h)-h*W)/det
    # Time derivative of log velocity, avoiding subtraction of two large sources.
    lp=(3*u*(k-h)*(k+h)+3*h*h-(u-1)*hp)/h
    return hp,lp

def stability(h,u,lp,mu,b=1/9):
    grad=b*(lp+4*h*(u-1))/u**2-b*b*(1-1/u)**2/(2*mu)
    kin=3*h*b/u**2+1.5*b*b*(1-1/u)**2/mu
    return grad,kin

def evolution(mu,h0,u0,m,r,end,method='DOP853',initial_excess=None):
    # Units kappa=c1=1, densities in M^4. m and r below are normalized by 3*mu.
    b=1/9
    def at(N,state):
        excess,lu,unused=state;u=np.exp(lu)
        matter,radiation=m*np.exp(-3*N),r*np.exp(-4*N)
        h=np.sqrt(excess+matter+radiation)
        hp,lp=derivatives(h,u,mu*(3*matter+4*radiation),mu)
        return h,u,hp,lp,matter,radiation
    def flow(N,state):
        h,u,hp,lp,matter,rad=at(N,state)
        # Integrate h^2-m-r. Cancel the pure material terms symbolically.
        det=2*mu*h+b*(u-1)**2
        dx=b*(u-1)*(6*u*(1-h)*(1+h)+(3*matter+4*rad)*(u-1))/det
        return [dx,lp/h,u/(mu*h)]
    nodes=np.linspace(0,end,201)
    x0=h0*h0-m-r if initial_excess is None else initial_excess
    sol=solve_ivp(flow,(0,end),[x0,log(u0),0.],t_eval=nodes,
                  method=method,rtol=2e-10,atol=[3e-12,3e-11,1e-13],dense_output=True)
    if not sol.success:raise RuntimeError(sol.message)
    init=x0-b*h0*(u0-1)/mu
    errs=[];rows=[]
    for N,state in zip(nodes,sol.y.T):
        h,u,hp,lp,matter,rad=at(N,state)
        residual=state[0]-(init-state[2]/3+b*h*(u-1)/mu)
        errs.append(abs(residual)/max(h*h,abs(state[2])/3,1))
        F,G=stability(h,u,lp,mu)
        rows.append(dict(N=float(N),h=h,u=u,h_prime=hp,q=-1-hp/h**2,
                     gradient=F,kinetic=G,cs2=F/G,mat=matter,rad=rad))
    assert max(errs)<4e-7,(mu,max(errs))
    return rows,max(errs)

def current_check(mu,h0,u0,m,r,end):
    # Independent current J=3 b h(1-1/u). Integrate J and the undifferentiated metric
    # constraint, deriving h from an algebraic quadratic at each step.
    from scipy.optimize import brentq
    b=1/9
    C=h0*h0-m-r-b*h0*(u0-1)/mu
    y0=3*b*h0*(1-1/u0)
    # Implicit h inversion: u=3 b h/(3 b h-J) for the physical positive velocity.
    def reconstruct(N,J,p):
        S=C+m*exp(-3*N)+r*exp(-4*N)-p/3
        hcrit=J/(3*b)
        def eq(h):return (h*h-S)*(h-hcrit)-b*h*hcrit/mu
        lower=max(hcrit,np.sqrt(max(S,0)),0)
        h=brentq(eq,lower,2+lower,xtol=3e-15)
        return h,h/(h-hcrit)
    def flow(N,state):
        J,p=state;h,u=reconstruct(N,J,p)
        return [1/h-3*J,u/(mu*h)]
    sol=solve_ivp(flow,(0,end),[y0,0],method='DOP853',rtol=5e-12,atol=5e-14)
    assert sol.success
    return reconstruct(end,*sol.y[:,-1])

def run():
    results=[];mu=1e4
    for u0 in (2.,sqrt(18*mu)+1,8e3):
        for d in (.01,.1,.5):
            rows,err=evolution(mu,1,u0,0,d,3)
            other,e=evolution(mu,1,u0,0,d,3,'Radau')
            mismatch=max(abs(x['h']-y['h']) for x,y in zip(rows,other))
            assert mismatch<2e-8
            # Matched histories: baseline h=1, vacuum is lowered by 3 mu d while equal radiation is produced.
            snapshots=[]
            for N in (0.,.3,.9,1.5,3.):
                row=min(rows,key=lambda z:abs(z['N']-N));a=exp(-4*row['N'])
                S=-(row['h']**2+row['h_prime']-1)/(d*(1+a))
                snapshots.append(dict(N=row['N'],h=row['h'],acceleration_change_over_GR=S,cs2=row['cs2']))
            impulse=1/(1+(u0-1)**2/(18*mu));assert abs(snapshots[0]['acceleration_change_over_GR']-impulse)<3e-11
            hJ,uJ=current_check(mu,1,u0,0,d,.45)
            sub,_=evolution(mu,1,u0,0,d,.45)
            assert abs(hJ-sub[-1]['h'])<2e-8 and abs(uJ/sub[-1]['u']-1)<3e-7
            results.append(dict(initial_u=u0,release_over_initial_density=d,initial_response=impulse,
                         samples=snapshots,min_h=min(q['h'] for q in rows),max_constraint_residual=err,
                         independent_H_discrepancy=mismatch,
                         independent_current_relative_u=abs(uJ/sub[-1]['u']-1),
                         first_nonpositive_gradient_N=next((q['N'] for q in rows if q['gradient']<=0),None)))
    # A radiation -> matter -> late acceleration history. Present-day comparison coefficients
    # only set component ratios in target Hubble units. No observational fit is inferred.
    start=-12.;m=.43*exp(-3*start);r=1.3e-4*exp(-4*start)
    h0=sqrt(1+m+r)
    histories=[]
    for mass_ratio in (1e3,1e6):
        hist,err=evolution(mass_ratio,h0,1.00001,m,r,14.,initial_excess=1.)
        cross=[]
        for N in (0.,3.,6.,9.,12.,14.):
            q=min(hist,key=lambda row:abs(row['N']-N))
            ref=sqrt(1+q['mat']+q['rad'])
            cross.append(dict(log_a=q['N']+start,h=q['h'],q=q['q'],h_over_GR_reference=q['h']/ref,
                              gradient=q['gradient'],kinetic=q['kinetic'],cs2=q['cs2']))
        histories.append(dict(mu=mass_ratio,samples=cross,maximum_constraint_residual=err,
                min_cs2=min(q['cs2'] for q in hist)))
    ranges=[]
    for m0 in (1e4,1e6,1e120):
        a=1/(18*m0);lo=(1+a)/(2+a+sqrt(4+3*a));hi=(2+a+sqrt(4+3*a))/a
        ranges.append(dict(mu=m0,lower_u=lo,upper_u=hi,positive_gradient_e_folds=log(hi/lo)/3,
                           e_folds_until_instability_from_u2=log(hi/2)/3))
    return dict(cases=results,history=histories,on_shell_stability=ranges,
                physical_scale='Hstar=kappa*M; dimensions and the rolling equations do not supply M in SI units.',
                notes='Some benchmark trajectories leave the positive-gradient interval. Background recovery after that point is a formal homogeneous continuation.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
