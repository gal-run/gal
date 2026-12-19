"""Conserved vacuum-to-radiation transition on the published low-curvature Gauss–Bonnet saddle."""
from math import exp, sqrt
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

def run_case(initial,eta,frac,method,relative_determinant=1e-4):
    rho=1.
    C=.01**2*(rho-.01);J=sqrt(8*eta*C/3);delta=frac*initial
    h0=sqrt(initial/3)
    phi0=3*J/(8*eta*initial**2)
    # Evolve displacement from the original field to preserve subtractions at small eta.
    def eq(t,y):
        H,x,v,N=y;r=delta*np.exp(-4*N);g=-eta*(phi0+x)
        lhs=[[2+16*H*g*v,8*H**2*g],[-24*H**2*g,1]]
        rhs=[-v*v-4*r/3+8*H**3*g*v+8*H*H*eta*v*v,
             -3*H*v+J+24*g*H**4]
        dH,dv=np.linalg.solve(lhs,rhs)
        return np.array([dH,v,dv,H])
    def turnaround(t,y):return y[0]
    turnaround.terminal=True;turnaround.direction=-1
    def endpoint(t,y):return y[3]-6.
    endpoint.terminal=True;endpoint.direction=1
    initial_det=2+192*h0**4*(eta*phi0)**2
    def kinetic_boundary(t,y):
        H,x,v,N=y;g=-eta*(phi0+x)
        return (2+16*H*g*v+192*H**4*g*g)/initial_det-relative_determinant
    kinetic_boundary.terminal=True;kinetic_boundary.direction=-1
    sol=solve_ivp(eq,(0,12/h0),[h0,0,0,0],rtol=8e-11,atol=2e-13,
                  dense_output=True,method=method,events=[turnaround,endpoint,kinetic_boundary],max_step=.12/h0)
    if not sol.success:raise ValueError(sol.message)
    H,X,V,N=sol.y
    r=delta*np.exp(-4*N);g=-eta*(phi0+X)
    residual=3*H*H-.5*V*V-initial+delta+J*X-r+24*H**3*g*V
    err=max(abs(residual))/initial
    assert err<3e-7
    rows=[]
    for n in (.10,.25,1.,2.,3.,6.):
        if N[-1]<n-1e-9:continue
        t=sol.t[-1] if abs(N[-1]-n)<1e-9 else brentq(lambda time:sol.sol(time)[3]-n,0,sol.t[-1])
        q=sol.sol(t);H=q[0];dH=eq(t,q)[0]
        ratio=(3*H**2-initial)/(-delta*(1-exp(-4*n)))
        accel_ratio=(3*(dH+H*H)-initial)/(-delta*(1+exp(-4*n)))
        rows.append(dict(e_folds=n,H0_elapsed=t*h0,expansion_response_over_GR=ratio,
                         geodesic_acceleration_response_over_GR=accel_ratio,scalar_displacement=q[1]))
    event='kinetic_matrix_condition_limit' if len(sol.t_events[2]) else 'turnaround' if len(sol.t_events[0]) else ('six_e_folds' if len(sol.t_events[1]) else 'twelve_initial_Hubble_times')
    return dict(branch='low' if initial<.5 else 'high',eta=eta,release_over_initial_curvature_density=frac,
                initial_Lambda=initial,delta_rho=delta,endpoint=event,relative_determinant_event=relative_determinant,last_e_folds=N[-1],
                last_initial_Hubble_times=sol.t[-1]*h0,constraint_relative_error=err,snapshots=rows)

def run():
    C=.01**2*.99
    high=brentq(lambda L:L*L*(1-L)-C,2/3,1)
    cases=[]
    for initial in (.01,high):
        for eta in (1e-8,1e-4,1.):
            # The high branch control needs a positive remaining matter vacuum. Use mild shifts there.
            for frac in ((.01,.1,2.) if initial==.01 else (.01,.1)):
                a=run_case(initial,eta,frac,'DOP853')
                b=run_case(initial,eta,frac,'Radau')
                assert a['endpoint']==b['endpoint']
                assert len(a['snapshots'])==len(b['snapshots'])
                mismatch=max([abs(a['last_e_folds']-b['last_e_folds'])]+
                             [abs(i['geodesic_acceleration_response_over_GR']-j['geodesic_acceleration_response_over_GR'])
                              for i,j in zip(a['snapshots'],b['snapshots'])])
                assert mismatch<3e-6,(a['branch'],eta,frac,mismatch)
                a['independent_solver_max_difference']=float(mismatch)
                if a['endpoint']=='kinetic_matrix_condition_limit':
                    earlier=run_case(initial,eta,frac,'DOP853',1e-3)
                    assert earlier['endpoint']==a['endpoint']
                    a['event_time_difference_if_threshold_ten_times_larger']=a['last_initial_Hubble_times']-earlier['last_initial_Hubble_times']
                    assert 0<a['event_time_difference_if_threshold_ten_times_larger']<1e-4
                cases.append(a)
    weak=next(r for r in cases if r['branch']=='low' and r['eta']==1e-8 and r['release_over_initial_curvature_density']==.1)
    at1=next(x for x in weak['snapshots'] if x['e_folds']==1)
    large=next(r for r in cases if r['branch']=='low' and r['eta']==1e-8 and r['release_over_initial_curvature_density']==2.)
    assert abs(at1['geodesic_acceleration_response_over_GR']-1)<1e-5 and large['endpoint']=='turnaround'
    return dict(cases=cases,matched_initial_H_and_total_energy=True,
                radiation_continuity='rho_rad=delta*exp(-4N), created from an equal loss of matter vacuum at N=0',
                initial_scalar='Exactly old steady solution, zero velocity, no initial perturbation or retuning.',
                weak_low_branch_at_one_efold=at1,weak_large_release_turnaround=large['last_initial_Hubble_times'],
                no_observational_calibration=True)
if __name__=='__main__':print(json.dumps(run(),indent=2))
