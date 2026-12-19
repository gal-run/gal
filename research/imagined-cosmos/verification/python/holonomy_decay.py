"""AdS radial dynamics in three dimensions. Radius is measured in units fixed by the MeV barrier."""
import json
from functools import lru_cache
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq
from holonomy_circle import Circle, V, save

SQ2 = np.sqrt(2.)


class Radion:
    """x=sqrt(2) log(h/h_barrier). Vfalse and the full Einstein-frame potential retain their physical sign."""
    def __init__(self, label, mesh=850, circle=None):
        self.circle = Circle(label) if circle is None else circle
        peaks = self.circle.extrema(np.log([.14, .205, 1e5, 1.5e5, 1.7e6, 2e6, 5e6]), -1, 1)
        self.hb = peaks[1]["inverse_length_eV"]
        self.scale = self.hb**6
        self.xf = np.log(1/(self.hb*self.circle.Lf))*SQ2
        self.true = np.log(peaks[2]["inverse_length_eV"]/self.hb)*SQ2 if len(peaks)>2 else None
        self.xtop = np.log(5e6/self.hb)*SQ2
        # Interpolate C and its exact first derivative. This avoids interpolating a large
        # cancellation between U, Vfalse and the Einstein friction near the AdS boundary.
        nodes = np.unique(np.r_[np.linspace(self.xf-2, self.xtop+.4, mesh), self.xf, 0., self.true if self.true is not None else self.xtop])
        vals = [self.circle.numerator(self.hb*np.exp(x/SQ2)) for x in nodes]
        data = np.array(vals)
        self.curve = CubicHermiteSpline(nodes, data[:,0], (data[:,1]-6*data[:,0])/SQ2)
        self.dcurve = self.curve.derivative()
        self.vf = self.pot(self.xf)[0]
        self.mf2 = self.second(self.xf)
        self.delta = 1+np.sqrt(1+self.mf2/abs(self.vf))

    def pot(self, x):
        u = float(self.curve(x));factor = np.exp(3*SQ2*x)
        return factor*u, factor*(3*SQ2*u+float(self.dcurve(x)))

    def second(self,x):
        return np.exp(3*SQ2*x)*(18*self.curve(x)+6*SQ2*self.dcurve(x)+self.curve(x,2))

    def planar(self):
        start = self.xf
        cf = self.curve(start)
        # P(xf)=sqrt(-Vf), P''/P=1+sqrt(1+V''/|Vf|). w=P/exp(3 x/sqrt(2)).
        eps=1e-4
        w0=np.sqrt(-cf)*(1+.5*self.delta*eps**2)*np.exp(-3*eps/SQ2)
        def rhs(x, y):
            return [np.sqrt(2*max(0., float(self.curve(x))+y[0]**2))-3*y[0]/SQ2]
        def end(x,y):return float(self.curve(x))+y[0]**2
        end.terminal=True;end.direction=-1
        s=solve_ivp(rhs,(start+eps,self.xtop),[w0],rtol=2e-10,atol=1e-12,events=end,max_step=.035)
        assert s.success
        if not len(s.t_events[0]):
            return dict(turning_h_eV=None)
        x=float(s.t_events[0][0])
        return dict(turning_h_eV=float(self.hb*np.exp(x/SQ2)),x=x,w=float(s.y_events[0][0,0]),dC_dx=float(self.dcurve(x)),
                    discriminant=abs(float(self.curve(x))+s.y_events[0][0,0]**2))

    def shoot(self, xc, rtol=2e-9, max_step=.12, target=None, dense=False):
        # r is the proper radial coordinate. Work in log r, p=dx/dlog r,
        # u=dlog b/dlog r, z=log(b/r); the center has b(0)=0 and b'(0)=1.
        potential, force = self.pot(xc)
        if not force<0:
            raise ValueError("central field must roll toward the false vacuum")
        r0=1e-5/np.sqrt(max(1.,abs(force),abs(potential)))
        t0=np.log(r0)
        init=[xc+force*r0**2/6, force*r0**2/3, 1-potential*r0**2/3,-potential*r0**2/6]
        def rhs(t,state):
            x,p,u,z=state
            v,vp=self.pot(x);r2=np.exp(2*t)
            return [p,(1-2*u)*p+r2*vp,u-u*u-p*p/2-r2*v,u-1]
        xf=self.xf if target is None else target
        def crossed(t,state):return state[0]-xf
        def turned(t,state):return state[1]
        def closed(t,state):return state[2]
        for f in (crossed,turned,closed):f.terminal=True
        crossed.direction=-1;turned.direction=1;closed.direction=-1
        s=solve_ivp(rhs,(t0,49.),init,method="DOP853",rtol=rtol,atol=[rtol*.02,rtol*.01,rtol*.01,rtol*.02],
                      events=(crossed,turned,closed),max_step=max_step,dense_output=dense)
        events=("crossed","turned","closed")
        event=next((name for name,ts in zip(events,s.t_events) if len(ts)), "timeout" if s.success else "failed")
        row=dict(center=xc,event=event,x=float(s.y[0,-1]),log_r=float(s.t[-1]),p=float(s.y[1,-1]),u=float(s.y[2,-1]),z=float(s.y[3,-1]))
        return (row,s) if dense else row


def main():
    for label in ("one_keV","electron_yukawa"):
        rad=Radion(label)
        print("PLANAR",label,rad.planar(),"xfalse",rad.xf,"delta",rad.delta,flush=True)
        centers=list(np.linspace(.25,min(rad.true-.08 if rad.true else rad.xtop,3.9),9))
        if rad.true: centers += [rad.true - x for x in (.025,.001,.00001,1e-8,1e-12)]
        for xc in centers:
            q=rad.shoot(xc)
            print("O3",label,xc,q["event"],q["x"],q["log_r"],flush=True)


if __name__=="__main__":
    main()
