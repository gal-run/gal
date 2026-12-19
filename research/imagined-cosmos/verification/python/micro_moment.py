"""Check the odd endpoint functional by images, continuum pressure and a forced IVP."""
from math import pi
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import kv
from micro_thermal import B0,read,save
from micro_inverse import near,sectors
from micro_neutrino import masses,osc


def images(y):
    if y==0:return np.array([B0,0.,0.,0.,0.])
    n=np.arange(1,max(1,int(np.ceil(65/y)))+1,dtype=float)
    t=n*y;w=1/(2*pi*pi*n**4)
    return np.array([w@(t**p*kv(o,t)) for p,o in [(2,2),(3,1),(4,0),(5,1),(6,0)]])


def fourth(n,j,k):
    return (100*n*n-388+14*j+k)/2


def even(n,j,k):
    a=(12*(n*n-3)+j)/np.sqrt(2)
    harmonic=sum(1/(n+2*i+1) for i in range(n))
    return a*a*harmonic/(4*n*n)+(n*n-1)/3-fourth(n,j,k)/6


def test_case(m,g,h,n):
    c,l,s,j,k=sum(q*images(mass/h) for q,mass in zip(g,m));c-=4*B0
    d=4*c+l;d2=4*d+2*l+s;d3=16*d+6*(2*l+s)+j
    a=(8*d+6*d2+d3)/(d*np.sqrt(2))
    assert d>0 and abs(3+d2/d-n*n)<1e-6
    def second(t):return np.exp(4*t)*sectors(m,g,h*np.exp(t))[2]
    e=.0003
    third=(second(-2*e)-8*second(-e)+8*second(e)-second(2*e))/(12*e)
    from_pressure=(8*d+6*d2+third)/(d*np.sqrt(2))
    def force(t,z):
        if t<1e-9:ratio=1.
        elif pi-t<1e-9:ratio=(-1)**(n+1)
        else:ratio=np.sin(n*t)/(n*np.sin(t))
        return [z[1],-n*n*z[0]-a*np.sin(t)*ratio**2/2]
    traj=solve_ivp(force,(0,pi),(0.,0.),method="DOP853",rtol=2e-12,atol=4e-14)
    endpoint=traj.y[0,-1];pred=-pi*a/(4*n**3) if n%2 else 0.
    assert traj.success and abs(endpoint-pred)<2e-9 and abs(a-from_pressure)<2e-6
    return dict(n=n,h_eV=h,cubic=a,cubic_from_continuum=from_pressure,
                endpoint=endpoint,predicted=pred,negative_floor_magnitude=pi*12*(n*n-3)/(4*np.sqrt(2)*n**3),
                signed_even_combination=even(n,j/d,k/d) if n%2==0 else None)


def even_measure(n,y2,w):
    # The weight w is the fractional contribution to 2L+S from the heavy state.
    low,high=images(1.),images(y2)
    norm=lambda x:2*x[1]+x[2]
    coeff=(w/(1-w))*norm(low)/norm(high)
    b,l,s,j,k=low+coeff*high;d=(2*l+s)/(n*n-7)
    bosons=(b-(d-l)/4)/B0
    assert d>0 and bosons>0
    return dict(heavy_mass_over_h=y2,heavy_moment_fraction=w,heavy_multiplicity=coeff,
                massless_boson_weight=bosons,projection_combination=even(n,j/d,k/d))


def main():
    ds=osc["solar"]["d21"];spin=read("results","micro-spin")["orderings"]
    rows=[];fits=[]
    for o,items in spin.items():
        atm=abs(osc[o]["d32"])
        for r in items:
            g=r["spin"];m=masses(o,ds,atm)
            for sol in r["fitted"]:
                x=test_case(masses(o,ds,atm,sol["m0_eV"]),g,sol["h_eV"],5)
                assert abs(x["predicted"]-sol["second_order_residue"])<1e-5
                fits.append(dict(order=o,sector=r["sector"],**x))
            if r["massless_fifth"]:
                for n in [3,4,5,6,7,9]:
                    for sol in near(m,g,n):
                        rows.append(dict(order=o,sector=r["sector"],**test_case(m,g,sol["h_eV"],n)))
    n=4;y=120.
    grid=np.r_[0.,np.geomspace(1e-5,.75,75)]
    signs=[even_measure(n,y,w)["projection_combination"] for w in grid]
    i=next(i for i in range(len(grid)-1) if signs[i]*signs[i+1]<0)
    zero=brentq(lambda w:even_measure(n,y,w)["projection_combination"],grid[i],grid[i+1],xtol=1e-15)
    mixed=[even_measure(n,y,w) for w in (0.,zero,min(2*zero,.9))]
    assert mixed[0]["projection_combination"]*mixed[-1]["projection_combination"]<0 and abs(mixed[1]["projection_combination"])<1e-8
    odd=[r for r in rows+fits if r["n"]%2];assert len(fits)==10 and all(-r["predicted"]>=r["negative_floor_magnitude"]-1e-9 for r in odd)
    result=dict(massless_branches=rows,fitted_branches=fits,even_weighted_measure=mixed,
                max_endpoint_error=max(abs(r["endpoint"]-r["predicted"]) for r in rows+fits),
                max_continuum_cubic_error=max(abs(r["cubic"]-r["cubic_from_continuum"]) for r in rows+fits),
                fifth_bound=-33*np.sqrt(2)*pi/125,
                scope="The even example uses positive real spectral weights, which need not be integer field multiplicities. It refutes a sign inference from positivity alone. It does not establish existence of an even-mode smooth nonlinear family.")
    save("moment",result)
    print("MOMENT",len(rows),len(fits),result["fifth_bound"],result["max_endpoint_error"],result["max_continuum_cubic_error"],[(r["heavy_moment_fraction"],r["projection_combination"]) for r in mixed],flush=True)


if __name__=="__main__":main()
