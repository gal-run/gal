"""Thermal momentum moments. Physical momenta and energies in eV, natural units."""
from pathlib import Path
import json
import numpy as np
from scipy.special import expit, roots_legendre

ROOT = Path(__file__).resolve().parents[1]
INPUT = json.loads((ROOT / "inputs/neutrino-inputs.json").read_text())
T0 = INPUT["photon_T_K"] * INPUT["kB_eV_K"] * (4/11)**(1/3)
DEG = INPUT["species_degeneracy"]
C = DEG/(2*np.pi**2)

def result(name, payload):
    path = ROOT / "results" / ("neutrino-"+name+".json")
    path.write_text(json.dumps(payload, indent=2, allow_nan=False, sort_keys=True)+"\n")
    return path

def momentum_grid(order):
    points, weights = roots_legendre(order)
    edges = [0, .002, .03, .3, 1, 4, 12, 28, 60]
    nodes, quadrature = [], []
    for left, right in zip(edges, edges[1:]):
        nodes.extend(left+(points+1)*(right-left)/2)
        quadrature.extend(weights*(right-left)/2)
    return np.array(nodes), np.array(quadrature)

def masses(lightest, ordering, solar=None, atmospheric=None):
    d21 = INPUT["solar_dmsq_eV2"] if solar is None else solar
    d32 = INPUT["atmospheric_32_eV2"][ordering] if atmospheric is None else atmospheric
    u = lightest**2
    return np.sqrt([u,u+d21,u+d21+d32] if ordering=="normal" else [u-d32-d21,u-d32,u])

def beta_mass(m):
    s12 = INPUT["sin2_theta12"]
    s13 = (1-np.sqrt(1-INPUT["sin2_2theta13"]))/2
    return np.sqrt(np.dot([(1-s13)*(1-s12),(1-s13)*s12,s13],m**2))

def radiation_pressure(T, count=3):
    return count*DEG*7*np.pi**2*T**4/720

def energy_reference():
    ref = INPUT["normalization"]
    hubble = ref["H0_km_s_Mpc"]*ref["hbar_eV_s"]/ref["Mpc_km"]
    return 3*(ref["Mbar_eV"]*hubble)**2*ref["Omega_Lambda"]

class Relic:
    def __init__(self, m, T=T0, order=24):
        y, dy = momentum_grid(order)
        p, E = T*y, np.hypot(T*y,m)
        v, r = p/E, m/E
        f = expit(-y)
        volume = C*p*p*T*dy
        susceptibility = volume*f*(1-f)/(T*v)
        compression = p*v/3
        self.v, self.p, self.E, self.r = v,p,E,r
        self.density_weight = volume*f
        self.static_weight = susceptibility*r*r
        self.s = self.static_weight.sum()
        self.b = np.sum(susceptibility*r*compression)
        self.K = np.sum(susceptibility*compression**2)
        self.rho = np.sum(volume*f*E)
        self.P = np.sum(volume*f*p*v/3)
        self.J = np.sum(volume*f*r)
        self.Jmm = np.sum(volume*f*p*p/E**3)
        self.enthalpy = self.rho+self.P
        self.n = np.sum(volume*f)

    def dynamic_s(self, g):
        if g == 0:
            return self.s
        r = self.v/g
        # Stable average of t/(t+gamma^2) over the direction of momentum.
        a = np.empty_like(r)
        small = r<.03
        z = r[small]**2
        a[small] = z*(1/3-z*(1/5-z*(1/7-z/9)))
        a[~small] = 1-np.arctan(r[~small])/r[~small]
        return np.dot(self.static_weight,a)

def support(s,b,l,factor=1.):
    center = factor*b/(2*s)
    radius = factor*np.sqrt(np.sum(b*b/s)*np.sum(l*l/s))/2
    return np.array([l@center-radius,l@center+radius])

def drift_ellipsoid(m,T=T0):
    species = [Relic(z,T) for z in m]
    return np.array([r.s for r in species]),np.array([r.b for r in species])

def directions(m):
    return {
        "mass3_dln_dln_a":np.array([0,0,3/m[2]]),
        "heavy_dln_dln_a":np.eye(3)[np.argmax(m)]*(3/np.max(m)),
        "solar_dln_dln_a":6*np.array([-m[0],m[1],0])/(m[1]**2-m[0]**2),
        "atmos32_dln_abs_dln_a":6*np.array([0,-m[1],m[2]])/(m[2]**2-m[1]**2),
    }
