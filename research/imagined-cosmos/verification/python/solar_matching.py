"""Nonlinear two-centre solutions, matched at the maximum radius of two Lorentzian open patches."""
from math import factorial,pi,sqrt
import numpy as np
from numpy.polynomial import Chebyshev
from numpy.polynomial.polynomial import polyval
from scipy.integrate import solve_ivp
from scipy.optimize import brentq,root
from solar_counts import load_json,write_result
from solar_spectrum import pressure


class MatchedInterior:
    def __init__(self,h,n,degree=14):
        self.n=n;self.h=h
        self.F=Chebyshev.interpolate(lambda ts: np.array([pressure(h*np.exp(t),n=230) for t in ts]),degree,domain=[-.055,.055])
        self.series=[self.F.deriv(j) for j in range(10)]
        self.origin=brentq(lambda t:self.series[2](t)+(3-n**2)*self.series[1](t),-.015,.015)
        self.rho0=self.density(self.origin)

    def density(self,t):
        return -self.F(t)-.5*self.series[1](t)

    def half(self,t0,amp,ratio):
        F=np.array([f(t0) for f in self.series])
        first=F[1]
        inc=np.array([F[j+1]/factorial(j+1) for j in range(8)])
        grad=np.array([(2*F[j+1]+F[j+2])/factorial(j+1) for j in range(8)])
        def physical(z):
            x=amp*z;u=x/sqrt(2);ex=np.exp(2*u)
            v=ex*(-1+2*u*polyval(u,inc)/first)
            force_over_amp=ex*z*polyval(u,grad)/first
            return v,force_over_amp
        def rhs(t,q):
            a,ap,z,p=q;v,g=physical(z)
            return [ap,a*(v-(amp*p)**2/2),p,-2*ap*p/a-g]
        def maximum(t,q):return q[1]
        maximum.direction=-1;maximum.terminal=True
        early=1e-6;v,g=physical(ratio)
        ini=[early+v*early**3/6,1+v*early**2/2,ratio-g*early**2/6,-g*early/3]
        sol=solve_ivp(rhs,(early,1.65),ini,method="DOP853",rtol=1e-12,atol=1e-14,max_step=.065,events=maximum)
        assert len(sol.t_events[0])==1
        return sol.y_events[0][0],sol.t_events[0][0]

    def solve(self,amp,coefficient):
        n=self.n;parity=(-1)**(n+1)
        def mismatch(v,detail=False):
            t0,other=v
            a,ta=self.half(t0,amp,1);b,tb=self.half(t0,amp,other)
            if detail:return a,b,ta,tb
            return [a[2]-b[2],a[3]+b[3]]
        v0=self.origin
        result=root(mismatch,[v0,parity],tol=2e-12)
        coords=result.x;res=mismatch(coords);a,b,ta,tb=mismatch(coords,True)
        assert max(abs(k) for k in res)<2e-10 and abs(a[0]-b[0])<2e-12
        rho=self.density(coords[0]);p=1 if n%2 else 2
        ratio=(rho-self.rho0)/(amp**p*coefficient)
        return dict(n=n,initial_amplitude=amp,south_over_north=coords[1],rho_MeV4=rho,
                    shift_MeV4=rho-self.rho0,measured_to_perturbative_shift=ratio,
                    radius_mismatch=float(a[0]-b[0]),field_velocity_residual=res,
                    duration=ta+tb,duration_minus_pi=ta+tb-pi)


def main():
    tower=load_json("results","solar-tower");rows=[]
    for row in tower["nonlinear"][:2]:
        calc=MatchedInterior(row["h_MeV"],row["mode"])
        for amp in [-.003,-.001,.001,.003]:
            v=calc.solve(amp,row["source_retuning_coefficient"]);rows.append(v)
        near=[r["measured_to_perturbative_shift"] for r in rows if r["n"]==row["mode"] and abs(r["initial_amplitude"])==.001]
        assert abs(np.mean(near)-1)<.001,near
    write_result("solar-matching",dict(cases=rows,scope="Two smooth Lorentzian centres matched by field, derivative and scale factor at the turning surface. Vacuum density and southern central field were allowed to vary; the Euclidean exterior was not imposed."))
    print("MATCH",[(r["n"],r["initial_amplitude"],r["measured_to_perturbative_shift"]) for r in rows])


if __name__=="__main__":main()
