"""Receive an inward flash from a galaxy receding at 1.5c in a flat accelerating FLRW solution."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
V=Path(__file__).resolve().parents[1]

def scale(t):return (1+t/2)**2
def hubble(t):return 1/(1+t/2)
def reach(t):return 2*t/(2+t)
def flash(t):return 1.5+.5*t-t*t/8

def solve():
    def received(t,u):return u[0]
    received.direction=-1
    def turns(t,u):return hubble(t)*u[0]-1
    turns.direction=-1
    proper=solve_ivp(lambda t,u:[hubble(t)*u[0]-1],(0,7),[1.5],rtol=1e-12,atol=1e-14,
                     method="DOP853",dense_output=True,events=(turns,received))
    comoving=solve_ivp(lambda t,u:[-1/scale(t)],(0,7),[1.5],rtol=5e-13,atol=1e-14,
                       dense_output=True,method="RK45",events=received)
    assert proper.success and comoving.success
    times=np.linspace(0,6,97);rows=[];max_err=0.
    for t in times:
        a=scale(t);H=hubble(t)
        future=quad(lambda s:1/scale(s),t,np.inf,epsabs=1e-13)[0]
        traversed=quad(lambda s:1/scale(s),0,t,epsabs=1e-13)[0]
        err=max(abs(proper.sol(t)[0]-flash(t)),abs(a*comoving.sol(t)[0]-flash(t)),
                abs(reach(t)-traversed),abs(a*future-(2+t)))
        max_err=max(max_err,err)
        rows.append([float(t),float(flash(t)),1/H,a*future,H*flash(t)-1])
    assert max_err<7e-11 and abs(proper.t_events[0][0]-2)<1e-10
    assert abs(proper.t_events[1][0]-6)<1e-10 and abs(comoving.t_events[0][0]-6)<1e-10
    # General condition has an explicit inverse, checked near and far from the horizon.
    arrivals=[]
    for source in [.2,1.,1.1,1.5,1.9,1.99,1.999]:
        when=2*source/(2-source)
        numeric=brentq(lambda t:quad(lambda s:1/scale(s),0,t)[0]-source,0,2*when+1)
        assert abs(numeric-when)<5e-8
        arrivals.append([source,when,numeric])
    data=dict(units="t in H0^-1, proper and comoving distances in c/H0 with a=1 at emission",
              acceleration_q=-.5,emission_recession_over_c=1.5,emission_photon_distance_derivative_over_c=.5,
              turning_time=proper.t_events[0][0],arrival_time_proper_ode=proper.t_events[1][0],
              arrival_time_comoving_ode=comoving.t_events[0][0],event_horizon_comoving_at_emission=2,
              largest_abs_discrepancy=max_err,columns=["tau","proper_flash_distance","hubble_radius","event_horizon_proper","proper_flash_derivative_over_c"],
              trajectory=rows,other_arrivals=arrivals,model="Smooth accelerating flat FLRW example; no observational parameters were fitted.",
              doi="10.1071/AS03040")
    path=V/"results/horizon-flash.json";path.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
    print("FLASH",max_err,proper.t_events[0][0],proper.t_events[1][0],comoving.t_events[0][0])
if __name__=="__main__":solve()
