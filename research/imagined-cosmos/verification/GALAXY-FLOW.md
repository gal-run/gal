# Measuring a local flow and testing a horizon scale

The cold self-tuning scalar is a dynamical rival to the Octic hypothesis. This unit tests its spherical pressureless sector. The positive-curvature and horizon-energy theorems test two separate proposals for the absolute acceleration scale. The data, priors, proper-time estimates and mathematical hypotheses for each appear on pages 282–287 of the cumulative manuscript.

## Experiments and sources

- The first local-flow protocol (private record monorepo#5310 comment 7250830782) predates the primary catalogue calculation. The forward-model protocol (private record monorepo#5310 comment 7250949686) and tidal estimator protocol (private record monorepo#5310 comment 7250949671) specify discrimination and failure conditions. The published Local Group flow zero and a phenomenological diagnostic fit were known before these physical comparisons.
- The curvature protocol (private record monorepo#5310 comment 7251005824) and horizon-energy protocol (private record monorepo#5310 comment 7251105963) precede the corresponding numerical tests. These are internal tests on selected models. The near-group transfer shares a distance methodology and authors with the local source. Fourteen tracers pass the explicit disjoint selection.
- Individual distances, sky coordinates, Local Group velocities and errors come from published Table 1. The prior checkout contains its author-archive extraction and SHA-256. [Karachentsev et al.](https://doi.org/10.1111/j.1365-2966.2008.14300.x)
- Table 7 of the group follow-up supplies observationally inferred radii and two individually reported velocity conversions. Table 6 supplies the orbital masses used in a sensitivity calculation. The script verifies the author archive before parsing the numerical tables. [Kashibadze and Karachentsev](https://doi.org/10.1051/0004-6361/201731645)
- A recent constrained local-universe reconstruction motivates the anisotropic sensitivity. The single fitted supergalactic tide covers only part of that physical freedom. [Local Group mass distribution](https://doi.org/10.1038/s41550-025-02770-w)
- Kim, Lee and Lee identify the boundary datum lost when differentiating the horizon integral. Here the positive-floor example gives its exact magnitude and shows why a finite-precision integration can miss it. [Causality and the horizon boundary condition](https://doi.org/10.1209/0295-5075/102/29001)
- The positive-floor contradiction uses the gravitational constraint and the photon horizon definition alone. Exchanging energy among nonnegative components preserves the obstruction. The horizon hypothesis and the case with an independent vacuum source were studied in the following primary publications. The constant-curvature perturbation calculation uses the published metric scalar mass. [Li](https://doi.org/10.1016/j.physletb.2004.10.014) · [Hu et al.](https://doi.org/10.1088/1475-7516/2015/08/012) · [Faraoni and Nadeau](https://doi.org/10.1103/PhysRevD.72.124005)

## Reproduce the measurements and checks

Run from the research tree's verification directory in a complete checkout. The numerical run used NumPy 2.5.5, SciPy 1.18.1 and mpmath 1.3.0 on a CPU. The paper’s checked renderer supplies the plotting and typesetting environments. An environment with the repository's pinned Lean toolchain and mathlib compiles the five formal modules. The ray and flow computations need no GPU.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python python/galaxy_profiles.py gr
python python/galaxy_profiles.py clock --n 88
python python/galaxy_refine.py
python python/galaxy_score.py
python python/galaxy_adverse.py
python python/galaxy_controls.py
python python/galaxy_finals.py
python python/galaxy_groups.py
python python/galaxy_invariants.py
python python/galaxy_horizon.py
python python/galaxy_holography.py
python python/galaxy_boundary.py
python python/galaxy_figures.py ../whitepaper/figures
(cd lean && lake env lean GalaxyTides.lean && lake env lean StableCurvature.lean && lake env lean LightReach.lean && lake env lean HorizonVacuum.lean && lake env lean HorizonMemory.lean)
python python/galaxy_verify.py
~~~

The controls script repeats the original distance likelihood by adaptive integration with breakpoints at each interpolated velocity knot. The model selection and residual velocity fits occur within each training fold. The primary procedure uses the five best moment-ranked profiles per family for exact distance-likelihood optimization in each individual fold. A 33-node calculation with 14 finalists and a larger profile bank checks that shortlist. The catalogue is selected on measured distances. The model conditions on those distances and available velocities. Possible velocity-dependent completeness and distance-error distributions outside the tested alternatives are unmeasured. The 3% shifts test a shared tracer distance scale at fixed Andromeda distance. The sky-block errors and the paired errors of the individual folds are descriptive for a common environment.

Scalar initial data fix conserved material rest mass and solve angular momentum and integrated Hamiltonian constraints. The central charge contrast, tilt and compensating annulus vary. The unperturbed initial proper phase fixes a growing seed. Adding initial tilt admits relative matter motion, so general tilted solutions carry more than the pure growing mode. The solver excludes a zero of the positive scalar-time sheet, negative angular/radial discriminant, or loss of a regular single-stream chart before evaluating a present profile. The computed matter radial speed is the proper derivative of areal radius. The conversion to spectroscopic velocity uses the first-order local weak-field, small-redshift expansion. The release gives the size of the potential and travel-time terms for an explicitly assumed mass. A complete two-centre, off-axis relativistic light cone would require a different calculation.

The GR family integrates the second-order shell equation through turnaround and independently reconstructs the common proper age by quadrature. A second family adds a smooth compact excess with finite core. The local mass and environment are fitted parameters. Local velocity data provide a test of the resulting shapes at the shared exterior scale. They do not measure the scalar clock frame. In the tidal experiment, the observed quantity would be the evolution of a material areal distance. Its drift differs from a raw spectrograph frequency drift.

Results in the flow-prefixed JSON files include the regular and failed profiles, measured catalogue references, numeric field inputs, all seven nuisance comparisons, individual and directional holdouts, refitted nuisance parameters, independent quadratures, flux controls, pure-future examples, root scans and idealized precision forecasts. The source and data digests for inherited dependencies reside in results/flow-inputs.json. The theorem audit closure lists the axioms reported for each declaration. Native proof checking establishes conditional equations; a predictive source of the observed acceleration remains open.
