# Reproduce the matter and null-boundary tests

The chapter tests the published Shaw–Barrow homogeneous equation, a specified homogeneous null action, and the geometry compatible with each. Sections below distinguish the conditional theoretical constructions from the measured data. All paths in the shell examples are relative to the Imagined Cosmos research directory.

## A one-minute starting point

With NumPy and SciPy installed, run the coordinate comparison. The small-curvature slopes for the unit-depth control with scale factor equal to conformal time approach 1/90 and 1/36. The code computes the raw bulk and null integrals in both charts. The analytic difference is one half the integral of x²(1−x)², equal to 1/60. That identity supplies a compact target for an external derivation.

```sh
python verification/python/matter_boundary_audit.py /tmp/cosmos-null-geometry.json
python -c "import json; print(json.load(open('/tmp/cosmos-null-geometry.json'))['small_curvature_slopes'][0])"
```

The direct calculation uses a regular central observer, initial conformal-sphere area normalization, a pressure reference for on-shell matter, and a vanishing regulated initial cap. The rate f″/f′ corresponds to the particular inaffinity and null generator in the cited action. Other quantum boundary states or extra surface terms are physical alternatives. A near-tip cutoff and a choice of boundary normalization must be specified when comparing separate derivations. [Shaw and Barrow](https://doi.org/10.1103/PhysRevD.83.043518) · [Lehner et al.](https://doi.org/10.1103/PhysRevD.94.084046).

## Full replay

Use Python with NumPy, SciPy and mpmath. A fixed BLAS thread count aids direct numerical comparison. The research worker used SciPy 1.18.1, NumPy 2.5.5 and mpmath 1.3.0. Exact fractions and the scientific decision criteria are portable. Byte-equivalence is a same-environment check. Set the output directory to a fresh or intentionally reusable scratch directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
v=verification
p="$v/python"
i="$v/inputs"
o=$(mktemp -d)
python "$p/matter_boundary.py" "$i/matter-boundary.json" "$i/matter-boundary-neutron.json" "$o/matter-boundary.json"
python "$p/matter_boundary_exact.py" "$o/matter-boundary-exact.json"
python "$p/matter_boundary_predictions.py" "$i/matter-boundary.json" "$i/causal-past.json" "$i/causal-past-clock.json" "$o/matter-boundary-highz-predictions.json"
python "$p/matter_boundary_highz.py" "$o/matter-boundary-highz-predictions.json" "$i/matter-boundary-eboss" "$o/matter-boundary-highz.json"
python "$p/matter_boundary_planck.py" "$i/matter-boundary-planck" "$o/matter-boundary-planck.json"
python "$p/matter_boundary_audit.py" "$o/matter-boundary-action.json"
python "$p/matter_boundary_backwards.py" "$i/matter-boundary.json" "$i/matter-boundary-planck" "$o/matter-boundary-backwards.json"
for item in "$o"/*.json; do cmp "$item" "$v/results/$(basename "$item")"; done
```

The fixed-occupation mode tests use a discrete coherent-state determinant, an eight-point exact number projection for a single mode, and a continuous evolution ODE. The flux test integrates shell lifetimes and conserved density independently. An omitted cap or an untransformed final-state overlap is an intentional error control. The exact inverse check uses rational beta integrals, 33 monomials and three 60-decimal-digit fourth-derivative tests on a manufactured source. The two chart calculations compare bulk and surface pieces separately. Eight Lean statements check algebra and differentiation in the project's mathlib environment.

```sh
(cd verification/lean && lake env lean MatterBoundary.lean)
```

## Observatory inputs and provenance

- The terrestrial comparison uses the published OffSpec vertical and horizontal intercepts, the cited grating calibration and apparatus values. The authors' copy of the nine-page paper has SHA-256 `afb097a08fb9af0ec001298d33ff7e1130d76fdd1cea9accd5127fbe44cc5c96`. The worker verified the numerical tokens against the source. [Published neutron measurements](https://doi.org/10.1103/PhysRevA.89.063611) · [Authors' institutional copy](https://repository.tudelft.nl/file/File_d7906c88-3d97-4b3d-b8c4-bd530dd751f9?preview=1).
- Two original 50 by 50 SDSS grids give the auto- and cross-correlation likelihoods at redshift 2.334. Their released README permits their product. Both share one unknown ruler and one radial scale as the likelihood is profiled. The repository preserves each native file, including its CRLF line endings, inside a deterministic gzip stream. The code decompresses it and verifies the SHA-256 of the original bytes. Bilinear interpolation of log likelihood gives a quadratic on each segment of a distance-ratio ray. We evaluated every stationary point and cell boundary, and independently used SciPy interpolation and a fine-grid search with local refinement. A cubic-interpolation sensitivity is reported for each fixed prediction. [SDSS release](https://svn.sdss.org/public/data/eboss/DR16cosmo/tags/v1_0_0/likelihoods/BAO-only/) · [Du Mas des Bourboux et al.](https://doi.org/10.3847/1538-4357/abb085).
- The official 11,805,855,817-byte Planck PR3 R3.01 ZIP provides four CMB-plus-lensing chains and four CMB-plus-lensing-plus-BAO chains. A range reader verified archive extents and native member CRCs. The repository retains the native parameter and weight tokens for all 24,525 draws, native member SHA-256 values, parameter-name and settings hashes, burn-in flags, and the exact archive names. The BAO combination is an importance-sampled lensing product with the release spelling `plikHM_TTTEEE_lowl_lowE_BAO_post_lensing`. The archive labels both products burn-removed. A further 30% discard within each chain is recorded as a sensitivity. [Official archive](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/) · [Planck Collaboration VI](https://doi.org/10.1051/0004-6361/201833910).
- The stellar ages, early density assumptions and formation-redshift sensitivities were fixed in the previous study. No stellar age is multiplied into the Planck chains. The joint Planck and pre-DESI BAO posterior is analyzed on its own, with no multiplication by the earlier BOSS or the supplementary high-redshift score. [Stellar age analysis](https://doi.org/10.1088/1475-7516/2025/10/030) · [Earlier clock protocol](CAUSAL-PAST-CLOCK-PROTOCOL.md).

To reconstruct the Planck column subsets from the primary release, run the following command. The script checks the ZIP member CRC while streaming, hashes every original chain member, and saves the native decimal tokens. The fetched-range count depends on archive layout and transfer implementation.

```sh
python verification/python/planck_extract.py "$o/planck-from-irsa"
cmp "$o/planck-from-irsa/cmb_lensing.txt.gz" verification/inputs/matter-boundary-planck/cmb_lensing.txt.gz
cmp "$o/planck-from-irsa/cmb_lensing_bao.txt.gz" verification/inputs/matter-boundary-planck/cmb_lensing_bao.txt.gz
```

The leading causal integrals use 513 samples in the square root of the scale factor, compare against 257 samples at every draw, and are checked against an independently evolved conformal-time tangent and the original adaptive solver on 13 draws per dataset. The registered baseline joint sampler reproduces the published curved-Lambda-CDM curvature estimate. Tail counts, block uncertainty, chain-wise results, sensitivity to neutrino physics, and finite weighted sampling limits are preserved in the JSON. The project uses internal independent methods. External replication and an independently justified cosmological boundary state are outstanding.
