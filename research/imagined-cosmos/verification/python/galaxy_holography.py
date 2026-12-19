"""Absolute scale and horizon-boundary stress test in Li's flat dust plus horizon energy."""
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp,quad
from scipy.special import expit
from galaxy_profiles import store,MU,C,H
def main():
    mp.mp.dps=65;rows=[]
    B=MU*(C*H)**2  # common physical dust density 8πGρ_m/3, in (km/s/Mpc)^2
    for om in (.12,.35,.53,.72,.88):
        u0=np.log(om/(1-om))
        # Evolve the logit to avoid loss of 1-Ω in the asymptotic de Sitter era.
        sol=solve_ivp(lambda x,y:[1+2*np.sqrt(expit(y[0]))],(0.,16.),[u0],dense_output=True,rtol=3e-13,atol=2e-14,method='DOP853')
        past=solve_ivp(lambda x,y:[1+2*np.sqrt(expit(y[0]))],(0.,-22.),[u0],rtol=3e-13,atol=2e-14,method='DOP853')
        def h(x):
            u=sol.sol(x)[0]
            return np.sqrt(B)*np.exp((-3*x+np.logaddexp(0,u))/2)
        y=mp.sqrt(mp.mpf(str(om)))
        K=y**6*(1+y)**3/((1-y)*(1+2*y)**8)
        hinf=float(mp.sqrt(mp.mpf(str(B))*K*3**8/16))
        # Independent future radial null travel, normalized as physical horizon today, in Mpc.
        photon=C*(quad(lambda x:np.exp(-x)/h(x),0.,16.,epsabs=2e-13)[0]+np.exp(-16)/hinf)
        predicted=C/(np.sqrt(om)*h(0.))
        rows.append(dict(fraction=om,H0=h(0.),Hinf=hinf,ode_Hinf=h(16),matter_era_fraction_at_log_a_minus22=expit(past.y[0,-1]),photon_Mpc=photon,fluid_horizon_Mpc=predicted,relative_ray_error=photon/predicted-1,constant=float(K)))
    assert max(abs(s['relative_ray_error']) for s in rows)<1e-10
    assert max(abs(s['ode_Hinf']/s['Hinf']-1) for s in rows)<1e-9
    tests=[]
    for coef in (1.,1.2,1.8):
        for L0 in (.2,.6,.9):
            lam=1.;cap=1/np.sqrt(lam);floor=np.sqrt(coef*coef+lam*L0*L0)-1
            bound=(cap-L0)/floor
            def fun(t,y):return [(coef*coef-1+lam*y[0]**2)/(1+np.hypot(coef,np.sqrt(lam)*y[0]))]
            def hit(t,y):return y[0]-cap
            hit.terminal=True;hit.direction=1
            sol=solve_ivp(fun,(0,bound+1),[L0],events=hit,rtol=1e-12,atol=2e-14,method='DOP853')
            time=sol.t_events[0][0];tm=quad(lambda z:(1+np.sqrt(coef*coef+lam*z*z))/(coef*coef-1+lam*z*z),L0,cap)[0]
            assert abs(time-tm)<2e-9 and time<bound
            tests.append(dict(d=coef,L0=L0,upper_bound=bound,actual_contact=time,independent=tm))
    store('holography',dict(dust_rate2=B,units='H in km/s/Mpc. Positive-floor control measures lengths and times in units of the vacuum radius and vacuum time.',dust=rows,positive_floor=tests,primary='10.1016/j.physletb.2004.10.014',vacuum_extension='10.1088/1475-7516/2015/08/012'))
    print('HOLOGRAPHY',rows[0],rows[-1],max(abs(r['relative_ray_error']) for r in rows),tests[1])
if __name__=='__main__':main()
