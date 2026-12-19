"""Shoot a central past null ray in the evolving sphere and an independent exact dust–Lambda LTB rival."""
import numpy as np
from scipy.integrate import solve_ivp,quad
from scipy.interpolate import CubicSpline,PchipInterpolator
from core_initial import V,read,write,witness,shape,common_bang,build,S
from core_sphere import Core

def radial_columns(g,fields):
    A,N,h,acc,u,R=fields
    def center(v):return (9*v[0]-v[1])/8
    return np.array([np.r_[center(z) if i<3 else 0.,z] for i,z in enumerate([A,N,h,acc,u,R])])
def metric(g,step,model):
    mu=g.mu;x0=np.log(g.a0);start=-max(.05,8*g.L);save=max(.003,2*step)
    if model=='scalar':
        Y,_=build(g);y=np.r_[Y.ravel(),g.L*np.array([.5,1,1.65]),np.zeros(3)]
        x=x0;xs=[];vs=[]
        while True:
            a=np.exp(x);hb=np.sqrt(1+mu/a**3);Nb=2*S/(2*S-4*g.e/(1+hb)**2)
            z=g.rate(y[:7*g.n].reshape(7,g.n),True)
            if x>=start and (not xs or x-xs[-1]>=save or x>=-1e-14):
                if xs and x>=-1e-14 and x-xs[-1]<save/3:xs.pop();vs.pop()
                xs.append(x);vs.append(radial_columns(g,[z['A'],z['N']/Nb,z['hr'],z['lapse_grad'],z['tilt_u'],z['R']]))
            if x>=-1e-14:break
            assert (g.e==0 or (min(z['ct'])>0 and min(z['rad'])>0)) and min(z['t'])>0
            c=max(max(z['N']/z['A']*(abs(z['drift'])+np.sqrt(z['rad']))),max(abs(z['red'])),1e-15)
            dx=min(step,.2*g.dr*hb*Nb/c,-x);f=g.evaluate
            k1=f(x,y);k2=f(x+dx/2,y+dx*k1/2);k3=f(x+dx/2,y+dx*k2/2);k4=f(x+dx,y+dx*k3)
            y+=dx*(k1+2*k2+2*k3+k4)/6;x+=dx
        return np.array(xs),np.array(vs)
    # General relativity: R=r b, Rdot^2/r^2=b^2 + mu/b - K(r), proper time and a common bang.
    r=g.r;K=g.K0*(shape(r,g.L,g.edge) if g.profile=='core' else np.zeros_like(r));gamma=np.sqrt(1-r*r*K)
    b=common_bang(g.a0,K,(1-S)*mu,mu/2,0.,mu);u=np.sqrt(b*b+mu/b-K)
    def rhs(x,state):
        B,U=np.split(state,2);hb=np.sqrt(1+mu*np.exp(-3*x))
        return np.r_[U,B-mu/(2*B*B)]/hb
    xs=np.linspace(start,0,int(-start/save)+2)
    sol=solve_ivp(rhs,(x0,0),np.r_[b,u],t_eval=xs,method='DOP853',rtol=2e-12,atol=1e-14)
    assert sol.success
    vals=[]
    for state in sol.y.T:
        b,u=np.split(state,2);Rp=b+r*g.grad(b);H=(u+r*g.grad(u))/Rp
        vals.append(radial_columns(g,[Rp/gamma,np.ones_like(r),H,np.zeros_like(r),np.zeros_like(r),r*b]))
    return xs,np.array(vals)
def ray(g,step,model):
    x,V=metric(g,step,model);rr=np.r_[0.,g.r];Rout=3.2*g.L
    # Local tensor-product cubic interpolation uses 16 nearby samples per ray step.
    def weights(q,nodes):
        out=np.ones(4)
        for j in range(4):
            for k in range(4):
                if j!=k:out[j]*=(q-nodes[k])/(nodes[j]-nodes[k])
        return out
    def sample(t,r):
        i=min(len(x)-4,max(0,np.searchsorted(x,t)-2));j=min(len(rr)-4,max(0,np.searchsorted(rr,r)-2))
        if t<x[0]-1e-10 or t>1e-10:raise ValueError('photon left time mesh')
        return np.einsum('i,ikj,j->k',weights(t,x[i:i+4]),V[i:i+4,:,j:j+4],weights(r,rr[j:j+4]))
    def rhs(r,y):
        x,_=y;A,Nrat,h,acc,u,R=sample(x,r);hb=np.sqrt(1+g.mu*np.exp(-3*x))
        return [-A*hb/Nrat,A*(h-acc)]
    radii=np.linspace(0,Rout,321);sol=solve_ivp(rhs,(0,Rout),[0.,0.],t_eval=radii,rtol=1e-10,atol=2e-14,method='DOP853',max_step=g.L/40)
    assert sol.success
    z=[];D=[]
    for r,(tx,nu) in zip(radii,sol.y.T):
        _,_,_,_,u,R=sample(tx,r);z.append(np.expm1(nu+np.arcsinh(u)));D.append(R)
    assert min(np.diff(z))>0
    return np.array(z),np.array(D)
def compare(e,size,amp,n,dx,flat=False):
    cal=witness(e);hs=cal['reference_Hstar_per_Mpc'];L=size*read('collapse-environment.json')['models']['cold' if e<1e-6 else 'bridge'][1]['scalar']['chiH']
    g=Core(n,L,e,cal['mu'],amp*cal['curvature_over_Hstar2'],profile='flat' if flat else 'core')
    z,D=ray(g,dx,'scalar');zg,Dg=ray(g,dx,'gr')
    ii=np.array([25,50,75,100,130,170,210,260,300]);zt=z[ii];Dref=PchipInterpolator(zg,Dg)(zt)
    Dflat=np.array([quad(lambda z:1/np.sqrt(1+g.mu*(1+z)**3),0,q,epsabs=3e-14)[0]/(1+q) for q in zt])
    ratio=D[ii]/Dref-1
    return dict(width=e,size=size,amp=amp,n=n,dt=dx,flat=flat,r_L=(ii/100).tolist(),observed_z=zt.tolist(),DA_Mpc=(D[ii]/hs).tolist(),DA_GR_Mpc=(Dref/hs).tolist(),fractional=ratio.tolist(),
                delta_distance_modulus=(5*np.log1p(ratio)/np.log(10)).tolist(),GR_vs_homogeneous=(Dref/Dflat-1).tolist(),scalar_vs_homogeneous=(D[ii]/Dflat-1).tolist())
def main():
    rows=[]
    for e in [2e-8,.002]:
        for amp,flat in [(1.,True),(1.,False)]+([(25.,False)] if e<1e-6 else []):
            for n,dx in [(128,.003),(256,.0015),(512,.00075)]:
                row=compare(e,1,amp,n,dx,flat);rows.append(row)
                print('RAY',e,amp,flat,n,max(abs(q) for q in row['fractional']),row['observed_z'][3],row['delta_distance_modulus'][3],flush=True)
    write('lightcone',dict(rows=rows,observer='central material and scalar-comoving today',rival='matched total dust coefficient, bang and primordial areal K(r) in exact dust plus Lambda LTB',comparison='interpolated at identical observed source redshift'))
if __name__=='__main__':main()
