"""Continue the regular Euclidean centre into an expanding and then contracting open FRW interior."""
import numpy as np
from scipy.integrate import solve_ivp
from solar_cone import Fjet,branch
from solar_counts import load_json,write_result


def run(h,displacement,tol):
    f=[Fjet(h,k) for k in range(5)]
    mu2=2+f[2]/f[1]
    cubic=(8*f[1]+6*f[2]+f[3])/(np.sqrt(2)*f[1])
    quartic=(24*f[1]+24*f[2]+8*f[3]+f[4])/(2*f[1])
    def coeff(delta):
        return mu2+delta*(cubic/2+quartic*delta/6)
    def pot(delta):
        return -1+delta**2*(mu2/2+delta*(cubic/6+quartic*delta/24))
    radius0=1e-5
    def proper(t,q):
        a,ap,y,yp=q
        d=-displacement*y;velocity=-displacement*yp
        return [ap,a*(pot(d)-velocity**2/2),yp,-2*ap*yp/a-y*coeff(d)]
    def turn(t,q):return q[1]
    def switch(t,q):return q[0]-.25
    turn.direction=-1;switch.direction=-1;switch.terminal=True
    init=[np.sin(radius0),np.cos(radius0),1-mu2*radius0**2/6,-mu2*radius0/3]
    sol=solve_ivp(proper,(radius0,3.14),init,method="DOP853",rtol=tol,atol=tol*.03,max_step=.035,events=(turn,switch))
    assert len(sol.t_events[0])==len(sol.t_events[1])==1
    a,ap,y,yp=sol.y[:,-1];x0=-np.log(a)
    def obs(l,z):
        a=np.exp(-l);Y,P=z;d=-displacement*Y/a
        v=-displacement*P/a**2
        D=np.sqrt(1+a*a*(pot(d)+v*v/2))
        return a,d,v,D,6*pot(d)-v*v
    def contracting(l,z):
        a,d,_,D,_=obs(l,z);Y,P=z
        return [-Y+P/D,-a*a*coeff(d)*Y/D]
    def doubled(l,z):return obs(l,z)[4]+12
    def patch(l,z):return abs(obs(l,z)[1])-1e-5
    doubled.direction=-1;patch.direction=1;patch.terminal=True
    s=solve_ivp(contracting,(x0,52),[a*y,a**2*yp],rtol=tol,atol=tol*.03,max_step=.18,events=(doubled,patch),dense_output=True,method="DOP853")
    assert len(s.t_events[0])==len(s.t_events[1])==1
    events=[obs(t[0],v[0]) for t,v in zip(s.t_events,s.y_events)]
    omega=np.sqrt(mu2+1);residue=np.sin(np.pi*omega)/omega
    analytic=np.sqrt(abs(displacement*residue)/np.sqrt(6.))
    # Independent proper-coordinate integration checks the Friedmann constraint.
    aa,ap,y,yp=sol.y
    constraint=np.max(abs(ap**2-1-aa**2*(pot(-displacement*y)+(displacement*yp)**2/2)))
    assert constraint<1e-11 and abs(events[0][0]/analytic-1)<1e-8
    # Direct finite displacement derivative check at the edges of this local field patch.
    fd=[]
    for dx in (-1e-5,1e-5):
        hh=h*np.exp(dx/np.sqrt(2));depth=h*h*f[1]/2
        gradient=hh**2*(2*Fjet(hh,0)+Fjet(hh,1))/np.sqrt(2)/depth
        fd.append(abs(gradient/(coeff(dx)*dx)-1))
    assert max(fd)<5e-8,fd
    return dict(tolerance=tol,mu2=mu2,cubic=cubic,quartic=quartic,turnaround_time=sol.t_events[0][0],
                turnaround_scale=sol.y_events[0][0,0],constraint_error=constraint,gradient_checks=fd,
                doubled_R=dict(scale=events[0][0],field_shift=events[0][1],velocity=events[0][2],R_over_k2=events[0][4],
                               linear_scale=analytic),patch_exit=dict(scale=events[1][0],field_shift=events[1][1],
                               R_over_k2=events[1][4],scale_speed=events[1][3]),
                propagated_residue=float(s.y[1,-1]),initial_residue=residue,
                track=[[float(t),float(obs(t,s.sol(t))[4])] for t in np.linspace(x0,s.t[-1],110)])


def main():
    orig=load_json("results","solar-cone");h=orig["zero_density_stationary"]["h_MeV"]
    rows=[run(h,orig["initial_displacement"],tol) for tol in (3e-10,2e-12)]
    assert abs(rows[0]["doubled_R"]["scale"]/rows[1]["doubled_R"]["scale"]-1)<1e-10
    out=dict(rows=rows,scale_units="A=kappa a, u=kappa t; kappa^2=-V(true) in the dimensionless three-dimensional units. R is the three-dimensional Ricci scalar.",
             limitations="Stopped at displacement 1e-5 from the lower minimum. The evolution does not assign an amplitude to the Euclidean stationary point or establish a divergence of the full four-dimensional theory.")
    write_result("solar-interior",out)
    print("INTERIOR",rows[-1]["turnaround_time"],rows[-1]["doubled_R"],rows[-1]["patch_exit"],flush=True)


if __name__=="__main__":main()
