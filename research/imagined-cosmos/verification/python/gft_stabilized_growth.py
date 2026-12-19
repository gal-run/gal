#!/usr/bin/env python3
"""Predict public eBOSS growth with the canonical scalar realizing the octic background."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import camb
import numpy as np
from scipy.linalg import solve_triangular

from gft_stabilized_cmb import Expansion


C_KMS = 299792.458
SPECTRAL_INDEX = 0.9649
LOG_AMPLITUDE = 3.044
LOG_AMPLITUDE_SD = 0.014
SOURCE = 'https://github.com/CobayaSampler/bao_data/tree/bb0c1c9009dc76d1391300e169e8df38fd1096db'
HASHES = {
    'LRG': ('a098ea4df320ac1c18a9404237a75ae26953e16403a20294beb1d9573be33c56',
            '409cabbf4ccf6993053427f5a34d52e6557f2429c17777267459471180e72f96'),
    'QSO': ('cddd6cbbca7dadc910a5e8742f1f2144c066cb347b8ba03ae0bd4876fa06d8ed',
            '88f844447fb546792769cdf09b4df7b7a7f77a948f02ef371f54a6f7dddb3d41'),
}


def consensus(folder, sample):
    stem = folder/f'sdss_DR16_BAOplus_{sample}_FSBAO_DMDHfs8'
    source = [stem.with_suffix('.dat'), stem.with_name(stem.name+'_covtot.txt')]
    assert tuple(sha256(path.read_bytes()).hexdigest() for path in source) == HASHES[sample]
    rows = [line.split() for line in source[0].read_text().splitlines() if line.strip() and not line.startswith('#')]
    z = np.array([float(row[0]) for row in rows])
    observed = np.array([float(row[1]) for row in rows])
    kinds = tuple(row[2].lower() for row in rows)
    assert set(kinds) == {'dm_over_rs','dh_over_rs','f_sigma8'}, kinds
    covariance = np.loadtxt(source[1])
    assert covariance.shape == (len(rows), len(rows))
    return z, observed, kinds, covariance


def linear_matter(fit, redshift, table_size=2400, accuracy=1, early_offset=1e-6):
    pars = camb.CAMBparams()
    pars.set_cosmology(H0=fit['H0'], ombh2=fit['omega_b'], omch2=fit['omega_bc']-fit['omega_b'],
                      omk=0, mnu=0.06, nnu=3.044, num_massive_neutrinos=1, tau=0.0544)
    pars.InitPower.set_params(As=1e-10*np.exp(LOG_AMPLITUDE), ns=SPECTRAL_INDEX)
    fraction = fit.get('octic_fraction_today', 0)
    if fraction > 1e-10:
        scale = np.geomspace(1e-5, 1, table_size)
        abundance = fraction*scale**3
        model = camb.dark_energy.DarkEnergyFluid() if early_offset else camb.dark_energy.DarkEnergyPPF()
        model.cs2 = 1
        model.set_w_a_table(scale, -1+early_offset+abundance/(1-abundance))
        pars.DarkEnergy = model
    else:
        pars.set_dark_energy(w=-1)
    pars.WantCls = False
    pars.set_accuracy(AccuracyBoost=accuracy)
    pars.set_matter_power(redshifts=redshift.tolist(), kmax=3.5)
    output = camb.get_results(pars)
    sigma = output.get_sigma8()
    growth = output.get_fsigma8()
    assert np.all(sigma > 0) and np.all(growth > 0)
    return output, growth, sigma


def observable_error(predicted, observed, covariance):
    residual = solve_triangular(np.linalg.cholesky(covariance), predicted-observed, lower=True)
    return float(residual @ residual)


def test_growth(fit, datasets, redshift, table_size=2400, accuracy=1, early_offset=1e-6):
    results, growth, sigma = linear_matter(fit, redshift, table_size, accuracy, early_offset)
    drag = results.get_derived_params()['rdrag']
    physical_parameters = [fit['omega_b'], fit['omega_bc'], fit['physical_dark_density_today'],
                           fit['physical_dark_density_today']*fit['octic_fraction_today']/(1-fit['octic_fraction_today'])]
    rates = np.array([results.hubble_parameter(z) for z in redshift])
    target = 100*np.sqrt(Expansion(48).rate(1/(1+redshift), physical_parameters, 'octic'))
    rate_error = float(np.max(abs(rates/target-1)))
    assert rate_error < 5e-5, rate_error
    evidence = {}
    for name, (z, observed, kinds, covariance) in datasets.items():
        fs = np.array([kind == 'f_sigma8' for kind in kinds])
        index = [int(np.flatnonzero(redshift == value)[0]) for value in z]
        radial = C_KMS / rates[index] / drag
        transverse = np.array([results.comoving_radial_distance(value) for value in z]) / drag
        predicted = np.select((np.asarray(kinds) == 'dh_over_rs', np.asarray(kinds) == 'dm_over_rs'),
                              (radial, transverse), growth[index])
        f_cov = covariance[np.ix_(fs,fs)]
        theory_growth = predicted[fs]
        envelope = [observable_error(theory_growth*np.exp(sign*1.5*LOG_AMPLITUDE_SD), observed[fs], f_cov)
                    for sign in (-1,1)]
        evidence[name] = {'geometry_and_growth_chi2': observable_error(predicted, observed, covariance),
                          'growth_chi2': observable_error(theory_growth, observed[fs], f_cov),
                          'growth_chi2_amplitude_endpoints': envelope,
                          'growth_model': theory_growth.tolist(), 'all_observables_model': predicted.tolist()}
    return {'max_fractional_background_H_error': rate_error, 'r_drag': drag, 'sigma8_today': sigma[-1],
            'growth_by_redshift': dict(zip((f'{z:g}' for z in redshift), growth.tolist())),
            'S8': float(sigma[-1]*np.sqrt((results.get_Omega('cdm') + results.get_Omega('baryon')
                                               + results.get_Omega('nu'))/0.3)),
            'released_consensus_comparisons': evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('acoustic_fit', type=Path)
    parser.add_argument('eboss_directory', type=Path)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    assert camb.__version__ == '1.6.5'
    datasets = {sample: consensus(arguments.eboss_directory, sample) for sample in HASHES}
    redshift = np.unique(np.r_[0, 0.38, *(data[0] for data in datasets.values())])[::-1]
    planck = {'H0':67.36,'omega_b':0.02237,'omega_bc':0.14237}
    _, check, sigma = linear_matter(planck, redshift)
    planck_check = float(check[np.flatnonzero(redshift == 0.38)[0]])
    assert abs(planck_check-0.4772) < 0.002 and abs(sigma[-1]-0.8111) < 0.003
    acoustic = json.loads(arguments.acoustic_fit.read_text())['fits']
    fits = {catalog: {model:test_growth(fit[model], datasets, redshift) for model in ('constant','octic')}
            for catalog,fit in acoustic.items()}
    sample = 'desdovekie'
    refined = test_growth(acoustic[sample]['octic'], datasets, redshift, 4800, 1.5)
    exact_ppf = test_growth(acoustic[sample]['octic'], datasets, redshift, 4800, 1.5, 0)
    control = max(abs(value-fits[sample]['octic']['growth_by_redshift'][redshift])
                  for redshift,value in refined['growth_by_redshift'].items())
    assert control < 6e-4, control
    fluid_to_ppf = max(abs(value-refined['growth_by_redshift'][redshift])
                       for redshift,value in exact_ppf['growth_by_redshift'].items())
    assert fluid_to_ppf < 6e-4, fluid_to_ppf
    output = {'fits': fits, 'camb_version':camb.__version__, 'pinned_consensus_source':SOURCE,
              'data_sha256':HASHES, 'background_refinement_maximum_growth_change':control,
              'w_table_fluid_offset': 1e-6, 'exact_w_ppf_maximum_growth_difference':fluid_to_ppf,
              'normalization':{'ln_10e10_As':LOG_AMPLITUDE, 'ln_As_marginal_sd':LOG_AMPLITUDE_SD,
                               'n_s':SPECTRAL_INDEX, 'planck_check_growth_at_z0_38':planck_check,
                               'planck_check_sigma8':sigma[-1]},
              'consensus':{name:{'z':z.tolist(),'observed':values.tolist(),'kinds':kinds,'covariance':cov.tolist()}
                           for name,(z,values,kinds,cov) in datasets.items()}}
    arguments.output.write_text(json.dumps(output, indent=2, sort_keys=True)+'\n')
    compact = {catalog:{model:{name:record['growth_chi2'] for name,record in fit['released_consensus_comparisons'].items()}
                       for model,fit in cases.items()} for catalog,cases in fits.items()}
    print(json.dumps({'growth_chi2':compact,'control':control,'planck_check':planck_check,'fluid_vs_ppf':fluid_to_ppf,
                      'dovekie':fits['desdovekie']}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
