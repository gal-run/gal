"""Two probe masses separate matched effective Octic backgrounds at a known volume."""
from pathlib import Path
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

params=json.loads((Path(__file__).resolve().parents[1]/"inputs/matter-clock.json").read_text())["synthetic"]
k=params["wave_k"]
xc=params["volume"]
masses=params["scalar_mass2"]
def run(e,m2):
    c,d=1-5*e/3,.1-5*e/2
    def fhat(x):
        return (1+1/x+c*sum(x**i for i in range(3))-d*sum(x**i for i in range(4))
                -e*sum(x**i for i in range(5)))/x**3
    def volume_rhs(y,state):
        x=1+y*y
        action=np.array([[0,1/x],[-k*k*x**(1/3)-m2*x,0]])
        return (2/(3*x*np.sqrt(fhat(x)))*action @ state.reshape(2,2)).ravel()
    vol=solve_ivp(volume_rhs,(0,1),np.eye(2).ravel(),method="DOP853",rtol=2e-13,atol=2e-14,
                  max_step=.035,dense_output=True)
    omega=np.sqrt(1.5)
    def radial(chi,state):
        r,p=state[:2]
        rpp=1.5/r**3+1.5*r+4.5*c*r**5-6*d*r**7-7.5*e*r**9
        a=r**(2/3)
        h=2*omega*p/(3*r**3)
        hdot=2*omega**2*(r*rpp-3*p*p)/(3*r**6)
        tensor=np.array([[0,1],[a*a*(2*h*h+hdot-m2)-k*k,0]]) @ state[2:].reshape(2,2)
        return np.r_[p,rpp,(r**(4/3)/omega*tensor).ravel()]
    def stop(chi,state):return state[0]**2-1.95
    stop.terminal=True
    rad=solve_ivp(radial,(0,2),np.r_[1,0,np.eye(2).ravel()],events=stop,method="DOP853",
                  rtol=1e-13,atol=1e-14,max_step=.008,dense_output=True)
    assert vol.success and rad.success and len(rad.t_events[0])==1
    def sample(x):
        t=brentq(lambda t:rad.sol(t)[0]**2-x,0,rad.t[-1],xtol=5e-15)
        sv=rad.sol(t)
        r,p=sv[:2]
        a=r**(2/3)
        ap=a*a*2*omega*p/(3*r**3)
        second=np.array([[1/a,0],[-ap,a]]) @ sv[2:].reshape(2,2)
        first=vol.sol(np.sqrt(x-1)).reshape(2,2)
        return first,second
    return sample,(xc-1)*fhat(xc)


def cross_ratio(rows):
    wedge=lambda i,j:np.linalg.det(rows[[i,j]])
    return abs(wedge(0,1)*wedge(2,3)/(wedge(0,2)*wedge(1,3)))


def case(e):
    solvers=[run(e,m) for m in masses]
    truth=solvers[0][1]
    errors=[];rows=[]
    for step in params["volume_spacing"]:
        x=xc+step*np.array([-1.5,-.5,.5,1.5])
        q=[]
        for solver,_ in solvers:
            matrices=np.array([solver(v) for v in x])
            errors.append(np.max(abs(matrices[:,0]-matrices[:,1])))
            q.append(cross_ratio(matrices[:,0,0,:]))
        estimate=(masses[1]-masses[0])*step**2/(36*xc**2*(q[1]-q[0]))
        rows.append(dict(spacing=step,mass_contrast=q[1]-q[0],reconstructed=estimate))
    ext=(4*rows[-1]["reconstructed"]-rows[-2]["reconstructed"])/3
    assert abs(truth-ext)<1e-6 and max(errors)<1e-9
    return dict(e=e,squared_rate=truth,estimated=ext,screens=rows,largest_solver_difference=max(errors))
if __name__=="__main__":
    cases=[case(e) for e in params["residual_bounce_e2"]]
    shift=abs(cases[1]["screens"][1]["mass_contrast"]-cases[0]["screens"][1]["mass_contrast"])
    print(json.dumps(dict(cases=cases,ideal_total_contrast_sigma_at_spacing_004=shift/3,
                mode="Canonical scalar probes with prescribed dimensionless pole masses. No neutrino identification."),indent=2))
