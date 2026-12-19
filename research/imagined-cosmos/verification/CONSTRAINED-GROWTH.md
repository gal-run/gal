# Vacuum screening, growth and completed horizon oscillations

The calculation tests the two-tensor spatial-curvature completion of the holographic horizon action and a separately specified external vacuum. The Octic hypothesis is a separate candidate. The latest book chapter starts on page 294 of the cumulative paper. A scale supplied through a counterterm or an initial conformal interval is an input throughout this study.

## Decisions fixed before the calculations

The constraint, matter-information and survey protocol (private record monorepo#5317 comment 7251895968) preceded the new likelihood evaluations. The completed-descent and common-observer protocol (private record monorepo#5317 comment 7252055869) preceded the new Pantheon contrast. The project had used the Pantheon distances in its preceding study. Euclid and DESI remain reserved. The numerical radiation-to-dust ratio and the conventional fiducial used by the lensing survey are explicit shared inputs.

## Reproduction from this research directory

Use the repository's pinned Lean toolchain and mathlib manifest under the verification directory. The pure Python integrity check requires only Python's standard library. The numerical replay uses NumPy, SciPy and mpmath. Fetching the four original FITS catalogs also requires fitsio. Reading the authors' vector paths requires PyMuPDF. Matplotlib rebuilds the figures. The provenance file gives measured versions and original checksums.

~~~bash
cd verification
python3 python/constrained_verify.py
cd lean
for name in ConstraintVolume GrowthInformation ScreenedRinging NullConeBenchmarks; do
  lake env lean -o "$name.olean" "$name.lean"
done
cd ../python
python3 constrained_algebra.py
python3 constrained_matter.py
python3 constrained_lensing.py
python3 constrained_ringing.py
python3 constrained_null_check.py
python3 constrained_figures.py ../../whitepaper/figures
~~~

The committed redshift histograms and reconstructed ACT probability densities suffice to repeat the likelihood calculation. The two ingestion commands rebuild them from the named public survey releases. The SHA-1 in the SDSS manifest is checked on the original compressed bytes. Each catalog additionally has a SHA-256 fingerprint, row counts, two sky-cap weights and a cut. Before updating a release, compare all changed input digests.

~~~bash
python3 constrained_surveys.py windows
python3 constrained_surveys.py curves
~~~

## Definitions and limits

For metric signature $(-+++)$ the constant external source is $b=\rho_{\rm ext}/(3M_P^2)$. The critical model has $c=6$, $b=0$. The suppressed branch tested in the distance bound has $b< 0$, $c>6$. Linear oscillations are underdamped for $2(c/3-2)>9/4$. Genuine suppression relative to the unscreened response requires $c>12$. These statements concern different parts of parameter space.

The reduced ADM action includes the constraint $C[u]=\int\sqrt h\,u\,{}^{(3)}R$. Varying the spatial metric and integrating by parts at fixed smearings gives $\delta C/(\sqrt h\,\delta h_{ij})=u(Rh^{ij}/2-R^{ij})+D^iD^ju-h^{ij}\Delta u$. Its trace is $uR/2-2\Delta u$. The primary bracket with a uniform vacuum vanishes. The twice-nested bracket in the manuscript follows by contraction with the Hessian of the ADM kinetic term. On a compact flat periodic slice a spatially uniform smearing integrates the remaining Laplacian to zero. A periodic multiplier therefore cannot generate an arbitrary nonzero uniform source from this Laplacian. In particular the homogeneous lapse equation changes when a constant is added. The finite-wavenumber minor calculation uses nonzero isotropic momentum, a regular flat slice and the DeWitt trace coefficient one-half. The script also changes this coefficient and checks a curved metric with independent smearing functions. [Ganz and Lin](https://doi.org/10.1088/1361-6382/ac902e)

For the critical branch, the growth equation is $D''+(2+d\ln H/d\ln a)D'=(3/2)\Omega_m(a)\mu D$, with primes denoting logarithmic scale factor derivatives. Comparing the two metric potentials gives $\Sigma=(1+\mu)/2$ and $E_G=\Omega_{m0}\Sigma/f$ in the subhorizon thin-shell limit. The code forwards this to each catalog using the CMB source geometry and galaxy redshift distributions. The effective-redshift and positive-power-envelope checks use the same background. Survey fiducial geometry is distinct from each candidate's predicted geometry. The reported compression gives every retained band equal weight in the absence of signed survey response matrices with the digitized figure. The smooth transfer is used only for weighting positive spectra; scale-dependent transfer data would need an early-time Boltzmann model. The two density-compatibility ratios share tracers, microwave lensing and method. Multiplication does not give a joint Bayes factor. The original calibrated amplitudes and bin selection belong to the ACT/BOSS team. [Wenzl et al.](https://doi.org/10.1103/PhysRevD.111.043535) · [Reid et al.](https://doi.org/10.1093/mnras/stv2382) · [Eisenstein and Hu](https://doi.org/10.1086/305424)

For the suppressed branch, the code works in $s=\ln(L/\varphi)$ with $R=a\varphi$ and $\dot\varphi=-1/a$, normalizing $a_0=1$. The identity $\chi=\varphi(z)-\varphi(0)=(1+z)R(z)-R(0)$ assumes flat FLRW and photons following the metric light cone. The observed luminosity distance uses the measured prefactor $1+z_{\rm hel}$; $z_{\rm cmb}$ supplies the scale-factor redshift. At a fixed common observer the contrast is maximized by taking all low-redshift source radii to their upper bound and all high-redshift radii to their lower bound. For the stated redshifts and the derived excursion these extremal low source terms lie below every high term. Each pairwise log ratio decreases with observer radius. At the common lower observer bound the maximum is the mean of $5\log_{10}[1+\epsilon(1+2/z_l)]$ minus $5\log_{10}(1-\epsilon)$. The signed equal weights act on the full binned statistical and systematic covariance. All bins, weights, seeds, solvers and a separate shared-observer optimization are recorded. [Scolnic et al.](https://doi.org/10.3847/1538-4357/aab9bb)

The field equations impose a restriction on the amplitude during an expanding complete descent. A measured source or observer lying on an incomplete first transient need not satisfy that restriction. The dust ceiling applies to those histories beyond the moments of observation if an associated extremum is outside the sampled interval. An observed local contraction, curvature, nonminimal matter coupling, a change of the input vacuum or a different action would change the inference. The 1.249 GHz frequency describes a spatially homogeneous mode with freely chosen amplitude and phase. A stochastic gravitational-wave prediction would require a separate perturbation calculation.

## A narrow check of the paper linked during this study

Chandrasekaran's preprint studies quantization on null cones. In §4.4 we independently summed the displayed graviton-pair series at five area scales and compared it with its dilogarithm. The discrepancy with a finite sum of 200,000 modes obeys the analytic tail bound in each case. Lean also checks absolute convergence at every physical value of the scale, by taking the norm of the complex phase and comparing with the inverse-square series. The harmonic series arising in the termwise expansion diverges. In §5.3 the fixed-mass ensemble sums angular momenta. A logarithm in dimensionless area has coefficient 106/45, equivalent to 212/45 for a logarithm in length. The calculation uses an established one-loop graviton/ghost determinant. Neither numerical check reconstructs the phase space or the path integral. Appendix B holds the cosmological constant fixed. The preprint supplies no calibration, observational input or scale-selection evidence for the horizon or Octic hypotheses. [Paper §4.4](https://arxiv.org/html/2611.34924v1#S4.SS4) · [Paper §5.3](https://arxiv.org/html/2611.34924v1#S5.SS3) · [Sen's published comparison](https://doi.org/10.1007/JHEP04(2013)156)

The next theoretical test is the finite-history boundary-value problem. Determine whether a first transient can span all measured light paths with monotonically expanding scale factor, positive matter and an independently fixed vacuum. A closed bound on the redshift interval accessible to a transient would extend or refute the present exclusion. An external CMB-lensing and velocity comparison with the joint estimator response could then distinguish altered growth from altered distance calibration.
