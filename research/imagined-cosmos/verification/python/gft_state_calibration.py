#!/usr/bin/env python3
"""Match two dressed gaps, infer an independent mixed coupling and test nonlinear response."""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path

import numpy as np
from scipy.linalg import eigh, eigvals
from scipy.optimize import root


ETA = 0.125
TARGET_OMEGA = 1.25
TARGET_MASS = 1.0
FREQUENCIES = (0.37+0.09j, 1.91+0.11j)


def coordinate(size, frequency):
    entries = np.sqrt(np.arange(1, size)/(2*frequency))
    return np.diag(entries, 1) + np.diag(entries, -1)


@dataclass(frozen=True)
class Basis:
    spatial: int
    timelike: int
    hermite: int


class Spectator:
    """Galerkin matrix elements of the continuum potential before parity truncation."""

    def __init__(self, basis):
        self.basis = basis
        frequency = 2.5
        size = basis.hermite
        x = coordinate(size+8, frequency)
        x2 = x@x
        x4 = x2@x2
        x8 = x4@x4
        self.harmonic = np.diag(frequency*(np.arange(size)+0.5))
        self.x2 = x2[:size, :size]
        self.x4 = x4[:size, :size]
        self.x6 = (x4@x2)[:size,:size]
        self.harmonic += ETA*x8[:size,:size] - 0.5*frequency**2*self.x2

    def basis_block(self, mass, parity):
        indices = np.arange(parity, self.basis.hermite, 2)
        select = np.ix_(indices, indices)
        h = self.harmonic[select] + 0.5*mass**2*self.x2[select]
        energies, u = eigh(h, subset_by_index=(0,self.basis.timelike-1))
        return energies, u.T@self.x4[select]@u, u.T@self.x6[select]@u

    def matrices(self, omega, mass, coupling, parity):
        energies, operator, sixth = self.basis_block(mass, parity)
        size = self.basis.spatial
        spatial = coordinate(size, omega)
        free = (omega*(np.arange(size)+0.5))[:, None]+energies
        h = np.diag(free.ravel())+coupling*np.kron(spatial, operator)
        return h, np.kron(spatial,np.eye(len(energies))), np.kron(np.eye(size),operator), sixth

    def gaps(self, omega, mass, coupling):
        blocks = [self.matrices(omega, mass, coupling, p)[0] for p in (0,1)]
        even = eigh(blocks[0], subset_by_index=(0,1), eigvals_only=True)
        odd = eigh(blocks[1], subset_by_index=(0,0), eigvals_only=True)[0]
        return np.array([even[1]-even[0],odd-even[0]])

    def diagonalize(self, omega, mass, coupling):
        h,x,o,sixth = self.matrices(omega, mass, coupling, 0)
        energy, states = eigh(h)
        vacuum = states[:,0].reshape(self.basis.spatial,self.basis.timelike)
        mean_b6 = np.einsum('ij,jk,ik->',vacuum,sixth,vacuum)
        return energy-energy[0], states.T@x@states, states.T@o@states, mean_b6


def statics(gaps, operator, degree=8):
    """Intermediate-normalization perturbation series for the dressed lowest eigenvalue."""
    ground = np.zeros(len(gaps))
    ground[0] = 1
    waves = [ground]
    energies = np.zeros(degree+1)
    for order in range(1,degree+1):
        value = operator@waves[-1]
        energies[order] = value[0]
        rhs = -value
        for k in range(1,order):
            rhs += energies[k]*waves[order-k]
        new = np.zeros_like(ground)
        new[1:] = rhs[1:]/gaps[1:]
        waves.append(new)
    return energies


def causal(gaps, drive, observable, z, degree=7):
    """All inputs have frequency z with Im z > 0; coefficients include no factorials."""
    v = drive-drive[0,0]*np.eye(len(gaps))
    o = observable-observable[0,0]*np.eye(len(gaps))
    state = np.zeros(len(gaps), dtype=complex)
    state[0] = 1
    right, left = [state], [state]
    result = [complex(observable[0,0])]
    for k in range(1,degree+1):
        right.append((v@right[-1])/(k*z-gaps))
        left.append((v.T@left[-1])/(-k*z-gaps))
        result.append(sum(left[j]@(o@right[k-j]) for j in range(k+1)))
    return np.array(result)


def commutator_response(gaps, drive, observable, z, degree):
    """Independent Liouville-space form evaluated on the same finite spectrum."""
    delta = gaps[:,None]-gaps[None,:]
    rho = np.zeros(delta.shape,dtype=complex)
    rho[0,0] = 1
    result = [complex(observable[0,0])]
    for k in range(1,degree+1):
        rho = (drive@rho-rho@drive)/(k*z-delta)
        result.append(np.einsum('ij,ji->', observable,rho))
    return np.array(result)


def local_potential(spectator_series, omega, coupling):
    """Static Legendre transform about the dressed mean at zero applied force."""
    n = len(spectator_series)-1
    e = spectator_series*(coupling/omega**2)**np.arange(n+1)
    e[2] -= 1/(2*omega**2)
    y = -np.arange(1,n+1)*e[1:]
    susceptibility = y[1]
    assert susceptibility>0
    inverse = np.zeros(n)
    inverse[1] = 1/susceptibility
    for order in range(2,n):
        power = inverse.copy()
        rest = 0.0
        for k in range(2,order+1):
            power = np.convolve(power,inverse)[:n]
            rest += y[k]*power[order]
        inverse[order] = -rest/susceptibility
    return {'mean_at_zero_force':y[0], 'linear_susceptibility':susceptibility,
            'coefficient_6':inverse[5]/6, 'coefficient_8':inverse[7]/8}


def numbers(z):
    return [float(z.real),float(z.imag)]


def reconstruct_coupling(gaps, x, o, omega, coupling):
    rows, target, measurements = [], [], []
    for z in FREQUENCIES:
        xx = causal(gaps,-x,x,z,1)[1]
        ox = causal(gaps,-x,o,z,1)[1]
        rows.extend([[xx.real,ox.real],[xx.imag,ox.imag]])
        rhs = 1+z*z*xx
        target.extend([rhs.real,rhs.imag])
        measurements.append({'z':numbers(z),'spatial':numbers(xx),'mixed':numbers(ox)})
    design = np.array(rows)
    fit = np.linalg.lstsq(design,target,rcond=None)[0]
    return {'measurements':measurements, 'fitted_omega_squared':fit[0], 'fitted_g':fit[1],
            'condition_number':np.linalg.cond(design), 'absolute_g_error':abs(fit[1]-coupling),
            'absolute_omega_squared_error':abs(fit[0]-omega**2),
            'identity_residual':np.linalg.norm(design@np.array([omega**2,coupling])-target)}


def retarded_checks(gaps, x, o, omega, g, z):
    direct = causal(gaps,-x,x,z)
    response = causal(gaps,o,o,z)
    propagator = lambda arg: 1/(omega**2-arg**2)
    checks = {}
    for k in (5,7):
        predicted = -g**(k+1)*propagator(k*z)*propagator(z)**k*response[k]
        checks[str(k+1)] = {'spatial_direct':numbers(direct[k]), 'transferred':numbers(predicted),
                             'dressed_composite':numbers(response[k]),
                             'relative_disagreement':abs(direct[k]-predicted)/abs(predicted)}
    return checks


def spectral_calibration(gaps, x, mean_b6, omega, g):
    # Weights are positive for the ground state. The central moment avoids subtraction
    # of two almost equal numbers in the weakly interacting case.
    delta = gaps[1:]
    weights = 2*delta*np.square(x[1:,0])
    bnorm = 16*mean_b6
    moments = [float(weights@delta**k) for k in (0,2,4)]
    def partial(count):
        w, d2 = weights[:count], delta[:count]**2
        center = (w@d2)/sum(w)
        return math.sqrt((w@np.square(d2-center))/bnorm)
    counts = (1,2,4,8,16,32,len(weights))
    lower = [partial(n) for n in counts]
    assert np.all(np.diff(lower)>=-1e-13)
    return {'moment_1_3_5':moments,'mean_b6':mean_b6,'spectral_g_magnitude':lower[-1],
            'absolute_g_error':abs(lower[-1]-abs(g)), 'mass_sum_rule_error':abs(moments[0]-1),
            'stiffness_sum_rule_error':abs(moments[1]-omega**2),
            'partial_lower_bounds':[{'levels':n,'minimum_abs_g':v} for n,v in zip(counts,lower)]}


def gaussian_moment(mean,variance,degree):
    return sum(math.comb(degree,2*k)*math.prod(range(1,2*k,2))*mean**(degree-2*k)*variance**k
               for k in range(degree//2+1))


def constrained_energy_bounds(omega,mass,g):
    # Absolute energies; the lower piecewise quadratic is convex under the stability condition.
    bounds = []
    for q in (-10000.,-100.,-10.,10.,100.,10000.):
        source = g*q
        center = (-source/(2*ETA))**0.25 if source<0 else 0.
        lower = 0.5*omega**2*q*q-min(source,0)**2/(4*ETA)
        if source<0:
            variance = 0.5/math.sqrt(mass**2+32*ETA*center**6)
        else:
            variance = 0.5/(mass**3+source)**(1/3)
        # The spatial Gaussian has variance 1/(2*omega); the timelike
        # Gaussian has variance given above. Each has the specified mean.
        upper = (0.5*omega**2*q*q+0.5*omega+1/(8*variance)
                 +0.5*mass**2*gaussian_moment(center,variance,2)
                 +source*gaussian_moment(center,variance,4)
                 +ETA*gaussian_moment(center,variance,8))
        assert 0<lower<upper
        bounds.append({'mean':q,'lower':lower,'upper':upper,'relative_width':(upper-lower)/lower})
    return bounds


def displacement_check(gaps,x,o,omega,g):
    errors = []
    h = np.diag(gaps)
    for force in (-0.7,-0.25,0.25,0.7):
        direct = eigh(h-force*x,eigvals_only=True,subset_by_index=(0,0))[0]
        shifted = eigh(h+g*force/omega**2*o,eigvals_only=True,subset_by_index=(0,0))[0]
        errors.append(abs(direct-(shifted-force*force/(2*omega**2))))
    return max(errors)


def circle_coefficients(gaps, operator, radius, nodes):
    # An independent complex-source contour extracts the analytic ground branch.
    size = min(75,len(gaps))
    h0, o = np.diag(gaps[:size]), operator[:size,:size]
    angles = 2*np.pi*np.arange(nodes)/nodes
    values = []
    separation = math.inf
    for angle in angles:
        levels = eigvals(h0+radius*np.exp(1j*angle)*o)
        by_distance = np.argsort(abs(levels))
        values.append(levels[by_distance[0]])
        separation = min(separation, abs(levels[by_distance[1]])-abs(levels[by_distance[0]]))
    assert separation > 0.25
    coefficients = {str(k):float((np.mean(values*np.exp(-1j*k*angles))/radius**k).real)
                    for k in (6,8)}
    ref = statics(gaps[:size],o)
    return {'radius':radius,'nodes':nodes,'levels':size,'branch_distance_margin':separation,
            'coefficients':coefficients,'largest_relative_error':
            max(abs(coefficients[str(k)]/ref[k]-1) for k in (6,8))}


def evaluate(spectator, omega, mass, g, detailed):
    assert ETA-g*g/(2*omega**2)>0
    gaps,x,o,mean_b6 = spectator.diagonalize(omega, mass, g)
    static = statics(gaps,o)
    potential = local_potential(static,omega,g)
    result = {'omega':omega, 'mass':mass, 'coupling':g,
              'confining_octic_margin':ETA-g*g/(2*omega**2),
              'dressed_gaps':spectator.gaps(omega,mass,g).tolist(),
              'dressed_energy_coefficients':[float(v) for v in static[1:]],
              'legendre':potential, 'spectroscopy':reconstruct_coupling(gaps,x,o,omega,g),
              'spectral_moments':spectral_calibration(gaps,x,mean_b6,omega,g),
              'constrained_energy_bounds':constrained_energy_bounds(omega,mass,g),
              'static_displacement_error':displacement_check(gaps,x,o,omega,g),
              'single_frequency_response':retarded_checks(gaps,x,o,omega,g,0.18+0.09j)}
    if detailed:
        # Distinct implementations, truncation, and driving speeds are reported separately.
        kmax = min(70,len(gaps))
        sc, oc = gaps[:kmax],o[:kmax,:kmax]
        z = 0.18+0.09j
        a,b = causal(sc,oc,oc,z),commutator_response(sc,oc,oc,z,7)
        result['liouville_max_relative_6_and_8'] = max(abs(a[k]/b[k]-1) for k in (5,7))
        result['cauchy_controls'] = [circle_coefficients(gaps,o,rad,40) for rad in (0.45,0.60)]
        result['slow_switch'] = []
        for speed in (0.06,0.03,0.015):
            spectrum = commutator_response(sc,oc,oc,1j*speed,7)
            finite_static = statics(sc,oc)
            result['slow_switch'].append({'switch_rate':speed, 'relative_static_errors':
                [abs(spectrum[k]/((k+1)*finite_static[k+1])-1) for k in (5,7)]})
    return result


def oscillator_control():
    # A completely different exact example: E(J) = sqrt(1+2J)/2.
    size = 32
    x = coordinate(size+2,1.0)
    x2 = (x@x)[:size,:size]
    gaps = np.arange(size,dtype=float)
    energies = statics(gaps,x2)
    value = 0.5
    errors = []
    for n in range(1,9):
        value *= (1.5-n)*2/n
        errors.append(abs(energies[n]/value-1))
    assert max(errors)<2e-13
    return max(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    coarse = Spectator(Basis(12,13,82))
    fine = Spectator(Basis(18,21,104))
    target = fine.gaps(TARGET_OMEGA,TARGET_MASS,0)
    cases, convergence = [], []
    for g in (0.16,0.32):
        def residual(p):
            return coarse.gaps(*p,g)-target
        match = root(residual,[TARGET_OMEGA,TARGET_MASS],tol=1e-9)
        assert np.linalg.norm(residual(match.x))<1e-8
        cf = evaluate(coarse,*match.x,g,False)
        ff = evaluate(fine,*match.x,g,g==0.32)
        cases.append(ff)
        convergence.append({'g':g, 'maximum_gap_error':max(abs(np.array(ff['dressed_gaps'])-target)),
            'relative_c6':abs(cf['legendre']['coefficient_6']/ff['legendre']['coefficient_6']-1),
            'relative_c8':abs(cf['legendre']['coefficient_8']/ff['legendre']['coefficient_8']-1)})
    ratio = {key:cases[1]['legendre'][key]/cases[0]['legendre'][key]
             for key in ('coefficient_6','coefficient_8')}
    # Check convergence, two independent coupling reconstructions, causal transfer
    # at both orders and the zero-frequency limit before exporting the evidence.
    for case,refined in zip(cases,convergence):
        assert refined['maximum_gap_error']<1e-7
        assert max(refined['relative_c6'],refined['relative_c8'])<1e-5
        assert case['spectroscopy']['absolute_g_error']<1e-7
        assert case['spectral_moments']['absolute_g_error']<1e-6
        assert case['static_displacement_error']<1e-7
        assert max(item['relative_disagreement'] for item in case['single_frequency_response'].values())<1e-4
    assert max(item['largest_relative_error'] for item in cases[1]['cauchy_controls'])<1e-7
    assert cases[1]['liouville_max_relative_6_and_8']<1e-9
    assert max(cases[1]['slow_switch'][-1]['relative_static_errors'])<0.005
    result = {'selection':'unique normalized ground state of both dynamical coordinates',
              'units':'hbar=1; benchmark oscillator units', 'target_gaps':target.tolist(),
              'timelike_octic_eta':ETA, 'driving_frequency':numbers(0.18+0.09j),
              'basis_sizes':{'coarse':vars(coarse.basis),'fine':vars(fine.basis)},
              'matched_models':cases,'refinement':convergence,'coefficient_ratios':ratio,
              'harmonic_static_relative_error':oscillator_control()}
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps({'target':target.tolist(),'ratios':ratio,'refinement':convergence,
                      'summary':[(case['legendre'],case['spectroscopy']['absolute_g_error'],
                                  case['single_frequency_response']) for case in cases],
                      'cauchy':cases[1]['cauchy_controls'],'slow':cases[1]['slow_switch'],
                      'liouville':cases[1]['liouville_max_relative_6_and_8'],
                      'inference':[{'moments':c['spectral_moments'],'mix_condition':c['spectroscopy']['condition_number'],
                                    'omega':c['omega'],'mass':c['mass'],'static_shift':c['static_displacement_error'],
                                    'bounds_at_extremes':[c['constrained_energy_bounds'][i]['relative_width'] for i in (0,-1)]}
                                   for c in cases]},indent=2))


if __name__ == '__main__':
    main()
