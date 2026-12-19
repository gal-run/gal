"""Independently differentiate V(phi) in reduced-Planck and H0 units at z=0."""
import json
from mpmath import mp
from matter_clock import MODEL, UNITS

mp.dps=60
B=mp.mpf("1.3")
Om=mp.mpf(".3")
def evaluate(d):
    d=mp.mpf(d)
    def density(z): return 1-Om+B*d*z/(d+z)
    def slope(z): return B*(d/(d+z))**2
    def energy(z): return Om*(1+z)**3+density(z)
    def potential_z(z): return 3*density(z)-(1+z)*slope(z)/2
    def field(z):return mp.quad(lambda t:mp.sqrt(slope(t)/((1+t)*energy(t))),[0,z])
    def potential_phi(v):
        return potential_z(mp.findroot(lambda z:field(z)-v, v/mp.sqrt(B)))
    # Symmetric finite differences in actual field displacement, after inversion.
    step=d*mp.mpf("0.00001")
    vm2,vm,v0,vp,vp2=[potential_phi(n*step) for n in (-2,-1,0,1,2)]
    force=(vm2-8*vm+8*vp-vp2)/(12*step)
    curvature=(-vp2+16*vp-30*v0+16*vm-vm2)/(12*step**2)
    predicted_force=mp.sqrt(B)*(mp.mpf("2.5")+1/d)
    predicted_curvature=4+mp.mpf(".1")/d-2/d**2
    assert abs(force/predicted_force-1)<mp.mpf("1e-14")
    assert abs(curvature/predicted_curvature-1)<mp.mpf("1e-14")
    assert predicted_curvature<=-1/d**2
    tau=UNITS["mpc_m"]/(1000*MODEL["H0_km_s_Mpc"])/UNITS["julian_year_s"]/1e6/mp.sqrt(-curvature)
    return dict(width=float(d),force_reduced_units=float(force),curvature_H0_squared=float(curvature),
                potential_slope_planck_units=float(force/v0),curvature_time_Myr=float(tau))
rows=[evaluate(d) for d in ("0.1","0.03","0.01","0.003","0.001","0.0003")]
print(json.dumps(dict(rows=rows,method="Five-point difference in phi after 60-digit quadrature and field inversion."),indent=2))
