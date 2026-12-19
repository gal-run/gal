# Reproduce the high-redshift velocity tests

From the Imagined Cosmos research directory, install NumPy, SciPy, Numba, h5py and Astropy and run:

```sh
python verification/python/high_redshift_replay.py
```

This reads the measured complex modes from the two repository archives and recomputes the new redshift, anchor, particle-sampling and FLAMINGO statistics. The results retain the per-source hashes and acquisition metadata. The statistic for the constructed velocity change at a specified wavenumber and the signed survey-weighted calibration moment use different normalizations.

To reconstruct the new Sahyadri modes from the official public files, use the reader commit pinned in `sahyadri_replay.py`, plus Astropy:

```sh
python verification/python/high_redshift_acquire.py "$scratch" "$sahyadri_reader"
python verification/python/high_redshift_acquire.py "$scratch" "$sahyadri_reader" --anchor
```

The analysis reads actual header redshifts. Each raw file is hashed before the halo and particle reductions, and the acquired primitive fields are publicly recoverable from the reported URLs. Use `--keep-raw` to retain the downloaded and derived scratch files. The equal-count sampling control and existing baseline replay need the prior full Sahyadri inputs:

```sh
python verification/python/particle_sampling.py "$scratch" particle-sampling.json --raw "$sahyadri_baseline/survey" --reader "$sahyadri_reader"
```

The public FLAMINGO service accepts field and row selection through hdfstream 0.0.28. The commands below acquire the required parameters and record the exact sampled ranges and array hashes. They need substantially less disk than full snapshots. Catalogues can take several minutes per epoch.

```sh
python verification/python/flamingo_acquire.py "$scratch/flamingo" L1_m9_DMO 37
python verification/python/flamingo_acquire.py "$scratch/flamingo" L1_m9 37
python verification/python/flamingo_modes.py "$scratch/flamingo" L1_m9_DMO 37
python verification/python/flamingo_modes.py "$scratch/flamingo" L1_m9 37
python verification/python/flamingo_shared.py "$scratch/flamingo" flamingo-shared-velocity.json --extract 37
```

The particle sample includes internally matched coordinates and velocities from the same row ranges. The fitted absolute response in the sparse FLAMINGO particle mesh is a numerical stress test. The paired momentum transfer uses no interpolation of particle velocities.
