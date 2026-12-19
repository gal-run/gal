#!/usr/bin/env python3
"""Replay the clock and area of a classical causal diamond, and its null Ricci focusing."""
import argparse
import cmath
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Callable

from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq


@dataclass(frozen=True)
class Universe:
    name: str
    scale: Callable[[float],float]
    hubble: Callable[[float],float]
    ricci: float
    null_ricci: float
    cosmological_constant: float
    pressure_8piG: float


def radial_intersection(model,duration):
    """Areal radius along each radial null ray obeys dR/dt=H(t)R +/- 1."""
    half = duration/2
    def ray(start, finish, direction):
        result = solve_ivp(lambda t,r:model.hubble(t)*r+direction,(start,finish),[0.],
                           method='DOP853',dense_output=True,rtol=2e-13,atol=2e-15)
        assert result.success
        return lambda t:float(result.sol(t)[0])
    future = ray(-half,half,1)
    past = ray(half,-half,-1)
    meeting = brentq(lambda t:future(t)-past(t),-half,half,xtol=8e-16)
    radius = future(meeting)
    # Conformal travel distances provide a second construction of the same sphere.
    total = quad(lambda t:1/model.scale(t),-half,half,epsabs=1e-14)[0]
    middle = brentq(lambda t:quad(lambda u:1/model.scale(u),-half,t)[0]-total/2,
                    -half,half,xtol=8e-16)
    check = model.scale(middle)*total/2
    assert abs(radius/check-1)<2e-11
    return (radius/half)**2


def optical_focusing(model,step):
    """Recover R_ab k^a k^b from an independently affine-parameterized light beam."""
    def screen(affine):
        def residual(t):
            return quad(model.scale,0,t,epsabs=1e-14)[0]-affine
        t = brentq(residual,-0.04,0.04,xtol=8e-16)
        return model.scale(t)*quad(lambda s:1/model.scale(s),-0.12,t)[0]
    middle = screen(0)
    second = (-screen(2*step)+16*screen(step)-30*middle
              +16*screen(-step)-screen(-2*step))/(12*step*step)
    return -2*second/middle


def check(model):
    durations = (0.125,0.0625,0.03125,0.015625)
    areas = [radial_intersection(model,t) for t in durations]
    estimates = [72*(1-area)/t**2 for t,area in zip(durations,areas)]
    richardson = (4*estimates[-1]-estimates[-2])/3
    focusing = [optical_focusing(model,h) for h in (1e-3,5e-4)]
    inferred = (richardson-focusing[-1])/4+model.pressure_8piG
    assert abs(richardson-model.ricci)<1e-5
    assert max(abs(x-model.null_ricci) for x in focusing)<5e-6
    assert abs(inferred-model.cosmological_constant)<4e-6
    return {'durations':durations,'area_over_flat':areas,'finite_duration_R':estimates,
            'extrapolated_R':richardson,'optical_null_ricci':focusing,
            'expected_R':model.ricci,'expected_null_ricci':model.null_ricci,
            'matter_pressure_8piG':model.pressure_8piG,'inferred_Lambda':inferred,
            'input_Lambda':model.cosmological_constant}


def boundary_pair(area, cutoff):
    """Equation (4.33), at s=A/(4 G hbar), for one harmonic and polarization."""
    theta = 2/area
    finite = sum(cmath.exp(-1j*k*theta)/k**2 for k in range(1,cutoff+1))/(2*area**2)
    # Integrate the logarithmic derivative of the dilogarithm on the unit circle.
    smooth = quad(lambda u:math.log(math.sin(u/2)/(u/2)),0,theta,epsabs=1e-15)[0]
    imaginary = theta*(math.log(theta)-1)+smooth
    real = math.pi**2/6-math.pi*theta/2+theta**2/4
    closed = complex(real,imaginary)/(2*area**2)
    tail = min(1/cutoff,1/(abs(math.sin(theta/2))*(cutoff+1)**2))/(2*area**2)
    assert abs(finite-closed)<=tail+8e-15/area**2
    return {'s':area,'cutoff':cutoff,'closed':[closed.real,closed.imag],
            'partial_sum':[finite.real,finite.imag],'difference':abs(finite-closed),
            'tail_bound':tail,'scaled_log_remainder':area**3*closed.imag+math.log(area)}


def pair_moments(area, omega):
    # Candidate affine generator with pair frequencies 2*k*omega. This identification
    # is a diagnostic for an operator match, not a cosmological time identification.
    rows = []
    for scale in (4,8,16,32,64):
        q = math.exp(-2/scale)
        exact = [-math.log1p(-q), q/(1-q)**2, q*(1+4*q+q*q)/(1-q)**4]
        normalized = []
        for degree, polylog in zip((1,3,5),exact):
            direct = sum(k**(degree-2)*math.exp(-2*k/scale) for k in range(1,40*scale))
            assert abs(direct/polylog-1)<5e-13
            normalized.append((2*omega)**degree*polylog/area**2)
        rows.append({'exponential_window':scale,'M1_M3_M5':normalized})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    universes = (
        Universe('de_sitter',math.exp,lambda t:1.,12.,0.,3.,0.),
        Universe('dust',lambda t:(1+3*t)**(2/3),lambda t:2/(1+3*t),12.,12.,0.,0.),
        Universe('radiation',lambda t:math.sqrt(1+2*t),lambda t:1/(1+2*t),0.,4.,0.,1.),
    )
    results = {model.name:check(model) for model in universes}
    de_sitter = results['de_sitter']
    error = max(abs(area-(math.tanh(t/2)/(t/2))**2)
                for area,t in zip(de_sitter['area_over_flat'],de_sitter['durations']))
    assert error<2e-11
    pairs = [boundary_pair(s,32768) for s in (2,8,32,128,1024)]
    assert abs(pairs[-1]['scaled_log_remainder']-(math.log(2)-1))<1e-6
    result={'units':'c=1; arbitrary time unit; k normalized to unit comoving frequency at the midpoint',
            'models':results,'de_sitter_exact_area_max_absolute_error':error,
            'null_cone_pair_amplitudes':pairs,
            'conditional_affine_spectral_moments':pair_moments(area=8,omega=1)}
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    for name, value in results.items():
        print(name, 'R', value['extrapolated_R'], 'null focusing', value['optical_null_ricci'][-1],
              'inferred Lambda',value['inferred_Lambda'])
    print('de Sitter exact area error',error)
    print('pair amplitude errors', [p['difference'] for p in pairs])
    print('last scaled logarithmic remainder',pairs[-1]['scaled_log_remainder'])


if __name__ == '__main__':
    main()
