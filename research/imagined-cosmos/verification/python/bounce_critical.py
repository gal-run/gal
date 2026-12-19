"""Test Einstein-static selection with conserved radiation and dust and independently evolved turning points."""
import json
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from bounce_focusing import ROOT, read_inputs, units

def roots_at_critical(B,C):
    r=(1.5*B+math.sqrt((1.5*B)**2+8*C))/2
    A=B/(2*r**3)+C/r**4
    return r,A

def velocity_sq(r,A,B,C):
    return A*r*r-1+B/r+C/r**2

def force(r,A,B,C):
    return A*r-B/(2*r*r)-C/r**3

def orbit(A,B,C,r,v,tmax):
    def rhs(t,y):return [y[1],force(y[0],A,B,C)]
    sol=solve_ivp(rhs,(0,tmax),[r,v],method='DOP853',rtol=2e-13,atol=2e-14,max_step=tmax/150)
    assert sol.success
    scale=max(1.,float(np.max(sol.y[1]**2)))
    error=float(np.max(abs(sol.y[1]**2-velocity_sq(sol.y[0],A,B,C)))/scale)
    assert error<2e-11
    return sol,error

def radiation_control(delta):
    A=1.;C=(1-delta)/4; rcrit=1/math.sqrt(2*A)
    if delta>0:
        xhi=(1+math.sqrt(delta))/(2*A)
        xlo=(1-math.sqrt(delta))/(2*A)
        z=math.sqrt(xhi); sol,err=orbit(A,0.,C,z,0.,.8)
        exact=(1+math.sqrt(delta)*np.cosh(2*sol.t))/(2*A)
        lower,_=orbit(A,0.,C,math.sqrt(xlo),0.,.08)
        assert sol.y[0,-1]>z and lower.y[0,-1]<math.sqrt(xlo)
        kind='two_turns'
    elif delta==0:
        z=rcrit;sol,err=orbit(A,0.,C,z,0.,.8);exact=np.full_like(sol.t,z*z);kind='static'
    else:
        sol,err=orbit(A,0.,C,rcrit,math.sqrt(velocity_sq(rcrit,A,0.,C)),.8)
        exact=(1+math.sqrt(-delta)*np.sinh(2*sol.t))/(2*A);kind='crosses'
        assert sol.y[0,-1]>rcrit and velocity_sq(rcrit,A,0.,C)>0
    error=float(np.max(abs(sol.y[0]**2-exact)))
    assert error<2e-12
    return dict(discriminant=delta,kind=kind,analytic_error=error,constraint_error=err)

def main():
    cases=[];perturbed=[]
    for B,C in [(0,1),(.3,.18),(1,.001),(1,0)]:
        r,A=roots_at_critical(B,C)
        assert abs(velocity_sq(r,A,B,C))<1e-13 and abs(force(r,A,B,C))<1e-13
        # An independent one-dimensional search treats the curvature equation as a quadratic.
        rr=brentq(lambda x:x*x-1.5*B*x-2*C,1e-10,3*r)
        growth=math.sqrt(A+B/r**3+3*C/r**4)
        steps=[]
        for eps in (-.05,.05):
            new_A=A*(1+eps)
            rmin=brentq(lambda x:force(x,new_A,B,C),r/4,4*r)
            floor=velocity_sq(rmin,new_A,B,C)
            roots=[]
            if floor<0:
                roots=[brentq(lambda x:velocity_sq(x,new_A,B,C),rmin*.001,rmin),
                       brentq(lambda x:velocity_sq(x,new_A,B,C),rmin,100*rmin)]
                sol,err=orbit(new_A,B,C,roots[1],0.,.25/growth)
                assert sol.y[1,-1]>0
            else:
                sol,err=orbit(new_A,B,C,rmin,math.sqrt(floor),.25/growth)
            steps.append(dict(fractional_vacuum_shift=eps,velocity_squared_minimum=floor,
                              turning_radii=roots,ode_constraint_error=err))
        cases.append(dict(B=B,C=C,R_static=r,lambda_reduced=A,saddle_eigenvalue=growth,
                          independently_solved_radius=rr,shift_tests=steps))
    for exponent in (3,5,7,9,11):
        d=10.**(-exponent)
        t=math.acosh(.2/math.sqrt(d)) # Total round-trip time at A=1; lambda_saddle=2
        perturbed.append(dict(detuning=d,elapsed=t,leading=t+.5*math.log(d)))
    asymptote=math.log(.4)
    assert abs(perturbed[-1]['leading']-asymptote)<1e-8
    p=read_inputs();u=units(p);og=u['rad_J_m3_K4']*p['temperature_K']**4/u['rho100_J_m3'];ob=p['baryon_omega']
    # Freeze this minimum first. The existing density enters only in the subsequent comparison.
    zg=p['galaxy_z']-3*p['galaxy_z_sigma'];ymin=1+zg
    min_photon=og*ymin**4
    min_baryon=ob*ymin**3/2
    cal=json.loads((ROOT/'inputs/axion-calibration.json').read_text())
    observed=cal['omega_DE']*(cal['H0_km_s_Mpc']/100)**2
    thresholds=[]
    for density in (0.,ob):
        y=brentq(lambda q:og*q**4+density*q**3/2-observed,.1,100)
        k=1.5*density*y+2*og*y*y
        thresholds.append(dict(baryon_omega=density,max_static_or_bounce_z=y-1,static_T_K=y*p['temperature_K'],
                               required_R0_for_static_Mpc=u['hubble100_Mpc']/math.sqrt(k)))
    assert all(v['static_T_K']<p['temperature_K']*ymin for v in thresholds)
    print(json.dumps(dict(mixed_equilibria=cases,radiation=[radiation_control(z) for z in (.8,.1,.001,0,-.01,-.3)],
                          near_static_dwell=perturbed,asymptotic_intercept=asymptote,galaxy_z_lower=zg,
                          required_omega_vac_photon=min_photon,required_omega_vac_baryon=min_baryon,
                          observed_omega_vac_for_comparison=observed,min_photon_in_observed_units=min_photon/observed,
                          min_combined_in_observed_units=(min_photon+min_baryon)/observed,
                          static_tests=thresholds),indent=2))
if __name__=='__main__':main()
