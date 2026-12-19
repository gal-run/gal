"""Shoot two reflected light cones at fixed, independently measured particle masses and vacuum density."""
from math import pi,sqrt
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from micro_thermal import read,save
from micro_neutrino import masses,osc
from micro_inverse import sectors
from micro_spin import admissible


class Well:
    def __init__(self,m,g,rho,step=.009):
        self.rho=rho;self.m=m;self.g=g
        ss=admissible(m,g,rho)
        if ss is None:raise ValueError("No negative minimum in this spectrum")
        self.h0=ss[0]
        c,d,dd=sectors(m,g,self.h0)
        self.norm=d/2;self.omega=sqrt(3+dd/d)
        self.src=rho/self.h0**4
        grid=np.arange(-7,1.7+step,step)
        cd=np.array([sectors(m,g,self.h0*np.exp(z)) for z in grid])
        self.f=CubicHermiteSpline(grid,cd[:,0],cd[:,1]-4*cd[:,0],extrapolate=False)
        self.fd=self.f.derivative()

    def potential(self,x,direct=False):
        s=x/sqrt(2);h=self.h0*np.exp(s)
        if direct:
            c,d,_=sectors(self.m,self.g,h,order=68)
        else:
            c=self.f(s);d=4*c+self.fd(s)
        v=np.exp(2*s)*(self.src+np.exp(4*s)*c)/self.norm
        dv=np.exp(2*s)*(2*self.src+np.exp(4*s)*(2*c+d))/(sqrt(2)*self.norm)
        return v,dv

    def half(self,amp,direct=False,method="DOP853",trajectory=False):
        vv,force=self.potential(amp,direct);e=1e-5
        ini=[e+vv*e**3/6,1+vv*e**2/2,amp-force*e*e/6,-force*e/3]
        def rhs(t,q):
            a,ap,x,v=q;u,g=self.potential(x,direct)
            return [ap,a*(u-v*v/2),v,-2*ap*v/a-g]
        def turn(t,q):return q[1]
        def escape(t,q):return min(15-q[0],2.1-q[2],q[2]+6)
        turn.terminal=True;turn.direction=-1;escape.terminal=True;escape.direction=-1
        sol=solve_ivp(rhs,(e,8),ini,method=method,rtol=3e-11,atol=3e-12,max_step=.06,events=(turn,escape),dense_output=trajectory)
        if not sol.success or not len(sol.t_events[0]):return None
        t=sol.t_events[0][0];q=sol.y_events[0][0]
        if not trajectory:return q[3]/amp
        grid=np.linspace(max(e,.0005),t,120);a,p,x,v=sol.sol(grid)
        pot=np.array([self.potential(z,direct)[0] for z in x]);con=p*p-1-a*a*(v*v/2+pot)
        return dict(amp=amp,turn_time=t,turn_field=q[2],turn_velocity=q[3],turn_radius=q[0],
                    max_constraint=max(abs(con)),sample=np.array([grid,a,x,v,6*pot-v*v]).T[::4].tolist())

    def even_extension(self,amp):
        # Continue finite field data at a regular pole into a real Euclidean section.
        vv,force=self.potential(amp);e=1e-5
        def rhs(t,q):
            a,ap,x,v=q;u,g=self.potential(x)
            return [ap,-a*(u+v*v/2),v,-2*ap*v/a+g]
        def cutoff(t,q):return min(2.0-q[2],q[2]+6,q[0]-.00005 if t>.0001 else 1.,1000-q[0])
        cutoff.terminal=True;cutoff.direction=-1
        init=[e-vv*e**3/6,1-vv*e**2/2,amp+force*e**2/6,force*e/3]
        sol=solve_ivp(rhs,(e,50),init,method="DOP853",rtol=3e-10,atol=1e-12,max_step=.07,events=cutoff)
        assert sol.success
        a,p,x,v=sol.y[:,-1];u,_=self.potential(x)
        turn=any(sol.y[1]<0);sign="positive-field exit" if x>1.99 else ("negative-field exit" if x<-5.99 else ("contracting cap" if a<.000051 else "finite integration limit"))
        return dict(end=sign,time=sol.t[-1],a=a,ap=p,x=x,v=v,ricci=v*v+6*u,
                    constraint=p*p-1-a*a*(v*v/2-u),turned=turn,scope="Last regular point at the specified field or radius cutoff.")


def main():
    ref=read("results","holonomy-response")["reference_eV4"]
    sectors0=[("normal","MMM"),("normal","MMD"),("normal","MDM"),("normal","MDD"),
              ("inverted","MMM"),("inverted","MDM"),("inverted","DMM"),("inverted","DDM")]
    catalog=[];follow=[]
    for o,tag in sectors0:
        m=masses(o,osc["solar"]["d21"],abs(osc[o]["d32"]));g=np.array([2 if s=="M" else 4 for s in tag])
        try:well=Well(m,g,ref)
        except ValueError:catalog.append(dict(order=o,sector=tag,well=False));continue
        amps=np.r_[np.linspace(-.68,-.015,25),np.linspace(.015,.55,23)]
        vals=[well.half(a) for a in amps];solutions=[]
        for i,(a,b) in enumerate(zip(amps,amps[1:])):
            if vals[i] is None or vals[i+1] is None or vals[i]*vals[i+1]>=0:continue
            if a<0<b:continue
            root=brentq(well.half,a,b,xtol=2e-13)
            sol=well.half(root,trajectory=True)
            check=well.half(root,direct=True,method="RK45",trajectory=True)
            assert abs(check["turn_velocity"])<2e-7 and check["max_constraint"]<2e-8
            sol.update(bracket=[a,b],boundary_signs=[vals[i],vals[i+1]],independent_velocity=check["turn_velocity"],
                       independent_constraint=check["max_constraint"],euclidean=well.even_extension(root))
            solutions.append(sol)
        catalog.append(dict(order=o,sector=tag,well=True,h0=well.h0,omega=well.omega,solutions=solutions))
        print("FINITE",o,tag,well.omega,[(s["amp"],s["turn_time"],s["independent_velocity"],s["euclidean"]["end"]) for s in solutions],flush=True)
        if solutions and (o,tag)==("normal","MMD"):
            initial=min(solutions,key=lambda s:abs(s["amp"]))["amp"]
            for multiplier in [.8,.95,1.,1.05,1.2]:
                w=Well(m,g,ref*multiplier);v0=initial
                probes=np.linspace(v0-.16,v0+.16,27);vals=[w.half(a) if abs(a)>1e-6 else None for a in probes]
                brackets=[(a,b) for a,b,z,v in zip(probes,probes[1:],vals,vals[1:]) if z is not None and v is not None and z*v<0 and a*b>0]
                if not brackets:continue
                a,b=min(brackets,key=lambda v:abs(sum(v)/2-v0));root=brentq(w.half,a,b,xtol=1e-13)
                h=w.half(root,trajectory=True);fast=w.half(root+.00001);slow=w.half(root-.00001)
                follow.append(dict(density_ratio=multiplier,rho_eV4=multiplier*ref,amp=root,turn_time=h["turn_time"],
                              slope=(fast-slow)/.00002,turn_velocity=h["turn_velocity"],max_constraint=h["max_constraint"]))
    save("window-finite",dict(cases=catalog,source_variation=follow,reference=ref,
        assumptions="Numerical single-field continuation of the reduced four-to-three-dimensional Einstein theory. A simultaneous zero of the field velocity and scale-factor derivative at maximum radius permits reflection. A finite-amplitude shot neither proves the extra circle exists nor prescribes the source. Euclidean integration is reported at its explicit stopping surface."))


if __name__=="__main__":main()
