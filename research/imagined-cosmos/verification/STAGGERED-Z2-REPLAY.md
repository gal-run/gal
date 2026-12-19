# Reproduce the staggered redshift-two velocity study

The study uses the public FLAMINGO L2p8_m9 DMO redshift-two snapshot and its official 1% particle downsample. The SOAP host cuts and old archive starts come from the preceding velocity study. Archive objects and source attribution are recorded in the result receipt. The Euclid and DESI holdouts remain sealed.

From `research/imagined-cosmos` with Python, NumPy, SciPy, and Numba, run the measured replay.

```bash
python verification/python/staggered_replay.py .
```

The replay checks the committed response, both cropped physical simulations, the projected full-size ideal example, and explicit cancellation of the low and high modes at independently chosen sampling positions. At the intermediate 6%-rms point it verifies the interpolation of the normal equations against a separately computed forward sample. The projection uses the same archived `common-joint.json` design and 0.03659396% limit for the signed redshift-two contribution.

The compressed `staggered-z2-physical-inputs.npz` and `staggered-z2-downsample-inputs.npz` retain each measured particle aperture, each site's average simulated velocity, and the matched SOAP selections. To regenerate the statistics from these measured arrays, use `staggered_calibration.py` with the `perform` and `reveal` subcommands. The accompanying calibration JSON contains the required `subcube-receipts.json` under `diagnostics.input_receipt`. The revealed answer must be written with ordinary Python JSON separators, sorted keys, and a final newline. Copy the committed JSON as `commitment.json` alongside it.

To fetch the upstream cells, use `staggered_ingest.py cube` with 16 cells per side and the given archive path. It requires the version of `hdfstream` recorded by the receipt. For the full snapshot, pass the prior raw evidence directory containing the validated `matter-plan.npz` and the previous particle chunks to reuse. The frozen starts and checksums ensure the same sites are used. The halo merge script reads the two recorded SOAP windows, checks each chunk digest, and deduplicates physical catalogue row identities.

The larger idealized control uses all native cell centers, constructed velocity fields, and the merged real SOAP geometry. Run `staggered_alias.py` first to generate `alias.json`, then use `staggered_joint.py fit` and `reveal`. See each script's help for output directory, prior raw evidence, and revealed answer paths. The two periodic phases and their imposed out-of-band amplitudes are simulation controls. The 476.7 h⁻¹ Mpc physical crops both come from the same realization. Both experiments constrain the estimator. Model selection and an external tracer calibration require other evidence.

## Reproduce the physical full-box 1% calibration

Replay the sufficient statistics, the new hidden transfer, and the independent eigensolver with:

```bash
python verification/python/staggered_full_release.py .
```

The full-volume receipt in `staggered-z2-full-volume.json` enumerates each pair of archive slices by chunk digest. The archive start and original native cells come from the deterministic selection in `staggered_ingest.py`. Use `cube ... --size 64 --archive downsample` with the existing documented `hdfstream` environment to reacquire the observations. The worker measured every native cell directly. The accompanying full-volume equations preserve the response and signed calibration; the source simulation preserves the raw particle catalogue.

Use `staggered_spline_validation.py` with the measured 1% subcube to compare the production gridding against arbitrary trigonometric modes and verify its adjoint. Then use `staggered_full.py fit` and `reveal` for a fresh reconstruction from the all-cell archive. The full simulation and the 1% archive were generated from the same realization. The extended physical measurement uses the released 1% selection, with its own measured velocity aperture.

### Fixed-coefficient halo mesh test

With the verified full archive in place, run `staggered_mesh.py` to repeat the joint physical fit at the registered tolerance and hold that field fixed. The mesh test compares fixed high-order halo interpolation with two assignment schemes at 96³ and 128³. The full-volume replay also checks the derived angular-block equations for this result.
