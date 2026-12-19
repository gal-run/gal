"""A canonical Jacobi field across the two Q=0 crossings, with an independent regular-center derivative."""
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from holonomy_circle import DATA,V,save
from holonomy_decay import Radion,SQ2
from holonomy_center import interior
from holonomy_match import exterior


def run(rad,row,step):
    root=row["extremal_center_log10_displacement"];dm=row["match_displacement"];eps=row["switch_displacement"]
    event,s=interior(rad,root,dm,eps,3e-11,True)
    assert event=="crossed"
    la=s.t[0]+.08;lb=s.t[-1]
    varying=[]
    for center in (root-step,root+step):
        _,u=interior(rad,center,dm*.35,eps,3e-11,True)
        assert u.t[0]<la<lb<u.t[-1]
        varying.append(u)
    init=(varying[1].sol(la)[:2]-varying[0].sol(la)[:2])/(2*step)
    def geom(l):
        x,y,_=s.sol(l);b=np.exp(l);v,vp=rad.pot(x)
        Q=1-b*b*v;D=np.sqrt(Q+y*y/2)
        left=y*b*b*vp/(2*D**3)
        J=np.array([[left,Q/D**3],[b*b*rad.second(x)/D + b**4*vp**2/(2*D**3),-1-left]])
        return J,Q,D,x,y,b
    evolved=solve_ivp(lambda l,p:geom(l)[0]@p,(la,lb),init,rtol=3e-10,atol=2e-12,method="DOP853",max_step=.045,dense_output=True)
    assert evolved.success
    def boundary(d):return exterior(rad,lb,d,5e-11,end=2.2)["y"]
    dd=dm*1e-4
    dyext=(boundary(dm+dd)-boundary(dm-dd))/(2*dd)
    eta,dy=evolved.y[:,-1]
    analytic=dy-dyext*eta
    f=[]
    for m in varying:
        x,y,_=m.sol(lb)
        f.append(y-boundary(x-rad.xf))
    fd=(f[1]-f[0])/(2*step)
    assert abs(analytic/fd-1)<.003 and f[0]*f[1]<0
    grid=np.linspace(la,lb,700);q=[geom(x)[1] for x in grid]
    roots=[brentq(lambda l:geom(l)[1],a,b) for a,b,z1,z2 in zip(grid,grid[1:],q,q[1:]) if z1*z2<0]
    assert len(roots)==2
    transitions=[]
    for r in roots:
        scale=max(1.,abs(geom(r)[4]))
        T=np.diag([1.,1/scale]);inv=np.diag([1.,scale])
        def jac(l,z):return (T@geom(l)[0]@inv@z.reshape(2,2)).ravel()
        w=solve_ivp(jac,(r-.1,r+.1),np.eye(2).ravel(),rtol=1e-10,atol=1e-12,method="DOP853",max_step=.025)
        ratio=np.linalg.det(w.y[:,-1].reshape(2,2))*np.exp(.2)
        assert w.success and abs(ratio-1)<1e-7
        transitions.append(dict(log_b=r,canonical_wronskian_ratio=ratio))
    mass=DATA["reduced_planck_eV"]
    ad=[];fourier=[];before=[]
    for l in grid:
        j,q,D,x,y,b=geom(l);h=rad.hb*np.exp(x/SQ2)
        factor=rad.hb**3/(mass*h*h)
        ad.append(factor*abs(y/b)/SQ2)
        if roots[0]<l<roots[1]:
            fourier.append(2*np.pi*19*factor*D/(b*(roots[1]-roots[0])*.68))
        before.append([float(l),float(evolved.sol(l)[0])])
    return dict(center_step=step,regular_source_derivative=analytic,central_difference=fd,fractional_difference=abs(analytic/fd-1),
                two_boundary_residuals=f,crossings=transitions,max_sampled_L_dlogL_per_four_distance=max(ad),
                max_sampled_L_times_highest_test_carrier_wave_number=max(fourier),
                conjugate_field=before[::8])


def main():
    p=json.loads((V/"results/holonomy-center.json").read_text())["cases"][-1]
    rad=Radion("one_keV",p["mesh"])
    rows=[run(rad,p,h) for h in (1e-4,4e-5)]
    for r in rows:print("JACOBI",json.dumps({k:v for k,v in r.items() if k!="conjugate_field"}),flush=True)
    save("jacobi",dict(checks=rows,boundary_coordinate="F=y-y_fast at fixed areal radius b_m, differentiated with respect to log10(x_true - x_center). y=b dx/dr.",
        mathematical_scope="Regular two-ended radial trajectory with a transverse numerical source zero. The canonical first-order ODEs remain smooth through Q=0. This does not fix the global physical integration cycle."))
if __name__=="__main__":main()
