"""Null propagation in dS2 x S2 and a free-axis fit to geometric galaxy distances."""
from pathlib import Path
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq,differential_evolution,minimize_scalar
from scipy.special import roots_hermitenorm,logsumexp

LIGHT=299792.458
TURN=brentq(lambda x:np.tan(x)+np.tanh(x),1.6,2.9)
u_grid=np.linspace(0,TURN-1e-5,12001)
size_grid=np.sqrt(np.sin(u_grid)*np.sinh(u_grid))
inv_area=PchipInterpolator(size_grid,u_grid,extrapolate=False)
def unit(ra,dec):
    r,b=np.radians(ra),np.radians(dec)
    return np.stack([np.cos(r)*np.cos(b),np.sin(r)*np.cos(b),np.sin(b)],axis=-1)
def axis(t,p):return np.array([np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)])
def angular(z,mu):
    """H_parallel D_A/c on the direct geodesic, before its first conjugate point."""
    z,mu=np.broadcast_arrays(np.asarray(z,float),np.asarray(mu,float))
    P=np.sqrt(np.maximum(0,(1-mu)*(1+mu)))
    r=z/(z+mu*mu);v=P*r
    with np.errstate(divide='ignore',invalid='ignore',over='ignore'):
        x=np.arctanh(np.minimum(v,1))
        xp=np.divide(x,P,out=np.array(r,copy=True),where=P>1e-9)
        ratio=np.sinc(x/np.pi)*np.divide(np.sinh(x),x,out=np.ones_like(r),where=x>1e-9)
        value=xp*np.sqrt(np.maximum(0,ratio))
    return np.where(x<np.pi,value,np.nan),x
def redshift(D,mu,H):
    P=np.sqrt(np.maximum(0.,(1-mu)*(1+mu)));q=H*D/LIGHT
    x=inv_area(q*P)
    y=np.divide(np.tanh(x),P,out=np.array(q,copy=True),where=P>1e-9)
    with np.errstate(divide='ignore',invalid='ignore'):z=mu*mu*y/(1-y)
    return np.where((y<1)&np.isfinite(x),z,np.nan)
def geodesic(z,mu):
    P2=1-mu*mu
    def rhs(l,y):
        t,E,j,jd,k,kd=y
        return [-E,mu*mu*np.exp(-2*t),jd,P2*j,kd,-P2*k]
    def end(l,y):return y[1]-(1+z)
    end.terminal=True
    q=solve_ivp(rhs,(0,15),[0.,1.,0.,1.,0.,1.],events=end,method='DOP853',rtol=9e-13,atol=3e-14,max_step=.03)
    assert len(q.y_events[0])==1
    t,E,j,jd,k,kd=q.y_events[0][0]
    return np.sqrt(j*k)
def fit_masers():
    g=json.loads(Path('inputs/fourform/measurements.json').read_text())['masers']
    sky=unit([x['ra'] for x in g],[x['dec'] for x in g])
    center=np.array([x['D_Mpc'] for x in g]);minus=np.array([x['minus_Mpc'] for x in g]);plus=np.array([x['plus_Mpc'] for x in g])
    vel=np.array([x['velocity_CMB_kms'] for x in g])
    def solve(order,scatter,seed,linear=False,wide=False):
        nodes,w=roots_hermitenorm(order)
        # Split log-normal summaries keep each measured median and its two side quantiles.
        D=center[:,None]*np.exp(np.where(nodes<0,-np.log1p(-minus/center)[:,None],np.log1p(plus/center)[:,None])*nodes)
        sv=np.hypot(scatter,[x['sigma_v_kms'] for x in g])[:,None]
        lw=np.log(w/np.sqrt(2*np.pi))
        def dev(x,iso=False):
            H=np.exp(x[-1])
            mu=np.ones(len(g)) if iso else np.abs(sky@axis(x[0],x[1]))
            if linear:p=H*D*mu[:,None]**2
            else:p=LIGHT*redshift(D,mu[:,None],H)
            score=lw-.5*((p-vel[:,None])/sv)**2
            val=-2*sum(logsumexp(np.where(np.isfinite(score),score,-1e12),axis=1))
            return val
        bounds=[(0,np.pi/2),(0,2*np.pi),(np.log(1 if wide else 10),np.log(4500 if wide else 700))]
        opt=differential_evolution(dev,bounds,seed=seed,popsize=22,tol=1e-9,workers=1,polish=True)
        iso=minimize_scalar(lambda h:dev([h],True),bounds=bounds[-1],method='bounded')
        H=float(np.exp(opt.x[2]));mu=np.abs(sky@axis(*opt.x[:2]))
        close=H*center*mu**2 if linear else LIGHT*redshift(center,mu,H)
        return dict(H_parallel=H,axis_ra_deg=float(np.degrees(opt.x[1])),axis_dec_deg=float(90-np.degrees(opt.x[0])),
            deviance=float(opt.fun),isotropic_H=float(np.exp(iso.x)),isotropic_deviance=float(iso.fun),
            deviance_difference=float(opt.fun-iso.fun),predicted_median_velocities=close.tolist(),observed_velocities=vel.tolist(),
            direction_cosines=mu.tolist(),peculiar_sigma_kms=scatter,quadrature=order)
    # At high quadrature order the distance tails are integrated even when velocity likelihood is narrow.
    return dict(primary=solve(120,250,312),wider_search=solve(180,250,1257,wide=True),
        linear=solve(120,250,2129,linear=True),larger_peculiar=solve(120,450,3133))
def run():
    cases=[]
    for z in (.003,.025,.07,.16):
        for mu in (.26,.40,.62,.87,.9999,1.):
            a=float(angular(z,mu)[0]);b=geodesic(z,mu);back=float(redshift(np.array([a*LIGHT]),np.array([mu]),1.)[0])
            cases.append(dict(z=z,mu=mu,relative_distance_error=abs(a/b-1),inverse_redshift_error=abs(back/z-1)))
    assert max(c['relative_distance_error'] for c in cases)<2e-10 and max(c['inverse_redshift_error'] for c in cases)<2e-9
    return dict(Jacobi_cases=cases,first_distance_maximum_X=TURN,masers=fit_masers(),
        assumptions='Comoving galaxies and observer in the planar Nariai congruence, independent Gaussian peculiar velocities and log-distance posterior summaries. Positive primary angular distances on the branch up to the first angular-diameter maximum. Parameter searches are numerical. An independent supernova calculation covers the whole angular parameter space.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
