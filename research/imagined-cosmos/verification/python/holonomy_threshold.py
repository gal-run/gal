"""Conservative four-dimensional density floor and a sterile-mass bifurcation at the electron threshold."""
import json
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from holonomy_circle import B0, DATA, V, Circle, kernel, save


def critical_mass(neutral_bosons, direct):
    me=DATA["electron_MeV"]*1e6
    ml=np.array(json.loads((V/"results/weak-texture.json").read_text())["masses_eV"])
    def shape(logh,mass):
        h=np.exp(logh)
        c=-neutral_bosons*B0
        for z in ml:c+=2*kernel(z/h,1,direct)[0]
        c+=6*kernel(mass/h,1,direct)[0]
        for z,n,spin in [(me,4,-1),(DATA["muon_MeV"]*1e6,4,-1),(DATA["pion_charged_MeV"]*1e6,-2,-1),
                         (DATA["pion_neutral_MeV"]*1e6,-1,1)]:
            c+=n*kernel(z/h,spin,direct)[0]
        return c
    lo,hi=np.log([2e4,5e6])
    def minimum(m):
        r=minimize_scalar(lambda x:shape(x,m),bounds=(lo,hi),method="bounded",options={"xatol":2e-12})
        assert r.success
        vals=[(r.fun,r.x),(shape(lo,m),lo),(shape(hi,m),hi)]
        return min(vals)
    mass=brentq(lambda m:minimum(m)[0],1e5,1e7,xtol=.00001)
    val,x=minimum(mass)
    grid=np.linspace(lo,hi,161)
    lower=min(shape(v,mass) for v in grid)
    assert lower >= val-1e-12 and lo<x<hi
    return dict(sterile_mass_eV=mass,ratio_to_electron=mass/me,inverse_length_eV=np.exp(x),residual_count=val/B0,
          sampled_minimum_count=lower/B0,derivative_dC_dlogM=(minimum(mass*np.exp(5e-5))[0]-minimum(mass*np.exp(-5e-5))[0])/1e-4,
          counts_at_factors=[[(1+f),minimum(mass*(1+f))[0]/B0] for f in (-.02,.02)],
          endpoint_counts=[shape(lo,mass)/B0,shape(hi,mass)/B0])


def main():
    rows={}
    for label in ("one_keV","electron_yukawa","one_eV"):
        c=Circle(label)
        lo,hi=np.log([2e4,5e6])
        def density(x,direct):
            h=np.exp(x)
            return h**4*c.numerator(h,direct=direct)[0]
        def floor(direct):
            r=minimize_scalar(lambda x:density(x,direct)/1e24,bounds=(lo,hi),method="bounded",options={"xatol":2e-12})
            v,x=min([(density(x,direct),x) for x in [lo,r.x,hi]])
            return dict(witness_eV4=max(0.,-v),inverse_length_eV=np.exp(x),sample_min_eV4=v)
        a=floor(False);b=floor(True)
        # If an interior extremum coexists with an endpoint, scan for all sign changes of
        # the derivative of h^4 C and take the lowest value.
        grid=np.linspace(lo,hi,185)
        def grad(x):
            shape,der=c.numerator(np.exp(x))
            return der-2*shape
        loc=[brentq(grad,x,y) for x,y in zip(grid,grid[1:]) if grad(x)*grad(y)<0]
        best=min([density(x,False) for x in [lo,hi,*loc]])
        if best < a["sample_min_eV4"] and abs(best-a["sample_min_eV4"])>2e-10*abs(best):
            x=min([lo,hi,*loc],key=lambda x:density(x,False))
            k=np.argmin(abs(grid-x));bounds=(grid[max(0,k-2)],grid[min(len(grid)-1,k+2)])
            for direct,rec in [(False,a),(True,b)]:
                rr=minimize_scalar(lambda z:density(z,direct)/1e24,method="bounded",bounds=bounds)
                rec.update(witness_eV4=max(0.,-density(rr.x,direct)),inverse_length_eV=np.exp(rr.x),sample_min_eV4=density(rr.x,direct))
        assert np.isclose(a["sample_min_eV4"],b["sample_min_eV4"],rtol=2e-8)
        rows[label]=dict(winding=a,integral=b,stationary_inverse_lengths_eV=[float(np.exp(v)) for v in loc])
    bounds={str(n):dict(winding=critical_mass(n,False),integral=critical_mass(n,True)) for n in (4,5)}
    for b in bounds.values():
        assert abs(b["winding"]["sterile_mass_eV"]/b["integral"]["sterile_mass_eV"]-1)<2e-8
    from phase_matrix import reference
    ref=reference()
    for r in rows.values():r["ratio_to_cosmological_reference"]=r["winding"]["witness_eV4"]/ref
    save("threshold",dict(interval_inverse_eV=[2e4,5e6],floors=rows,critical_degenerate_sterile_masses=bounds,reference_eV4=ref,
        interpretation="The witness is a necessary lower bound for an everywhere nonnegative compact energy. A conjecture excluding only absolutely stable AdS vacua is weaker. Degenerate sterile masses are an auxiliary one-loop benchmark with the light spectrum fixed; their critical values are conditional and do not constitute measurements."))
    print("FLOORS",[(k,v["winding"],v["ratio_to_cosmological_reference"]) for k,v in rows.items()],flush=True)
    print("BIFURCATION",[(k,v["integral"]) for k,v in bounds.items()])


if __name__=="__main__":main()
