"""Compare independent reconstructions with published leading-order string vacua.

Run with one BLAS thread. --hessian STEP makes a central-difference Kähler-sector
Hessian for Example 1. The five-example default run uses the actual deposited data.
"""
import argparse
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.special import zeta

from string_vacua_source import read_examples, published_functions, COMMIT, HASHES
from toric_vacuum_geometry import Geometry


class ArrayOperations:
    """Use BLAS for two exact contractions in the deposited NumPy routines."""
    def __getattr__(self, name):
        return getattr(np, name)

    def einsum(self, pattern, *args):
        if pattern == 'k,ki,kj->ij':
            weights, left, right = args
            return (left.T * weights) @ right
        if pattern == 'kj,lj,j->kl':
            left, right, weights = args
            return (left * weights) @ right.T
        return np.einsum(pattern, *args)


def polylog(order, curve):
    z = np.exp(2j*np.pi*curve)
    if order == 0:
        return z/(1-z)
    if order == 1:
        return -np.log1p(-z)
    out = np.zeros(z.shape, dtype=complex)
    mask = np.abs(z) < 0.72
    small = z[mask]
    if len(small):
        term = small.copy()
        acc = term.copy()
        for k in range(2, 180):
            term *= small
            change = term/(k**order)
            acc += change
            if np.max(np.abs(change)) < 2e-18:
                break
        out[mask] = acc
    for idx in np.flatnonzero(~mask):
        out[idx] = complex(mp.polylog(order, complex(z[idx])))
    return out


def superpotential():
    # x = exp[-2π·7·Im(tau)/(28·29)] reduces the printed exponents to 28 and 29.
    with mp.workdps(100):
        x = mp.mpf(56)/(29*252)
        s = -28*29*mp.log(x)/(2*mp.pi*7)
        pref = mp.sqrt(8/mp.pi**5)
        W = lambda t: pref*(-2*mp.exp(-2*mp.pi*7*t/29)+252*mp.exp(-2*mp.pi*7*t/28))
        # Solve for the zero independently by bisecting the derivative in the physical variable.
        root = mp.findroot(lambda t:mp.diff(W,t),(85,95),solver='bisect',tol=mp.mpf('1e-75'),maxsteps=350)
        reduced = pref*(mp.mpf(2)/29)*x**28
        if abs(root-s)>mp.mpf('1e-68') or abs(abs(W(root))/reduced-1)>mp.mpf('1e-68'):
            raise ValueError("Leading racetrack root disagrees with direct exponential evolution.")
        return dict(x=str(x), leading_abs_W=float(reduced), leading_gs=float(1/s),
                    quoted_abs_W=6.46e-62, quoted_full_AdS_energy=-1.68e-144,
                    fractional_W_difference=float(reduced/mp.mpf('6.46e-62')-1),
                    squared_discrete_hierarchy=float((mp.mpf(2)/252)**58))


def functions(cache):
    symbols={'np':ArrayOperations(),'zeta':zeta}
    for k in (0,1,2,3):
        symbols['polylog'+str(k)]=lambda x,order=k:polylog(order,x)
    return published_functions(symbols, cache)


def evaluate(row, phase, funcs):
    geometry = Geometry(row,phase)
    ds = phase == 'dS'
    gs = row['gs' if ds else 'SUSY gs']
    W0 = abs(row['W0' if ds else 'SUSY W0'])
    mirror = row['volTilde' if ds else 'SUSY volTilde']
    t = np.array(row['kahler '+phase])
    phi = np.array(row['phi '+phase])
    shape = [np.array(row[k]) for k in ('rigid divisors','dual coxeter numbers')]
    tail = (*shape, W0, gs, np.array(row['Pfaffians']))
    kw = dict(bfield=np.array(row['bfield']), GV=np.array(row['GVs '+phase]),vtilde=mirror,
              c_uplift=row['c uplift'],CSFterm=row['CSFterm'])
    def energy(t_eval, p_eval, uplift):
        return funcs['potential_km'](geometry,t_eval,p_eval,*tail,**kw,uplift=uplift)
    def gradient(t_eval,p_eval):
        return funcs['gradient_potential_km'](geometry,t_eval,p_eval,*tail,**kw,
                                              uplift=ds,return_potential=True)
    gs_args=dict(bfield=kw['bfield'],GV=kw['GV'])
    volume=funcs['compute_corrected_cy_volume'](geometry,t,gs,**gs_args)
    divisors=funcs['compute_corrected_divisor_volumes'](geometry,t,gs,**gs_args)
    volume_relative_error=abs((volume/gs**1.5)/row['corrected CY volume '+phase]-1)
    divisor_error=float(np.max(np.abs(divisors-row['corrected divisor volumes '+phase])))
    if volume_relative_error>1e-8 or divisor_error>2e-6:
        raise ValueError(('geometry',row['paper name'],phase,volume_relative_error,divisor_error))
    base=energy(t,phi,False)
    brane=row['c uplift']/volume**(4/3) if ds else 0.
    cs=gs**3*row['CSFterm']/volume**2 if ds else 0.
    physical=math.fsum([base,brane,cs])
    standalone=energy(t,phi,ds)
    grad,grad_energy=gradient(t,phi)
    norm=W0**2/(128*mirror)
    ref=row['V '+phase]
    if abs(physical/ref-1)>2e-7 or abs(grad_energy/ref-1)>2e-7:
        raise ValueError(('relative energy',row['paper name'],phase,physical,grad_energy,ref))
    if abs((standalone-(base+norm*(brane+cs)))/ref)>1e-9:
        raise ValueError("Standalone normalization does not satisfy the predicted identity.")
    output=dict(fan_simplices=geometry.simplices,nonzero_CY_triples=len(geometry.triples),
                relative_volume_error=volume_relative_error,max_abs_divisor_error=divisor_error,
                kahler_F=base,brane=brane,complex_structure_F=cs,physical=physical,
                released_reference=ref,gradient_entry_energy=grad_energy,standalone_entry_energy=standalone,
                normalization=norm,max_abs_gradient_over_energy=float(np.max(np.abs(grad))/abs(physical)))
    if ds:
        output.update(fractional_joint_uplift_cut_to_zero=physical/(brane+cs),
                      fractional_brane_only_cut_to_zero=physical/brane,
                      smallest_released_kahler_mass_over_H=min(row['km mass spectrum in Hubble units']),
                      smallest_released_cs_mass_over_H=min(row['csm mass spectrum in Hubble units']))
    return output, gradient, np.r_[t,phi]


def hessian_matrix(row, funcs, step):
    info,gradient,point=evaluate(row,'dS',funcs)
    n=len(point)//2
    columns=[]
    for j in range(2*n):
        dx=np.zeros(2*n)
        dx[j]=step*max(1,abs(point[j]))
        gp=gradient((point+dx)[:n],(point+dx)[n:])[0]
        gm=gradient((point-dx)[:n],(point-dx)[n:])[0]
        columns.append((gp-gm)/(2*dx[j]*info['physical']))
    return np.array(columns).T


def summarize_hessian(matrix, step):
    symmetric=(matrix+matrix.T)/2
    vals=np.linalg.eigvalsh(symmetric)
    return dict(step=step,dimension=len(matrix),minimum_eigenvalue=float(vals[0]),
                maximum_eigenvalue=float(vals[-1]),positive_count=int(np.sum(vals>0)),
                skew_max=float(np.max(np.abs(matrix-matrix.T))),
                coords="Hessian of V/V_dS in deposited real Kahler and axion coordinates. No canonical mass units.")


def refinement_verdict(result):
    first, second = result['richardson'][-2:]
    positive = (first['positive_count'] == second['positive_count'] == second['dimension']
                and min(first['minimum_eigenvalue'], second['minimum_eigenvalue']) > 0)
    stable = abs(first['minimum_eigenvalue']/second['minimum_eigenvalue']-1) < .01
    converged = second['previous_relative_form_difference'] < .01
    return dict(relative_tolerance=.01, positive_count_ok=positive, smallest_eigenvalue_stable=stable,
                form_converged=converged, passed=positive and stable and converged)


def refine_hessian(row, funcs):
    # Preserve the two coarse failures; central differences have an O(h²) leading error.
    steps=(2e-6,1e-6,5e-7,2.5e-7,1.25e-7,6.25e-8,3.125e-8)
    direct=[]
    extrapolated=[]
    previous=None
    prev_extrap=None
    for step in steps:
        matrix=hessian_matrix(row,funcs,step)
        direct.append(summarize_hessian(matrix,step))
        if previous is not None:
            rich=(4*matrix-previous)/3
            out=summarize_hessian(rich,step)
            if prev_extrap is not None and out['positive_count']==len(matrix):
                # Compare in the quadratic form of the new estimate. This is invariant
                # to field units and avoids a tolerance dominated by the stiffest mode.
                from scipy.linalg import eigvalsh
                curr=(rich+rich.T)/2
                old=(prev_extrap+prev_extrap.T)/2
                out['previous_relative_form_difference']=float(max(abs(eigvalsh(old-curr,curr))))
            extrapolated.append(out)
            prev_extrap=rich
        previous=matrix
    result = {'direct':direct,'richardson':extrapolated}
    result['criterion'] = refinement_verdict(result)
    return result


def main():
    args=argparse.ArgumentParser()
    args.add_argument('--cache',type=Path)
    args.add_argument('--hessian',type=float)
    args.add_argument('--refine-hessian',action='store_true')
    opt=args.parse_args()
    rows=list(read_examples(opt.cache))
    funcs=functions(opt.cache)
    if opt.refine_hessian:
        result=refine_hessian(rows[0],funcs)
    elif opt.hessian:
        result=summarize_hessian(hessian_matrix(rows[0],funcs,opt.hessian),opt.hessian)
    else:
        result=dict(commit=COMMIT,sha256=HASHES,negative_vacuum=superpotential(),positive_candidates=[])
        for row in rows:
            phases={phase:evaluate(row,phase,funcs)[0] for phase in ('AdS','dS')}
            result['positive_candidates'].append(dict(example=row['paper name'],h11=int(row['h11']),**phases))
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
