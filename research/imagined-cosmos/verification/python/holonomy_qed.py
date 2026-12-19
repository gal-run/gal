"""On-shell QED free energy at the antiperiodic electron minimum through exchange and plasmon order."""
from functools import lru_cache
import json
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize_scalar
from scipy.special import expit
from holonomy_circle import B0, DATA, V, Circle, kernel, save
from holonomy_decay import Radion
from holonomy_match import match

ME=DATA["electron_MeV"]*1e6
E2=4*np.pi/DATA["alpha_inverse"]


@lru_cache(None)
def nodes(n):
    x,w=leggauss(n)
    t=(x+1)/2
    p=t/(1-t); wp=w/(2*(1-t)**2)
    z=1-t**4;wz=w/2*4*t**3*(np.log(2-t**4)-4*np.log(t))
    return p,wp,z,wz


def corrections(y,n=60,independent=False):
    """F/T^4. The two-loop expression is minus P^(2) in Bennett et al., exchange pressure."""
    if y>120:return 0.,0.,0.
    def fd(u):
        return 2*expit(-np.hypot(u,y))
    def W(u):
        return u/np.hypot(u,y)*fd(u) if y>0 else fd(u)
    if independent:
        # Different quadrature, treating the logarithmic endpoint as a Jacobi weight.
        def exchange(p):
            if p==0:return 0.
            outer=p*W(p)
            a=quad(lambda z: W(p*z)*np.log1p(z),0,1,epsabs=3e-12)[0]
            b=quad(lambda z: W(p*z),0,1,weight="alg-logb",wvar=(0.,0.),epsabs=3e-12)[0]
            return 2*outer*(a-b)
        j=quad(exchange,0,55,epsabs=5e-12,epsrel=2e-10)[0]
        i=quad(lambda p:p*W(p),0,55,epsabs=2e-13)[0]
        debye=quad(lambda p:p*p*fd(p)*(1-fd(p)/2),0,55,epsabs=2e-13)[0]
    else:
        p,wp,z,wz=nodes(n)
        weights=W(p[:,None]*z)
        j=2*np.dot(wp*p*W(p),weights@wz)
        i=np.dot(wp,p*W(p))
        E=np.hypot(p,y)
        debye=np.dot(wp,(p*p+E*E)/E*fd(p))
    exlog=-E2*y*y*j/(16*np.pi**4)
    return (E2*i/(12*np.pi**2)+E2*i*i/(8*np.pi**4)+exlog,
            -(E2**1.5)*debye**1.5/(12*np.pi**4),exlog)


class QEDCircle(Circle):
    def __init__(self,label,order,n=64):
        x=np.linspace(np.log(ME/121),np.log(1.2e7),280)
        y=[corrections(ME/np.exp(t),n) for t in x]
        vals=[q[0]+(q[1] if order==3 else 0) for q in y]
        self.fre=CubicSpline(x,vals)
        self.minlog=x[0]
        self.dfre=self.fre.derivative()
        self.order=order
        super().__init__(label)

    def numerator(self,h,angle_sign=-1,direct=False):
        if angle_sign!=-1:raise ValueError("The thermal QED result requires the antiperiodic charged minimum")
        c,g=super().numerator(h,angle_sign,direct)
        x=np.log(h)
        if x<self.minlog:return c,g
        f=float(self.fre(x))
        return c+f,g+6*f+float(self.dfre(x))


def bifurcation(n,order):
    c=QEDCircle("one_keV",order)
    lights=c.neutral[:3]
    def val(x,ms):
        h=np.exp(x);f=float(c.fre(x))
        out=-n*B0+f+sum(2*kernel(float(m/h),1,False)[0] for m in lights)
        out+=6*kernel(ms/h,1,False)[0]
        for mass,g,charged in c.species[6:]:out+=g*kernel(mass/h,-1 if charged else 1,False)[0]
        return out
    def mini(m,ret=False):
        r=minimize_scalar(lambda x:val(x,m),bounds=np.log([2e4,5e6]),method="bounded",options={"xatol":1e-12})
        return (r.fun,np.exp(r.x)) if ret else r.fun
    m=brentq(mini,5e5,3e6,xtol=.00001)
    _,h=mini(m,True)
    return dict(mass_eV=m,inverse_length_eV=h)


def main():
    checks=[]
    for y in (0.,.25,1.,2.2,4.,10.,30.):
        a=corrections(y,64);b=corrections(y,84);c=corrections(y,independent=True)
        assert np.allclose(a,c,rtol=2e-6,atol=8e-13) and np.allclose(b,c,rtol=2e-8,atol=8e-13),(y,a,b,c)
        checks.append(dict(m_over_h=y,gauss64=a,gauss84=b,adaptive=c))
    assert abs(checks[0]["adaptive"][0]-5*E2/288)<2e-14
    assert abs(checks[0]["adaptive"][1]+E2**1.5/(36*np.sqrt(3)*np.pi))<1e-15
    bas=json.loads((V/"results/holonomy-threshold.json").read_text())
    models={}
    for order in (2,3):
        bounds={str(n):bifurcation(n,order) for n in (4,5)}
        for n,b in bounds.items():b["change_from_one_loop_eV"]=b["mass_eV"]-bas["critical_degenerate_sterile_masses"][n]["winding"]["sterile_mass_eV"]
        c=QEDCircle("one_keV",order);h=1794000.
        rho=-h**4*c.numerator(h)[0]
        rad=Radion("one_keV",950,circle=c)
        saddle=match(rad,dm=.0045,eps=7e-5,tol=2e-11,end=2.6,method="areal")
        models[str(order)]=dict(critical_sterile=bounds,fixed_radius_floor_eV4=rho,
            saddle=saddle,deep_minimum_h_eV=rad.hb*np.exp(rad.true/np.sqrt(2)))
        print("QED",order,bounds,rho,saddle["action_B"],flush=True)
    save("qed",dict(orders=models,crosschecks=checks,source="10.1088/1475-7516/2020/03/003",
            convention="Electron-photon subsystem at theta=pi only. Renormalized thermal pressure enters as minus P/h^4. Exchange includes the logarithmic term, ring is the screened zero mode. Neutrinos, muon and pions remain at leading order. No bound on higher radiative orders."))


if __name__=="__main__":main()
