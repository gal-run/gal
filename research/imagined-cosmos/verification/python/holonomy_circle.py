"""One-loop compact vacuum on the neutral scalar's symmetry plane, including charged thresholds."""
from functools import lru_cache
from pathlib import Path
import json
import mpmath as mp
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import kv
from weak_joint import masses_at_phase

V = Path(__file__).resolve().parents[1]
B0 = np.pi**2 / 90
DATA = json.loads((V / "inputs/holonomy-inputs.json").read_text())


def save(name, value):
    (V / ("results/holonomy-" + name + ".json")).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def spectrum(label):
    mp.mp.dps = 95
    doc = json.loads((V / "results/weak-texture.json").read_text())
    light = [mp.mpf(str(x)) for x in doc["masses_eV"]]
    case = doc["cases"][label]
    mass = mp.mpf(str(case["Dirac_mass_eV"]))
    heavy = [mass**2 / x for x in light]
    scale = max(heavy)
    v = sorted((h - z) / scale for h, z in zip(heavy, light))
    orientation = mp.mpf(case["matched_orientations"][0]["t"])
    return np.array(masses_at_phase(orientation, [-v[2], *v[:2]], mass, scale, mp.pi), dtype=float)


@lru_cache(maxsize=20000)
def periodic(y):
    """Return B and -y B'(y). The high-temperature truncation is used only below 0.001."""
    if y < 0.001:
        return B0 - y*y/24 + y**3/(12*np.pi), y*y/12 - y**3/(4*np.pi)
    if y > 65:
        return 0., 0.
    n = np.arange(1, max(2, int(np.ceil(38/y))) + 1)
    return (y*y * np.sum(kv(2, n*y)/n**2)/(2*np.pi**2),
            y**3 * np.sum(kv(1, n*y)/n)/(2*np.pi**2))


@lru_cache(maxsize=4000)
def thermal(y, sign):
    """Independent direct logarithm across continuous momenta for periodic (+1) and twisted (-1)."""
    if y > 150:  # absolute thermal integral well below the numerical residual
        return 0., 0.
    def integrand(p, derivative):
        energy = np.hypot(p, y)
        if energy > 680:
            return 0.
        if derivative:
            return p*p*y*y / (energy*(sign*np.exp(energy)-1)) if sign < 0 else p*p*y*y/(energy*np.expm1(energy))
        return -p*p*(np.log1p(np.exp(-energy)) if sign < 0 else (np.log1p(-np.exp(-energy)) if energy>1 else np.log(-np.expm1(-energy))))
    return tuple(quad(integrand, 0, np.inf, args=(derivative,), epsabs=1.5e-13, epsrel=1.5e-11, limit=160)[0]/(2*np.pi**2)
                 for derivative in (False, True))


def kernel(y, sign, direct):
    if direct:
        return thermal(y, sign)
    a, b = periodic(y)
    if sign == 1:
        return a, b
    u, v = periodic(2*y)
    return u/8-a, v/8-b


class Circle:
    def __init__(self, label):
        self.label = label
        self.neutral = spectrum(label)
        self.Lf = json.loads((V / "results/weak-joint.json").read_text())["cases"][label]["5"]["L_inverse_eV"]
        self.species = [(x, 2, False) for x in self.neutral]
        self.species.extend([(DATA["electron_MeV"]*1e6, 4, True), (DATA["muon_MeV"]*1e6, 4, True),
                             (DATA["pion_charged_MeV"]*1e6, -2, True), (DATA["pion_neutral_MeV"]*1e6, -1, False)])
        self.false = -self.potential(1/self.Lf)[0]

    def numerator(self, h, angle_sign=-1, direct=False):
        value = -DATA["neutral_bosons"]*B0
        change = 0.
        for mass, count, charged in self.species:
            a, b = kernel(float(mass/h), angle_sign if charged else 1, direct)
            value += count*a
            change += count*b
        return value, 6*value+change

    def potential(self, h, angle_sign=-1, direct=False):
        """3D Einstein-frame density per L0, using L0 = 1/eV, and dU/d(log h)."""
        u, grad = self.numerator(h, angle_sign, direct)
        return h**6*u, h**6*grad

    def extrema(self, hgrid, sign, idx):
        def curve(x, direct=False):
            return self.numerator(np.exp(x), sign, direct)[idx]
        vals = [curve(x) for x in hgrid]
        rows = []
        for left, right, a, b in zip(hgrid, hgrid[1:], vals, vals[1:]):
            if a*b >= 0:
                continue
            x = brentq(curve, left, right, xtol=1e-13)
            xd = brentq(lambda y: curve(y, True), left, right, xtol=1e-12)
            assert abs(x-xd) < 3e-8
            h = float(np.exp(x))
            u = self.potential(h, sign)[0]
            rows.append(dict(inverse_length_eV=h, circumference_um=DATA["hbarc_eV_um"]/h, U_eV4=u,
                             log_h_residual=abs(x-xd), rising=bool(b>a)))
        return rows


def main():
    out = {}
    grid = np.linspace(np.log(.14), np.log(DATA["maximum_inverse_length_MeV"]*1e6), 280)
    for key in ("one_eV", "one_keV", "electron_yukawa"):
        c = Circle(key)
        assert c.false > 0
        cases = {}
        for sign, name in ((-1, "pi"), (1, "zero")):
            extrema = c.extrema(grid, sign, 1)
            zeros = c.extrema(grid, sign, 0)
            rows = []
            for h in (.2, 1., 1e3, 1e5, 4e5, 6e5, 1e6, 2e6, 5e6):
                v, g = c.numerator(h, sign)
                num, dn = c.numerator(h, sign, direct=True)
                assert max(abs(num-v), abs(dn-g)) < 1e-9
                rows.append(dict(inverse_length_eV=h, U_eV4=v*h**6, effective_count=v/B0, direct_count_residual=(num-v)/B0))
            cases[name] = dict(extrema=extrema, zeros=zeros, samples=rows)
        assert abs(cases["pi"]["extrema"][0]["inverse_length_eV"]*c.Lf-1) < 1e-8
        out[key] = dict(spectrum_eV=c.neutral.tolist(), false_energy_eV4=-c.false, Lf=c.Lf, angles=cases,
                        figure=[[float(np.exp(x)/1e6), float(c.numerator(np.exp(x))[0]/B0),
                                 float(c.numerator(np.exp(x), 1)[0]/B0)] for x in grid])
        print(key, "pi stationary", [(r["inverse_length_eV"], r["U_eV4"]) for r in cases["pi"]["extrema"]],
              "zeros", [r["inverse_length_eV"] for r in cases["pi"]["zeros"]], flush=True)
    save("circle", dict(cases=out, convention="U=L0^2 h^6 C for L0=1/eV. Density normalized per L0. Minima found on the sampled interval are checked with direct momentum integrals. The charged sector is a one-loop low-energy approximation."))


if __name__ == "__main__":
    main()
