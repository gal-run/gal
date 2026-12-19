"""Derive the null-face and volume scalars from spherical metric tensors."""

import json
from pathlib import Path
import sys

import sympy as sp


def connection(coords, entries):
    """Christoffel symbols of a diagonal metric, computed component by component."""
    n = len(coords)
    def metric(i, j):
        return entries[i] if i == j else 0
    return [[[sp.simplify((sp.diff(metric(i, k), coords[j]) +
                           sp.diff(metric(i, j), coords[k]) -
                           sp.diff(metric(j, k), coords[i])) / (2 * entries[i]))
              for k in range(n)] for j in range(n)] for i in range(n)]


def ricci(coords, ch, i, j):
    n = len(coords)
    result = 0
    for k in range(n):
        result += sp.diff(ch[k][i][j], coords[k]) - sp.diff(ch[k][i][k], coords[j])
        result += sum(ch[k][i][j] * ch[m][k][m] - ch[m][i][k] * ch[k][j][m]
                      for m in range(n))
    return sp.simplify(result)


def main(output):
    t, r, theta, phi = sp.symbols("t r theta phi", positive=True)
    coords = [t, r, theta, phi]
    sigma = sp.Function("sigma")(t, r)
    C = sp.exp(sigma)
    metric = [-C**2, C**2, C**2*r**2, C**2*r**2*sp.sin(theta)**2]
    ch = connection(coords, metric)
    ch3 = connection(coords[1:], metric[1:])
    Rr = ricci(coords, ch, 1, 1)/metric[1]
    Rang = ricci(coords, ch, 2, 2)/metric[2]
    R3r = ricci(coords[1:], ch3, 0, 0)/metric[1]
    # The unit timelike normal has only a time component. Its acceleration
    # projected on the radial unit vector is independent of its orientation.
    ar = sp.simplify(C * ch[1][0][0]/C**2)
    kl = sp.simplify(sp.diff(metric[2], r)/(C*metric[2]))
    gamma_source = sp.simplify(R3r + sp.diff(ar, r)/C - ar*kl)
    volume = C**4*r**2
    area = C**2*r**2
    # The flux through r+t=U is F^t+F^r. This choice has flux -area D sigma,
    # with D = partial_t - partial_r along the future-directed face.
    ft = -area*sp.diff(sigma, t)
    fr = area*sp.diff(sigma, r)
    divergence = (sp.diff(ft,t) + sp.diff(fr,r))/volume
    gamma_flux = sp.simplify(Rr + divergence)
    pressure_reference = sp.simplify(volume*(Rang + divergence))
    sr, srr = sp.diff(sigma,r), sp.diff(sigma,r,2)
    expected = {
        "initial_slice_R3rr": (C**2*R3r, -2*srr-2*sr/r),
        "lapse_acceleration": (C*ar, sr),
        "angular_expansion_of_radial_unit_vector": (C*kl, 2*(sr+1/r)),
        "volume_scalar_from_source_definition": (C**2*gamma_source, -srr-4*sr/r-3*sr**2),
        "volume_scalar_from_oriented_face_flux": (C**2*gamma_flux, -2*srr+2*sr**2),
        "volume_scalar_difference": (C**2*(gamma_source-gamma_flux), srr-4*sr/r-5*sr**2),
        "pressure_reference_density": (pressure_reference, -2*C**2*r*sr),
        "source_residual_in_geometric_variables": (gamma_source-gamma_flux,
                                                    sp.diff(ar,r)/C-2*ar*kl),
    }
    forms = {}
    for key, (actual, prediction) in expected.items():
        assert sp.simplify(actual-prediction) == 0, key
        forms[key] = str(sp.factor(actual))
    # Differentiate the exact chart using its inverse null-coordinate jets.
    k = sp.symbols("K", real=True)
    p, q = t+r, t-r
    E = (p+q)/2-k*(p**3+q**3)/24
    a = sp.Function("a")
    sigma_linear = sp.log(a(E)) - k*(p**2+q**2)/8
    sigma_r1 = sp.simplify(sp.diff(sigma_linear,r,k).subs(k,0))
    B = 1+t*sp.diff(a(t),t)/a(t)
    assert sp.simplify(sigma_r1+r*B/2) == 0
    # The source manuscript's perturbation has gamma_t,r = K r t / 2.
    # At this order sigma = log a and Gamma vanishes in the flat background.
    h = sp.symbols("H")
    local_slopes = {"direct": 1+t*h, "source_geometric": 5*(1+t*h)/2,
                    "source_perturbative": 3+2*t*h}
    assert sp.simplify(local_slopes["source_perturbative"] -
                       local_slopes["source_geometric"] - (1-t*h)/2) == 0
    u = sp.symbols("u", positive=True)
    power_slopes = []
    for n in (1,2,3):
        R = 1-u
        w = u**(2*n)
        direct = sp.integrate(w*(R**3/6 + u*R**2/2),(u,0,1))
        printed = sp.integrate(w*(2*R**3/3 + u*R**2),(u,0,1))
        intermediate = sp.integrate(w*sp.Rational(5,6)*(1+n)*R**3,(u,0,1))
        assert direct == sp.Rational(1,(2*n+1)*(2*n+3)*(2*n+4))
        assert printed == sp.Rational(2,(2*n+1)*(2*n+2)*(2*n+4))
        assert intermediate == 5*direct/2
        power_slopes.append(dict(power=n, bare=str(direct),source_scalar=str(intermediate),
                                 leading=str(printed),difference=str(printed-direct)))
    output.write_text(json.dumps(dict(sympy=sp.__version__, exact_identities=forms,
          metric_radial_curvature_jet=str(sigma_r1), local_slopes={
          key:str(value) for key,value in local_slopes.items()},unit_depth=power_slopes),
          indent=2)+"\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
