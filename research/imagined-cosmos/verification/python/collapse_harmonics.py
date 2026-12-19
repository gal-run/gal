"""Finite closed scalar harmonics of the constrained clock, minimally coupled pressureless matter and GR.

The common initial seed fixes the dust and charge growing direction during matter domination.
Linear transfer amplitudes and ratios are dimensionless. Large transfer invalidates finite-amplitude linear inference.
"""
import json
import numpy as np
from scipy.integrate import solve_ivp
from collapse_background import S,V,write

def background(a,e,mu,K):
    p=mu/(2*a**3); m=2*(1-S)*p; ka=K/a**2
    shift=(2*p+2*e-ka)/(1+e/p)
    h=np.sqrt(1+shift); t=shift/(2*p*(1+h)); v=2*S-4*e*t*t
    dt=(p*t+4*p*p*t*t-S*p/2+e*p*t*t+e-2*e*t-m/4)/(p+e)
    fp=(t+8*p*t*t-S/2+e*t*t-dt)/(p+e)
    ft=(p+8*p*p*t+2*e*p*t-2*e)/(p+e)
    fm=-.25/(p+e)
    cs=e*(24*p*t*t+4*h*t-4*dt-v)/(3*v*(p+e))
    return p,m,h,t,v,dt,fp,ft,fm,cs

def build(a,e,mu,K,k2):
    p,m,h,t,v,f,fp,ft,fm,cs=background(a,e,mu,K)
    lap=k2/a**2; lapse=8*e*t/v; thq=6*p*t; thy=6*p
    continuity=3*h*lapse+thy
    mat=np.array([[-thq,-continuity-4*e*lap/(3*v*p),0,0,0],
                  [fp*p,ft+lapse*f,fm*m,0,0],
                  [-thq,-continuity,0,-1,0],[0,lap*lapse,0,-2*h,0],
                  [0,0,0,0,0]],float)
    # Hamiltonian curvature on the scalar-clock slicing and independent momentum/metric evolution.
    delta=k2-3*K
    pre=1.5*a*a/delta
    constraint=pre*np.array([v*p-2*h*thq/3,-8*e*p*t-4*e-2*h*thy/3,m,0])
    ws=np.array([0,-2*e,0,-1.5*m/lap])
    mat[4,:4]=np.array([0,h*lapse,0,0])+ws+K/delta*(3*ws-np.array([thq,thy,0,0]))
    return mat,h,constraint,cs,4*e*fp/(3*v)

def modes(e,mu,K,k,ai,ae,solver):
    k2=k*k
    p,m,h,t,v,*_=background(ai,e,mu,K)
    y0=np.array([ai,(-h*ai-6*p*t*ai)/(6*p),ai,0,0])
    z0=build(ai,e,mu,K,k2)[2]@y0[:4];y0[4]=z0
    # Different independent variables in the two solvers; absolute tolerances track asymptotic size.
    log=solver=='DOP853'
    def rhs(x,y):
        a=np.exp(x) if log else x
        mat,h,*_=build(a,e,mu,K,k2)
        return (mat@y)/(h if log else a*h)
    grid=np.geomspace(ai,ae,440)
    tt=np.log(grid) if log else grid
    sol=solve_ivp(rhs,(tt[0],tt[-1]),y0,t_eval=tt,method=solver,rtol=7e-10,
                  atol=np.maximum(abs(y0)*1e-12,[2e-15,2e-18,2e-15,2e-15,1e-19]))
    assert sol.success,sol.message
    zs=[];err=0.
    for a,y in zip(grid,sol.y.T):
        mat,h,rec,c1,c2=build(a,e,mu,K,k2);zs.append(rec@y[:4]);err=max(err,abs(c1-c2))
    # Curvature may physically vanish or undergo enormous amplification, use a norm anchored to initial curvature.
    zs=np.array(zs);cz=np.max(abs(zs-sol.y[4])/np.maximum.reduce([abs(zs),abs(sol.y[4]),np.full(len(zs),abs(z0))]))
    targets=[int(np.argmin(abs(grid-a))) for a in [1,ae]]
    return dict(initial_curvature=z0,initial_a=ai,final=sol.y[:,-1].tolist(),peak=np.max(abs(sol.y),axis=1).tolist(),
                relative_curvature_residual=float(cz),speed_crosscheck=err,steps=sol.nfev,
                a=grid[::3].tolist(),q=sol.y[0,::3].tolist(),dust=sol.y[2,::3].tolist(),curvature=zs[::3].tolist(),
                reference_values=[sol.y[:,i].tolist() for i in targets])

def main():
    r=json.loads((V/'results/collapse-return.json').read_text());rows={}
    for key in ('0.002','2e-08'):
        w=r['witnesses'][key];e=w['eps'];mu=w['mu'];hs=w['reference_Hstar_per_Mpc'];K=w['curvature_over_Hstar2']
        ae=w['negative_interval_a'][1];out=[]
        for target in (.012,.035,.084):
            n=max(2,round(np.sqrt(1+(target/hs)**2/K)-1));k=np.sqrt(n*(n+2)*K)
            bright=modes(e,mu,K,k,.004,ae,'DOP853');ind=modes(e,mu,K,k,.004,ae,'Radau')
            early=modes(e,mu,K,k,.002,ae,'DOP853');flat=modes(e,mu,0.,k,.004,ae,'DOP853')
            ratios=np.array(bright['final'])/np.array(flat['final'])
            solver_err=np.abs(np.array(bright['final'])-ind['final'])/np.maximum(np.abs(bright['final']),np.array(bright['peak'])*1e-6)
            start_err=np.abs(np.array(bright['final'])-early['final'])/np.maximum(np.abs(bright['final']),np.array(bright['peak'])*1e-6)
            row=dict(n=n,k_Mpc=k*hs,target_Mpc=target,curved=bright,flat=flat,independent_final=ind['final'],start_a002=early['final'],
                     normalized_solver_errors=solver_err.tolist(),normalized_start_change=start_err.tolist(),end_ratios_to_flat=ratios.tolist(),
                     curvature_checks=[z['relative_curvature_residual'] for z in [bright,ind,early,flat]],
                     cone_checks=[z['speed_crosscheck'] for z in [bright,ind,early,flat]])
            print('MODE',key,n,k*hs,'ratios',ratios,'sol',max(solver_err),'initial',max(start_err),'C',row['curvature_checks'],'symbol',max(row['cone_checks']),flush=True)
            out.append(row)
        rows[key]=out
    write('harmonics',{'models':rows,'components':['charge density contrast','clock coordinate perturbation','dust density contrast','dust peculiar divergence','spatial curvature']})
if __name__=='__main__':main()
