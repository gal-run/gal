# Clock, stress and the absolute curvature of a horizon model

The local horizon action can reproduce measured supernova distances while assigning every positive future expansion rate to the same dust and radiation abundances. Its signed multiplier exchanges energy with the horizon field. In the critical model the freely specifiable conformal span at the radiation bang sets the future curvature. The local initial-value problem is regular away from the bang on the expanding, positive-radius branch, and the explicit critical family has the correct global photon boundary.

A negative external vacuum admits a branch with a reduced curvature susceptibility. In Lin's three-mode theory every coupling that suppresses this response gives an oscillatory homogeneous equilibrium. Arbitrarily small disturbances visit intervals of negative scalar gradient. Replacing spatial shear with an exact internal volume symmetry eliminates the tensor mass while preserving this scalar sign change. The paper gives the full nonlinear radial and angular bounds, the subluminal critical window, a separate material-action Hessian check and the hypotheses of each conclusion. All logarithms in the predictive scores are natural.

The calculation also tests an actual observable. The 26 low-redshift Pantheon calibration bins and 14 correlated higher-redshift bins predictively differ by 0.330 log units in favor of constant vacuum. The same published survey was used elsewhere in the project. A covariance-aware predictive score uses a fixed division and the common nuisance prior. The independently published GWTC-3 bound is relevant only if the stated positive constant mass dispersion applies on the observed paths.

## Reproduce

Run the following from the research tree's verification directory. The frozen Python, NumPy, SciPy and mpmath versions are in the environment record. The two archived original Pantheon products carry SHA-256 checks for both their compressed repository forms and their decompressed survey bytes. The paper contains the physical units, data split, covariance prescription and mathematical assumptions. The numerical work runs on a CPU.
```sh
python python/local_horizon_pantheon.py
python python/local_horizon_checks.py
python python/local_horizon_focus.py
python python/local_horizon_shear.py
python python/local_horizon_jeans.py
python python/local_horizon_force.py
python python/local_horizon_matching.py
python python/local_horizon_verify.py
python python/local_horizon_figures.py ../whitepaper/figures
```

Compile each of CovariantHorizon, HorizonInitialData, VacuumFocus, HorizonShear, HorizonJeans and HorizonMatching with `lake env lean <module>.lean` in the repository's pinned Lean environment. Each file enumerates its axiom dependencies. The formal results cover the explicit critical ODE solution and its limit, non-identifiability, fixed-point response, nonlinear phase-plane inequalities, the signed sound gradient at a crossing, local constitutive identities, the leading response equations and off-shell matter identities. The passage from angular rotation to recurring crossings and the full perturbation reduction are analytic arguments in the manuscript. The complete Einstein–matter PDE, a physical value of the dark energy and a UV completion have no formal proof here.

The theorem `unique_span_for_expansion_history` quantifies over every positive target Hubble rate. At fixed positive dust abundance and nonnegative radiation abundance, exactly one positive initial conformal span gives an expansion history tending to each target. The proof uses the intermediate value theorem, strict monotonicity and the limit of the time-dependent Hubble rate. In units where light speed is one, `light_arrives_iff_inside_horizon` proves that a radial flash emitted at conformal parameter $s_0$ covers a nonnegative comoving distance $D$ at a finite later parameter precisely when $D < L e^{-s_0}$. A flash approaches the limiting distance indefinitely. Both statements refer to the flat critical family studied in this chapter.

## Checks and interpretation

The original multiplier integral, independently differentiated scale factor, and Friedmann equation agree at 85-digit working precision. A second numerical solver integrates from the radiation bang in conformal time. Direct conditional predictive integration and the all-bins-to-training evidence ratio agree. The remaining checks differentiate the unreduced material action numerically, test finite determinant-preserving deformations, and compare three solutions for the redshifting metric perturbation. A separate Gaussian Fourier integral checks the retarded laboratory response against a real-space Gaussian derivative after removing its small common prefactor.

Equating a Higgs potential difference to the entire external vacuum is a stress test. The benchmark late rate of 55 km/s/Mpc is supplied. The ghost-condensate perturbation analysis assumes the leading operators apply at the Jeans scale and weak gravitational mixing. It does not give a nonlinear saturation amplitude. A 13.86 cm wavelength and a small time-dependent acceleration in a designed instrument are forecasts. Neither has been measured for this theory. The one-loop matching computation uses a single real massive field with a classical metric and an independently variable clock. The three-subtraction remainder is insensitive to a quadratic polynomial in mass squared, whereas the additive gravitational vacuum energy remains a free coupling. The remote research commit and its Entire checkpoint are attached to the running private PR.
