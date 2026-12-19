# Reproduce the joint particle–halo velocity calibration

The two primary datasets are physically sampled FLAMINGO gravity-only snapshots at redshift two. The large input uses the already verified low-mass host apertures and alternate window. The independent input uses L1_m9 snapshot 0037 and the full SOAP raw row scan. The initial-condition phase descriptors come from Appendix B and Table A3 of [the FLAMINGO project paper](https://doi.org/10.1093/mnras/stad2419). The project distributes the original simulation data in its [peer-reviewed archive release](https://doi.org/10.1016/j.ascom.2026.101159).

From `research/imagined-cosmos` with Python, NumPy, SciPy and Numba:

```bash
python verification/python/joint_halo_replay.py .
```

This independently reconstructs the signed transfer and the projected curvature from the saved evidence. It checks the two phase receipts, the opened response commitment, the compressed input digests, and the determinations against the fixed 0.03659396% limit.

To repeat the numerical fit, copy the four `joint-halo-*-inputs.npz` archives into a scratch directory using the names `large-inputs.npz`, `independent-inputs.npz`, `large-upper-inputs.npz`, and `independent-upper-inputs.npz`. Write the input provenance embedded in the report to the corresponding `*-inputs.json` files. The revealed answer is stored as sorted JSON with a newline. Place that file in the answer directory as `answer.json`. The registered commitment remains at `verification/results/joint-halo-velocity-commitment.json`.

```bash
python verification/python/joint_halo_proof.py . /path/to/large-inputs.npz /path/to/proof.json
python verification/python/joint_halo_study.py perform . /path/to/results /path/to/answer --phase large
python verification/python/joint_halo_study.py perform . /path/to/results /path/to/answer --phase independent
python verification/python/joint_halo_study.py reveal . /path/to/results /path/to/answer
```

The physical input arrays preserve measured particle positions and velocity means, the fixed complementary halves and the halo-window membership. The public raw acquisition uses `joint_halo_ingest.py` with the recorded `hdfstream` transport, followed by `joint_halo_inputs.py` to recreate the selected inputs. The original independent raw receipt specifies every chunk digest, native cell and upstream catalogue range. The auxiliary refinement and mass-cut scripts repeat the corresponding profiles. `joint_halo_sahyadri.py` uses the previously verified dense Sahyadri snapshot 25 and its host catalogue.

To regenerate the source checks, use the saved FLAMINGO header receipt and the dense Sahyadri fields from the same run. Each retained mesh is hashed before the squared longitudinal Fourier amplitudes are summed.

```bash
python verification/python/joint_halo_phase_audit.py /path/to/results
python verification/python/joint_halo_spectrum.py /path/to/sahyadri /path/to/results
```

The two constructed phases test exact known-signal transfer under the two measured geometries. The physical fits use the original simulated velocities. The Sahyadri support check starts from the dense measured longitudinal field and injects a known tracer response. Cluster-based error bounds are conditional on these simulation windows. The reserved Euclid and DESI observations remain sealed.
