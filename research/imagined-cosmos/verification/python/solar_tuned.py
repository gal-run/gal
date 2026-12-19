"""Test a mass-tuned fifth mode against the same source-free Euclidean boundary condition."""
from math import pi, sqrt
import numpy as np
from scipy.optimize import root,brentq
from scipy.special import kv
from solar_counts import load_json,write_result
from solar_cone import LIGHT,NEUTRALS,PARTICLES,B0,derivatives
from holonomy_circle import Circle
from holonomy_decay import Radion
from holonomy_center import interior
from holonomy_match import exterior


def jet(h,d,k):
    z=-5*B0*4**k*h**4
    z+=sum(2*(4**k*B0*h**4-2**k*m*m*h*h/24+m**3*h/(12*pi)) for m in LIGHT)
    species=[(m*d*d,2,False) for m in NEUTRALS[3:]]
    species += [(PARTICLES["electron_MeV"],4,True),(PARTICLES["muon_MeV"],4,True),
                (PARTICLES["pion_charged_MeV"],-2,True),(PARTICLES["pion_neutral_MeV"],-1,False)]
    for m,g,twist in species:
        y=m/h
        if y>100:continue
        n=np.arange(1,int(np.ceil(70/y))+2,dtype=float);terms=derivatives(k)
        weights=np.where((n%2)!=0,-1.,1.) if twist else np.ones_like(n)
        ks={v:kv(v,n*y) for _,_,v in terms}
        z+=g*h**4/(2*pi*pi)*sum(c*y**p*np.dot(weights*n**j,ks[v]) for (p,j,v),c in terms.items())
    return z


def resonant_source(d,h0):
    def gap(h):
        return jet(h,d,2)-22*jet(h,d,1)
    h=brentq(gap,h0*.996,h0*1.004,xtol=5e-15)
    return -jet(h,d,0)-jet(h,d,1)/2


class TunedCircle(Circle):
    def __init__(self,d):
        super().__init__("one_keV")
        self.neutral=np.r_[LIGHT,NEUTRALS[3:]*d*d]*1e6
        self.species=[(x,2,False) for x in self.neutral]+self.species[6:]
        self.Lf=1/brentq(lambda h:self.numerator(h)[1],.14,.205)
        self.false=-self.potential(1/self.Lf)[0]


def shooting(d,mesh,dm,eps,rtol):
    rad=Radion("tuned",mesh,TunedCircle(d));k=np.sqrt(-rad.vf)
    def residual(logd,physical=False):
        event,s=interior(rad,logd,dm,eps,rtol)
        if event!="crossed":return (1.,event)
        lb=s.t[-1];yin=s.y[1,-1]
        if not physical and (-yin>20*dm or lb+np.log(k)>0):return (-min(20.,-yin/dm),"overshoot")
        outer=exterior(rad,lb,dm,min(rtol,1e-10),2.8,physical)
        return ((yin-outer["y"])/dm,"matched")
    grid=np.arange(-43.5,-4.,2.)
    samples=[]
    for q in grid:
        rr,kind=residual(q);samples.append([float(q),float(rr),kind])
        if len(samples)>1 and rr*samples[-2][1]<0:break
    if len(samples)==len(grid) and samples[-1][1]*samples[-2][1]>=0:
        return dict(mesh=mesh,bracket_samples=samples,matched=False)
    key=brentq(lambda v:residual(v)[0],samples[-2][0],samples[-1][0],xtol=1e-11)
    res,kind=residual(key,True)
    assert kind=="matched" and abs(res)<2e-5,(res,kind)
    return dict(mesh=mesh,match_displacement=dm,switch_displacement=eps,bracket_samples=samples,
                log10_displacement=key,initial_signed_displacement=-10**key,relative_match_residual=res,
                parent_inverse_length_eV=1/rad.circle.Lf,barrier_inverse_length_eV=rad.hb,
                lower_inverse_length_eV=rad.hb*np.exp(rad.true/np.sqrt(2)),matched=True)


def main():
    def eq(v):
        h,d=v
        return [jet(h,d,0)+jet(h,d,1)/2,jet(h,d,2)-22*jet(h,d,1)]
    s=root(eq,[.45536,.52209],tol=2e-13)
    h,d=s.x
    assert max(abs(np.array(eq((h,d)))))<1e-12
    f1,f2,f3=[jet(h,d,k) for k in (1,2,3)]
    g=(8*f1+6*f2+f3)/(np.sqrt(2)*f1)
    slope=(f3*f1-f2*f2)/(10*f1*f1*(-f1-f2/2))
    coeff=-g/(100*slope)
    delta=1e-6
    dm=(resonant_source(d+delta,h)-resonant_source(d-delta,h))/(2*delta)
    ref=load_json("results","holonomy-response")["reference_eV4"]*1e-24
    cases=[shooting(d,850,.003,.0007,6e-10),shooting(d,1200,.004,.0003,4e-10)]
    for c in cases:
        if c["matched"]:
            rho=coeff*c["initial_signed_displacement"]
            c.update(leading_retuned_density_MeV4=rho,density_over_reference=rho/ref,
                     mass_precision_keV_for_displacement=abs(rho/dm))
    assert cases[0]["matched"]==cases[1]["matched"]
    if cases[0]["matched"]:
        assert abs(cases[0]["initial_signed_displacement"]/cases[1]["initial_signed_displacement"]-1)<.02
    doc=dict(dirac_mass_keV=d,inverse_length_MeV=h,zero_density_frequency=5,absolute_gap_in_solver=max(abs(np.array(eq(s.x)))),
             density_response_to_mass_MeV4_per_keV=dm,mass_precision_keV_for_reference=abs(ref/dm),
             nonlinear_retuning_coefficient_MeV4=coeff,domega_drho=slope,reference_MeV4=ref,cases=cases,
             scope="Conditional on an exact zero-density linear resonance in the one-loop real-species mass family, with the measured light eigenvalues kept fixed and all heavy masses scaled as d^2. The rounded mass used for Euclidean matching cannot resolve the additive vacuum residual on the reference scale. Compare the leading correction only. No independent input enforces this mass or the fifth harmonic.")
    write_result("solar-tuned",doc)
    print("TUNED",d,h,dm,coeff,doc["mass_precision_keV_for_reference"],[(c["matched"],c.get("log10_displacement"),c.get("density_over_reference")) for c in cases],flush=True)


if __name__=="__main__":main()
