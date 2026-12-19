"""Differentiate the real scalar energy of Example 1 independently with autograd 1.8.0."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import autograd.numpy as anp
import mpmath as mp
import numpy as np
from autograd import grad, hessian
from autograd.extend import defvjp, primitive
from scipy.linalg import eigvalsh
from scipy.special import spence, zeta

from string_vacua_source import read_examples
from string_vacuum_audit import evaluate, functions
from toric_vacuum_geometry import Geometry


def real_polylogs(sign):
    """At integer/half-integer B-field periods the polylog argument is real."""
    @lru_cache(maxsize=16)
    def compute(order, log_bytes):
        logs = np.frombuffer(log_bytes, dtype=np.float64)
        z = sign * np.exp(logs)
        if np.any(z >= 1) or np.any(abs(z) >= 1):
            raise ValueError("The power series requires sub-unit instanton factors.")
        if order == -1:
            return z/(1-z)**2
        if order == 0:
            return z/(1-z)
        if order == 1:
            return -np.log1p(-z)
        if order == 2:
            return spence(1-z)
        with mp.workdps(30):
            return np.array([float(mp.polylog(3, v)) for v in z])

    def make(order, lower=None):
        @primitive
        def poly(logs):
            return compute(order, np.asarray(logs, dtype=np.float64).tobytes())
        if lower is not None:
            defvjp(poly, lambda ans, logs: lambda seed: seed*lower(logs))
        return poly

    values = {}
    for k in range(-1, 4):
        values[k] = make(k, values.get(k-1))
    return values


def scalar(row, geometry, reverse=False):
    """Real expression for the published F-term and both normalized positive terms."""
    n = geometry.h11()
    g = row['gs']
    G = geometry.charges
    q = np.array(row['GVs dS'])[:, :-1]
    mult = np.array(row['GVs dS'])[:, -1]
    parity = 2*q@np.array(row['bfield'])
    if np.max(abs(parity-np.rint(parity))) > 1e-10:
        raise ValueError("The real phase reduction needs integer or half-integer periods.")
    li = real_polylogs(np.where(np.rint(parity).astype(int) % 2, -1., 1.))
    indices = slice(None, None, -1 if reverse else 1)
    i = (geometry._ij//n)[indices]
    j = (geometry._ij % n)[indices]
    k = geometry._k[indices]
    v = geometry._v[indices]
    gather = np.eye(n)[:, i]
    def contract(t):
        return anp.dot(gather, v*t[j]*t[k])
    tau = 2*np.pi
    xi = zeta(3.)*(geometry.h21()-n)/(2*tau**3)
    chi = geometry.chern[1:] + np.array([geometry.triples.get((u,u,u),0) for u in range(1,n+5)])
    cox = np.array(row['dual coxeter numbers'])
    pf = np.array(row['Pfaffians'])
    w0 = abs(row['W0'])
    def energy(point):
        t, phi = point[:n], point[n:]
        ts = anp.sqrt(g)*t
        triple_t = contract(t)
        triple_ts = g*triple_t
        curve = anp.dot(q,ts)
        logs = -tau*curve
        l1 = mult*li[1](logs)
        l2 = mult*li[2](logs)
        l3 = anp.dot(mult, li[3](logs))
        vol = anp.dot(ts,triple_ts)/6 + xi + (l3+tau*anp.dot(l2,curve))/(2*tau**3)
        divs = anp.dot(G.T, triple_t/2 + anp.dot(q.T,l2)/(g*tau**2))-chi/(24*g)
        y = triple_ts-anp.dot(q.T,l1*curve)/tau
        modulus = anp.exp(-tau*divs/cox)/w0
        angle = -tau*anp.dot(G.T,phi)/cox
        wr = modulus*(pf.real*anp.cos(angle)-pf.imag*anp.sin(angle))
        wi = modulus*(pf.real*anp.sin(angle)+pf.imag*anp.cos(angle))
        dr, di = anp.dot(G, -tau*wr/cox), anp.dot(G, -tau*wi/cox)
        w_real, w_imag = 1+anp.sum(wr), anp.sum(wi)
        xr, xi_imag = anp.dot(y,dr)/2, anp.dot(y,di)/2
        contraction = (anp.sum(v*ts[k]*(dr[i]*dr[j]+di[i]*di[j]))
                       - anp.dot(l1,anp.dot(q,dr)**2+anp.dot(q,di)**2)/tau)
        eta = (3*xi/(2*vol)
               +(3*l3/tau**2+3*anp.dot(l2,curve)/tau+anp.dot(l1,curve**2))/(4*tau*vol))
        bracket = (4*(xr**2+xi_imag**2)-4*g*(xr*w_real+xi_imag*w_imag)
                   +eta*g**2*(w_real**2+w_imag**2))
        f = (4*g**2/vol)*(-contraction+bracket/(anp.dot(ts,y)-2*vol))
        total = f*w0**2/(128*row['volTilde'])+row['c uplift']/vol**(4/3)+g**3*row['CSFterm']/vol**2
        return total/row['V dS']
    return energy


def check(cache):
    row = next(read_examples(cache))
    geo = Geometry(row,'dS')
    first = scalar(row,geo)
    second = scalar(row,geo,reverse=True)
    info, reference, point = evaluate(row,'dS',functions(cache))
    n = geo.h11()
    gradients = []
    for delta in (0.,2e-6,-1e-5):
        x = point + delta*np.maximum(1.,abs(point))*np.sin(np.arange(len(point))+.37)
        gv, ref = reference(x[:n],x[n:])
        true_grad = gv/row['V dS']
        de = abs(first(x)-ref/row['V dS'])
        dg = max(abs(grad(first)(x)-true_grad))/max(1.,max(abs(true_grad)))
        gradients.append(dict(fractional_perturbation=delta,energy_error_over_reference=de,
                              relative_sup_gradient_error=dg))
    a = hessian(first)(point)
    scales = np.geomspace(.1,10.,len(point))
    b_scaled = hessian(lambda u: second(point+scales*u))(np.zeros_like(point))
    b = b_scaled/scales[:,None]/scales[None,:]
    sym = (a+a.T)/2
    eigen = np.linalg.eigvalsh(sym)
    error = float(max(abs(eigvalsh((b+b.T)/2-sym,sym))))
    result = dict(dimension=len(a), positive_count=int(np.sum(eigen>0)), min_eigenvalue=float(min(eigen)),
                  max_eigenvalue=float(max(eigen)), max_skew=float(max(abs(a-a.T).flat)),
                  relative_form_difference_reversed_and_rescaled=error, gradient_checks=gradients,
                  max_abs_stationary_gradient_over_reference=info['max_abs_gradient_over_energy'],
                  units='Scalar potential divided by the tabulated positive energy, in deposited Kahler and axion coordinates.')
    print(json.dumps(result,indent=2,allow_nan=False),flush=True)
    assert all(v['energy_error_over_reference']<1e-7 and v['relative_sup_gradient_error']<2e-6 for v in gradients)
    assert len(eigen)==300 and min(eigen)>0 and error<.01


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--cache',type=Path)
    check(ap.parse_args().cache)
