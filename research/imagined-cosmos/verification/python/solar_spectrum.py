"""Independent pressure quadrature, radiative corrections and sensitivity to the independently varied sterile scale."""
from functools import lru_cache
from math import factorial,pi
import numpy as np
from numpy.polynomial import Chebyshev
from scipy.optimize import brentq
from solar_counts import DATA,MASS,load_json,write_result
from solar_cone import LIGHT,PARTICLES,branch
from holonomy_qed import corrections


@lru_cache(None)
def momentum(n):
    t,w=np.polynomial.legendre.leggauss(n);p=(t+1)*25
    return p,w*25*p**2/(2*pi**2)


def pressure(h,mass_factor=1.,bosons=5,n=170):
    # Direct continuum log-determinant, available for complex log h in a small disk.
    p,w=momentum(n)
    def one(m,sign):
        factor=np.exp(-np.sqrt(p*p+(m/h)**2))
        return -w@np.log1p(-sign*factor)
    val=-bosons*pi**2/90
    val+=2*sum(one(m,1) for m in LIGHT)+2*sum(one(m*mass_factor,1) for m in MASS["line_masses_MeV"])
    val+=4*one(PARTICLES["electron_MeV"],-1)+4*one(PARTICLES["muon_MeV"],-1)
    val-=2*one(PARTICLES["pion_charged_MeV"],-1)+one(PARTICLES["pion_neutral_MeV"],1)
    return h**4*val


def local_jet(h,factor,bosons,order,n=24):
    R=.045
    us=np.exp(2j*pi*np.arange(n)/n)
    vals=np.array([pressure(h*np.exp(R*u),factor,bosons) for u in us])
    result=np.array([(np.mean(vals/us**k)).real*factorial(k)/R**k for k in range(3)])
    if order:
        ss=np.cos((np.arange(n)+.5)*pi/n)*R
        def qed(l):
            z=h*np.exp(l)
            a,b,_=corrections(PARTICLES["electron_MeV"]/z,n=72)
            return z**4*(a if order==2 else a+b)
        fit=Chebyshev.fit(ss,[qed(l) for l in ss],9,domain=[-R,R])
        result+=np.array([fit.deriv(k)(0) for k in range(3)])
    return result


def one(factor,bosons,qed,rho=0):
    def eq(h):
        f,d,_=local_jet(h,factor,bosons,qed)
        return -(f+d/2)-rho
    xs=np.geomspace(.05,max(4,3*factor),55);vals=[eq(x) for x in xs]
    changes=[i for i in range(len(xs)-1) if vals[i]>0>vals[i+1]]
    if not changes:return None
    i=changes[-1];h=brentq(eq,xs[i],xs[i+1])
    f,d,d2=local_jet(h,factor,bosons,qed)
    if d<=0:return None
    omega=np.sqrt(3+d2/d)
    inv_time=PARTICLES["reduced_planck_eV"]*DATA["hbar_MeV_s"]*1e6/(1e12*np.sqrt(-f-rho))
    return dict(h_MeV=h,omega=omega,residue=np.sin(pi*omega)/omega,
                R4_time_unit_s=inv_time,comoving_4d_turnaround_s=pi*inv_time/2,
                rho_MeV4=rho,sterile_mass_factor=factor,bosons=bosons,qed_order=qed)


def main():
    base=one(1,5,0)
    assert abs(base["omega"]-np.sqrt(branch(base["h_MeV"])["omega_squared"]))<2e-5
    radiative=[base,one(1,5,2),one(1,5,3)]
    varied=[one(d*d,b,0) for b in [4,5] for d in [.55,.65,.75,.85,1,1.2,1.6,2.]]
    varied=[r for r in varied if r]
    # Eliminate the density: at a stationary point, the two-cone condition
    # constrains f''+(3-n^2)f'=0. Repeat at corrected pressure.
    roots=[]
    for order in (0,3):
        for n,bracket in [(4,(1.95,2.20)),(5,(1.65,1.93))]:
            def gap(h):
                _,d,d2=local_jet(h,1,5,order)
                return d2+(3-n*n)*d
            try:h=brentq(gap,*bracket)
            except ValueError:
                grid=np.geomspace(.9,3.,46)
                hits=[(l,r) for l,r in zip(grid,grid[1:]) if gap(l)*gap(r)<0]
                h=brentq(gap,*min(hits,key=lambda p:abs(p[0]-base["h_MeV"])))
            f,d,_=local_jet(h,1,5,order)
            roots.append(dict(n=n,qed_order=order,h_MeV=h,rho_MeV4=-f-d/2))
    report=dict(radiative=radiative,sterile_variations=varied,resonant_densities=roots,
                scope="Independent thermal momentum integration and analytic differentiation on a circle in complex log h. Real pressure corrections use locally differentiated polynomial interpolation. The four-dimensional proper time is for an observer comoving in the hypothetical bubble, lifted using ds4=(L0 h) ds3 along the constant-radius background.")
    write_result("solar-spectrum",report)
    print("RADIATIVE",[(r["omega"],r["comoving_4d_turnaround_s"]) for r in radiative],roots,flush=True)
    print("VARIED",[(v["bosons"],v["sterile_mass_factor"],v["omega"]) for v in varied],flush=True)


if __name__=="__main__":main()
