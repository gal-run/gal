"""Compare unresolved shift intervals with a tree-level Higgs potential depth from particle data."""
from decimal import Decimal as D,getcontext
from pathlib import Path
import json
from scipy.optimize import minimize_scalar

def run():
    getcontext().prec=110
    z=json.loads(Path('inputs/flux-anchors.json').read_text(),parse_float=D)
    m=z['mH_GeV'];s=z['mH_sigma_GeV'];GF=z['GF_GeVm2'];M=z['reduced_Planck_GeV']
    v=(1/(D(2).sqrt()*GF)).sqrt();depth=lambda mass:mass**2*v*v/8
    W=depth(m)/M**4;errband=(depth(m+s)-depth(m-s))/M**4
    eps=z['observed_density_eV4']/(M*D('1e9'))**4
    vf=float(v);mf=float(m);V=lambda h:-mf**2*h*h/4+mf**2*h**4/(8*vf*vf)
    res=minimize_scalar(V,bounds=(0,2*vf),method='bounded')
    assert res.success and abs(-res.fun/float(depth(m))-1)<1e-12
    cases=[]
    for k in json.loads(Path('inputs/flux-spectrum.json').read_text())['inputs'].values():
        modes=2*k['B']+1
        cap=modes**k['J']
        needed=((W/eps).ln()/D(modes).ln()).to_integral_value(rounding='ROUND_CEILING')
        cases.append(dict(pairs=k['J'],difference_radius=k['B'],
            full_depth_max_covered_fraction=float(min(1,cap*eps/W)),
            experimental_mass_band_max_covered_fraction=float(min(1,cap*eps/errband)),
            full_depth_necessary_pairs=int(needed)))
    return dict(v_GeV=float(v),tree_depth_GeV4=float(depth(m)),tested_shift_width_M4=float(W),
                mass_error_band_width_M4=float(errband),observed_tolerance_M4=float(eps),
                independent_energy_minimum_relative_error=abs(-res.fun/float(depth(m))-1),comparisons=cases,
                scope='Classical symmetry-breaking potential difference, with an arbitrary common vacuum counterterm. The interval from zero to this depth tests resilience to a hypothetical additive shift. Neither a uniform physical prior nor observation of cosmic vacuum energy across a phase transition is implied.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
