# Finite six-point matching and the cosmological constant in group field theory

*The Neutral Sextic Condensate Model · Imagined Cosmos Research Project · 28 November 2026*

## Abstract

We test whether a quantum-gravity condensate with an oriented quintic interaction can predict the amplitude of a cosmological constant. In a regulated group field theory calculation, the leading connected contraction of a quintic vertex with its conjugate generates a neutral six-point interaction. In a local, homogeneous single-mode projection with a scalar clock, its finite coefficient $c_6$ yields a constant contribution to the late-time Friedmann equation. Two effective actions with coefficients $c_6$ and $2c_6$ have identical lower-order matching and initial data but give $G\Lambda_2=2G\Lambda_1$. The construction identifies the renormalized six-point coefficient as an independent input at this order. We verify the nonzero projection in a finite-spin block and check the matching construction independently with exact arithmetic and Lean. A predictive microscopic model would need to fix the physical six-point coefficient through a Lorentzian continuum limit or an independent matching condition. In a fully quantized two-coordinate reduction, the same two excitation gaps admit a 73-fold change in the sixth-order coefficient. A spectral sum fixes the coupling magnitude when an independent timelike moment is supplied. A compact BF benchmark with a scalar clock gives a regulator-independent static coefficient. Its quadratic vacuum and its static approximation both fail on the large-amplitude history. With a canonical scalar clock, the exclusion persists when volume contains fixed positive quadratic spectator terms. The public DESI DR2 distances also exclude extrapolating the benchmark's fixed power law through the measured interval. For the separate effective Octic expansion hypothesis, a second coefficient in a rival gravity law changes a 5.15% high-redshift log-growth gap to −1.11%. The fit exceeds our tighter gravity allowance. Growth and geometry in the current SDSS compression have insufficient precision to resolve these predictions. A calibrated metric gravity rival predicts a two-scale velocity-growth ratio of 0.942 at redshift two. A leading tracer velocity response can erase the split from unity. The surviving three-wavelength curvature is 0.64%, and released galaxy multipoles separate the hardened templates by 0.0026 standard deviations. Light deflection gives a distinct target of 0.9863 versus unity. Even an ideal full-sky shape measurement restricted to the tested linear modes gives 1.57 standard deviations. Overlapping KiDS, BOSS and 2dFLenS measurements lose this shape after velocity calibration is freed. For a specified quarter-sky survey we derive the signed tracer-velocity measurement needed to restore three-standard-deviation sensitivity and compare that requirement with published halo bands. A direct test in two matched-phase simulations misses the required accuracy. Disjoint sampling of their fiducial matter field and host catalogue identifies tracer sampling as the larger sensitivity. New simulation epochs demonstrate why velocity calibration needs measurements before and after a proposed high-redshift change.

## Contents

- [Introduction](#introduction)
- [Model and observables](#model-and-observables)
- [Finite matching and the scale obstruction](#finite-matching-and-the-scale-obstruction)
- [Verification and reproducibility](#verification-and-reproducibility)
- [Discussion](#discussion)
- [References](#references)
- [Archived studies](#archived-studies)
  - [Verification white paper](#verification-white-paper)
  - [Theory census and elimination](#theory-census-and-elimination)
  - [Verification and census addendum](#verification-and-census-addendum)
  - [Running Vacuum Model reproduction](#running-vacuum-model-reproduction)
  - [DESI DR2 update](#desi-dr2-update)
  - [Exact-background DESI DR2 fit](#exact-background-desi-dr2-fit)
  - [Euclid preregistration](#euclid-preregistration)
  - [Bound Dark Energy](#bound-dark-energy)
  - [Causal six-point clock response](#causal-six-point-clock-response)
  - [Dynamical spectator feedback](#dynamical-spectator-feedback)
  - [Spectator volume and the present-data distance test](#spectator-volume-and-the-present-data-distance-test)
  - [Planck spectra and galaxy shear](#planck-spectra-and-galaxy-shear)
  - [The acceleration scale with scalar rods](#the-acceleration-scale-with-scalar-rods)
  - [Causal sectors and Lorentzian six-point matching](#causal-sectors-and-lorentzian-six-point-matching)
  - [Coupled Lorentzian condensates and Gaussian stability](#coupled-lorentzian-condensates-and-gaussian-stability)
  - [Real-time quantum evolution](#real-time-quantum-evolution)
  - [The conserved-current metric and late-time expansion](#the-conserved-current-metric-and-late-time-expansion)
  - [The conservative sextic equation of state](#the-conservative-sextic-equation-of-state)
  - [High-spin volume and the limits of the free energy bound](#high-spin-volume-and-the-limits-of-the-free-energy-bound)
  - [Scalar-clock unitarity and sustained acceleration](#scalar-clock-unitarity-and-sustained-acceleration)
  - [Noncanonical clocks and the stability of spatial reference fields](#noncanonical-clocks-and-the-stability-of-spatial-reference-fields)
  - [Quantum evolution and volume at the scalar-clock endpoint](#quantum-evolution-and-volume-at-the-scalar-clock-endpoint)
  - [Finite-resolution quantum clocks and large-volume conditioning](#finite-resolution-quantum-clocks-and-large-volume-conditioning)
  - [What the quantum bounce fixes about the acceleration scale](#what-the-quantum-bounce-fixes-about-the-acceleration-scale)
  - [Testing a finite accelerating phase with supernova distances](#testing-a-finite-accelerating-phase-with-supernova-distances)
  - [The growth of higher interactions in the weak bare-coupling limit](#the-growth-of-higher-interactions-in-the-weak-bare-coupling-limit)
  - [Galaxy growth for a canonical scalar with the octic background](#galaxy-growth-for-a-canonical-scalar-with-the-octic-background)
  - [A quantum spectator test of the higher-interaction limit](#a-quantum-spectator-test-of-the-higher-interaction-limit)
  - [Spectral calibration of a quantum geometric interaction](#spectral-calibration-of-a-quantum-geometric-interaction)
  - [Null-cone amplitudes and a curvature measurement with a clock](#null-cone-amplitudes-and-a-curvature-measurement-with-a-clock)
  - [Which fluctuations determine the quintic interaction?](#which-fluctuations-determine-the-quintic-interaction)
  - [Choosing experiments that distinguish dark-energy models](#choosing-experiments-that-distinguish-dark-energy-models)
  - [What released distances can predict about a missing redshift](#what-released-distances-can-predict-about-a-missing-redshift)
  - [A gravity law that ties galaxy motions to light](#a-gravity-law-that-ties-galaxy-motions-to-light)
  - [Can light break the velocity degeneracy?](#can-light-break-the-velocity-degeneracy)
  - [When do light and galaxy motions measure the same gravity?](#when-do-light-and-galaxy-motions-measure-the-same-gravity)
  - [How accurately do haloes trace the matter velocity?](#how-accurately-do-haloes-trace-the-matter-velocity)
  - [Which redshifts distinguish an evolving velocity bias?](#which-redshifts-distinguish-an-evolving-velocity-bias)
  - [Can a large volume supply the required velocity field?](#can-a-large-volume-supply-the-required-velocity-field)
  - [Can staggered sampling separate overlapping velocity modes?](#can-staggered-sampling-separate-overlapping-velocity-modes)
  - [Can particles and halos share the short-wavelength velocity field?](#can-particles-and-halos-share-the-short-wavelength-velocity-field)
  - [Do shorter waves or the crop boundary dominate the velocity error?](#do-shorter-waves-or-the-crop-boundary-dominate-the-velocity-error)
  - [Can halo sampling explain the redshift-two velocity error?](#can-halo-sampling-explain-the-redshift-two-velocity-error)
  - [Can two views of a moving clock distinguish the universes?](#can-two-views-of-a-moving-clock-distinguish-the-universes)
  - [Can a different observer break the dark-energy tie?](#can-a-different-observer-break-the-dark-energy-tie)
  - [Can the strong interaction set the acceleration scale?](#can-the-strong-interaction-set-the-acceleration-scale)
  - [Can early inflation set the late acceleration?](#can-early-inflation-set-the-late-acceleration)
  - [Can the past light cone set the acceleration?](#can-the-past-light-cone-set-the-acceleration)
  - [Which matter action does the sky permit?](#which-matter-action-does-the-sky-permit)
  - [What fixes the light-cone boundary term?](#what-fixes-the-light-cone-boundary-term)
  - [What does one proton fix?](#what-does-one-proton-fix)
  - [Can cold matter reverse the sign?](#can-cold-matter-reverse-the-sign)
  - [How many universes have the same bounce?](#how-many-universes-have-the-same-bounce)
  - [What can a freely propagating wave tell us?](#what-can-a-freely-propagating-wave-tell-us)
  - [Can a particle clock determine whether we accelerate today?](#can-a-particle-clock-determine-whether-we-accelerate-today)
  - [Can every region change acceleration at the same time?](#can-every-region-change-acceleration-at-the-same-time)
  - [What can the Octic pressure law support?](#what-can-the-octic-pressure-law-support)
  - [Can the same microscopic motion give opposite cosmic tides?](#can-the-same-microscopic-motion-give-opposite-cosmic-tides)
  - [Can quantum geometry supply the missing vacuum scale?](#can-quantum-geometry-supply-the-missing-vacuum-scale)
  - [Can a field inside spacetime detect its global shape?](#can-a-field-inside-spacetime-detect-its-global-shape)
  - [Can curvature absorb a change in vacuum energy?](#can-curvature-absorb-a-change-in-vacuum-energy)
  - [Can a laboratory length predict cosmic acceleration?](#can-a-laboratory-length-predict-cosmic-acceleration)
  - [Can a horizon absorb a constant vacuum energy?](#can-a-horizon-absorb-a-constant-vacuum-energy)
  - [What survives a change in vacuum energy?](#what-survives-a-change-in-vacuum-energy)
  - [How many different universes does a flux count describe?](#how-many-different-universes-does-a-flux-count-describe)
  - [Where are we between the quantum and cosmic scales?](#where-are-we-between-the-quantum-and-cosmic-scales)
  - [When does a small QCD correction become cosmologically large?](#when-does-a-small-qcd-correction-become-cosmologically-large)
  - [How hot could a smooth cosmic bounce have been?](#how-hot-could-a-smooth-cosmic-bounce-have-been)
  - [Can a massive quantum field select the cosmic acceleration?](#can-a-massive-quantum-field-select-the-cosmic-acceleration)
  - [Does the quantum vacuum survive a change in curvature?](#does-the-quantum-vacuum-survive-a-change-in-curvature)
  - [Can the accelerating vacuum itself be healthy?](#can-the-accelerating-vacuum-itself-be-healthy)
  - [How far can a light signal ever travel?](#how-far-can-a-light-signal-ever-travel)
  - [Can relic neutrinos supply the energy of acceleration?](#can-relic-neutrinos-supply-the-energy-of-acceleration)
  - [Does a neutrino phase fix the energy of the vacuum?](#does-a-neutrino-phase-fix-the-energy-of-the-vacuum)
  - [What do laboratory masses determine about vacuum energy?](#what-do-laboratory-masses-determine-about-vacuum-energy)
  - [Can the compact vacuum decay?](#can-the-compact-vacuum-decay)
  - [Does a second light cone fix the vacuum energy?](#does-a-second-light-cone-fix-the-vacuum-energy)
  - [Can measured particles select a smooth compact universe?](#can-measured-particles-select-a-smooth-compact-universe)
  - [Can a stable vacuum hide a change in its energy?](#can-a-stable-vacuum-hide-a-change-in-its-energy)
  - [How much vacuum energy can a rolling clock hide?](#how-much-vacuum-energy-can-a-rolling-clock-hide)
  - [Can a rolling vacuum impersonate matter?](#can-a-rolling-vacuum-impersonate-matter)
  - [Where do the two distance histories part company?](#where-do-the-two-distance-histories-part-company)
  - [Which clock did the primordial universe start?](#which-clock-did-the-primordial-universe-start)
  - [How much can the initial sky conceal?](#how-much-can-the-initial-sky-conceal)
  - [Can the rolling field follow matter into a galaxy?](#can-the-rolling-field-follow-matter-into-a-galaxy)
  - [Can a self-tuning clock propagate in a curved universe?](#can-a-self-tuning-clock-propagate-in-a-curved-universe)
  - [Can a rolling clock live inside a bound structure?](#can-a-rolling-clock-live-inside-a-bound-structure)
  - [Can an accelerating universe hide its future?](#can-an-accelerating-universe-hide-its-future)
  - [Can a local action give the cosmic horizon its scale?](#can-a-local-action-give-the-cosmic-horizon-its-scale)
  - [Can a rapidly oscillating horizon hide a constant vacuum energy?](#can-a-rapidly-oscillating-horizon-hide-a-constant-vacuum-energy)
  - [Can the first excursion of a cosmic horizon evade the distance test?](#can-the-first-excursion-of-a-cosmic-horizon-evade-the-distance-test)
  - [Can a cosmic horizon hide an additive vacuum shift?](#can-a-cosmic-horizon-hide-an-additive-vacuum-shift)
  - [Can one falling clock weigh the vacuum?](#can-one-falling-clock-weigh-the-vacuum)
  - [Does knowing the matter let one clock fix the vacuum?](#does-knowing-the-matter-let-one-clock-fix-the-vacuum)
  - [Does a fifth clock derivative choose between the two vacua?](#does-a-fifth-clock-derivative-choose-between-the-two-vacua)
  - [Can the horizon model predict the acceleration scale at all?](#can-the-horizon-model-predict-the-acceleration-scale-at-all)
  - [Can a formula in electron constants name the vacuum density?](#can-a-formula-in-electron-constants-name-the-vacuum-density)
  - [What leftover does sequestering force?](#what-leftover-does-sequestering-force)
  - [Does the complete sequestering universe accelerate?](#does-the-complete-sequestering-universe-accelerate)
  - [Does friction on granular spacetime give the observed dark energy?](#does-friction-on-granular-spacetime-give-the-observed-dark-energy)
  - [Does a variation of the Planck mass give the fraction of dark energy?](#does-a-variation-of-the-planck-mass-give-the-fraction-of-dark-energy)
  - [Does a causal boundary give the fraction of dark energy?](#does-a-causal-boundary-give-the-fraction-of-dark-energy)
  - [Does a boundary condition at the observer give the fraction of dark energy?](#does-a-boundary-condition-at-the-observer-give-the-fraction-of-dark-energy)
  - [Does a causal variation of the cosmological constant predict the measured curvature?](#does-a-causal-variation-of-the-cosmological-constant-predict-the-measured-curvature)
  - [Does nonlocal gravity with the expansion history built in fit the growth of structure?](#does-nonlocal-gravity-with-the-expansion-history-built-in-fit-the-growth-of-structure)
  - [Does nonlocal gravity bend light as much as the measurements allow?](#does-nonlocal-gravity-bend-light-as-much-as-the-measurements-allow)
  - [Does the proposed screening of nonlocal gravity work in the solar system?](#does-the-proposed-screening-of-nonlocal-gravity-work-in-the-solar-system)
  - [Is the observed vacuum energy typical under the Causal Entropic Principle?](#is-the-observed-vacuum-energy-typical-under-the-causal-entropic-principle)

## Introduction

The late-time Friedmann equation contains a term that is consistent with constant vacuum energy. In units with $\hbar=c=1$, the cosmological constant $\Lambda$ sets $\rho_\Lambda=\Lambda/(8\pi G)$, where $G$ is Newton's constant. The project's reference cosmology gives $\rho_\Lambda^{1/4}\simeq 2.24\,\mathrm{meV}$. Explaining that value requires a rule that selects a small, positive $G\Lambda$ from independently determined inputs and controls the effects of quantum corrections.

Group field theory offers a framework in which homogeneous expansion emerges from condensates of quantum geometry. Oriti, Sindoni and Wilson-Ewing [1] recovered Friedmann dynamics in a scalar-clock construction. Marchetti, Ladstätter and Oriti [2] showed how effective interactions can drive accelerated expansion. Calcinari et al. [3] obtained a cosmological-constant term from a sextic interaction in a single-mode model with Gaussian closure and used the observed dark-sector ratio to constrain combinations of microscopic inputs.

Here we trace the neutral sextic term to an oriented quintic vertex and its conjugate. We then ask whether lower-order matching fixes the amplitude of that induced term. **Neutral Sextic Condensate Model** is our working name for this candidate in the group field theory family. The [working theory census](../verification/THEORY-CENSUS.md#neutral-sextic-condensate-model) records its status and the evidence needed to advance it.

## Model and observables

Let $P$ be the homogeneous quintic vertex with coupling $g$, and include its conjugate with coupling $\bar g$. The regulated calculation uses an orthonormal gauge-invariant mode basis, one normalized external condensate mode, and cross propagators between opposite charges. Expand about the symmetric background using the complex mode amplitude $z$. The discrete transformation $z\mapsto e^{2\pi i/5}z$ requires a degree-six monomial $z^p\bar z^q$ to have $p-q$ divisible by five. Since $p+q=6$, this leaves $p=q=3$. The resulting term preserves the phase symmetry of the single-mode dynamics.

The second connected Euclidean cumulant at order $|g|^2$ contains two cross contractions. In the one-component normalization $P(\phi)=\phi^5$, selecting two internal legs at each vertex gives the factor $2\binom{5}{2}^2=200$. In the finite-spin calculation, these combinatorial factors are carried by a tensor built from the two oriented vertices and the regulated propagators. Before projecting to zero external clock frequency, the induced interaction is bilocal in the clock. The local term represents a leading derivative expansion. [Contraction and finite-spin calculation](../verification/GFT-SEXTIC-MATCHING.md#the-two-vertex-projection)

For the local Lorentzian projection, write the condensate amplitude as $\sigma=R e^{i\theta}$ and set $V=vR^2$, with $v>0$ the volume per quantum in the selected mode. Use a massless scalar clock $\chi$ with conserved momentum $\pi_\chi\ne 0$ and $\dot\chi=\pi_\chi/V$. A prime denotes a derivative with respect to $\chi$. With kinetic normalization $Z_L>0$ and a real, renormalized neutral coefficient $c_6$, the mode equation is

$$
\sigma''=E^2\sigma+\frac{3c_6}{Z_L}|\sigma|^4\sigma.
$$

The phase charge $Q=R^2\theta'$ is conserved.

The radial equation integrates to
$$
R'^2=E^2R^2+\frac{c_6}{Z_L}R^6+C-\frac{Q^2}{R^2},
$$
where $C$ is fixed by the initial data. Substituting $H=2\dot\chi R'/(3R)$ gives terms proportional to $V^{-2}$, $V^0$, $V^{-3}$ and $V^{-4}$, respectively. The $V^{-2}$ term is the contribution of the massless scalar clock.

The scalar-clock contribution matches the homogeneous general-relativistic Friedmann equation at $E^2=3\pi G$. The remaining constant term in $H^2$ is $\Lambda_\infty/3$, with

$$
\Lambda_\infty=\frac{4\pi_\chi^2}{3v^2 Z_L}c_6.
$$

Positive $c_6$ gives positive asymptotic curvature in the expanding branch of this truncation. The Lorentzian expression treats $c_6$ as a matched physical coefficient. The sign of the regulated Euclidean graph alone does not determine its value.

## Finite matching and the scale obstruction

Hold fixed $G$, $Z_L$, $v$, $\pi_\chi$, the effective quintic data, and the initial values of $R$, $R'$ and $Q$. A finite local contribution proportional to $|\sigma|^6$ preserves the symmetry and has zero derivatives through order five at the symmetric background. Consequently two effective actions can satisfy the same lower-order matching while having different physical six-point coefficients. At this order any lower-order subtractions needed to keep the effective conditions fixed are part of the matching.

For positive $c_6$ the resulting logarithmic response at fixed matched inputs is exactly $\partial\ln(G\Lambda_\infty)/\partial\ln c_6=1$. Choosing $c_6$ and $2c_6$ keeps the initial expansion rate equal and doubles the asymptotic curvature. The integration constant adjusts to the same initial conditions in each case. These are two choices of physical six-point data within the effective description. A change of subtraction convention at fixed physical data leaves the curvature invariant.

![The two matched expanding backgrounds start at the same Hubble rate and tend to different positive limits as the volume increases.](figures/neutral-sextic-matching.png)

**Figure 1.** Exact homogeneous backgrounds for an illustrative pair of matched effective actions. The horizontal axis is the volume relative to its initial value ($V/V_i$) and the vertical axis is the squared Hubble rate relative to its common initial value ($H^2/H_i^2$). In these units the fixed scalar-clock coefficient is 0.60, the fixed phase-charge coefficient has magnitude 0.05, and the two constant terms are 0.20 and 0.40. The integration constant enforces the shared initial rate. The curves are an analytic control with dimensionless illustrative inputs. [Figure source](figures/neutral_sextic_matching.py) Interactive 3D replay (`public/condensate-expansion-3d.html`; `scripts/fetch_data.py films`)

## Verification and reproducibility

| Verification control | Result |
| --- | ---: |
| One-component Wick multiplicity | 200 |
| Spin-$1/2$ SU(2) BF assignments | 32 |
| Squared norm of the projected block | $13/8$ |
| Cutoff-frequency integrals | 27 |
| Matched examples | 16 |
| Lean checks with kernel replay | 8 |

The benchmark implementation contracts the finite-spin tensor and verifies the lower-order derivatives independently of the matched cosmological branches. The proofs check the stated identities. The comparison leaves the microscopic continuum limit, contributions from retained modes and derivative operators, and the theory's full radiative and dynamical stability open. The [technical note and reproduction command](../verification/GFT-SEXTIC-MATCHING.md#reproduction) link the numerical and formal artifacts, and the [verification guide](../verification/README.md) documents the wider execution environment.

## Discussion

The neutral interaction gives a concrete route from a regulated group field theory calculation to a term with the background behavior of a cosmological constant. The matching result limits its predictive content. A strictly pure quintic action with a specified finite regulator supplies a definite graph once the microscopic inputs are fixed. The decisive theoretical test is whether a Lorentzian continuum construction or an independently constrained physical six-point observable fixes the finite coefficient under the same lower-order conditions. A surviving solution would also need a stability argument and an observational prediction beyond the homogeneous constant term.

In a confining two-sector reduction, an independently normalized spectrum and timelike moment determine the mixed coupling. The full static potential has quadratic asymptotes. In the published Barrett–Crane mean-field action, a common rescaling leaves the Gaussian response unchanged. A normalized mixed cubic vertex supplies the missing scale in the quintic truncation, and a quartic vertex tests that truncation. Higher terms can invalidate the inverse. A cosmological prediction requires independent physical matching of these operators. The archived null-cone comparison is historical background. [Spectral calibration](#spectral-calibration-of-a-quantum-geometric-interaction) · [Mixed fluctuations](#which-fluctuations-determine-the-quintic-interaction)

A compact follow-up retains both admitted internal spins and treats the growing condensate as an external coordinate. Two clock regulators give the same local result, $c_6/|g|^2=37/1024$ for the stated gaps. The stable Gaussian spectator vacuum ends at a finite amplitude. The bare retarded response also stays bounded on the local asymptotic history for which the static source diverges. These are restrictions on the homogeneous interpretation within this benchmark. [Causal clock response](#causal-six-point-clock-response)

Evolving the compact condensate and its spectator covariances together carries the calculation through the first instability. The three tested histories accelerate at late sampled radii with a decreasing Hubble rate. An analytic bound excludes a positive constant rate in the finite quadratic closure with the fixed proper-time dictionary. [Dynamical spectator feedback](#dynamical-spectator-feedback)

Including spectator position and momentum variances in the physical volume preserves the finite-closure exclusion of a positive Hubble limit, under a conserved canonical scalar clock. A separate distance analysis rejects applying the benchmark $a(t)\propto t^{4/3}$ through the DESI DR2 redshift range. Its power-law phase would need a derived onset and a prediction independent of the distance fit. [Spectator volume and distance evidence](#spectator-volume-and-the-present-data-distance-test)

A matched comparison of flat $\Lambda$CDM and evolving $w_0,w_a$ uses full Planck primary spectra, DESI DR2 and public supernovae. The companion study measures the effect of galaxy shear and the Planck lensing reconstruction on the same likelihood. [Full Planck and shear](#planck-spectra-and-galaxy-shear)

With one clock and three Gaussian scalar rods, the compact BF spectator loop acquires a logarithmic divergence at fixed lower-order couplings. Subtraction fixes the running and the frequency dependence relative to zero frequency. The finite zero-frequency matching value remains independent. Correct normalization of the homogeneous cell cancels its coordinate volume from the conditional curvature. [Scalar-rod calculation](#the-acceleration-scale-with-scalar-rods)

In the published two-vertex Lorentzian Barrett–Crane action with CDT-like vertices, each bare vertex carries at most one spacelike tetrahedron. The pure spacelike six-point projection vanishes at one loop. The first graph allowed by the causal labels uses six vertices and seven loops. The mixed-sector terms start at fourth power in the timelike amplitude. The full Lorentzian kernel, renormalized amplitude and physical clock state would be needed for an absolute scale. [Causal-sector test](#causal-sectors-and-lorentzian-six-point-matching)

In the clock-local two-mode Barrett–Crane projection, the bare mixed quintic dynamics exclude a Hubble rate bounded above and away from zero at late proper time, including histories with fast timelike growth. An attracting local mixed sextic solution can give constant expansion. The generating two-mode Gaussian loses positivity at a finite radius along every mixed direction with nonzero $(4,1)$ coupling. [Coupled dynamics](#coupled-lorentzian-condensates-and-gaussian-stability)

Real-time two-mode quantum trajectories cross the Gaussian threshold with nonzero excess kurtosis. Two confining completions agree near the threshold and give distinct later proper-time volumes. For a canonical scalar clock and quadratic volume, a lower-bounded potential gives a general proper-time growth bound incompatible with indefinitely sustained acceleration. A separate attractive quintic ray has distinct self-adjoint wall-removal limits. [Real-time evolution](#real-time-quantum-evolution)

With homogeneous canonical fields and a metric reconstructed from the conserved translation currents, a regular local potential excludes a future event horizon. The attractive quintic and sextic give decelerating late-time power laws. The one-dimensional inverse-quartic potential required for a positive constant Hubble limit has no lower quantum energy bound. A simple Gaussian eigenvalue zero supplies a weaker singularity. [Conserved-current reconstruction](#the-conserved-current-metric-and-late-time-expansion)

The [conservative sextic](#the-conservative-sextic-equation-of-state) bounds the equation of state. [Scalar-clock unitarity](#scalar-clock-unitarity-and-sustained-acceleration) bounds late-time volume concentration. The Running Vacuum Model illustrates why background agreement can coexist with a free present-day density. Bound Dark Energy yields a conditional central value of $1.676\,\mathrm{meV}$ for the fourth root of the present scalar density, with $1.089$–$2.585\,\mathrm{meV}$ across its published theory endpoints. Its microscopic conformal-regime question remains open, and the thermal model's extra radiation can be tested using primordial abundances. The Euclid chapter records the distinct preregistered test and its timestamp. The current study contains no new held-out survey fit. [Running vacuum study](#verification-white-paper) · [Bound Dark Energy study](#bound-dark-energy) · [Euclid timestamp record](../prereg/euclid-dr1-v0.stamp.md)

Withholding each public DESI distance slice gives a prior-sensitive comparison of constant and rising past dark density. An independent relative growth measurement at redshift 0.35 is the most informative of six candidates under the specified gravity model. [Distance prediction and growth forecast](#what-released-distances-can-predict-about-a-missing-redshift)

The experiment-design comparison uses forecast distributions and full public covariance blocks to select between proposed measurements. For the two specified expansion histories the combined galaxy distances and growth give the most information at equal cost in all five calibration scenarios. The microscopic study separately reports which observables distinguish its exact controls. [Choosing experiments](#choosing-experiments-that-distinguish-dark-energy-models)

A rival proposal relates the vacuum to the matter action on our past light cone. Projecting onto one proton fixes the ordinary propagation phase in units of its whole rest mass. A clock-dependent final preparation can change the cosmological coefficient. With the ordinary phase and a nonnegative cold matter response, neither of the two tested action prescriptions accommodates any of the 4,688 retained Planck plus legacy BAO geometry draws. Allowing a freely specified boundary phase restores freedom in the acceleration scale. [Proton phase and cosmological geometry](#what-does-one-proton-fix)

A controlled test of the cold component sharpens the causal rival. Collisionless matter with fixed positive occupations has a nonnegative light-cone response under an increasing scale-factor variation. A coherent field can reverse the sign for a fraction of an oscillation. The reversal disappears in every benchmark integrated to the present. An exact number-state calculation reproduces the distinction. The response therefore depends on which phase is selected and for how long. A physical rule that selects that phase independently of the cosmic acceleration is still missing. [Cold matter and the duration of the measurement](#can-cold-matter-reverse-the-sign)

Resolving the volume into regions exposes a second ambiguity in the Octic curvature inverse. Distinct local interactions can give exactly the same two aggregate curvature measurements at fixed initial states. A covariance of regional bounce acceleration with scalar-clock calibration supplies a sign test, and a fourth proper-time derivative of curvature separates an exact pair of rivals. [Regional bounce dynamics](#how-many-universes-have-the-same-bounce)

Four-epoch tensor strain can recover the combination $H^2/c_T^2$ in a controlled propagation experiment. A second expansion history with different wave speed and kinetic normalization reproduces the complete wave signal. Independent matter clocks or microscopic predictions for propagation determine whether the histories can be distinguished. [What can a freely propagating wave tell us?](#what-can-a-freely-propagating-wave-tell-us)

Two canonical scalar histories can give exactly the same photon distance, massive-particle phase and endpoint expansion rates while having opposite acceleration today. A second family passes arbitrarily close to the flat cosmological-constant distance curve by shortening the duration of a scalar transition. Its reconstructed potential curvature quantifies the physical cost. [Matter clocks and the sign of acceleration](#can-a-particle-clock-determine-whether-we-accelerate-today)

Perturbations put the assumption of a simultaneous late transition at risk. A stable relative clock can make local pressure and acceleration differ across large regions. We compare the size of that effect with what can reach our past light cone. [Local clocks and the observer](#can-every-region-change-acceleration-at-the-same-time)

The Octic pressure law excludes an isentropic fluid and permits scalar fields with identical expansion and different clustering. Microwave lensing and low-redshift velocities quantify the precision needed to distinguish them. [Octic pressure and clustering](#what-can-the-octic-pressure-law-support)

A conserved current can reproduce the same local ruler and expansion rate while yielding opposite cosmic tides. A neutron-star merger and a binary pulsar test how a wave can propagate on this reconstructed geometry. [Current, physical tides and the light cone](#can-the-same-microscopic-motion-give-opposite-cosmic-tides)

Two lattice formulations yield a test of the absolute vacuum term. Supernova distances reject the low-curvature zero-intercept example. [Quantum geometry and the missing vacuum scale](#can-quantum-geometry-supply-the-missing-vacuum-scale)

A scalar distinguishes locally matched four-dimensional geometries. Near a black hole a calculable vacuum trace grows with curvature. [Matter, horizons and the absolute vacuum](#can-a-field-inside-spacetime-detect-its-global-shape)

The response to a constant matter vacuum shift is bounded by homogeneous stability in a broad class of scalar gravity actions. [Vacuum response and horizon clocks](#can-curvature-absorb-a-change-in-vacuum-energy)

Supernovae test the particle-horizon midpoint rule. The mass of a compact dimension tests two independent vacuum contributions. [Laboratory lengths and cosmic acceleration](#can-a-laboratory-length-predict-cosmic-acceleration)

Measured matter and the future null integral independently test the fixed horizon law. [Matter inventory and a vacuum-shift theorem](#can-a-horizon-absorb-a-constant-vacuum-energy)

Two flux constraints distinguish vacuum stability from a prediction of curvature. Supernovae test how a given curvature appears to nearby observers. [Fixed fluxes and the angular sky](#what-survives-a-change-in-vacuum-energy)

The number of distinct vacuum densities bounds the ability of a flux spectrum to absorb independent energy shifts. [Quantum states and observable curvature](#how-many-different-universes-does-a-flux-count-describe)

Five microscopic charge lattices and a cyclic QCD axion test whether particle phases predict an absolute vacuum density. [Microscopic phases and cosmic acceleration](#where-are-we-between-the-quantum-and-cosmic-scales)

The first physical correction tests the replicated QCD energy scale, and an observed high-redshift galaxy tests a closed cyclic spacetime. [The microscopic correction and the sky test](#when-does-a-small-qcd-correction-become-cosmologically-large)

Geometric maser distances bound a hot bounce, and exact quantum entropies test a proposed law for the cosmic scale. [A hot bounce and the entropy of a closed universe](#how-hot-could-a-smooth-cosmic-bounce-have-been)

A free quantum scalar and a prepared classical field give distinct tests of how spacetime responds to a constant source. [The massive field and the stability of vacuum compensation](#can-a-massive-quantum-field-select-the-cosmic-acceleration)

## References

1. D. Oriti, L. Sindoni and E. Wilson-Ewing, *Emergent Friedmann dynamics with a quantum bounce from quantum gravity condensates* (2016). [arXiv:1602.05881](https://arxiv.org/abs/1602.05881).
2. L. Marchetti, T. R. Ladstätter and D. Oriti, *Cosmic Acceleration from Quantum Gravity: Emergent Inflation and Dynamical Dark Energy* (2025). [arXiv:2512.11712](https://arxiv.org/abs/2512.11712).
3. A. Calcinari, F. Greco, D. Oriti and P. Pellecchia, *Emergent dark sector in group field theory cosmology* (2026). [arXiv:2609.04328](https://arxiv.org/abs/2609.04328).

## Archived studies

The November 25 null-cone preprint is retained as historical background. The dark-energy evidence and the independent matching calculation use the sources identified in the main article.

The following chapters retain the full texts and dated results from the earlier papers, addendum, and companion notes. Their headings and links are adapted to the manuscript.

---

## Verification white paper

*Machine-verification draft dated 24 November 2026.* Source: whitepaper-verification-20261124.md · SHA-256 `f299a13babc611bda0ee5f249e60f0cbd1470d9259188f8c522a5c9f826bb358`.

### Imagined Cosmos — Verification White Paper (draft, 2026-11-24)

**Scope.** Machine verification of the accumulated Imagined Cosmos research at draft
private record enterprise#3407, head 7b1ad01d04025ef49347181a8f423eae539ab78c (stacked on #2519/#2518, history #2392),
using the Alpöge workflow: fixed independent challenge, Lean 4 kernel, Comparator, axiom audit, independent
kernel replay (nanoda; --paranoid = all bundled kernels), alongside a pinned empirical replay.
**No discovery is claimed.** This paper certifies what is proved, what fails, and what remains open.

#### Toolchain (all pinned, digest-checked on the guest)

Lean 4.36.0 (commit 611c117b), Mathlib v4.36.0 (fc4f59e5), CLASS v3.4.3 (1542f2c9) with the g-scale patch,
CAMB 2.0.5, Cobaya 3.6.2, Planck native data v1, DESI DR2 raw inputs fetched from CobayaSampler/bao_data
bb0c1c90 and sn_data 61d96434 (10/10 SHA-256 match). Run on GAL Cloud guest gal-cosmos-dev
(0848039d, 4 vCPU/8 GiB, Ubuntu 24.04, bubblewrap sandbox after AppArmor userns fix).

#### Results (44 claims: 32 pass, 9 fail, 2 unreproduced, 1 pending — results3/verdicts.json sha256 50189957b8f1283deee0b88fb23ca8e75bdbb22cc12437757c6540110fa953e7, VERDICTS.md sha256 2cb39d11280498442e090725300e9ff9050f7bf3ca49fdcbc89a28abdf22e966)

- **Background theorems: all accepted, including --paranoid.** LCDM limit, Friedmann constraint, RVM≡ΛCDM
  effective matter (pointwise and as functions), general-species twin, distance degeneracy, ν unidentified
  by distances, wₐ limit/sign/closed form. Exact statement matching; axioms limited to propext, Quot.sound,
  Classical.choice.
- **Negative controls: all pass.** Sign-flipped effective matter and the historical wₐ sign are rejected
  against the canonical challenge and accepted against their own paired challenges — the rejections are
  attributable to the sign, not to tooling. sorry and smuggled-axiom proofs are rejected as axiom violations
  (`Illegal axiom detected: 'sorryAx'`, `'ImaginedCosmos.cheat'`). Definition swap rejected.
- **Cosmological-constant theorems: not judged (challenge build defect).** ChallengeCC.lean:42 (`accel3`,
  κ/2 division) lacks `noncomputable`, so the canonical challenge module does not compile to code under
  Lean 4.36. All 9 CC claims + CC paranoid therefore fail with reason `build`. The candidate SolutionCC
  defect of the same kind was repaired; the challenge repair requires a re-frozen challenge commit and is
  recorded as the first follow-up, not silently edited (the challenge is canonical).
- **Empirical replay: reproduced.** DESI second implementation (CAMB, independent likelihoods) on the 10
  pinned raw files; inputs pinned 10/10; evals 12/23/40 unchanged and passing; theorem-data link; CLASS+HyRec
  cross-check; Planck evaluate. Planck profile: unreproduced (BOBYQA minimisation failed at ν=0 and ν=0.02
  in this environment). Fixture regeneration: 3/6 byte-identical; the three supernova fixtures differ in
  bytes (recorded, not hidden). Euclid stamp: pending (OpenTimestamps calendars), as before.
- **What the proved theorems mean.** The running-vacuum background is exactly ΛCDM with rescaled densities
  at late times; its correction vanishes at H=H₀ and today's vacuum density is a free input
  (CC-RVM-TODAY-FREE / NO-MECHANISM pattern — stated here from the background+CC theorem statements; the CC
  judgments themselves await the challenge repair). The project is **not** a solution to dark energy or the
  cosmological constant problem; the CC requirements stand at mechanism FAILED, radiative stability FAILED
  (under assumption A1), ν-stability and A1 scheme-dependence UNTESTED, discriminating observable PARTIAL
  (early G_eff = G/(1−ν)).

#### Verifier defects found by exercising the run (all fixed, regression-tested)

1. Report provenance: verdicts were revalidated only against claims.json; changed adapters/proofs left old
   PASS standing. Verdicts now bind full adapter + source identities (incl. candidate Lean modules); any
   change marks the verdict stale (report exit 1). Proven live: changing the adapter after this fix made the
   report stale, exactly as designed.
2. VM runner exit: A=1 B=1 C=1 with 17 errors still exited 0. Streams now isolate outputs, preserve the
   worst per-stream exit, merge once, and exit 1 (fail/error), 2 (soft only), 0 (complete only).
3. Generated manifest: `lake update` creates lean/lake-manifest.json, which the canonical set then demanded
   be pinned, refusing every subsequent claim. Generated artifacts are no longer canonical.
4. Axiom classifier: Lean 4.36 emits `Illegal axiom detected: '<name>'`; the classifier only recognised a
   different message form, so axiom rejections were unattributable (`other`). Regex extended.
Candidate-proof repairs (disclosed, candidate files only): `h1.pow 3` → `h1.fun_pow 3` at six sites
(Solution, Negative/Sorry, Negative/Axiom — a Pi-pow vs pointwise-pow instance mismatch), and
`noncomputable` on SolutionCC.accel3. Challenges, claims, tolerances and evals were never edited.

#### Reproduce

Guest: isolated checkout of #3407 + verifier-fixes patch; `python3 verification/provision.py install`
(bubblewrap needs `kernel.apparmor_restrict_unprivileged_userns=0` on Ubuntu 24.04); fetch the 10 raw
inputs from the pinned CobayaSampler commits; run the claim groups sequentially on ≤4 GiB or concurrently
via the corrected `vm-run.sh` on ≥8 GiB. Verdicts, per-claim comparator logs, and this paper's counts are
retained with SHA-256 in the run receipt.

#### Follow-ups (in order)

1. ChallengeCC re-freeze (mark accel3 noncomputable in the challenge, re-freeze CANONICAL, re-judge CC).
2. Planck-profile minimisation discrepancy; supernova fixture byte differences.
3. The elimination program: formalized obstructions, theory census kill sheet, one surviving candidate —
   see the companion census white paper. No candidate is claimed tonight.

---

## Theory census and elimination

*Second white-paper draft dated 24 November 2026.* Source: whitepaper-census-20261124.md · SHA-256 `b692c986626a37089577e529ff3936b884883fd0e798924585508e0f6984ac2a`.

### Dark Energy — Theory Census and Elimination Programme (White Paper 2, draft 2026-11-24)

**Question.** Which dark-energy theory is correct, and can mathematics prove it?
**Method.** Elimination, not assertion: every theory class is formalized until it is either (i) killed by a
proved obstruction (its scale is an input, or it fails a proved radiative-stability bound), or (ii) survives
with a scale derivation, a stability bound, and a preregistered discriminating prediction confirmed on
held-out data. Only the last surviving class earns "correct so far". The census table lives in
theory-census-20261123.md (18 rows); prior art (do-not-redo) in prior-art-20261123.md.

#### Where the incumbent stands (proved, White Paper 1)

The running-vacuum line is fully machine-verified as a framework (all background theorems accepted through
every bundled kernel) and fully refuted as a solution: its present density is a free input and the family
realises every value; under assumption A1 its small Λ is radiatively unstable. ΛCDM shares the second
failure. These are theorems, not opinions — the elimination has begun, with 2 of 18 rows closed.

#### The obstructions (to formalize next)

1. Scale: any candidate with Λ_eff = Λ_bare + κΔ and Δ unbounded across field content cannot explain the
   observed value without re-tuning (generalize CC-RADIATIVE-INSTABILITY).
2. Stability: the bound must cover the candidate's own running parameters (ν-stability is currently
   untested) and state its scheme dependence (A1 is currently an unexamined premise).
3. Geometry: the Einstein vacuum-stress relation should be derived from G_μν, not postulated
   (currently untested; Physlib tensor route to evaluate).

#### Priority order for the census (strongest literature claims first)

Sequestering (cancels all matter loops; residual scale arbitrary; predicts future collapse) and unimodular
gravity (vacuum does not gravitate; Λ as integration constant) carry the strongest stability claims and
known scale gaps — formalize both with the gap as an explicit theorem, then judge whether the gap is
fatal under obstruction 1. Quintessence/quintom and modified-gravity rows follow, each entering only with
a stated scale derivation; any row whose scale is an input is killed on entry.

#### Discriminating tests (preregister before unblinding)

Early-G_eff (RVM handle, S8/CMB), w-crossing (quintom, DESI/Euclid), growth index (modified gravity),
future-collapse boundary conditions (sequestering — weak, long-horizon), Euclid DR1 per the existing
preregistration stamp. DESI's evolving-DE preference (2.8–4.2σ, sample-dependent; Bayesian reanalyses
disagree) is a hint to test against, not evidence to fit by construction.

#### Honest status

Tonight (updated): 4 rows eliminated as solutions (LambdaCDM, RVM, unimodular, sequestering), 14 untested, 0 survivors, no solution claimed. All three CC obstruction units closed: Einstein derived (coordinate chain), nu-stability proved under its named assumption, A1 examined. Unified verdict set at successor dae1caefa: 56 pass / 0 fail / 2 unreproduced / 1 pending of 59 claims (verdicts.json sha256 51440f7ecae33f59f5293cc3407c397a11634efdb894ccc4ea218ebf9acbc3a2). The programme's
next proofs are the obstruction theorems and the sequestering/unimodular formalizations. A solution, if
one exists in the census, is the output of that elimination — it cannot be scheduled as a discovery, only
as a search with proved kill criteria.

---

## Verification and census addendum

*Companion draft dated 24 November 2026. Its results follow the interim census figures in the preceding chapter.* Source: whitepaper-addendum.md · SHA-256 `5fd92b36fea46101a8da5bf9fd328bdf829f1158b2157bc2167dd656b5eebeae`.

### Dark Energy — White Paper Addendum (draft, 2026-11-24)

**Scope.** This addendum updates White Paper 2 (theory census and elimination programme) with three
results obtained since its interim counts: the final unified verdict set, the transmutation
bookkeeping unit, and the existing-data S8 test. **No discovery is claimed.** It certifies what is
proved, what is narrowed, and what remains open, in the same terms as the papers it updates.

#### 1. Final unified verdict set

The unified verdict set at `9ed0be12a` is final for this round: **80 pass / 0 fail / 1 pending**
(81 claims). This supersedes the interim count quoted in White Paper 2 (56 pass / 0 fail /
2 unreproduced / 1 pending of 59 at successor `dae1caefa`). No claim in the set fails; one claim
remains pending and is not judged here.

At their stated scopes, all 18 census rows fail survivor criterion (i) — derivation of
$\rho_\Lambda^{1/4} = 2.24$ meV from the dynamics rather than as an input (see
scale-candidate-scope-20261124.md). The verdict set therefore closes the census as scoped; it does
not promote any row.

#### 2. Transmutation unit A1 — bookkeeping only, not a survivor

Unit A1 is the dimensional-transmutation bookkeeping unit scoped in
scale-candidate-scope-20261124.md §A (not assumption A1, the additivity premise of the radiative
obstruction). A hidden gauge coupling running to confinement generates a scale
$\Lambda_h = M \exp(-8\pi^2/(b\,g^2(M)))$ from a dimensionless input, as $\Lambda_{\rm QCD}$ is
generated in QCD. A1 treats this route at bookkeeping level: the transmuted scale written as a
derived function of $(g(M), b, M)$, with the tuning ledger stated honestly — exponential generation
moves the tuning into $g(M)$, and $d(\log \Lambda_h)/d(g)$ quantifies what precision on $g$ the meV
target requires.

That is the extent of the result. A1 is **bookkeeping, not dynamics**:

- Radiative stability is **unproved**. The vacuum-energy accounting — the condensate's own vacuum
  energy and all SM loop contributions under the A1 obstruction — has no proved cancellation or
  decoupling mechanism inside the same dynamics. Sequester-like decoupling is proved only in scalar
  bookkeeping so far; dynamics is outstanding.
- Perturbations, ghosts, screening and fifth-force bounds are **unformalized**.
- No preregistered discriminating prediction from this route has been confirmed on held-out data.

A1 therefore does **not** meet the survivor bar — (i) scale derivation at full scope, (ii)
radiative-stability bound at full dynamics level, (iii) preregistered prediction confirmed on
held-out data — and is **not a survivor**. It remains the only structurally scale-deriving route
found in the prior-art sweep, which is a statement about the search, not about the route working.
None is claimed to work.

#### 3. Existing-data S8 test — the RVM road narrowed, not closed

Question: does data that already exists support the RVM early-$G_{\rm eff}$ handle ($\nu>0$),
without touching any held-out release? Method: committed Planck PR4 + DESI DR2 profile grid
(`9ed0be12a`; planck-geff-s8.json sha256 43180684…) plus published weak-lensing $S_8$ summaries as a
Gaussian term on $S_{8,\rm gravitating}$ (lensing responds to gravitating potentials). Inputs:
KiDS-1000 $0.759\,^{+0.024}_{-0.021}$ (Asgari+2021), DES Y3 3x2pt $0.776\pm0.017$ (Abbott+2022),
HSC Y3 $0.776\pm0.032$ (Dalal+2023); official joint KiDS+DES $0.790\,^{+0.018}_{-0.014}$
(Abbott+2023) as cross-check. Survey $S_8$ values are ΛCDM-inferred summaries: this is a
summary-statistic test, not a likelihood-level RVM refit of the surveys. The naive combination
assumes independence; the official joint is the correlated cross-check.

Results (total $\Delta\chi^2$ vs $\nu=0$; negative = $\nu$ preferred):

- Naive lensing $0.7708\pm0.0125$: $\nu=0.01$ +0.11; 0.02 +0.11; 0.03 +1.68; 0.05 +2.85;
  0.07 +3.68; 0.10 +12.59. Best: $\nu=0$ exactly.
- Official joint $0.790\pm0.016$: $\nu=0.01$ −0.36; 0.02 −0.69; 0.03 +0.53; 0.05 −0.47;
  0.07 +2.57; 0.10 +9.24. Best: $\nu=0.02$ at −0.69 (&lt;1σ).

Verdict at today's data:

- **No significant support for $\nu>0$** in either treatment (best preference 0.8σ). The
  Planck+DESI profile's mild pull to $\nu\sim0.02$–$0.05$ (≤1.4σ alone) does not survive adding
  lensing.
- **$\nu=0.10$ excluded at ~3σ** (both treatments); $\nu\geq0.07$ disfavoured.
- **$\nu=0.01$–$0.03$ neither supported nor excluded**: the small-$\nu$ window stays open and is
  exactly what the registered held-out test (prereg-geff-final-20261124.md; Euclid LE3 June 2027 /
  DESI DR3 2027) is designed to decide at 3σ.
- The overall lensing-vs-Planck $S_8$ offset exists already at $\nu=0$ and is not an RVM signal; it
  is subtracted by quoting everything vs $\nu=0$.

Status effect: R-CC-OBSERVABLE stays partial. The survivor road is narrowed today (large $\nu$
closed), not closed. Nothing here upgrades RVM to a solution: R-CC-MECHANISM and
R-CC-RADIATIVE-STABILITY remain failed.

#### 4. Honest bottom line

**Survivors: 0.** No solution is claimed, and no candidate is claimed to work.

What remains:

1. One pending claim in the unified set at `9ed0be12a`, not judged in this addendum.
2. The transmutation route beyond bookkeeping: a proved vacuum-energy cancellation or decoupling
   mechanism inside the same dynamics, then dynamics and stability (perturbations, ghosts,
   screening/fifth-force bounds), then a discriminating prediction for the preregistered road.
   The neutrino-relation check (one named relation, coefficient-freeness) follows the same bar;
   holographic/agegraphic routes remain ineligible while their scale is set by $H$ today.
3. The small-$\nu$ window ($\nu=0.01$–$0.03$), decidable only by the registered held-out test
   (Euclid LE3 June 2027 / DESI DR3 2027) once its preregistration gates pass. No held-out
   Euclid/DESI data may be quoted before those gates pass.

A solution, if one exists in or beyond the census, remains the output of that elimination — it
cannot be scheduled as a discovery, only as a search with proved kill criteria.

---

## Running Vacuum Model reproduction

*Reproduction of the model background and an illustrative comparison with DESI DR1.* [Source chapter](../whitepaper/reproduction-note.md) · SHA-256 `e5355e132656c7aeaf5d3a445ac9f374c754e35a3dfffc509839fb29eb362010`.

### Imagined Cosmos — Reproduction Note

**A dependency-free reference implementation of a Running Vacuum Model background
and its illustrative confrontation with DESI DR1 summary statistics**

> **Status: reproduction note, not original research.** This document re-derives
> and re-implements established, peer-reviewed results. It claims no new theory,
> no new measurement, and no priority. Every physical statement below traces to
> the cited literature. The purpose is pedagogical and engineering: to show that
> the published Running Vacuum Model (RVM) phenomenology can be reproduced
> end-to-end in a few hundred lines of dependency-free code, and to make the
> calculation auditable and runnable by anyone.

---

#### 1. Scope and disclaimer

The cosmological model implemented in this repository — a cosmological "constant"
whose value runs with the Hubble rate `H` — is the **Running Vacuum Model**, a
research program developed over more than a decade by Solà Peracaula, Basilakos,
Polarski, de Cruz Pérez, and collaborators. We reproduce three things:

1. the RVM modified-Friedmann equation and its linearised mapping onto the
   Chevallier–Polarski–Linder (CPL) equation-of-state parameters `(w0, wa)`;
2. a transparent χ² fit of the single running coefficient `ν` to the published
   DESI DR1 + CMB + SN compressed `(w0, wa)` posterior; and
3. the result that — with the **corrected leading-order** CPL slope
   (`wa = +3να + O(ν²)`, see §3.3) —
   the H²-line model is **disfavoured** by the DESI DR1 `(w0, wa)` posterior: the
   best fit remains close to ΛCDM (`ν* ≈ 0.045`) with `χ²_min ≈ 15.23` in the
   illustrative compressed Gaussian used here. Only the *sign* (`ν > 0`) is the literature-supported
   feature — the data prefer `wa < 0` while the model gives `wa > 0`. (An earlier
   version reported a spurious `ν ≈ 0.5` "fit within ~2σ", an artifact of a sign
   error now corrected. See §3.3, §6 and §8.)

Within the repository and UI the implementation is packaged under the label
"CVC." **CVC is not a distinct or competing theory.** It is shorthand for this
project's self-contained encoding of the published RVM equations of state; the
name carries no physical claim beyond what the citations support.

What we **do not** do: solve the cosmological-constant problem, run a Boltzmann
code, use raw likelihoods, perform a full MCMC, or marginalise over the complete
parameter set. The fit uses compressed summary statistics only.

#### 2. The cosmological-constant problem (background, cited)

Quantum field theory estimates of the vacuum energy density exceed the observed
dark-energy density by ~120 orders of magnitude — "the worst prediction in
physics" (Weinberg 1989; Carroll 2001). The observed late-time acceleration
(Riess et al. 1998; Perlmutter et al. 1999) is well described by a constant `Λ`
in the six-parameter ΛCDM model (Spergel et al. 2003; Planck 2018), but ΛCDM
leaves both the magnitude and the dynamical status of `Λ` unexplained. Two
empirical pressures motivate exploring a *dynamical* dark energy:

- the **Hubble tension**: CMB-inferred `H0 = 67.4 ± 0.5` (Planck 2018) vs the
  local distance-ladder `H0 = 73.04 ± 1.04` (SH0ES, Riess et al. 2022), a ~5σ
  discrepancy; and
- the **DESI DR1 result** (DESI Collaboration 2024): DESI+CMB reported 2.5σ,
  3.5σ, and 3.9σ preferences over ΛCDM with PantheonPlus, Union3, and DES-SN5YR,
  respectively. The `w0≈−0.73, wa≈−1.05` values used here are the DES-SN5YR
  central values; those published significances do not come from our Gaussian.

#### 3. The Running Vacuum Model (re-derivation)

##### 3.1 Vacuum density running

The RVM posits a renormalisation-group-style running of the vacuum density with
the cosmic expansion scale:

```
ρ_Λ(H) = ρ_Λ0 + (3 ν / 8π) M_P² (H² − H0²)   [ + (ν2 / ...) M_P²(H⁴ − H0⁴)/H0² ]
```

where `ν` is a small dimensionless coefficient (`ν = 0` ⇒ ΛCDM) and `ν2`
governs an optional higher-order `H⁴` term used in early-universe RVM work.
This is the form studied in Basilakos, Polarski & Solà (2012) and in the
Solà Peracaula & de Cruz Pérez (2022, 2024) phenomenology papers.

##### 3.2 Modified Friedmann equation (H²-only case)

This project reproduces the **H²-running-vacuum effective background** with
**conserved matter** (`ρ_m ∝ (1+z)³`): substituting `ρ_Λ/ρ_c0 = Ω_Λ0 + ν(E²−1)`
into the Friedmann constraint `E² = Ω_m0(1+z)³ + ρ_Λ/ρ_c0` gives, for the
`H²`-only model, the closed form

```
E²(z) = H²(z)/H0² = [ Ω_m0 (1+z)³ + Ω_Λ0 − ν ] / (1 − ν).
```

`ν = 0` recovers flat-ΛCDM. We keep the matter exponent at **3** (conserved
matter) and treat the running term as an effective dark-energy component with the
equation of state of §3.3. The microphysical mechanism that reconciles a running
vacuum with conserved matter — e.g. a running gravitational coupling, or a
matter–vacuum interaction — is a modelling choice we do not commit to here, and
the exact correspondence to a specific *named* RVM variant in the literature is
left to the cited references (this nomenclature is flagged for expert review).
This conserved-matter form is distinct from the **matter-exchange** variant, in
which matter dilutes anomalously as `(1+z)^{3(1−ν)}` (Basilakos–Polarski–Solà
2012, arXiv:1204.4806; Basilakos 2015, arXiv:1501.03749). The
relation is implemented in `src/lib/physics/theory.ts`; `eval/eval.mjs` verifies
the closed form solves its own Friedmann constraint and checks the CPL sign.

##### 3.3 Linearised CPL mapping

Expanding the effective dark-energy equation of state near `z = 0` gives, to
first order in `ν`, the compact mapping used throughout:

```
w0 = −1 + ν α + O(ν²),    wa = +3 ν α + O(ν²),
α ≡ Ω_m0 / Ω_Λ0 ≈ 0.4599 (Planck 2018).
```

For `ν > 0` (quintessence, `w0 > −1`) the slope `wa` is **positive**: the
effective DE density `ρ_DE = E² − Ω_m0(1+z)³` carries a `+ν Ω_m0(1+z)³` term, so
`w_eff` rises toward the past. Eliminating `ν` gives the consistency relation
`wa = +3(1 + w0) + O(ν²)`. This project displays that first-order relation only
for `|ν| ≤ 0.1`, a teaching guardrail rather than an observational bound. (An
earlier version of this note and the code carried
`wa = −3να`; that sign error — corrected here, with an independent sign check
added to `eval/eval.mjs` — spuriously placed the model in DESI's preferred
`wa < 0` quadrant. See §6.) The `H⁴` extension shifts the model off this line; see §6.

#### 4. Data (public summary statistics)

| Quantity | Value | Source |
|---|---|---|
| `Ω_m, Ω_Λ, H0` | 0.315, 0.685, 67.4 | Planck 2018 (arXiv:1807.06209) |
| `H0` (local) | 73.04 ± 1.04 | SH0ES, Riess+ 2022 (arXiv:2112.04510) |
| `w0` | −0.727 ± 0.067 | DESI 2024 VI (arXiv:2404.03002) |
| `wa` | −1.05 +0.31/−0.27 (symmetrised here to ±0.29) | DESI 2024 VI |
| `ρ(w0, wa)` | ≈ −0.90 (rounded reconstruction from the published contour/pivot) | Illustrative approximation |

These are encoded immutably in `src/lib/physics/data.ts`. The resulting 2D
Gaussian is a transparent teaching approximation, not the DESI likelihood or a
publication-grade parameter constraint.

#### 5. Likelihood and fit (re-implementation)

We use the correlated 2D Gaussian χ² in the `(w0, wa)` plane:

```
χ²(ν) = 1/(1−ρ²) · [ p_w0² − 2 ρ p_w0 p_wa + p_wa² ],
        p_w0 = (w0(ν) − w0_obs)/σ_w0,   p_wa = (wa(ν) − wa_obs)/σ_wa.
```

Because `w0(ν)` and `wa(ν)` are linear in `ν`, `χ²(ν)` is quadratic and the
minimum is available in closed form (`analyticBestNu` in `optimizer.ts`); the UI
solver also reaches it by damped Newton steps for illustration. The conditional
`Δχ²=1` width on `ν` follows from the curvature at the minimum under this
reconstructed Gaussian and first-order map.

#### 6. Results (reproduction)

Running the harness (`npm run eval`) on the compressed DESI DR1 posterior yields:

- **The H²-line model is *disfavoured* by DESI.** With the correct slope
  leading-order `wa = +3να + O(ν²)`, positive `ν` near ΛCDM forces `wa > 0`, but DESI
  DR1 prefers `wa = −1.05 < 0`. The correlated χ² drives the best fit toward
  `ν* ≈ 0.045` (close to ΛCDM), at `w0 ≈ −0.979, wa ≈ +0.062`, with
  **χ²_min ≈ 15.23** and √χ² ≈ 3.90 as a Mahalanobis radius. This radius is not
  a standalone Gaussian Nσ significance.
- **The canonical H²-line RVM does not sit near DESI's `(w0, wa)`.** This is
  consistent with recent running-vacuum work in the DESI era, which examines
  threshold and off-line RVM variants (beyond the simple H²-line) against
  DESI-DR2-era data (de Cruz Pérez, Gómez-Valent & Solà Peracaula 2025,
  arXiv:2512.20616).
- **ΛCDM limit** at `ν = 0` is reproduced exactly.

> **Correction note.** An earlier version reported `ν* ≈ 0.50`, `χ²_min ≈ 3.4`,
> "within ~2σ of DESI." That apparent agreement was an artifact of a **sign error**
> in the CPL slope (`wa = −3να` instead of `+3να`), which flipped the model into
> DESI's preferred `wa < 0` quadrant. `eval/eval.mjs` now derives the slope's sign
> independently from `E(z)` and asserts `wa > 0`, so the regression cannot recur.

The `H⁴` extension ("CVC-2.0") is an optional phenomenological second coefficient
`ν2` that moves the UI control *off* the first-order
`wa = +3(1+w0)+O(ν²)` relation. It is presented
only as a *what-if* knob. The early-universe literature motivation for `H⁴` does
not by itself establish this late-time CPL mapping, and this repository does not
claim it as a fitted or literature-calibrated result.

#### 7. Numerical cross-checks (the eval harness)

`eval/eval.mjs` re-implements the relations above independently of the app code
(`src/lib/physics`) and asserts:

1. the closed-form `E²(z)` solves its own running-vacuum Friedmann constraint
   `E² = Ω_m0(1+z)³ + Ω_Λ0 + ν(E²−1)` to machine precision;
2. **CPL sign self-consistency** — `wa` obtained by numerically differentiating
   the effective EoS `w_eff(z)` derived from `E(z)` is **positive** for `ν > 0`
   and agrees at leading order with `wa = +3να + O(ν²)` (so a regression to `−3να` fails);
3. **DESI confrontation** — the illustrative χ² minimum is `χ²_min ≈ 15.23` at
   `ν* ≈ 0.045`, i.e. the H²-line is disfavoured in the stated approximation;
4. the `ν = 0` ΛCDM limit is exact.

These run in CI on every PR.

#### 8. Limitations

- Compressed summary statistics, not full likelihoods; no marginalisation over
  `Ω_m`, `H0`, nuisance parameters.
- The `(w0, wa)` linearisation is first-order in `ν`; large-`ν` behaviour uses
  the exact `E(z)` but the CPL mapping is approximate.
- No Boltzmann/CMB computation; the code makes no quantitative H₀-shift prediction.
- The CVC-2.0/`ν2` path is a CPL-only teaching control; H⁴ background evolution
  is intentionally unimplemented pending a separate derivation.
- Best-fit `ν` is illustrative of the method, not a publication-grade constraint.

#### 9. References

1. Einstein, A. (1917). *Kosmologische Betrachtungen zur allgemeinen
   Relativitätstheorie.* Sitzungsber. Preuss. Akad. Wiss.
2. Friedmann, A. (1922). *Über die Krümmung des Raumes.* Z. Phys.
3. Hubble, E. (1929). PNAS 15, 168. doi:10.1073/pnas.15.3.168
4. Riess, A. G. et al. (1998). AJ 116, 1009. arXiv:astro-ph/9805201
5. Perlmutter, S. et al. (1999). ApJ 517, 565. arXiv:astro-ph/9812133
6. Weinberg, S. (1989). Rev. Mod. Phys. 61, 1.
7. Carroll, S. M. (2001). Living Rev. Rel. 4, 1. arXiv:astro-ph/0004075
8. Spergel, D. N. et al. (2003). ApJS 148, 175. arXiv:astro-ph/0302209
9. **Basilakos, S., Polarski, D., Solà, J. (2012).** *Generalizing the running
   vacuum energy model and comparing with the entropic-force models.*
   Phys. Rev. D 86, 043010. arXiv:1204.4806
10. Planck Collaboration (2020). A&A 641, A6. arXiv:1807.06209
11. Riess, A. G. et al. / SH0ES (2022). ApJL 934, L7. arXiv:2112.04510
12. **Solà Peracaula, J., Gómez-Valent, A., de Cruz Pérez, J., Moreno-Pulido, C.
    (2023).** *Running Vacuum in the Universe: Phenomenological Status in Light of
    the Latest Observations, and Its Impact on the σ₈ and H₀ Tensions.* Universe
    9(6), 262. arXiv:2304.11157. doi:10.3390/universe9060262
13. **Solà Peracaula, J. (2024).** *Composite running vacuum in the Universe:
    implications on the cosmological tensions.* arXiv:2410.20382
14. DESI Collaboration (2024). *DESI 2024 VI: Cosmological Constraints from BAO.*
    arXiv:2404.03002
15. Cohen, A. G., Kaplan, D. B., Nelson, A. E. (1999). PRL 82, 4971.
    arXiv:hep-th/9803132
16. Gibbons, G. W., Hawking, S. W. (1977). Phys. Rev. D 15, 2738.

---

*Prose and figures: CC BY 4.0. Code: Apache-2.0. See repository LICENSE files.*

---

## DESI DR2 update

*Historical comparison with DESI DR2 using the compressed equation-of-state route.* [Source chapter](../whitepaper/dr2-update-20261117.md) · SHA-256 `257185a19525d61ec329fbd92b29628fe76bc8a786f6701bc09824b4745a373d`.

### Imagined Cosmos — DESI DR2 update

**Label: reproduction.** Dated 2026-11-17, written about 17:00 Asia/Jerusalem (IST, UTC+2).
Companion to [`reproduction-note.md`](#running-vacuum-model-reproduction), which stays unchanged.

> **Status.** This note re-runs an existing, published-literature reproduction against a newer
> public data release. It claims **no new physics, no new measurement and no priority**. Every
> physical number below is either (a) a published number, cited with its paper, version and
> table or equation, (b) a number *derived here from public data*, labelled "derived", or (c) the
> output of our compressed-Gaussian fit, labelled "this fit". The section "What would count as new"
> lists directions only; none of them is claimed.

#### Scorecard (standing, founder 2026-11-17)

Six tests, shown next to the result, one evidence pointer each. "No" is the honest answer for most notes most of the time.

| Test | Status | Evidence |
|---|---|---|
| **New**: survives the prior-art search | **No** (reproduction) | §9: RVM fits to DESI DR2 already exist (arXiv:2512.20616, 2608.23633); this fit adds nothing to them. |
| **Testable**: predicts a difference from ΛCDM larger than the next release's error bars | **No** | §1: ν\* is consistent with 0 on every row (\|ν\*\|/σ_ν ≤ 1.2), so the H² line predicts ΛCDM-like data. |
| **Pre-registered**: timestamped before the data | **No** | Written 2026-11-17 after DESI DR2 (public since 2025); only the git commit date exists. |
| **Explains a known puzzle** (DESI evolving DE, H₀, S8) with no more free parameters | **No** | §1: Δχ² over ΛCDM at most 1.5 against DESI's 12.5–21.0 for w₀wₐ (Table 6, arXiv:2503.14738v3). |
| **Confirmed by data at ≥3σ** | **No** | Nothing is claimed; no combination crosses even the 25 threshold of this note. |
| **Independently reproduced** | **No** | One agent, one pipeline; the chain-moment recipe is a re-derivation by the same hand (§6). PR #2519 refits the exact background with a different method and does not change the verdict. |

---

#### 1. Answer in one table

The same χ² fit of the running coefficient ν of the H²-line "CVC" background, as for DESI DR1,
against the DESI DR2 (w₀, wₐ) posteriors (recipe "published", §3). Verdict = the project's teaching
threshold (χ²_min ≤ 4 within threshold; 4–25 needs revision; > 25 strongly disfavoured).

| Dataset | ν\* ± σ_ν (conditional Δχ²=1) | (w₀, wₐ) at ν\* | χ²_min | √χ²_min | χ²(ΛCDM) | Δχ² (ΛCDM → ν\*) | Verdict |
|---|---|---|---|---|---|---|---|
| *DR1 DESI+CMB+DESY5 (existing, unchanged)* | 0.0453 ± 0.0385 | −0.979, +0.062 | 15.23 | 3.90 | 16.61 | 1.39 | needs revision |
| **DR2 DESI+CMB** | −0.0565 ± 0.0462 | −1.026, −0.078 | **8.41** | 2.90 | 9.91 | 1.49 | needs revision |
| **DR2 DESI+CMB+Pantheon+** | −0.0028 ± 0.0305 | −1.001, −0.004 | **9.43** | 3.07 | 9.44 | 0.01 | needs revision |
| **DR2 DESI+CMB+Union3** | 0.0038 ± 0.0366 | −0.998, +0.005 | **14.71** | 3.84 | 14.72 | 0.01 | needs revision |
| **DR2 DESI+CMB+DES-SN5YR** | 0.0275 ± 0.0301 | −0.987, +0.038 | **18.12** | 4.26 | 18.95 | 0.84 | needs revision |

**Does DR2 change the DR1 conclusion that the H²-line RVM is disfavoured?** No. It strengthens it,
modestly, and the verdict is the same.

- On the DR1 combination (DESI+CMB+DES-SN5YR), χ²_min rises from 15.23 to 18.12 (+2.9, +19 %), the
  Mahalanobis radius √χ²_min from 3.90 to 4.26. Under the chain-moment recipe it is 17.50 (+2.3).
- No DR2 combination is within the teaching threshold (smallest χ²_min = 8.41) and none crosses
  25 (largest = 18.16 across all recipes), so the verdict stays "needs revision", exactly as in DR1.
  The threshold of 25 is a pedagogical choice of this project, not a universal contour.
- ν\* is consistent with zero in every case (|ν\*|/σ_ν = 1.22, 0.09, 0.10, 0.91 for the four rows).
  Letting ν run improves χ² over ΛCDM by at most 1.5 (one parameter). The H² line is as far from the
  DR2 centres as ΛCDM is (χ²(ΛCDM) = 9.4–19.0 against the DR2 Gaussians), so it adds nothing to
  ΛCDM here.
- The reason is geometric and was already true in DR1. The first-order line is
  wₐ = +3(1 + w₀) through (−1, 0): for ν > 0 it has w₀ > −1 *and* wₐ > 0, while every DR2 centre has
  w₀ > −1 and wₐ < 0. DR2 tightens the contours; it does not move them toward the line. (DESI+CMB
  alone prefers ν\* < 0, which gives wₐ < 0 but w₀ < −1: the other side of the line, equally off the
  data.)

What this does **not** show: that running-vacuum cosmology is disfavoured. Only this one-parameter
H²-line, conserved-matter, first-order-CPL packaging is. See §8 and §9.

#### 2. Data, from primary sources only

##### 2.1 DESI DR2 (read 2026-11-17)

| What | Where | Used for |
|---|---|---|
| DESI Collaboration, *DESI DR2 Results II: Measurements of BAO and Cosmological Constraints*, **arXiv:2503.14738v3** (9 Oct 2025; published Phys. Rev. D 112, 083515). Read from the arXiv HTML of v3. | Eqs. 23–28, Table 6, Sec. VII | published (w₀, wₐ) marginals and the published preference over ΛCDM |
| DESI Collaboration, *DESI DR2 Results II: Supplementary data*, **Zenodo doi:10.5281/zenodo.16644577** (CC BY 4.0, published 2025-08-20), file `dr2-bao-zenodo.zip`, nested `cosmology_chains.zip`, folder `cobaya/base_w_wa/` | the paper's own MCMC chains (the README says they reproduce Tables V–VII and the inline equations) | the correlation ρ(w₀, wₐ), which the paper does not tabulate |

Published inputs (all from arXiv:2503.14738v3; wₐ errors are quoted asymmetric, "+upper −lower"):

| Combination | w₀ | wₐ | Equation |
|---|---|---|---|
| DESI+CMB | −0.42 ± 0.21 | −1.75 ± 0.58 | Eq. 25 |
| DESI+CMB+Pantheon+ | −0.838 ± 0.055 | −0.62 (+0.22 −0.19) | Eq. 26 |
| DESI+CMB+Union3 | −0.667 ± 0.088 | −1.09 (+0.31 −0.27) | Eq. 27 |
| DESI+CMB+DESY5 | −0.752 ± 0.057 | −0.86 (+0.23 −0.20) | Eq. 28 |

Derived here from the public chains (script `scripts/derive-dr2-posteriors.mjs`, output
`data/desi-dr2-chain-moments.json`, with the SHA-256 of every chain file; 30 % burn-in discarded):

| Combination | ρ(w₀, wₐ) | chain mean ± std w₀ | chain mean ± std wₐ | effective samples |
|---|---|---|---|---|
| DESI+CMB | −0.9777 | −0.4178 ± 0.2051 | −1.7515 ± 0.5796 | 36,500 |
| DESI+CMB+Pantheon+ | −0.8940 | −0.8380 ± 0.0552 | −0.6166 ± 0.2076 | 42,800 |
| DESI+CMB+Union3 | −0.9331 | −0.6669 ± 0.0885 | −1.0853 ± 0.2933 | 46,000 |
| DESI+CMB+DESY5 | −0.9052 | −0.7521 ± 0.0572 | −0.8611 ± 0.2213 | 26,100 |

Check that the chains are the published posterior: the chain means and standard deviations
reproduce Eqs. 25–28 (means within 0.005, standard deviations within 3 % of the published values
after symmetrising wₐ) and each chain's own `chain.margestats` file. An independent cross-check of ρ
from the paper's text alone: the paper gives the pivot-redshift constraint w_p = w(z_p), which by
definition is uncorrelated with wₐ, so ρ = −√(1 − (σ_p/σ_w0)²). With DESI+CMB (z_p = 0.53,
w_p = −1.024 ± 0.043) this gives −0.979, and with DESI+CMB+DESY5 (z_p = 0.31,
w_p = −0.954 ± 0.024) it gives −0.907 (rounding in σ_p moves these by about ±0.01). Both agree with
the chains. These are Gaussian-marginal arithmetic on published numbers, not new results.

##### 2.2 DR1 numbers used for comparison (already in the repository, re-verified)

DESI Collaboration 2024, DESI 2024 VI, **arXiv:2404.03002v3**, Eq. 32: DESI+CMB+DESY5
w₀ = −0.727 ± 0.067, wₐ = −1.05 (+0.31 −0.27). Preferences over ΛCDM 2.5σ, 3.5σ, 3.9σ
(Pantheon+, Union3, DESY5), Δχ²_MAP = −8.7, −15.2, −18.1. The DR1 correlation ρ = −0.90 in the
existing fit is **reconstructed** from a contour (not published, not derived from chains); the DR2
chains give −0.905 for the same combination, which supports it but does not prove it for DR1.

##### 2.3 Euclid: there is no usable public dark-energy constraint yet

Stated plainly. As of 2026-11-17 no Euclid cosmology release gives a (w₀, wₐ) or w constraint.

- Euclid released **DR1-Foundation on 12 November 2026** (ESA Euclid DR1 page,
  cosmos.esa.int/web/euclid/euclid-dr1): about 13 months of observations, around 1,900 deg²
  (14 % of the final survey), more than a billion objects, over 900 million galaxies, over 160 million
  spectra.
- It contains photometric redshifts, corrected photometry, object classes and SED estimates. The
  photo-z paper (Euclid Collaboration, Hartley et al., **arXiv:2611.15987v1**) states that "the
  products describing the redshift distributions, n(z), of the cosmology samples will be released
  alongside the cosmology data-vector products, such as the cosmic shear power spectra, and are not
  part of the DR1-Foundation release". Calibrated sample-level n(z) "will be presented in a future
  publication".
- The first Euclid cosmological analyses are to be based on the full DR1, scheduled for
  **June 2027** (Observatoire de Paris – PSL page of 12 Nov 2026; this date is from a partner
  institute's page, not from ESA, and is unconfirmed).
- The earlier Quick Release Q1 (March 2025) carried no cosmological constraints either (from my
  knowledge of that release; not re-read in this session).
- Euclid dark-energy numbers circulating today (for example, in talks) are forecasts, not data.

So the Euclid half of the data request returns an empty result, with this search scope: ESA's DR1
page, the arXiv text of the DR1 photo-z paper 2611.15987, the abstract page of 2611.16480, the
titles of other DR1 papers that turned up in search results, and two web searches for Euclid w₀/wₐ
results. I did not enumerate every Euclid paper.

#### 3. Method

Unchanged from DR1 (see `reproduction-note.md` §3–§5 and `src/lib/physics/`).

- Theory: the conserved-matter H² running-vacuum background; first-order CPL map
  w₀ = −1 + να, wₐ = +3να with α = Ω_m0/Ω_Λ0 = 0.45985 (Planck 2018 fiducial), domain |ν| ≤ 0.1.
- Likelihood: the correlated 2-D Gaussian χ² in (w₀, wₐ), closed-form minimum in ν, conditional
  Δχ² = 1 width, teaching thresholds 4 and 25.
- New, DR2 only: the Gaussian for each combination is built in three ways.
  1. **published** (headline, the DR1 recipe): published central values, wₐ error symmetrised by the
     arithmetic mean of the two sides (as in DR1, which used 0.29 from +0.31/−0.27), and ρ from the chains.
  2. **chain-moments**: posterior mean, standard deviation and correlation of the chains.
  3. **published, DR1 ρ**: recipe 1 with ρ forced to DR1's −0.90, to show ρ is not driving the result.

Code: `src/lib/physics/data.ts` (new `DESI_DR2_2025`, `DESI_DR2_TABLE6`, `dr2Constraints`; the DR1
constants are untouched and `ObservationalConstraints` is only widened from literal to `number`
fields), and `src/lib/physics/fit-report.ts` (new, pure, no dependencies; `fitReport`). The physics
engine remains dependency-free.

#### 4. Results

##### 4.1 Sensitivity to the recipe (this fit)

| Dataset | published: χ²_min | chain-moments: χ²_min | published, DR1 ρ: χ²_min | ν\* (published / chain / DR1 ρ) |
|---|---|---|---|---|
| DR2 DESI+CMB | 8.41 | 8.67 | 8.76 | −0.0565 / −0.0401 / −0.0586 |
| DR2 DESI+CMB+Pantheon+ | 9.43 | 9.21 | 9.40 | −0.0028 / +0.0001 / −0.0030 |
| DR2 DESI+CMB+Union3 | 14.71 | 14.40 | 14.97 | +0.0038 / +0.0077 / +0.0044 |
| DR2 DESI+CMB+DESY5 | 18.12 | 17.50 | 18.16 | +0.0275 / +0.0346 / +0.0277 |

The ordering and the verdict are the same in every recipe. Changing the recipe moves χ²_min by up to
0.7 (DESI+CMB+DESY5: 17.50 to 18.16).

##### 4.2 Does the compressed Gaussian track the published preference?

Calibration, not a result. χ²(ΛCDM) in our Gaussian against DESI's published Δχ²_MAP (Table 6) for
w₀wₐCDM over ΛCDM:

| Dataset | χ²(ΛCDM) in our Gaussian | DESI published \|Δχ²_MAP\| | ratio | DESI published significance |
|---|---|---|---|---|
| DESI+CMB | 9.91 | 12.5 | 0.79 | 3.1σ |
| DESI+CMB+Pantheon+ | 9.44 | 10.7 | 0.88 | 2.8σ |
| DESI+CMB+Union3 | 14.72 | 17.4 | 0.85 | 3.8σ |
| DESI+CMB+DESY5 | 18.95 | 21.0 | 0.90 | 4.2σ |

The Gaussian recovers 79–90 % of the published Δχ² and ranks the four combinations in the published
order (the harness asserts both). It runs low because the posterior is skewed in wₐ and DESI's
number is at the maximum-posterior point, not a posterior mean. The two numbers are different
statistics and are not interchangeable.

##### 4.3 Is the Gaussian approximation adequate in the tail?

Using the chains: the fraction of chain weight beyond the Mahalanobis radius of (a) ΛCDM and (b) the
best point on the H² line, against the Gaussian expectation exp(−χ²/2).

| Dataset | ΛCDM: chain / Gaussian | best line point: chain / Gaussian |
|---|---|---|
| DESI+CMB | 0.0067 / 0.0090 | 0.0096 / 0.0131 |
| DESI+CMB+Pantheon+ | 0.0106 / 0.0100 | 0.0106 / 0.0100 |
| DESI+CMB+Union3 | 0.0010 / 0.0007 | 0.0011 / 0.0007 |
| DESI+CMB+DESY5 | 7.6e-5 / 8.3e-5 | 1.5e-4 / 1.6e-4 |

Within a factor 1.5 everywhere. The chains put about 1.5 × 10⁻⁴ of the DESI+CMB+DESY5 weight farther
from the posterior centre than the best H² point, so the line lies outside roughly the 99.985 %
ellipse of that posterior. At this level the chain holds only a handful of effective samples
(resolution 1/n_eff ≈ 4 × 10⁻⁵), so the DESY5 row is uncertain by tens of per cent. The DESI+CMB
chain also reaches the wₐ > −3 prior edge (minimum wₐ = −2.9999), so its Gaussian is the crudest.

#### 5. What DESI DR2 itself says about evolving dark energy (published numbers, not our result)

All from DESI Collaboration, arXiv:2503.14738v3, Table 6 and Sec. VII. "Significance" is DESI's
frequentist significance for two extra parameters from Δχ²_MAP; Δ(DIC) = DIC(w₀wₐ) − DIC(ΛCDM).

| Datasets | Δχ²_MAP | Significance | Δ(DIC) |
|---|---|---|---|
| DESI | −4.7 | 1.7σ | −0.8 |
| DESI+(θ\*, ω_b, ω_bc) CMB | −8.0 | 2.4σ | −4.4 |
| DESI+CMB (no lensing) | −9.7 | 2.7σ | −5.9 |
| DESI+CMB | −12.5 | 3.1σ | −8.7 |
| DESI+Pantheon+ | −4.9 | 1.7σ | −0.7 |
| DESI+Union3 | −10.1 | 2.7σ | −6.0 |
| DESI+DESY5 | −13.6 | 3.3σ | −9.3 |
| DESI+DESY3 (3×2pt) | −7.3 | 2.2σ | −2.8 |
| DESI+DESY3 (3×2pt)+DESY5 | −13.8 | 3.3σ | −9.1 |
| DESI+CMB+Pantheon+ | −10.7 | 2.8σ | −6.8 |
| DESI+CMB+Union3 | −17.4 | 3.8σ | −13.5 |
| DESI+CMB+DESY5 | −21.0 | 4.2σ | −17.2 |

- Abstract: preferred over ΛCDM "at 3.1σ for the combination of DESI BAO and CMB data" and, with
  supernovae, "2.8–4.2σ depending on which SNe sample is used".
- DESI BAO alone (Eq. 23): w₀ = −0.48 (+0.35 −0.17), wₐ < −1.34 (68 % limit); 1.7σ.
- DR1 → DR2 published: DESI+CMB+{Pantheon+, Union3, DESY5} 2.5σ, 3.5σ, 3.9σ (arXiv:2404.03002v3)
  became 2.8σ, 3.8σ, 4.2σ. DESI+CMB alone: about 2.2σ in DR1 (w₀ = −0.45 (+0.34 −0.21),
  wₐ = −1.79 (+0.48 −1.00)) became 3.1σ.
- The favoured w(z) has w > −1 at low z and a crossing to w < −1 above z ≃ 0.4 for every
  combination; pivot values are w_p(z_p = 0.53) = −1.024 ± 0.043 (DESI+CMB) and
  w_p(z_p = 0.31) = −0.954 ± 0.024 (DESI+CMB+DESY5).
- DESI's own cautions: "no combination exceeds 4.2σ" and the level "does not yet rise to the 5σ
  threshold"; the significance depends on the supernova sample, which is why it ranges from 2.8σ to
  4.2σ; it falls from 3.1σ to 2.4σ when the full CMB is replaced by the minimal (θ\*, ω_b, ω_bc)
  prior; BAO and CMB are in 2.3σ tension in ΛCDM; and DESI lists a statistical fluctuation, supernova
  low-z calibration, a CMB systematic and a BAO systematic as alternative explanations (BAO systematic
  shifts of 1.5 % would be 6–10× the quoted systematic budget).

#### 6. Checks (CI) and how to reproduce

All run in the repository gate (`npm test`, `npm run eval`, `npm run lint`, `npm run build`); the
four commands pass locally on this branch. No existing eval or test was edited and all still pass;
DR2 checks are only added (plus a new import and header comment in `eval/eval.mjs`).

- `eval/eval.mjs` check 6 (independent re-derivation, reads `data/desi-dr2-chain-moments.json`):
  chain moments reproduce Eqs. 25–28; ρ strongly negative; analytic ν\* equals a brute-force scan for
  every combination and recipe; pinned ν\*, χ²_min; χ²_min between 4 and 25 for every combination and
  recipe; the DR1 combination is more disfavoured than in DR1; |ν\*|/σ_ν < 2; χ²(ΛCDM) is 0.7–1.05 of
  DESI's |Δχ²_MAP| and rank-ordered like Table 6; chain tail mass within a factor 2 of Gaussian.
- `tests/physics-regression.test.cjs`: DR1 constants and its fit (ν\* = 0.0453, χ²_min = 15.23)
  unchanged; DR2 constants equal the published values and Table 6; `data.ts` agrees with the committed
  chain summary; recipes; production path against a scan and pinned values; verdicts; `fitReport`.
- Re-derive the committed summary from the public data (about 1.4 GB scratch, a minute):

```bash
python3 scripts/fetch-dr2-chains.py --out /tmp/dr2-chains     # CRC-32 checked
node scripts/derive-dr2-posteriors.mjs /tmp/dr2-chains         # rewrites data/desi-dr2-chain-moments.json
```

  Run on 2026-11-17, this reproduced the committed `data/desi-dr2-chain-moments.json` byte for byte.

#### 7. Limitations

- **Compressed summaries, not likelihoods.** The fit uses (w₀, wₐ) Gaussians, not the DESI BAO, CMB
  or supernova likelihoods. The (w₀, wₐ) posterior was itself derived assuming CPL and flat priors on
  w₀, wₐ; the RVM is not exactly CPL beyond z ≈ 1.
- **First-order CPL map**, valid for |ν| ≤ 0.1 (a guardrail, not a bound). All four ν\* are inside it.
- **Non-Gaussian posterior.** wₐ is skewed; §4.2 shows the Gaussian runs 10–20 % low against DESI's
  Δχ²_MAP, and §4.3 shows the tail behaves roughly as a Gaussian. DESI+CMB touches the wₐ > −3 prior.
- **ρ is derived, not published**, and the DR1 ρ is still a reconstruction.
- **Same teaching thresholds as DR1** (4 and 25); they are not universal contours. We do not quote
  √χ²_min as an N-σ significance. (In this approximation the H² line is a one-parameter submodel of
  the two-parameter Gaussian, which would make Δχ² = χ²_min a one-degree-of-freedom statistic, but
  that inherits every limitation above.)
- **One variant only.** Only the H²-line, conserved-matter, ν-only background is tested. The H⁴ term
  ("CVC-2.0") is a CPL-only teaching control and has no background evolution in this code.
  Solving the code's own two-coefficient first-order map exactly for the DR2 centres needs
  ν ≈ 2.9–9.3 and ν₂ ≈ −1.3 to −4.0 (DR1: ν ≈ 4.9, ν₂ ≈ −2.2), far outside the map's validity
  (|ν| ≤ 0.1, and 1 − ν appears in the denominator). It is arithmetic on the teaching map, not a fit,
  and shows only that the knob is non-perturbative where the data sit.
- **No H₀, no Boltzmann code, no marginalisation** over Ω_m or nuisance parameters, as in DR1.
- **Prior art exists** for running vacuum against DR2 and it is stronger than this fit; see §9.

#### 8. What would count as "new" next (directions, none claimed)

A result becomes "new" only if it survives (i) a prior-art search, (ii) an independent
re-implementation, (iii) a stated significance with a stated approximation, and (iv) disagreement
with, or an extension of, a published analysis. Each item below says what would make it a reproduction
instead.

1. **Fit the exact background to the DR2 likelihood data, not to the (w₀, wₐ) summary.** The DR2 BAO
   means and covariance are public (`CobayaSampler/bao_data`, `desi_bao_dr2/`, 13 distance measurements);
   add the compressed early-universe prior (θ\*, ω_b, ω_bc) and the three public supernova likelihoods.
   Fit ν, Ω_m, h·r_d directly with the closed-form E²(z), with no CPL step, in the dependency-free
   engine. Testable output: the Δχ² of the H² line against ΛCDM and against w₀wₐCDM, per supernova
   sample, with the CPL-summary result of §1 as the prediction to beat. *New* if it disagrees with §1
   and with the full-likelihood RVM fits already published (§9). *Reproduction* if it agrees.
2. **A reachability map of running-vacuum families against the DR2 posteriors.** For each family
   (H², H⁴, matter-exchange `(1+z)^{3(1−ν)}`, the "flipped"-sign variant) compute the region of
   (w₀, wₐ) it can reach inside its own parameter domain and the credible level at which it touches
   each DR2 chain. This needs the stable H⁴ background the code still lacks. Testable: whether any
   family reaches the DR2 centres with perturbative parameters, and the ν–ν₂ degeneracy direction.
   §7 predicts the plain H⁴ extension cannot, so a positive result would be informative either way.
3. **A shape test independent of the CPL parametrisation, plus a pre-registered Euclid rule.** DESI
   publishes its binned reconstruction (`figure12/figure12_binned-w_data.txt`, four bins, Zenodo
   16644577), in which w(z ≈ 0.35) is above −1 and w(z ≈ 1.05) is below it. The H² line has
   w(z) rising with z for ν > 0. Compare the sign and size of dw/dz of the H² background with the
   binned points. Then write, before the Euclid DR1 cosmology release (scheduled June 2027), the
   decision rule: which compressed or full-likelihood statistic, at which threshold, counts as the
   H² line surviving or failing, and run it in CI the day new public chains appear (DESI DR3, DES,
   Euclid). A pre-registered rule is the new part; the number it produces is a reproduction until
   it disagrees with someone.
4. *(smaller)* Replace the symmetrised-wₐ Gaussian by a skew-aware likelihood fitted to the chains
   (§4.2 shows 10–20 % of Δχ² is lost) and confirm the verdict is unchanged.
5. *(smaller)* Run the identical pipeline on the DR1 chains if DESI releases them, to replace the
   reconstructed ρ = −0.90.

#### 9. Unverified, and prior art

- **Prior art on RVM against DR2** (read as abstracts only, not full texts): de Cruz Pérez,
  Gómez-Valent and Solà Peracaula, *Dynamical Dark Energy models in light of the latest
  observations*, **arXiv:2512.20616** (v1 2025-12-23, v3 2026-03-02): compares RVM variants including a
  "flipped RVM" with ΛCDM and w₀wₐCDM using DESI DR2 BAO, Planck PR4 CMB and Pantheon+ or DES-Y5; per
  its abstract the flipped RVM "points to significant evidence of dynamical DE" at a level comparable
  to w₀wₐCDM, a threshold RVM shows a weaker signal, and traditional interacting vacuum models a less
  pronounced one. Our H² result is consistent with that picture (the plain H² line cannot do it) but
  does not test their variants. Kardaddech et al., arXiv:2608.23633 (v1 2026-08-23, physics.gen-ph),
  fits generalised RVMs with an Ḣ term to CMB shift parameters, DESI DR2, Pantheon+ and H(z), and
  reports lower AIC and DIC than ΛCDM (abstract only; an unrefereed preprint).
- **Not verified:** the numbers inside those two papers (only abstracts were read); the Euclid DR1
  schedule beyond the Observatoire de Paris statement; whether any other Euclid cosmology paper exists
  (the search scope is in §2.3).
- **Not verified:** that DESI's published central values for the asymmetric wₐ are posterior means
  rather than modes. The chains agree with them to within 0.005, which does not settle which.
- **How the sources were read.** The arXiv HTML of 2503.14738v3, 2404.03002v3 and 2611.15987, the
  Zenodo record, and the ESA and Observatoire de Paris pages were downloaded and read as raw text, and
  every number above was taken from that text. The abstract pages of 2611.16480, 2512.20616 and
  2608.23633 and a phys.org news item were read only through a summarising fetch tool.
- **Not done:** a DESI-likelihood fit, an independent re-implementation of the DR1 ρ, the Euclid fit
  (no data), and any UI change (nothing is deployed or published; the repository stays private).

#### 10. References

1. DESI Collaboration (2025). *DESI DR2 Results II: Measurements of Baryon Acoustic Oscillations and
   Cosmological Constraints.* **arXiv:2503.14738v3**; Phys. Rev. D 112, 083515. Eqs. 23–28, Table 6,
   Sec. VII.
2. DESI Collaboration (2025). *DESI DR2 Results II: Supplementary data.* Zenodo,
   **doi:10.5281/zenodo.16644577**, CC BY 4.0 (the cosmology chains).
3. DESI Collaboration (2024). *DESI 2024 VI: Cosmological Constraints from the Measurements of
   Baryon Acoustic Oscillations.* **arXiv:2404.03002v3**. Eqs. 30–32; Δχ²_MAP −8.7, −15.2, −18.1.
4. Euclid Collaboration, Hartley et al. (2026). *Euclid Data Release 1 (DR1): Photometric-redshift
   pipeline overview and validation.* **arXiv:2611.15987v1**.
5. Euclid Collaboration, Ruffenach et al. (2026). *Euclid Data Release 1 (DR1): An overview of the
   Science Ground Segment architecture and operations.* **arXiv:2611.16480v1**.
6. ESA, Euclid DR1 page, cosmos.esa.int/web/euclid/euclid-dr1 (DR1-Foundation, 12 Nov 2026).
7. de Cruz Pérez, J., Gómez-Valent, A., Solà Peracaula, J. (2025–26). *Dynamical Dark Energy models in
   light of the latest observations.* **arXiv:2512.20616v3**.
8. Kardaddech, L. et al. (2026). *Testing the running vacuum model in light of DESI-DR2
   Measurements.* **arXiv:2608.23633v1**.
9. Basilakos, S., Polarski, D., Solà, J. (2012). arXiv:1204.4806; Solà Peracaula, J. et al. (2023).
   arXiv:2304.11157; Planck Collaboration (2020). arXiv:1807.06209 (as in `reproduction-note.md`).

---

*Prose and figures: see [`LICENSE`](../LICENSE) (proprietary, prospective notice). The DESI chains are
CC BY 4.0 and are cited, not redistributed; only derived moments and file hashes are committed.*

---

## Exact-background DESI DR2 fit

*Historical fit using direct evaluation of the model background.* [Source chapter](../whitepaper/dr2-exact-fit-20261117.md) · SHA-256 `f6f5403e672f0ba3748f13563f7a0d79d594fbb7b79bc1daeb0724a799e17840`.

### Imagined Cosmos — exact-background fit to DESI DR2 (no CPL step)

**Label: reproduction** for the late-time algebra and for DESI's own best fits. **Candidate new, needs independent
re-implementation** for the DR2-specific numbers of §1 and the full-CMB profile of §5.1 only (the prior-art search of §7 found no published fit of this
exact variant; two implementations, both mine, agree). Updated 19:40 IST with DES-Dovekie, a second Boltzmann code, the full Planck PR4 test (§5.1) and the scorecard. No discovery is claimed. Dated 2026-11-17, written about 18:10
Asia/Jerusalem (IST, UTC+2). Companion to [`dr2-update-20261117.md`](#desi-dr2-update) (the CPL route), which stays
unchanged.

> Direction 1 of that note: fit the exact Running Vacuum Model background directly to the DESI DR2 BAO measurements and
> covariance, a compressed CMB prior and the three public supernova likelihoods, with no (w₀, wₐ) step, and say whether the
> CPL-route conclusion changes.

#### Scorecard (standing, founder 2026-11-17)

Six tests for this note's exact-background fit (the full-Planck test of §5.1 has its own card there). One evidence pointer each.

| Test | Status | Evidence |
|---|---|---|
| **New**: survives the prior-art search | **Candidate** (needs re-implementation) | §7: no published fit of this conserved-matter H² variant to DR2 BAO + CMB + supernovae, arXiv-only search; the late-time algebra is elementary and asserted in-house by #2385. |
| **Testable**: predicts a difference from ΛCDM larger than the next release's error bars | **No** | §2, §5.1: late-time distances are exactly ΛCDM's; the early-gravity form moves S8 by +0.002 to +0.010 and D_V/r_d not at all. |
| **Pre-registered**: timestamped before the data | **No** | Run after DESI DR2, the compressed result and the full-CMB result were seen; thresholds in `eval/eval-exact.mjs` were set after the first pass. The Euclid pre-registration is a separate note (`prereg-euclid-dr1-v0-20261117.md`). |
| **Explains a known puzzle** (DESI evolving DE, H₀, S8) with no more free parameters | **No** | §1, §5.1: RVM gains ≤ 1.8 against w₀wₐ's 7.5–17.9; H₀ = 72.3 costs Δ = +8; S8 rises. |
| **Confirmed by data at ≥3σ** | **No** | Best Δ ≈ −1.8 (about 1.4σ) with the full likelihood; the compressed-prior 2σ (Δχ² 3.2–4.8) did not survive. |
| **Independently reproduced** | **Partly** | §4: DESI's CAMB best fits reproduced (χ² to 0.1, CamSpec to 0.4), CLASS and CAMB agree to 2 × 10⁻⁵, TypeScript = Python; no third party has re-run the ν result. |

---

#### 1. Answer in one table

The model is the one in `theory.ts`, E²(z) = [Ωₘ(1+z)³ + Ω_Λ − ν]/(1−ν), extended with photons and neutrinos so it can
reach recombination (§3). Data: DESI DR2 BAO (13 numbers, full covariance) + DESI's compressed prior on (θ\*, ω_b, ω_bc) +
one supernova sample (offset marginalised). ΛCDM is the same code with ν = 0 and w₀wₐCDM the same code with the CPL
background, so every Δχ² is "fitted the same way". ν is confined to the project's guardrail |ν| ≤ 0.1 unless it says "free".

| Combination | ΛCDM χ²_min (DESI's CAMB fit) | w₀wₐ Δχ² (DESI's) | **A**: ν\*, Δχ² (RVM vs ΛCDM) | A, ν free: ν\*, Δχ², H₀ | **B**: ν\* [Δχ²=1 interval], Δχ² |
|---|---|---|---|---|---|
| DESI+CMB prior | 15.049 (15.142) | 7.95 (8.01) | +0.100 (edge), 1.28 | 0.444, 4.73, 92.7 | **0.0244** [0.013, 0.035], **4.75** |
| +Pantheon+ | 1420.838 (1420.938) | 7.53 (7.57) | +0.100 (edge), 1.20 | 0.436, 4.37, 91.9 | **0.0220** [0.011, 0.033], **3.92** |
| +Union3 | 43.476 (43.576) | 13.73 (13.78) | +0.100 (edge), 1.21 | 0.437, 4.41, 92.0 | **0.0224** [0.011, 0.033], **4.03** |
| +DES-SN5YR | 1664.541 (1664.649) | 17.92 (17.98) | +0.100 (edge), 1.13 | 0.429, 4.02, 91.1 | **0.0199** [0.009, 0.031], **3.20** |
| +DES-Dovekie (recalibrated DES, added 18:30; no DESI fit exists) | 1650.156 (n/a) | 10.73 (n/a) | +0.100 (edge), 1.18 | 0.434, 4.24, 91.6 | **0.0212** [0.010, 0.032], **3.66** |

*A0 (the treatment of §5 with no recombination response): the ν profile is flat, |Δχ²| < 10⁻¹¹, on all four rows; ν is
exactly degenerate with H₀.* The three treatments differ in how the compressed CMB prior is coupled to ν (§5); none is a
full CMB likelihood. Treatment A is the literal reading (prior on the model's own densities, exact θ\*, drag and
recombination epochs responding to the expansion rate). Treatment B reads the prior's ω_bc as the gravitating density
ω_bc/(1−ν). Sources and checks: §2, §4. χ² here is a data χ² (the sum of the three parts), not a distance to a
posterior centre. **Update (19:30 IST): treatment B's preference does not survive the full Planck PR4 likelihood (§5.1).**

For comparison, the CPL route of the earlier note gave (ν\* ± σ, χ²_min against the DR2 (w₀, wₐ) Gaussian, Δχ² over ΛCDM):
−0.0565 ± 0.0462, 8.41, 1.49 (DESI+CMB); −0.0028 ± 0.0305, 9.43, 0.01 (+Pantheon+); +0.0038 ± 0.0366, 14.71, 0.01 (+Union3);
+0.0275 ± 0.0301, 18.12, 0.84 (+DES-SN5YR). Its χ²_min and this table's χ² are different statistics; the comparable
quantity is Δχ² over ΛCDM.

#### 2. Does the conclusion change?

**The verdict does not change; the mechanism and the numbers do.**

- *Verdict.* The H² line does not explain DESI DR2's evolving dark energy. In the same pipeline w₀wₐCDM improves χ² over ΛCDM
  by 7.5–17.9 (this reproduces DESI's own CAMB-based best-fit Δχ² to 0.06, §4). The RVM improves it by at most 1.3 (A, inside
  the guardrail) or 3.2–4.8 (B): 60 %, 52 %, 29 % and 18 % of the w₀wₐ gain on DESI+CMB, +Pantheon+, +Union3, +DES-SN5YR.
  The more the supernova sample pushes evolving dark energy, the less the RVM keeps up. The recalibrated DES-Dovekie sample sits where
  the literature says it should, between Pantheon+ and the original DES-SN5YR (w₀wₐ 10.73; the RVM keeps 34 %), and changes nothing else.
- *Mechanism (new).* In the exact model, late-time E(z; ν, Ωₘ) is **exactly** ΛCDM's E(z; 0, Ωₘ/(1−ν)) (asserted at
  machine precision against `theory.ts`). BAO and supernovae alone cannot see ν. The CPL-route ν\* ≈ 0 ± 0.04 came from
  mapping the line to (w₀, wₐ) at fixed Ωₘ = 0.315, which is precisely what the exact degeneracy says one must not do: it
  attributed to ν a shift that Ωₘ absorbs. In the exact fit ν enters only through the early expansion rate (H² carries
  1/(1−ν) at all times). Even there it is exactly degenerate with H₀: (1−ν)·S(a; ν, h) = S(a; 0, h√(1−ν)), so with the CMB prior
  on the model's own densities and no response of recombination to H the likelihood is invariant under
  (ν, h) → (0, h√(1−ν)). ν is then fixed only by an absolute H₀ (arithmetic, not a fit: H₀ = 73.04 would need ν = 0.124 and
  H₀ = 67.4 would need ν = −0.029 on the DESI+CMB row) or by how the CMB prior is read.
- *Numbers.* Where ν does get a value, A gives a runaway (ν\* = 0.43–0.44, H₀ = 91–93, G_eff = 1.8 G, Δχ² 4.0–4.7, outside any
  perturbative or physical domain; inside the guardrail the best point is the edge, Δχ² ≈ 1.1–1.3). B gives ν\* = 0.020–0.024 ± 0.01
  with Δχ² = 3.2–4.8, about 1.8–2.2σ for one parameter; this is larger than the CPL route's "at most 1.5" and is **not**
  dark-energy evolution: it is G_eff/G − 1 = 2.0–2.5 % in the radiation and matter eras relieving the BAO–CMB tension (H₀ = 69.4
  instead of 68.4). It is assumption-dependent (it exists only if the CMB sees the gravitating density), and **it does not survive the full Planck PR4 likelihood**
  (§5.1): at ν = 0.02 the full CMB + BAO fit gains about 1.1, not 4.6, and its profile is flat from 0 to 0.05.
  ν\* in B moves by ≤ 0.0002 and Δχ² by ≤ 0.07 on all four rows when the θ\* mean is the paper's rounded value, and by ≤ 0.0004
  and ≤ 0.15 on the DESI+CMB row when z\* is moved by ±0.1.

#### 3. Method

Code: `src/lib/physics/exact-background.ts` (physics) and `exact-fit.ts` (likelihood, Levenberg–Marquardt, ν profile),
both pure, dependency-free TypeScript with no I/O; data in `data/dr2-exact/`; Python reference
`scripts/exact_rvm_reference.py` (numpy/scipy, full supernova samples).

- **Background.** S(a) = H²/(100 km/s/Mpc)² = [Σᵢ ωᵢ(a) + h²(1−ν) − Σᵢ ωᵢ,₀]/(1−ν), i.e. ρ_Λ(H) = ρ_Λ,₀ + 3ν(H² − H₀²)/8πG
  with every conserved species gravitating as in the Friedmann line, matter conserved (this is `theory.ts`'s line; ν = 0 is flat
  ΛCDM). Species: baryons, CDM, photons (T = 2.7255 K), two massless neutrinos and one 0.06 eV massive neutrino with
  N_eff = 3.044, the DESI base model. The massive-neutrino density comes from the Fermi–Dirac integral (table + 4-point
  Lagrange). w₀wₐCDM replaces the vacuum term by the CPL dark-energy density.
- **Distances.** D_M, D_H, D_V by Gauss–Legendre quadrature (32 nodes on z ≤ 2.5, 64 in ln(1+z) beyond); sound horizons
  r_s(z) = ∫c_s/H dz from 0 to a(z) in the model's own H (48 nodes), c_s with R_b = 3ω_b/(4ω_γ)·a.
- **Early sector (calibrated to CAMB through DESI's public files, `scripts/calibrate-early-sector.py`).** z_drag: CAMB's value
  is a very weak function of the densities; ln z_d is linear in (ln ω_b, ln ω_c) with exponents 0.049 and 0.008 and rms
  0.74 ppm over the 11,534 rows of DESI's own ΛCDM chain (DESI+compressed CMB), so that regression is used. z\*: the Hu &
  Sugiyama (1996) fit times 0.9983 (the Eisenstein & Hu 1998 z_d fit, 1020 against CAMB's 1060, would bias r_d by 2.5 % and was not used), the constant that DESI's eight best-fit χ²_CMB values require (0.99825–0.99833). With CAMB's
  own z_drag this code's sound-horizon integral reproduces CAMB's rdrag to 1.5 ppm (std 25 ppb) at 300 chain points. For
  ν ≠ 0 the fit formulas are fed the gravitating density ω_m/(1−ν) with the thermodynamic ω_b unchanged ("matched"); the
  unmatched alternative is treatment A0.
- **Data, all public, pinned by commit and SHA-256 (`scripts/prepare-dr2-exact-data.py`).** BAO: the 13 DR2 values and
  full 13 × 13 covariance that DESI's Cobaya likelihood reads (CobayaSampler/bao_data @ bb0c1c9009dc, `desi_bao_dr2/
  desi_gaussian_bao_ALL_GCcomb_{mean,cov}.txt`); the means equal Table IV of arXiv:2503.14738v3. Observed: the covariance file's
  diagonal errors are 0.2–6.5 % larger than the errors printed in Table IV (largest: LRG3+ELG1 D_M/r_d, 0.162 vs 0.152);
  the file is what DESI's likelihood code reads and reproduces DESI's χ²_BAO to 0.005 (§4), so it is used as is. CMB prior:
  DESI's Gaussian on (θ\*, ω_b, ω_bc), taken unrounded from the `CMB_standard_compression_PR4` block of the best-fit
  configuration in Zenodo 16644577 (θ\* mean 0.01041027; the paper prints 0.01041 in Eq. 35, a rounding of up to 2σ
  in θ\*, whose effect is in §2). Supernovae: CobayaSampler/sn_data @ 61d96434cafc, treated as in Cobaya's
  likelihoods (D_L = (1+z_HEL)·D_M(z_HD), offset marginalised; Pantheon+ with z_HD > 0.01, 1590 supernovae, STAT+SYS
  covariance; DES-SN5YR original release, 1829 supernovae, covariance covsys + diag(MUERR_FINAL²); Union3, 22 UNITY1.5 bins).
  The official DES repository now carries the recalibrated "Dovekie" release instead; the original is used because that is
  what DESI DR2 used.
- **Supernova sufficient statistics.** With the offset marginalised, χ²_SN is a quadratic form in f(z) = 5 log₁₀ D_M(z) at the
  supernova redshifts. The preparation script interpolates f between 64 knots (4-point Lagrange in ln z; Union3 uses its 22
  bins exactly) and stores (c, b, M) with χ²_SN = c − 2b·f + f·M·f, 100 KB per sample. The interpolation error against the
  full likelihood is ≤ 1.5 × 10⁻⁴ in χ² over six models (including ν = 0.3, H₀ = 90). The raw files (84 MB) are not committed.

#### 4. Validation against DESI's own CAMB-based fits

DESI ships best fits with the same BAO data, the same compressed prior and the same supernova likelihoods (Zenodo 16644577,
`iminuit/{base,base_w_wa}/*CMB-compressed*/bestfit.minimum.txt`, summarised with provenance in `data/dr2-exact/desi-bestfits.json`).
All of these are asserted in `eval/eval-exact.mjs`:

| Quantity | This code | DESI (CAMB) |
|---|---|---|
| ΛCDM χ²_min, four combinations | 15.049, 1420.838, 43.476, 1664.541 | 15.142, 1420.938, 43.576, 1664.649 (−0.09 to −0.11) |
| w₀wₐ − ΛCDM Δχ² | 7.946, 7.528, 13.730, 17.921 | 8.010, 7.566, 13.783, 17.977 (−0.04 to −0.06) |
| ΛCDM best-fit H₀ | 68.358, 68.252, 68.264, 68.145 | 68.357, 68.250, 68.262, 68.141 |
| w₀wₐ best fit (w₀, wₐ), DESI+CMB | (−0.448, −1.636) | (−0.446, −1.644) |
| χ²_SN at DESI's best-fit parameters | within 0.002 of DESI's (Pantheon+ 1405.66, Union3 28.33, DES-SN5YR 1648.96) | |
| r_drag at DESI's best-fit parameters | within 1.2 ppm of CAMB's | |
| TypeScript (compressed SN) vs Python (full SN) | agree to 3 × 10⁻⁵ in χ², 2 × 10⁻⁸ in ν\* (B) | |

Second Boltzmann code (`scripts/boltzmann-crosscheck.py`, `data/dr2-exact/boltzmann-crosscheck.json`, eval check 7). CAMB 2.0.5 and CLASS
v3.4.3 with HyRec recombination, 12 points around DESI's ΛCDM posterior (ω_b ± 3 × 10⁻⁴, ω_c ± 2 × 10⁻³, H₀ ± 1), same N_eff, Σmν
and Y_He. Worst relative differences:

| | z\* | z_drag | r_drag | θ\* |
|---|---|---|---|---|
| CLASS vs CAMB | 2.2 × 10⁻⁵ | 2.2 × 10⁻⁵ | 1.6 × 10⁻⁵ | 1.5 × 10⁻⁵ |
| this code vs CAMB | 1.1 × 10⁻⁴ | 1.2 × 10⁻⁵ | 6.3 × 10⁻⁶ | 6.7 × 10⁻⁵ |
| this code vs CLASS | 1.1 × 10⁻⁴ | 3.4 × 10⁻⁵ | 2.2 × 10⁻⁵ | 6.6 × 10⁻⁵ |

The two Boltzmann codes agree to 2 × 10⁻⁵, so the z\* calibration does not hinge on one code. In CLASS with `G_scale` = 1/(1−ν) (§5.1) the matched early sector reproduces the response to ν: θ\* to ≤ 1.2 × 10⁻⁴ and r_drag to ≤ 1.4 × 10⁻⁴ for ν = −0.02…0.1, with the drag and recombination epochs responding 0.81–0.84 of CLASS's (eval check 7).

This code's z\* is 1 × 10⁻⁴ above both (θ\*
5.6 × 10⁻⁵ low, 0.22 σ of DESI's θ\* prior); that is the residual 0.1 in χ² against DESI's CAMB fit below, shared by ΛCDM and RVM.

The residual 0.1 in χ² is the calibration limit of z\*; it is the same for ΛCDM and RVM and cancels in every Δχ². DESI's
published Δχ² with the *full* CMB (Table 6: 12.5, 10.7, 17.4, 21.0) is larger than the compressed-prior values above, as
DESI notes; it is not the comparison used here.

#### 5. The three treatments, and why none is a full answer

The compressed prior was built for modifications after recombination ("independent of the late-time evolution", DESI
Sec. IV.2). The H² line also changes the expansion before recombination, so the prior is outside its stated domain; what
follows brackets the effect, it does not remove it.

- **A0** (diagnostic): prior on the model's own densities, exact θ\*, recombination and drag epochs unchanged. All observables are
  ratios of distances, so (ν, h) ≡ (0, h√(1−ν)): the profile is flat, Δχ² = 0.
- **A** (literal): as A0 but the epochs respond to the faster expansion (through the CAMB-calibrated density exponents, 0.008 for
  z_drag). This one small thermodynamic response is the only source of ν-dependence, a slope of about −0.125 in χ² per 0.01 of ν,
  which carries ν to 0.44 and H₀ to 92. Not credible as a measurement; it shows how weak the sensitivity is.
- **B**: the prior's ω_bc is read as the gravitating density ω_bc/(1−ν) (the CMB measures Gρ). This couples ν to ω_bc/h² and
  breaks the degeneracy. Its H² → H²/(1−ν) also rescales radiation, which acts like a small dark-radiation excess
  (an arithmetic reading of the model, not a fit to N_eff).
A self-consistent treatment needs the model's perturbations in a Boltzmann code, which does not exist here (§8).

##### 5.1 Treatment B against the full Planck PR4 CamSpec likelihood (added 2026-11-17, about 19:30 IST)

The coordinator's next step: replace the compressed prior by the full likelihood, with the same 1/(1−ν) early gravity and
consistent perturbations, by best-fit minimisation and a ν profile, not a chain.

*Model.* The conserved-matter H² line is GR with G_eff = G/(1−ν) and a cosmological constant (§3). A 47-line patch to CLASS v3.4.3
(`scripts/class-g-scale.patch`) adds one input parameter, `G_scale`, that multiplies Newton's constant wherever CLASS uses it: the
Friedmann equation, the photon and neutrino densities (T_cmb stays the physical temperature), the baryon number density in
recombination, and the perturbation equations. With G_scale = 1/(1−ν), input fractions Ω = G_scale·ω/h² and H₀ the actual
expansion rate, CLASS is that model with HyRec recombination and full perturbations. §4 shows the matched early sector reproduces its
response in θ\* and r_drag to ≤ 1.4 × 10⁻⁴ for |ν| ≤ 0.1.

*Likelihoods* (Cobaya 3.6.2 native, `planck_native_data` v1): Planck PR4 CamSpec TTTEEE (9915 points) + native low-ℓ TT and EE
(sroll2) + Planck **PR3** lensing (a stand-in for DESI's Planck PR4 + ACT DR6 lensing, which needs another package) + DESI DR2 BAO. No BBN
(Y_He fixed at 0.2454), N_eff = 3.044, one 0.06 eV neutrino. Best fits by BOBYQA, warm-started along the exact (ν, h) background
degeneracy, 2–4 passes per point with shrinking step; `scripts/planck-geff-profile.py`, results in `data/dr2-exact/planck-geff-profile.json`.

*Validation.* At DESI's CAMB best-fit point this pipeline gives χ² CamSpec 10547.21 (DESI 10547.63), BAO 11.945 (11.971); low-ℓ TT 22.67
native (22.60 clik) and EE 390.09 sroll2 (396.04 SimAll clik, a different likelihood). Its own ν = 0 best fit has H₀ = 68.216 (DESI's CAMB
68.219), ω_b = 0.022306 (0.022307), ω_c = 0.117469 (0.117466), CamSpec χ² 10547.05.

*Result* (Δ relative to ν = 0, same pipeline; −2 ln posterior includes the Gaussian priors on the calibration parameters):

| ν | G_eff/G | Δ(−2 ln post), full CMB + BAO | CamSpec | low-ℓ TT+EE | lensing | BAO | H₀ | Δχ², compressed prior (B) | passes |
|---|---|---|---|---|---|---|---|---|---|
| -0.03 | 0.9709 | **+4.17** | +2.83 | +1.00 | -0.29 | +0.37 | 67.09 | +17.88 | 3 |
| -0.01 | 0.9901 | **+1.32** | +0.90 | +0.52 | -0.19 | +0.00 | 67.86 | +4.56 | 3 |
| +0.00 | 1.0000 | **+0.00** | +0.00 | +0.00 | +0.00 | +0.00 | 68.22 | +0.00 | 3 |
| +0.01 | 1.0101 | **-0.52** | -0.48 | +0.04 | -0.24 | +0.25 | 68.56 | -3.08 | 3 |
| +0.02 | 1.0204 | **-0.96** | -0.65 | -0.35 | -0.04 | +0.14 | 68.95 | -4.60 | 4 |
| +0.03 | 1.0309 | **+0.12** | +0.60 | -0.54 | -0.01 | -0.00 | 69.32 | -4.49 | 4 |
| +0.05 | 1.0526 | **-1.84** | -1.38 | -0.92 | -0.84 | +0.50 | 70.11 | +0.91 | 4 |
| +0.07 | 1.0753 | **+2.17** | +2.05 | -0.39 | +0.68 | -0.48 | 71.06 | +13.77 | 3 |
| +0.10 | 1.1111 | **+7.85** | +6.26 | -1.02 | +0.36 | +0.27 | 72.26 | +48.62 | 4 |

- **B's compressed-prior preference does not survive.** At ν = 0.02 the compressed profile gains 4.6; the full likelihood gains
  0.96 (CamSpec -0.65, low-ℓ -0.35, BAO +0.14). The compressed prior, which
  pins ω_bc to 0.9 %, was about three times too tight in ν: its profile rises by +4.6 at ν = −0.01 where the full one rises by +1.32.
- **The full CMB + BAO profile is flat from ν = 0 to 0.05** (Δ between -1.84 and +0.12; the minimiser's noise is about
  0.3–0.5), rises by +4.17 at ν = −0.03, by +2.17 at 0.07 (still falling with passes) and by +7.85 at 0.10. Planck allows G_eff/G − 1 of roughly −3 % to +8 % at 2σ with no BBN
  prior, and the best fit sits at ν ≈ 0.02–0.05 with Δ ≈ -1.8 (about 1–1.4σ). A quadratic through |ν| ≤ 0.05 gives vertex
  0.044, half-width at Δ = 1 of 0.032; it is a summary of a flat profile, not a measurement.
- **H₀ follows the degeneracy**: 68.2 at ν = 0, 69.0 at 0.02, 70.1 at 0.05, 72.3 at 0.10. A 5 % rescale of early gravity buys 2 km/s/Mpc at no
  cost in χ², and ν = 0.10 (H₀ = 72.3) costs Δ ≈ +8: the Hubble tension is not removed for free. BBN, which would constrain G_eff at the
  few-per-cent level, is not included.
- **S8 does not improve** (CLASS best fits, `data/dr2-exact/planck-geff-s8.json`): the S8 = σ₈√(Ω̃ₘ/0.3) a ΛCDM analysis of lensing would infer, with Ω̃ₘ the
  gravitating matter fraction, is 0.8028 at ν = 0, 0.8053 at 0.02 and 0.8127 at 0.05: it goes up by +0.002 to +0.010.
- **Adding Pantheon+** (compressed statistics, same fit): Δ(0.02) = -0.00, i.e. nothing, as the exact degeneracy says the supernovae carry no information on ν.
- Convergence: points with |ν| ≤ 0.03 moved by ≤ 0.2 in the last pass; ν = 0.05, 0.07 and 0.10 were still creeping down by 0.1–1.7 in their last
  pass and are upper bounds on the profile there, not converged values (ν = 0.07 dropped from +8.8 to +2.2 between passes).

**What survives.** The exact late-time degeneracy and the verdict (the line cannot explain DESI's evolving dark energy: its best Δ against
ΛCDM is ≈ −1.8, w₀wₐ gains 7.5–17.9) survive. Treatment B's 2σ preference and its ν\* = 0.020–0.024 ± 0.01 do not: they were an artefact of the compressed
prior. What the full likelihood adds is a first measurement of the early-gravity rescale this model implies, ν = 0.04 ± 0.03 (flat),
which is a low-significance **candidate new** result that needs an independent re-implementation, a BBN prior and PR4 + ACT lensing before it is
worth a claim. This replaces the statement in §2 and §7 that treatment B would conflict with published bounds on the early gravitational constant: those bounds
(arXiv:1602.00809, 1702.00742) are for scalar-tensor models with a varying G and cannot be transferred; the direct test above shows no conflict.

| Test | Status (this section) | Evidence |
|---|---|---|
| **New** | **Candidate** | §7: no published fit of this line against Planck PR4 CamSpec found (arXiv only); needs re-implementation. |
| **Testable** | **No** | ν = 0.02–0.05 ± 0.03 moves S8 by +0.002 to +0.010 and leaves D_V/r_d unchanged: below any release's errors I can name. |
| **Pre-registered** | **No** | Run after seeing the compressed result; thresholds in `eval/eval-exact.mjs` check 8 were set after the first pass. |
| **Explains a known puzzle with no more free parameters** | **No** | DESI evolving DE: Δ ≥ −1.8 vs 7.5–17.9; H₀: 72.3 costs Δ = +8; S8: goes up. |
| **Confirmed at ≥ 3σ** | **No** | Best Δ ≈ −1.8 (1.4σ). |
| **Independently reproduced** | **Partly** | DESI's CAMB fits and CamSpec χ² reproduced to 0.1 and 0.4; two Boltzmann codes agree to 2 × 10⁻⁵; nobody else has re-run the ν profile. |

#### 6. Checks (CI) and how to reproduce

`npm test` (physics regression + `tests/exact-fit.test.cjs`, 10 tests) and `npm run eval` (the unchanged `eval/eval.mjs`, then
`eval/eval-exact.mjs`, 40 checks). No existing eval or test was edited; `package.json` only chains the new files. The new eval
asserts data integrity (SHA-256 manifest, Table IV values, supernova compression error), the exact algebra, the validation of
§4, TypeScript = Python on all four combinations and three treatments, and the conclusion of §2.

```bash
# full-CMB test (§5.1; needs the patched CLASS, Cobaya, the native Planck data; the results are pinned in data/dr2-exact/planck-geff-profile.json)
python3 scripts/boltzmann-crosscheck.py --out data/dr2-exact/boltzmann-crosscheck.json
python3 scripts/planck-geff-profile.py minimize --packages PKG --nu 0.02 --out RUN/nu0.02/mn --lensing
python3 scripts/planck-profile-summary.py --runs RUN --out data/dr2-exact/planck-geff-profile.json

python3 scripts/prepare-dr2-exact-data.py --raw /tmp/dr2-raw --out data/dr2-exact --fetch   # 84 MB, SHA-256 pinned
python3 scripts/fetch-dr2-bestfits.py --out /tmp/dr2-bestfits                                  # 50 MB kept, 1.4 GB peak
python3 scripts/calibrate-early-sector.py --files /tmp/dr2-bestfits --out data/dr2-exact
python3 scripts/exact_rvm_reference.py --raw /tmp/dr2-raw --out data/dr2-exact/python-reference.json
```

#### 7. Prior art, and what was read

Search scope: arXiv API queries (title/abstract/all-field, 30 queries over running vacuum, Λ(H), vacuum decay, interacting
vacuum, DESI DR2, DESY5/Union3/Pantheon+, effective gravitational constant at recombination), 2026-11-17. ADS, INSPIRE and
Google Scholar were not searched, and a paper that fits this variant under another name (for example "running G with Λ(t)")
could be missed. Read in full text: arXiv:2512.20616v3 (model definition and data sections) and 2608.23633v1 (model and
conservation equations). Read as abstracts: 2502.12915, 2604.16564, 2610.33729, 2607.26050, 2609.01632, 2610.41780, 2502.17792,
2605.30259, 2609.26566, 1602.00809, 1702.00742, astro-ph/0212360. In-house: the bodies of open PRs #2385 (DR2 BAO likelihood +
exact late-time degeneracy), #2388 and #2389 (matter-exchange variant); their BAO fixtures are byte-identical to the ones used
here (same Cobaya commit), which confirms the data and nothing else.

- **No published fit of this exact variant** (matter conserved, ρ_Λ(H) = ρ_Λ,₀ + 3ν(H² − H₀²)/8πG, i.e. the Friedmann line) to DR2
  BAO + compressed CMB + Pantheon+/Union3/DES-SN5YR was found.
- The published RVM-versus-DR2 analyses fit the **matter-exchange** variant (ρ_dm ∝ a^{−3(1−ν)}, a different model): de Cruz
  Pérez, Gómez-Valent, Solà Peracaula, arXiv:2512.20616 (DESI DR2 + Planck PR4 CamSpec through CLASS + Pantheon+ or DES-Y5,
  full perturbations, MCMC; finds the flipped RVM and RVM with threshold favoured, the canonical RVM less so), and Kardaddech et al.,
  arXiv:2608.23633 (an H² + Ḣ vacuum with exchange, CMB shift parameters, DR2, Pantheon+, H(z); lower AIC/DIC than ΛCDM; abstract
  and the conservation equations only). They do not test this variant and do not use Union3 or DES-SN5YR in the same fit.
- The late-time algebra is elementary (E² is ΛCDM at Ωₘ/(1−ν)); #2385 already asserts it in-house. The early-universe half is a
  constraint on the early gravitational constant, G_eff = G/(1−ν). Published bounds on it come from scalar-tensor models with a time-varying G (G_rec/G₀ < 1.0056 at
  95 % from Planck 2015, arXiv:1602.00809; G_rec/G₀ − 1 < 1.9 × 10⁻³ at 95 % with BAO, arXiv:1702.00742; a Planck forecast δG/G ≲ 0.028,
  astro-ph/0212360; all abstract-level) and cannot be transferred to a constant rescale of the whole Friedmann line. The direct test of §5.1 (full Planck PR4 CamSpec
  + BAO, patched CLASS) finds ν = 0.04 ± 0.03 with a flat profile, which is the same order as the Planck forecast and not in conflict with it.

Label under the project rule: the DR2-specific numbers are *candidate new, needs independent re-implementation*. They are
low-significance, assumption-dependent and probably superseded by the full-CMB G bounds above, which is why nothing here is
called new.

#### 8. Limitations and not verified

- **Compressed prior outside its domain** (§5): treatments A/A0/B bracket it. A real answer needs the RVM H² line in CLASS/CAMB with
  its perturbation equations, which this phenomenological variant does not specify.
- **Calibrations rest on DESI's CAMB runs**: z\* is a constant factor fitted to eight best fits (spread 0.01 %), valid near the DESI
  posterior; z_drag is a local power law. Both were cross-checked against CLASS + HyRec (§4: z\*, z_drag, r_drag, θ\* agree to ≤ 1.1 × 10⁻⁴, CLASS and CAMB to 2 × 10⁻⁵).
- **One neutrino setting** (one 0.06 eV species, N_eff = 3.044); no Σmν, N_eff or curvature freedom, no BBN prior.
- **No H₀ information** in any fit (as in DESI's). ν is a free direction against H₀ (§2); I did not add SH0ES or Planck H₀.
- **Supernova systematics**: DES-SN5YR is the original release; DES-Dovekie (the recalibrated sample) was added in a rerun (§1). The
  Pantheon+ cut and covariance follow Cobaya's, not a re-derivation from the Pantheon+ paper.
- **Not verified**: the numbers inside the full-CMB G bounds (abstracts only); that treatment B's mapping to ΔN_eff-like radiation
  is more than arithmetic; the TypeScript and Python code share my physics reading, so agreement is a check of the
  implementation, not of the physics (the physics checks are the DESI comparisons).
- **Full-CMB test (§5.1)**: no BBN (Y_He fixed), N_eff fixed, Planck PR3 lensing instead of PR4 + ACT DR6, native low-ℓ likelihoods (sroll2 EE, not SimAll),
  derivative-free best fits whose noise is 0.3–0.5 (points above ν = 0.03 not converged), a single patched code (CLASS v3.4.3 + `class-g-scale.patch`), no chain, no
  posterior. The profile is a summary of a flat likelihood.
- **Statistics**: Δχ² = 1 intervals are profile crossings; "σ" for Δχ² = 3–5 and one parameter is the Gaussian reading.

#### 9. Next

Done since the first version: DES-Dovekie, a second Boltzmann code, the full Planck PR4 CamSpec test (§5.1). Next, in order: (1) the Euclid pre-registration,
`prereg-euclid-dr1-v0-20261117.md`, stamped before any Euclid cosmology product; (2) the full-CMB ν profile with a BBN prior (Y_He and D/H as functions of G_eff),
Planck PR4 + ACT DR6 lensing and a chain, to turn the flat profile into an interval and to see whether the H₀ direction survives BBN; (3) a supernova-free
low-z (BAO-only) w₀wₐ significance, the test that would move the Euclid credence (pre-registration §6).

#### 10. References

0. DES Collaboration (2025), DES-Dovekie, arXiv:2511.07517 (read through Cobaya's loader only). CLASS v3.4.3 (Blas, Lesgourgues, Tram), CAMB 2.0.5, Cobaya 3.6.2, `CobayaSampler/planck_native_data` v1 (CamSpec NPIPE, sroll2, low-ℓ TT) and `planck_supp_data_and_covmats` v2.1 (PR3 lensing).
1. DESI Collaboration (2025). DESI DR2 Results II. arXiv:2503.14738v3; Phys. Rev. D 112, 083515. Table IV, Table 6, Sec. IV.2, Eqs. 35–36.
2. DESI Collaboration (2025). DESI DR2 Results II: Supplementary data. Zenodo doi:10.5281/zenodo.16644577 (CC BY 4.0).
3. CobayaSampler/bao_data @ bb0c1c9009dc76d1391300e169e8df38fd1096db; CobayaSampler/sn_data @ 61d96434cafc2770928322c38e5a750e686368ae;
   CobayaSampler/cobaya (SN likelihood classes, read 2026-11-17).
4. Brout et al. (2022), Pantheon+, arXiv:2202.04077. DES Collaboration (2024), DES-SN5YR, arXiv:2401.02929. Rubin et al. (2023), Union3,
   arXiv:2311.12098.
5. Hu & Sugiyama (1996), ApJ 471, 542 (z\* fit); Eisenstein & Hu (1998), ApJ 496, 605 (the z_d fit it replaces here).
6. de Cruz Pérez, Gómez-Valent, Solà Peracaula, arXiv:2512.20616v3; Kardaddech et al., arXiv:2608.23633v1; arXiv:2502.12915v2;
   arXiv:1602.00809v2; arXiv:1702.00742v2; Zahn & Zaldarriaga, astro-ph/0212360.
7. In-house: PRs #2385, #2388, #2389 (open, stacked); `whitepaper/dr2-update-20261117.md` (PR #2518).

---

*Prose and figures: see [`LICENSE`](../LICENSE) (proprietary, prospective notice). DESI chains and best-fit files are CC BY 4.0 and
are cited, not redistributed; only derived summaries and file hashes are committed.*

---

## Euclid preregistration

*Dated protocol reproduced from the original draft. See the timestamp record linked above.* [Source chapter](../whitepaper/prereg-euclid-dr1-v0-20261117.md) · SHA-256 `b7445c3ad1826d99fdb13c34feab129947a3df5b98c0adfee73e5b2b7f168523`.

### Pre-registration (draft v0): Euclid's first cosmology release against evolving dark energy

**Label: pre-registration of a test between two published hypotheses. Nothing here is a new effect and nothing is claimed as new.**
Drafted 2026-11-17 about 19:35 Asia/Jerusalem (IST, UTC+2), before any Euclid cosmology product exists. Public data only. The
repository stays private; only a hash is timestamped (see `prereg/euclid-dr1-v0.stamp.md`).

Founder, 2026-11-17 about 19:2x IST: "Yes, and pre-register for Euclid (Recommended)": every note gets six scores; this agent's
next goal is one sharp prediction, written and timestamped before Euclid's June 2027 cosmology release. (The June 2027 date comes
from a partner-institute page and is unconfirmed; `whitepaper/dr2-update-20261117.md` §2.3.)

#### 1. The prediction in one paragraph

**Observable.** The (w₀, wₐ) posterior of the Euclid first cosmology release, Euclid probes combined with a CMB prior only (no DESI,
no supernovae), summarised by its mean **m_E** and covariance **C_E** exactly as Euclid publishes them.
**Prediction.** m_E lies within Euclid's own 95 % region of ΛCDM, (w₀, wₐ) = (−1, 0), and is closer, in Euclid's metric, to ΛCDM than
to the DESI DR2 evolving-dark-energy point (−0.752, −0.86). **Decision rule** in §5; it is fixed now and not changed after the data.
**Credence**: 0.60 that both parts hold (low confidence, §6).

#### 2. Candidate ideas, and why this one

| Idea (from this track) | What it predicts for Euclid | Testable by DR1? |
|---|---|---|
| The H² running-vacuum line, conserved matter (`dr2-exact-fit-20261117.md`) | Late-time E(z) is exactly ΛCDM's at Ωₘ/(1−ν); BAO and supernova distances identical. With the full Planck + DESI BAO fit its early-gravity form G_eff = G/(1−ν) has ν = 0.02–0.05 ± 0.03, which moves the S8 a ΛCDM analysis of lensing would infer by +0.002 to +0.010 (CLASS best fits, `data/dr2-exact/planck-geff-s8.json`). | **No**: no difference larger than errors. |
| Early-gravity rescale as a Hubble-tension fix | H₀ = 70.1 at ν = 0.05 for free in χ², 72.3 at ν = 0.10 at Δ = +8; S8 goes up, not down. | No, and it does not fix S8. |
| **DESI DR2 evolving dark energy** (not ours) | w₀wₐ gains Δχ² = 7.5–17.9 over ΛCDM in our pipeline (DESI's own best fits: 7.6–18.0), but the distance observables it predicts differ from ΛCDM by only ≤ 0.5 % in D_M/r_d and ≤ 0.8 % in D_H/r_d at z = 0.9–1.8 (best-fit DESI+CMB+DES-SN5YR, §4). | **Yes**, through Euclid's lensing and clustering amplitude and its own (w₀, wₐ) constraint, if C_E is tight enough (§5 power rule). |

Our own idea is untestable by Euclid, so it is the wrong thing to pre-register. The live question that Euclid can answer and that this
track's pipeline can score, and the one the North Star turns on, is whether the DESI signal persists. This note takes the ΛCDM side
because every test run in this track (exact degeneracy, Dovekie recalibration, full-CMB profile) found nothing that supports
the evolving-dark-energy side, and says so as a bet, not a theory.

#### 3. Hypotheses (points in the (w₀, wₐ) plane)

- **H0 (this prediction): ΛCDM**, **m_Λ** = (−1, 0). The exact RVM H² line and its G_eff variants are ΛCDM-like at late times and
  predict the same.
- **H1: DESI DR2 evolving dark energy**, **m_D** = (−0.752, −0.86), the DESI+CMB+DES-SN5YR posterior means
  (arXiv:2503.14738v3 Eq. 28; w₀ = −0.752 ± 0.057, wₐ = −0.86 +0.23 −0.20). Chosen as the strongest published claim (4.2σ), so that a
  win for H0 is against the hardest version of H1. The weaker DR2 combinations lie between the two points
  (Pantheon+ (−0.838, −0.62), Union3 (−0.667, −1.09)).

#### 4. Context from public data (derived here)

Distance observables of the DESI+CMB+DES-SN5YR best fits (Zenodo 16644577, `iminuit/{base,base_w_wa}/desi-bao-all_desy5sn_CMB-compressed-…`),
w₀wₐ against ΛCDM, same pipeline as `dr2-exact-fit-20261117.md`:

| z | D_M/r_d difference | D_H/r_d difference | D_V/r_d difference |
|---|---|---|---|
| 0.9 | −0.54 % | −0.06 % | −0.38 % |
| 1.1 | −0.44 % | +0.35 % | −0.18 % |
| 1.3 | −0.34 % | +0.61 % | −0.02 % |
| 1.5 | −0.25 % | +0.76 % | +0.09 % |
| 1.8 | −0.14 % | +0.83 % | +0.18 % |

Both hypotheses fit the BAO data DESI already has. Euclid's spectroscopic BAO alone cannot separate them (differences below 1 %); the
test needs Euclid's combined (w₀, wₐ) constraint, which is why the observable is the posterior and not a distance.

#### 5. Observable, statistic and decision rule (fixed now)

Let Δ = m_D − m_Λ = (0.248, −0.86), and from Euclid's published mean m_E and covariance C_E (Gaussianised if only marginals and a
correlation are given):

- d²_Λ = (m_E − m_Λ)ᵀ C_E⁻¹ (m_E − m_Λ), d²_D = (m_E − m_D)ᵀ C_E⁻¹ (m_E − m_D),
- **T = d²_D − d²_Λ** (twice the log likelihood ratio of H0 to H1 for two simple hypotheses), and **s² = ΔᵀC_E⁻¹Δ** (the separation of
  the two points in Euclid's metric).

**Validity (power) rule.** The test is scored only if Euclid publishes (w₀, wₐ) with its covariance for Euclid + CMB without DESI or
supernovae, and **s² ≥ 4**. Otherwise it is recorded as "not decisive", not as a result.

**Predictions of H0.** (P1) d²_Λ < 6.18 (ΛCDM inside the 95 % region, 2 dof); (P2) T > 0, with T ≈ s² ± 2s. If H0 is true and Euclid's
errors are Gaussian: P(P1 fails) = 4.6 %, P(d²_Λ ≥ 11.83) = 0.27 %, P(T < 0) = Φ(−s/2) (16 % at s = 2, 2.3 % at s = 4, 0.1 % at s = 6).
H1 predicts the opposite: T ≈ −s² ± 2s.

**Decision rule.**
1. **H0 falsified** if d²_Λ ≥ 11.83 (3σ for 2 dof) **or** T ≤ −6 (likelihood ratio against H0 of about 20).
2. **H1 falsified** if T ≥ +6 **and** d²_D ≥ 6.18.
3. Anything else is **inconclusive**, reported as such. No change of H1, of the CMB prior, of the Gaussianisation or of the thresholds after
   the data are seen. If Euclid publishes several analyses, the first one it labels its baseline for the combination above is used.

#### 6. Why 0.60, and what would change it

Evidence for H0: DESI's own caveats (the significance falls from 3.1σ to 2.4σ with the minimal CMB prior; it runs 2.8–4.2σ across the
three supernova samples); our DES-Dovekie rerun, where the recalibrated DES sample moves w₀wₐ's gain from 17.9 to 10.7
(`dr2-exact-fit-20261117.md` §1); the BAO–CMB tension that the exact line cannot explain. Evidence for H1: four DESI+CMB combinations
all prefer w₀ > −1, wₐ < 0 at 2.8–4.2σ, and the preference grew from DR1 to DR2 (2.5–3.9σ → 2.8–4.2σ), which is what a real effect does
and a fluctuation need not. A credence near 0.6 is a weak bet; it would move to 0.4 if the DESI DR2 Lyα or LRG systematics checks fail and
to 0.8 if a supernova-free low-z (BAO-only) combination reaches 3σ.

#### 7. Limits, stated plainly

- Euclid's DR1 errors are not known yet (14 % of the final area); if they are too large (s² < 4) the test returns nothing.
- Euclid's analysis choices (nuisance parameters, intrinsic alignments, baryonic feedback) can shift m_E; the rule uses what it publishes.
- The (w₀, wₐ) summary is the CPL parametrisation; a model that is not CPL-shaped can be right and still lose this test.
- This pre-registers a test of a published claim. It is **not** a new result and is scored "New: No" below.
- The release date is unconfirmed (§ header); if the cosmology release is split or delayed, the rule applies to the first release that meets the validity rule.

#### 8. Scorecard

| Test | Status | Evidence |
|---|---|---|
| **New** | **No** | The hypotheses are published (DESI DR2: arXiv:2503.14738v3; ΛCDM); the test design is standard. |
| **Testable** (difference from ΛCDM larger than next release's errors) | **Not yet known** | §4: BAO differences ≤ 0.8 %; the (w₀, wₐ) separation s² in Euclid's metric is known only at release; §5 power rule. |
| **Pre-registered** | **Yes, once stamped** | Signed git tag and OpenTimestamps proof, `prereg/euclid-dr1-v0.stamp.md`; date before any Euclid cosmology product. |
| **Explains a known puzzle** | **No** | It tests a puzzle; it explains none. |
| **Confirmed by data at ≥ 3σ** | **No** | No data yet. |
| **Independently reproduced** | **No** | Nothing to reproduce yet; the context numbers of §4 come from one pipeline validated against DESI's own fits. |

#### 9. Data, code, timestamps

Public data: DESI DR2 (Zenodo doi:10.5281/zenodo.16644577, arXiv:2503.14738v3), the Euclid release when it exists. Code:
`research/imagined-cosmos` at the tagged commit. The note's SHA-256, the signed tag (`prereg/euclid-dr1-v0`), the signer's public key
and the OpenTimestamps proof are in `prereg/euclid-dr1-v0.stamp.md`. A later version (v1) gets a new tag and a new proof; v0 stays as the
earliest stamped statement.

---

## Bound Dark Energy

*Conditional background forecast and microscopic assessment.* [Source chapter](../verification/BDE-TRANSMUTATION.md) · SHA-256 `2029874804387a472bcdf1b499dd540dacbc61f295cca8c15e7fd3723f6f01da`.

### Bound Dark Energy and the transmutation scale

#### Candidate screen

Bound Dark Energy (BDE) gives a concrete background calculation from an assumed shared visible and hidden unification boundary and a specified thermal history. It distinguishes the gauge crossover at tens of eV from the late scalar density at meV scales. This extends the earlier comparison of a gauge scale directly with the observed fourth root of the dark-energy density. [Almaraz and de la Macorra, 2019](https://arxiv.org/abs/1812.01133) · [de la Macorra and Lozano Torres, theory and supplementary information](https://arxiv.org/html/2503.19098v1).

The electroweak axion starts with a measured visible coupling. The instanton potential additionally requires explicit baryon-plus-lepton violation, a UV prescription and a supersymmetric spectrum. In the updated estimate the fourth root of the axion amplitude scales as `c^(1/4) epsilon^(5/2) m_gravitino^(3/4)`. The gravitino mass and the Wilson-coefficient normalization are unspecified independently. A tenfold change of the gravitino mass alone changes the fourth root by a factor of 5.62. Rolling also requires a decay constant and initial angle. These inputs leave the late energy density underdetermined. [Nomura, Watari and Yanagida](https://arxiv.org/abs/hep-ph/0004182) · [Updated estimate, Eq. (3)](https://arxiv.org/html/2208.06843).

#### Conditional homogeneous solution

The one-loop coefficient is `b0 = 3 Nc - Nf = 3`. With reference MSSM inputs `M_GUT = 1.05e16 GeV` and `alpha_GUT^(-1) = 25.83`, `Lambda_c = M_GUT exp[-2 pi alpha_GUT^(-1)/b0]` gives **33.62238 eV**. The published theory interval is 23–50 eV. Holding the unification scale and theory fixed, the logarithmic slope with respect to the inverse coupling is `-2 pi/3`. The calculation assumes equality of the hidden and visible couplings and a shared thermal initial condition. The visible-coupling extrapolation assumes the MSSM spectrum.

Use the canonical scalar `V(phi) = Lambda_c^(4+2/3) phi^(-2/3)` in spatially flat FLRW. At `a_c = 1.0939e-4 eV / Lambda_c`, set `phi = Lambda_c`, `rho_phi = 3 Lambda_c^4` and `w_phi = 1/3` on the positive-velocity branch. This gives `dot(phi) = 2 Lambda_c^2`. The transition normalization follows the newer paper. The older abstract gives `1.0934e-4 eV`. [Almaraz's thesis, Eqs. (3.36)–(3.42)](https://tesiunamdocumentos.dgb.unam.mx/ptd2018/mayo/0774516/0774516.pdf).

Solve the Friedmann and scalar equations with matter `omega_m = 0.14237` from rounded flat-LambdaCDM Planck physical baryon and cold-dark-matter densities and `omega_r = 4.18e-5` for photons and approximately massless standard neutrinos. These are fixed benchmark physical densities. The Planck values are conditional on its cosmological model. `H100 = 100 km/s/Mpc` defines units. The calculation solves for `H0`, `Omega_phi0` and the scalar density. Inputs are the theory-only values of `Lambda_c` and the benchmark densities. [Planck 2018 cosmological parameters, Table 2](https://arxiv.org/abs/1807.06209).

The initial field is of order `10^-26 M_Pl`. Evolve `ln(a)` and `ln(dot(phi)/Lambda_c^2)` against `ln(phi/Lambda_c)` until `phi/M_Pl = 1e-4`. Then use `ln(a)` as the independent variable through `a = 1`. Repeat with Radau, a tighter tolerance and the switch at `5e-4 M_Pl`. The cases below agree to within `4.2e-10` relative across the reported outputs.

| Theory scale (eV) | Scalar density to the 1/4 power (meV) | w0 | Omega_phi0 | H0 (km/s/Mpc) | Deceleration q0 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 23 | 1.089 | -0.9893 | 0.109 | 39.97 | +0.3387 |
| 33.62238 | 1.676 | -0.9590 | 0.406 | 48.98 | -0.0844 |
| 50 | 2.585 | -0.9213 | 0.795 | 83.31 | -0.5983 |

The central fourth root is about 25% below the project's 2.24 meV reference, equivalent to about 31% of its energy density. The theory endpoints bracket the reference and span both acceleration and deceleration today. They are evaluations at the published endpoints with no probability interpretation. The local sensitivity `d ln(rho_phi0) / d ln(Lambda_c)` is 4.46. Varying the fixed matter input from 0.13 to 0.16 gives 1.674–1.679 meV for the central scale. For the stated thermal history, the pre-transition radiation ratio is about 0.127, or about 0.945 in additional effective neutrino units after electron–positron annihilation. A primordial-abundance test would require a separate BBN calculation.

#### Microscopic and vacuum-energy verdict

In undeformed massless four-dimensional supersymmetric QCD, `Nc = 3, Nf = 6` obeys `3 Nc/2 < Nf < 3 Nc`. At the symmetric origin it flows to an interacting infrared conformal theory. The pole of the one-loop running estimates the crossover out of weak coupling. Establishing a confining thermal transition to a single scalar requires more than this pole. The original ADS runaway applies at `Nf < Nc`. Its formal continuation to more flavors on massive branches or away from the physical massless moduli does not supply the proposed single-field potential in this cosmological history. A passage into a different regime would require a specified deformation or trajectory and a derivation of the relevant effective action. [Seiberg, sections 2–4](https://arxiv.org/abs/hep-th/9411149) · [Intriligator and Seiberg, sections 4–5](https://arxiv.org/abs/hep-th/9509066).

A simple supersymmetric mass deformation illustrates the problem. Integrating out five electric flavors with holomorphic masses `m_i` gives `Lambda_1^8 = Lambda_6^3 product(m_i)` in a common matching convention. Each mass enters the new scale with logarithmic slope 1/8. On the weakly coupled D-flat one-flavor branch, setting `Q, Q_tilde` proportional to a canonical field gives `W_ADS proportional to Lambda_1^4 / phi` and `V proportional to Lambda_1^8 / phi^4`. This route changes both the amplitude inputs and the inverse-power slope. A different completion remains possible and needs its own calculation.

A field-independent shift of the effective potential leaves its derivative unchanged and contributes directly to the Friedmann source. The effective scalar calculation uses zero additive vacuum term. The microscopic proposal supplies no demonstrated protection of the total gravitating vacuum energy against threshold contributions. The background benchmark survives as a conditional scalar model. The published minimal SQCD argument does not pass the independent microscopic normalization test.

#### Replay

From this directory run `python3 python/bde_background.py` with SciPy available. The [measured output](../verification/results/bde-background.json) records the exact replay versions, parameters and numerical checks. The calculation operates without the Euclid/DESI datasets or likelihoods.

---

## Causal six-point clock response

*Finite-clock follow-up.* [Source chapter](../verification/GFT-SIX-POINT-CLOCK.md) · SHA-256 `cc61425bfa0214ba62f08ac94bbb55ae4d13be8ad0bc408e69455cfe202bb145`.

### Causal clock response of the neutral six-point interaction

#### Result

With a compact SU(2) BF four-simplex vertex, a spin-$1/2$ boundary and a specified stable scalar-clock spectator vacuum, the complete two-vertex projection gives the finite local coefficient $c_6/|g|^2=37/1024$. Sharp and Gaussian clock cutoffs give the same limit. The quadratic spectator vacuum loses stability at finite condensate amplitude. The causal response of the bare Gaussian graph also stays bounded on the history for which its static approximation diverges. The benchmark fixes a conditional local coefficient and exposes a breakdown of the proposed asymptotic use of that coefficient.

#### Specified microscopic block

Use the oriented quintic vertex and its conjugate from [the previous matching calculation](../verification/GFT-SEXTIC-MATCHING.md). Keep the normalized spin-$1/2$ singlet-pair condensate mode $z$ external and integrate the other modes at quadratic order. The clock $\chi$ has positive kinetic terms $|\partial_\chi z|^2$ and $|\partial_\chi y|^2$. The condensate has the inverted potential $-E^2|z|^2$, with $E^2=3\pi G$ for this normalization. Each spectator has the stable potential $\mu_s^2|y_s|^2$. The benchmark sets $\mu_{1/2}=1$ and $\mu_{3/2}=2$ in clock units, with unit spectator kinetic normalizations. The covariance is diagonal in the ordered spin and intertwiner labels. The interaction potential is $gP+\bar{g}\,\bar{P}$. The gaps specify this action independently of the observed density. Their derivation from a gravitational theory remains open. [Relational-clock action, Oriti et al., Eq. (62)](https://arxiv.org/html/1602.05881)

For the pair of contracted tetrahedra, the shared triangle is the sole free face at each vertex. Tensoring three spin-$1/2$ representations gives two copies of spin $1/2$ and one of spin $3/2$. These are the only spins that can couple with the three fixed faces to a singlet.
There are two intertwiner channels at shared spin $1/2$ and one at $3/2$. The singlet at $1/2$ is the external growing mode, leaving the triplet-pair channel in this partial integration. The three external condensate slots fix the nine unshared faces. The compact geometric face cutoff has no effect once both admitted spins are present. The Lorentzian EPRL vertex also involves auxiliary boost sums. [Lorentzian vertex and its recoupling expansion](https://arxiv.org/abs/1807.03066)

Write the order-$z^3$ quadratic vertex as $z^3y^{\mathsf{T}}By$. With the earlier complementary-pentagon convention and normalized Clebsch–Gordan intertwiners, all ten placements of the mixed face have absolute vertex amplitude $1/8$. The position of that face among the four ordered field arguments labels the four mixed-spin modes. The projected matrices are
$$
B_{1/2}=(1/4),\qquad
B_{3/2}=\frac{1}{16}
\begin{pmatrix}
2&-1&0&0\\
-1&2&0&0\\
0&0&-2&-1\\
0&0&-1&-2
\end{pmatrix}.
$$
Their squared Frobenius norms are $1/16$ and $5/64$. The earlier all-stable example included the condensate singlet in its covariance. This calculation keeps it external. The spin-$1/2$ contractions give zero for a single triplet spectator with four singlets. A mixed-spin spectator cannot occur alone because the shared face touches two tetrahedra.

#### Removing the clock cutoff

For gap $\mu_s$, the Euclidean propagator in clock time is $e^{-\mu_s|\tau|}/(2\mu_s)$. The two-line bubble with incoming frequency $\nu$ is
$$
J_s(\nu)=\int_{\mathbb{R}}\frac{dp}{2\pi}
 \frac{1}{[(p+\nu/2)^2+\mu_s^2][(p-\nu/2)^2+\mu_s^2]}
 =\frac{1}{\mu_s(\nu^2+4\mu_s^2)}.
$$
Squaring the time-domain propagator gives the transform. The loop integrand is integrable, and both cutoff multipliers lie between zero and one and converge pointwise to one. Dominated convergence gives the same limit for $|p|\le P$ and for the Gaussian multiplier $\exp[-(p^2+\nu^2/4)/P^2]$. The second cumulant gives the static potential
$$
U_{\mathrm{eff}}(z)=-|g|^2|z|^6\sum_s2\|B_s\|_F^2 J_s(0)
                  =-|g|^2|z|^6\,\frac{37}{1024}.
$$
In the positive-kinetic action convention this potential gives the earlier radial coefficient $c_6=-U_{\mathrm{eff}}/|z|^6>0$. The Lorentzian oscillator energies give an independent sign and normalization check. The growing external coordinate is outside the stationary Gaussian measure.

The numerical replay covers 140 regulated integrals across both gaps, five external frequencies and seven cutoff values. At $P=256$ the maximum relative discrepancy is $4.05\times10^{-7}$ for the sharp cutoff and $1.82\times10^{-4}$ for the Gaussian cutoff. Uncut quadrature agrees with the analytic expression.

#### The spectator vacuum has a finite stability interval

Let $\eta=|g||z|^3$ be the mixing amplitude, and let $b$ be a real eigenvalue of $B_s$. A common phase rotation makes the mixing real. At fixed $z$, the complex oscillator splits into two real oscillators with squared frequencies $\mu_s^2\pm 2\eta b$. Its vacuum-energy shift is
$$
\frac{\sqrt{\mu_s^2+2\eta b}+\sqrt{\mu_s^2-2\eta b}}{2}-\mu_s
   =-\frac{b^2}{2\mu_s^3}\eta^2+O(\eta^4).
$$
Summing the shifts reproduces the static coefficient. The spin-$1/2$ block first loses a positive Hessian at $\eta=2$. The mixed block reaches its threshold at $\eta=32/3$. The proposed local constant-curvature branch requires $|z|\to\infty$ at fixed nonzero $g$. Its full history extends beyond the stability domain of this spectator vacuum.

#### The retarded response stays bounded on the local test history

After removing the Euclidean cutoff, the stable vacuum gives the analytic retarded response by $\nu^2\mapsto-(\omega+i0)^2$. In clock time the response to $f=z^3$, after extracting $|g|^2$, is
$$
K_R(u)=\theta(u)\sum_s\frac{\|B_s\|_F^2}{\mu_s^2}\sin(2\mu_s u).
$$
The zero-frequency response is $37/1024$, and its nearest pair pole is at $|\omega|=2$. In the local expanding solution, $R'\sim\sqrt{c_6/Z_L}\,R^3$ for $R=|z|$. This gives a finite-clock endpoint $\chi_*$ with $R\propto(\chi_*-\chi)^{-1/2}$. Proper time diverges in the local solution because $\dot\chi\propto R^{-2}$. The local source $f$ nevertheless varies increasingly fast in clock time.

For the corresponding constant-phase test history $f(\chi)=A(\chi_*-\chi)^{-3/2}$ starting at $\chi_0$, write $\delta=\chi_*-\chi$ and $T=\chi_*-\chi_0$. For a finite spectator spectrum, $|K_R(u)|\le u\sum_s2\|B_s\|_F^2/\mu_s$. Thus
$$
|(K_R*f)(\chi)|\le
 |A|\sum_s\frac{2\|B_s\|_F^2}{\mu_s}
 \int_0^{T-\delta}\frac{u\,du}{(\delta+u)^{3/2}}
 \le 2|A|\sqrt{T}\sum_s\frac{2\|B_s\|_F^2}{\mu_s}.
$$
The causal response of the bare Gaussian graph stays bounded, and the static response grows as $\delta^{-3/2}$. In the unit-amplitude test at $T=1/2$ and $\delta=10^{-5}$, the calculated causal-to-static ratio is $2.33\times10^{-7}$. The response test concerns a specified history in the order-$|g|^2$ kernel. The full strong-amplitude evolution would require an interacting state and a causal calculation about that state.

The geometric part here is compact BF and the scalar-clock evolution is Lorentzian. The physical four-dimensional Lorentzian EPRL interaction, the state-dependent matching, the higher orders and an observationally calibrated $G\Lambda$ remain open.

#### Reproduce

From the verification directory, run the following with SciPy and SymPy.

    python python/gft_six_point_clock.py

The program contracts the ten mixed-spin placements, verifies the two regulator sequences, derives the vacuum-energy coefficient symbolically, and tests the retarded transform and clock history numerically. [Measured JSON](../verification/results/gft-six-point-clock.json)

---

## Dynamical spectator feedback

*Coupled dynamics follow-up.* [Source chapter](../verification/GFT-CLOCK-FEEDBACK.md) · SHA-256 `6b19447a4e28b54232a39023df130036e91dbf46ae8daa155095b0236c910c4f`.

### Dynamical spectator feedback and the proper-time expansion rate

#### Result

The compact condensate model continues to expand after its first spectator frequency squared becomes negative. In three coupled evolutions the expansion accelerates at late sampled radii, and the proper-time Hubble rate falls approximately as $R^{-1/2}$. An analytic bound excludes a positive constant Hubble limit for the finite quadratic-spectator system with the prescribed scalar-clock dictionary. An accelerating scale factor can have a Hubble rate that tends to zero.

#### Coupled dynamics

Use the compact SU(2) BF projection and clock gaps from [the six-point clock calculation](../verification/GFT-SIX-POINT-CLOCK.md). The complex mean condensate is $z$ with $R=|z|$. The normalized bare vertex for five external singlets is $-z^5/8$. For positive real coupling $g$ the mean-field potential is $-|z|^2-g\,\mathrm{Re}(z^5)/4$, in units with unit kinetic normalizations and $E^2=1$. This retains the oriented quintic term. A static sextic would double-count the effect of the spectators evolved below.

The five complex spectators give $(\mu_s,|b_s|,m_s)=(1,1/4,1),(2,1/16,2),(2,3/16,2)$ after diagonalizing the two vertex blocks, with gap $\mu_s$, pairing eigenvalue $b_s$, and multiplicity $m_s$. Opposite signs of the pairing eigenvalue are equivalent by a constant rotation of the real oscillator coordinates. The chosen initial states respect this rotation.

Let $F_s$ be a real $2$ by $4$ matrix of oscillator mode functions and $Q_s=F_sF_s^{\mathsf{T}}$ its position covariance. The real stiffness is $D_s(z)=\mu_s^2I+2g b_s M(z^3)$, where
$$
M(x+iy)=\begin{pmatrix}x&-y\\-y&-x\end{pmatrix}.
$$
The conserved clock-time energy is
$$
\mathcal{E}=|z'|^2-|z|^2-\frac{g}{4}\mathrm{Re}(z^5)
 +\frac12\sum_s m_s\,\mathrm{tr}\left(F_s'F_s'^{\mathsf{T}}+D_s Q_s\right).
$$
Primes denote scalar-clock derivatives. The spectator equation $F_s''=-D_s F_s$ evolves the Gaussian covariance exactly for a prescribed mean field. Varying the same Hamiltonian with respect to the condensate gives
$$
z''=z+\frac{5g}{8}\bar{z}^{\,4}
 -\frac{3g}{2}\bar{z}^{\,2}\sum_s m_s b_s
 (Q_{s,11}-Q_{s,22}-2iQ_{s,12}).
$$
The covariance therefore changes the mean field, which changes the oscillator frequencies in turn. The energy and oscillator commutators are conserved through the first zero of a stiffness eigenvalue. The initial state is a pure Gaussian in the positive-frequency basis, with an optional initial squeeze. This truncation treats the condensate as a classical mean field and retains spectator terms through quadratic order. [Time-dependent Gaussian variational dynamics](https://arxiv.org/abs/quant-ph/9610013) · [Scalar-clock GFT convention, Oriti et al., Eq. (62)](https://arxiv.org/html/1602.05881)

Use the condensate volume $V=vR^2$ and the prescribed dictionary $d\chi/dt=K/R^2$, with constant $K=\pi_\chi/v>0$. Then $H=(2K/3)R'/R^3$ and $a\propto R^{2/3}$ in proper time. The simulations use $K=1$. This closure leaves the derivation of the clock dictionary and the spectator contributions to the physical volume operator open.

#### A positive constant Hubble limit is excluded in this closure

Assume $H(t)\to h>0$ at late proper time. The dictionary implies $R\to\infty$ and a finite clock endpoint $\chi_*$. Write $\delta=\chi_*-\chi$. Integrating $(R^{-2})'=-3H/K$ gives
$$
R^{-2}\sim\frac{3h}{K}\delta,\qquad R'\sim\frac{3h}{2K}R^3 .
$$
For any condensate phase, each stiffness norm is $O(\delta^{-3/2})$. Integrating the oscillator equation twice from $\chi_0< \chi_*$ gives a Volterra integral with kernel $(\chi-u)D_s(u)$:
$$
F_s(\chi)=F_s(\chi_0)+(\chi-\chi_0)F_s'(\chi_0)
 -\int_{\chi_0}^{\chi}(\chi-u)D_s(u)F_s(u)\,du.
$$
Since $\chi-u\le\chi_*-u$, the norm of the kernel is bounded by a constant times $(\chi_*-u)^{-1/2}$. This bound is integrable. Grönwall's inequality bounds every $F_s$ and therefore every $Q_s$ uniformly up to the putative endpoint. The bound holds for either sign of the instantaneous stiffness.

The covariance force is consequently at most $O(R^2)$ and the bare quintic force is $O(R^4)$. Thus $|z''|=O(\delta^{-2})$ and $|z'|=O(\delta^{-1})$. The inequality $|R'|\le|z'|$ contradicts the required $R'\propto\delta^{-3/2}$. This excludes the positive constant limit for expanding solutions of this finite closure with the fixed clock dictionary.

#### Numerical evolution

The fixed initial radius is $8$, with initial radial velocity equal to the radius. The three runs use $g=10^{-4},10^{-4},3\times10^{-4}$, initial phases $0,0.08,-0.06$, initial phase rates $0,0.03,0.06$, and Gaussian width factors $1,1.15,0.85$, respectively. The first stiffness crossing is at $R_c=(2/g)^{1/3}$. Each run samples the expanding solution from $0.5R_c$ through $64R_c$, with samples on both sides of the crossing.

At the final sample, the deceleration parameters lie between $-0.24997$ and $-0.24994$. The log slope of $H$ against $R$ between $16R_c$ and $64R_c$ ranges from $-0.50021$ to $-0.50018$. A dominant real oriented quintic yields $R'^2\propto R^5$, $H\propto R^{-1/2}$ and $a\propto t^{4/3}$. The observed finite-interval trend agrees with this power law. The analytic argument establishes the exclusion of a positive constant limit independently of the sampled trend.

![The Hubble rate decreases through the instability, and the deceleration parameter becomes negative at larger radius.](figures/causal-feedback.png)

**Figure.** The upper panel divides each Hubble history by its value at $4R_c$. The dashed guides show the oriented-quintic power law. The vertical line marks the first stiffness crossing.

Switching off the covariance force changes the final Hubble rate by $2.5\times10^{-5}$ to $7.7\times10^{-5}$ relative to the corresponding run. The largest sampled spectator-to-condensate variance ratio is $1.31\times10^{-2}$. This checks the amplitude hierarchy. The omitted interactions could still be important near a zero of the stiffness.

DOP853 in clock time and RK45 in $\log R$ agree in $H$ within $3.2\times10^{-11}$ relative across samples. The energy residual divided by the sum of absolute Hamiltonian terms is below $3.1\times10^{-11}$. The real-mode commutator check is below $1.7\times10^{-10}$ absolute. Finite differences independently check the force at fixed covariance. [Measured JSON](../verification/results/gft-clock-feedback.json)

#### Scope and reproduction

The exclusion applies to the compact finite model, the quadratic spectator closure, and the fixed clock dictionary. The full Lorentzian geometric theory, nonlinear spectator interactions, and an independently normalized dark-energy prediction remain open.

From the verification directory, run the following with SciPy and SymPy.

    python python/gft_clock_feedback.py

Render the figure from that JSON with the companion plotting script and Matplotlib.

---

## Spectator volume and the present-data distance test

*Volume and current-data follow-up.* [Source chapter](../verification/PRESENT-DATA-CONDENSATE.md) · SHA-256 `c9683b13c88b186ba25c844b8650e62d0d1c7a13de9f96afe0479c335141f9fe`.

### Spectator volume and a present-data test of condensate expansion

**Research question.** Can the compact Neutral Sextic Condensate Model sustain a positive constant Hubble rate when spectators contribute to physical volume? Is the earlier sampled $a(t)\propto t^{4/3}$ regime compatible with the measured distances if it already operates through the observed interval?

A positive constant Hubble limit is excluded for the finite quadratic closure with fixed positive quadratic spectator volume and a conserved canonical scalar clock. In the compact intrinsic volume convention, only the half-spin spectator carries volume. DESI DR2 distances reject the benchmark that extends $t^{4/3}$ expansion through the measured interval. A transient model would need to predict when its accelerating regime begins.

#### Conditional theorem with spectator volume

Let $R=|z|$ measure the condensate amplitude. The finite set of mode functions $F_s$ and their derivatives $P_s=F_s'$ carries the spectator covariances. Primes denote derivatives with respect to the scalar clock $\chi$. The [coupled equations](../verification/GFT-CLOCK-FEEDBACK.md) give $F_s''=-D_s(z)F_s$ with $\|D_s\|\le C(1+R^3)$. The condensate force is bounded by $C(1+R^4+R^2\sum_s\|F_s\|^2)$. Constants can depend on the fixed model and initial state.

Consider a volume consisting of a positive condensate weight $vR^2$ and a fixed positive semidefinite quadratic form in the centered spectator coordinates and momenta. A fixed normal-ordering subtraction is allowed. For some $v>0$ and finite $C$, suppose

$$
vR^2-C\le V\le C\left(1+R^2+\sum_s(\|F_s\|^2+\|P_s\|^2)\right).
$$

A homogeneous canonical massless scalar has the proper-time kinetic action $\tfrac12\int V\dot\chi^2\,dt$. Shift symmetry gives the conserved momentum $\pi_\chi=V\dot\chi>0$. The effective dictionary assumes this canonical matter law and uses the same $V$ in $H=\dot V/(3V)$. Deriving this law in the full microscopic theory remains an independent problem. [Scalar-clock convention](https://arxiv.org/abs/1602.05881) · [Relational Hamiltonian quantization](https://arxiv.org/abs/1810.01259)

Suppose $H(t)\to h>0$. Volume grows at least exponentially at sufficiently late proper time, so $\chi$ tends to a finite endpoint $\chi_*$. Writing $\delta=\chi_*-\chi$, integration of $(1/V)'=-3H/\pi_\chi$ gives $V\sim \pi_\chi/(3h\delta)$. The lower volume bound implies $R=O(\delta^{-1/2})$.

In the Volterra equation for $F_s$, the kernel $(\chi-u)D_s(u)$ is bounded by $C(\chi_*-u)^{-1/2}$, which is integrable. Grönwall's inequality bounds each $F_s$. It follows that $z''=O(\delta^{-2})$, then $z'=O(\delta^{-1})$, and finally $R=O(1+|\log\delta|)$. With this sharper estimate the stiffness itself is integrable, since $\|D_s\|=O(1+|\log\delta|^3)$. The mode equation now bounds every $P_s$ as well. Thus $V=O(1+|\log\delta|^2)$, which contradicts $V\sim \pi_\chi/(3h\delta)$.

The argument allows both position and momentum variances in the spectator volume. Its scope is the finite quadratic closure, fixed volume weights, and conserved canonical matter clock. A nonlinear or continuum completion has its own equations.

#### Intrinsic volume in the retained spin sectors

Use the intrinsic tetrahedral normalization $V_{\mathrm{tet}}=\sqrt{|q_{123}|}$, where $q_{123}=\mathbf J_1\cdot(\mathbf J_2\times\mathbf J_3)$. A common volume factor is suppressed. On the invariant subspace the other triples agree up to signs. This convention leaves the separate vertex embedding factor outside the calculation. [Ashtekar and Lewandowski](https://arxiv.org/abs/gr-qc/9711031)

Direct tensor-product multiplication and the independent identity $q_{123}=(i/4)[(\mathbf J_1+\mathbf J_2)^2,(\mathbf J_2+\mathbf J_3)^2]$ give the same matrices. The two all-half-spin invariant states have oriented eigenvalues $\pm\sqrt3/4$ and equal positive intrinsic volumes $3^{1/4}/2$. The one-dimensional invariant sector with a single spin $3/2$ has zero triple product in each of the four mixed slots. The four mixed modes still enter the evolution.

The numerical replay uses two examples of spectator volume with the all-half-spin volume weight set to one. The first takes half the coordinate covariance trace. The second takes the number expectation of two real oscillators in a fixed reference basis of gap $\mu$. This gives $(\mu\|F\|^2+\mu^{-1}\|P\|^2)/2-1$. The calculation uses each volume in the canonical clock conversion. A map from the reference oscillators to microscopic GFT creation operators is still required to select a physical dictionary.

Across three preparations at $64R_c$, the coordinate contribution is $3.12\times10^{-5}$ to $1.08\times10^{-4}$ of the condensate volume. The oscillator-number contribution reaches 2.96 to 10.22 times the condensate volume. Its proper-time Hubble rates there are 0.20 to 0.51 times the condensate-only rates. The two integrators agree within $3.2\times10^{-11}$ relative across the sampled cases. This sensitivity concerns the finite-time prediction. Both prescriptions fall within the exclusion theorem. [Volume spectrum and replay](../verification/results/gft-volume-clock.json)

#### Distance benchmark from public observations

For the flat power-law benchmark $a(t)\propto t^{4/3}$, $E(z)=(1+z)^{3/4}$, $H_0D_H/c=E^{-1}$, and $H_0D_M/c=4[(1+z)^{1/4}-1]$. Fit the same overall BAO amplitude $c/(H_0r_d)$ for every model. Supernova magnitudes have a free absolute offset. Flat $\Lambda$CDM fits $\Omega_m$, and the flat evolving model adds $w_0,w_a$ in $w(a)=w_0+w_a(1-a)$. The supernova samples enter separately because their observations and calibration can overlap.

Use the project's pinned public DESI DR2 BAO likelihood and pinned Pantheon+, DES-Dovekie and Union3 covariance products. The covariance is retained in every fit. A direct full-covariance evaluation of each fitted history agrees with the fast supernova calculation within $1.41\times10^{-4}$ in $\chi^2$. The current Unite paper defers its public likelihood until journal acceptance. [DESI DR2 likelihood](https://arxiv.org/abs/2503.14738) · [Pantheon+](https://arxiv.org/abs/2202.04077) · [DES-Dovekie](https://arxiv.org/abs/2511.07517) · [Union3](https://arxiv.org/abs/2311.12098) · [Supernovae Unite](https://arxiv.org/abs/2609.05053v2)

| Data | Fixed power law $\chi^2$ | Flat $\Lambda$CDM $\chi^2$ | Evolving model minus flat $\Lambda$CDM |
|---|---:|---:|---:|
| DESI DR2 BAO, $z\le2.33$ | 1364.93 | 10.27 | −4.65 |
| DESI DR2 BAO, $z< 1$ | 33.17 | 8.52 | −4.64 |
| Full BAO and Pantheon+ | 2777.98 | 1416.14 | −4.86 |
| Full BAO and DES-Dovekie | 3001.88 | 1645.28 | −7.16 |
| Full BAO and Union3 | 1390.96 | 38.81 | −10.03 |

As a check independent of the overall scale, form $D_M/r_d-\mathcal R(z)D_H/r_d$ at the six paired redshifts, where $\mathcal R(z)$ is the fixed power law's predicted $D_M/D_H$. The covariance of the contrasts follows by a linear transformation of the full BAO covariance. The six-bin result has $\chi^2=188.17$ for six degrees of freedom. Below redshift one the three paired bins have $\chi^2=13.34$ for three degrees of freedom. The contrasts reuse the same BAO measurements. Fitting a free power-law index to all 13 measurements gives an index of 1.096 and a $\chi^2$ of 96.97. The fixed extrapolation fails without selecting $H_0$ or $r_d$.

![Scale-independent BAO distance ratios and sensitivity of conditional Hubble histories to spectator volume](figures/present-data-condensate.png)

**BAO shape and conditional volume.** The left panel shows marginal propagated ratio errors for display. The contrast test uses the full transformed covariance. The right panel compares the oscillator-number proper-time Hubble rate with the condensate-only rate for three preparations.

The improvement for the two-parameter evolving fluid varies by supernova compilation. These values compare best fits in the specified parameter box. The BAO-only minima reach a box edge. The comparison uses the distance likelihood and a free ruler amplitude. A claim about time-varying dark energy requires early-universe and growth likelihoods and a model comparison that accounts for the extra parameters. [Machine-readable fits and cross-checks](../verification/results/current-distance-benchmark.json)

#### Reproduction and scope

From the Imagined Cosmos directory, run the scripts with NumPy, SciPy and SymPy installed. For the distance calculation, supply the pinned public supernova files specified by the existing preparation script.

    python verification/python/gft_volume_clock.py
    python verification/python/current_distance_benchmark.py --raw-sn /path/to/pinned/raw-data

The distance test eliminates the constant-index extrapolation. A predictive alternative needs a physical volume and clock map, a controlled model for the onset and perturbations of acceleration, and an independently fixed scale. The designated Euclid and DESI data remained frozen.

---

## Planck spectra and galaxy shear

*Current public-data comparison.* [Source chapter](../verification/PLANCK-SHEAR-CPL.md) · SHA-256 `910796690de8210af06b4773d1eda9b68672bb0d9a589e7f5f390cecc7430e91`.

### Evolving dark energy with full Planck spectra and public galaxy shear

This study compares two flat background and perturbation models using the same public likelihoods. The null model uses a cosmological constant. The evolving model uses $w(a)=w_0+w_a(1-a)$. The measured quantity is the reduction in fitted chi-squared when the two equation-of-state parameters can vary. We test how that reduction changes when a galaxy cosmic-shear likelihood is added.

The best-fit advantage of the evolving model changes from 4.85 to 4.90 in penalized chi-squared on adding DES Year 1 shear to the Pantheon+ panel. For the DES-Dovekie panel it changes from 8.18 to 8.54. Adding the Planck PR4 reconstruction separately to the Pantheon+ panel gives 6.07. Adding DES Y1 shear to that result gives 6.49.

#### Models and likelihoods

Both models use the same baryon and cold dark matter densities, Hubble parameter, primordial amplitude and tilt, optical depth, and calibration parameters. They use CLASS with one 0.06 eV massive neutrino, the same radiation convention and helium abundance, and Halofit nonlinear matter power. The evolving model adds $w_0$ and $w_a$ with the CLASS PPF treatment of phantom crossing and the restriction $w_0+w_a< 0$ so its density relative to matter vanishes as $a\to0$.

The baseline uses the full Planck primary spectra through PR4 NPIPE CamSpec high-multipole TT, TE and EE plus the public low-multipole temperature and SRoll2 polarization likelihoods. It combines these with DESI DR2 BAO and one supernova compilation. Separate runs use Pantheon+ and DES-Dovekie. The supernova absolute magnitude is marginalized. The common pipeline and input hashes are included in the machine-readable record. [CamSpec PR4](https://arxiv.org/abs/2205.10869) · [SRoll2 polarization](https://arxiv.org/abs/1908.09856) · [DESI DR2](https://arxiv.org/abs/2503.14738) · [Pantheon+](https://arxiv.org/abs/2202.04077) · [DES-Dovekie](https://arxiv.org/abs/2511.07517)

The matched growth test adds the public DES Year 1 galaxy cosmic-shear likelihood in Cobaya. It evaluates the cut tomographic $\xi_+$ and $\xi_-$ vector with the released covariance. Both models use the same shear calibration, redshift calibration and intrinsic-alignment nuisance parameters. The joint likelihood is a product across probes with covariance included within each survey likelihood. A separate sensitivity panel adds the public Planck PR4 lensing reconstruction to the same Pantheon+ baseline. A final panel adds galaxy shear to the primary spectra and reconstruction together. [DES Y1 cosmic shear](https://arxiv.org/abs/1708.01538) · [Planck PR4 lensing](https://arxiv.org/abs/2206.07773)

#### Matched fit results

$\Delta\chi^2$ is the flat $\Lambda$CDM score minus the evolving-model score. Positive values favor the evolving model in best fit. The final column uses the same statistic after adding the Gaussian calibration penalties for each model. The tabulated scores come from optimizing the joint likelihood with those calibration constraints.

| Supernova data | Additional lensing | Flat $\Lambda$CDM $\chi^2$ | Evolving $\chi^2$ | $\Delta\chi^2$ with calibration |
|---|---|---:|---:|---:|
| DES-Dovekie | None | 12606.683 | 12598.544 | 8.182 |
| DES-Dovekie | DES Y1 shear | 12836.081 | 12827.541 | 8.545 |
| Pantheon+ | None | 12377.245 | 12372.407 | 4.854 |
| Pantheon+ | DES Y1 shear | 12606.672 | 12601.779 | 4.897 |
| Pantheon+ | Planck PR4 reconstruction | 12387.905 | 12381.860 | 6.065 |
| Pantheon+ | PR4 reconstruction and DES Y1 shear | 12617.239 | 12610.702 | 6.492 |

The galaxy-shear contribution changes the score difference by +0.04 with Pantheon+ and by +0.36 with DES-Dovekie. The separate Planck reconstruction panel changes the same Pantheon+ baseline by +1.21. Adding galaxy shear with that reconstruction already included changes the gap by +0.43. The two supernova compilations are alternative panels, and the lensing panels share the baseline data.

These comparisons measure best-fit preference for a two-parameter extension. A Bayesian model comparison also depends on how much of each model's parameter space fits. Newer probe combinations provide useful context. The KiDS-Legacy extended analysis found that newer cosmic shear and CMB lensing alone favored flat $\Lambda$CDM, while adding other probes yielded a mild preference for CPL in its Bayesian comparison. These data mixtures and statistics differ from the controlled one-probe additions here. [KiDS-Legacy extended analysis, Table 3](https://arxiv.org/html/2512.11041v2)

#### Replay and interpretation

The shear likelihood uses 227 measured correlations after the release scale cuts. 12 fits were rerun at a smaller trust radius. The largest shift in their penalized scores was 0.50609. Fresh likelihood evaluations agreed with the saved scores to 0 in total chi-squared. Across all fits the direct supernova covariance differed from the compressed statistic by at most 3.47e-05. The maximum total chi-squared discrepancy in the 4 nested-limit controls was 0.

The nested limit uses identical parameters in both implementations with $w_0=-1$ and $w_a=0$. The exact covariance check compares the compressed supernova evaluation to the original public redshifts, magnitudes and covariance at the fitted points. The scores address a phenomenological expansion and growth model. Establishing a physical explanation still requires a mechanism that independently predicts the strength and evolution of dark energy. The designated future Euclid and DESI products remained frozen.

[Machine-readable fits, likelihood components, and control results](../verification/results/current-planck-shear.json)

#### Reproduction

Use Cobaya and CLASS in the project's existing Planck profile environment. Install the public Cobaya likelihood data for the listed components. The optional PR4 lensing package is version 1.0.3 at the commit recorded in the results. Use a separate output directory for each fit and each refinement.

    python verification/python/profile_current_dark_energy.py minimize \
      --cosmology lcdm --packages /path/to/cobaya-packages \
      --sn pantheonplus --lensing none --output /path/to/first-pass
    python verification/python/profile_current_dark_energy.py minimize \
      --cosmology lcdm --packages /path/to/cobaya-packages \
      --sn pantheonplus --lensing none --rhoend .008 \
      --start /path/to/first-pass/result.json --output /path/to/refinement
    python verification/python/replay_current_dark_energy.py \
      /path/to/refinement/result.json --packages /path/to/cobaya-packages \
      --raw-sn /path/to/pinned-raw-sn

Repeat for the evolving model and the lensing options shown in the table. Keep the first and refined results under directories named SAMPLE-MODEL-LENSING and SAMPLE-MODEL-LENSING-refine. Save each replay under replay-SAMPLE-MODEL-LENSING.log and the Pantheon+ nested controls under nested-LENSING.log. Run the aggregation command with the same data packages.

    python verification/python/summarize_profiles.py /path/to/profile-results \
      --packages /path/to/cobaya-packages

---

## The acceleration scale with scalar rods

*Microscopic scale benchmark.* [Source chapter](../verification/GFT-ROD-SCALE.md) · SHA-256 `d1cc8c524c55025ef4af28dc87ebbc7e36fc9c5a4cc08c06fa3c4882a5b3b7a8`.

### The acceleration scale with three scalar reference coordinates

#### Abstract

We extend the compact SU(2) BF spectator calculation to one scalar clock and three translation-invariant scalar reference coordinates. At order $|g|^2$, a quadratic rod dispersion produces a logarithmically divergent neutral six-point coefficient. Sharp and Gaussian rod cutoffs give the same logarithmic slope and a calculable finite difference. The zero-frequency subtraction cancels the divergence and gives the same spectral shape in either scheme. Homogeneous cell normalization cancels the coordinate volume in the conditional Friedmann equation. Two finite six-point matching conditions give different positive asymptotic curvatures at the same lower-order inputs, subtracted spectrum and scalar clock density. A family of finite higher-derivative dispersions exhibits scale dependence even with a vanishing bare sextic in each member.

#### Scalar reference fields and the spectator loop

Scalar reference fields have been used to construct coordinates and define an effective metric in group field theory [1]. We use this choice to specify a Euclidean benchmark. Retain the two compact BF spectator blocks from the earlier clock calculation, with $(\mu_s,\|B_s\|^2_F)=(1,1/16),(2,5/64)$. Add three translation-invariant real scalar coordinates $\mathbf x$, with a pointwise interaction in the clock and rods. For a clock momentum $p$ and rod momentum $\mathbf k$, stipulate the free covariance

$$
C_s(p,\mathbf k)=\frac{1}{Z(p^2+\mu_s^2+\alpha|\mathbf k|^2)},\qquad Z,\alpha>0 .
$$

This is a specific Gaussian dispersion. Its coefficients and the fixed nonzero oriented quintic coupling $g$ are assumed known through the lower-order matching. The large-momentum dispersion is part of the benchmark. At zero external rod momentum the two-vertex contraction contributes $-c_{6,\mathrm{loop}}(\Omega)$ to the Euclidean action density, with $c_{6,\mathrm{loop}}(\Omega)=2|g|^2\sum_s\|B_s\|_F^2 I_s(\Omega)$. The frequency integral gives

$$
\int_{\mathbb R}\frac{dp}{2\pi}\, C_s(p+\Omega/2,\mathbf k)C_s(p-\Omega/2,\mathbf k)
=\frac{1}{Z^2 E_s(\Omega^2+4E_s^2)},\qquad E_s^2=\mu_s^2+\alpha |\mathbf k|^2 .
$$

A sharp radial rod cutoff $P$ gives

$$
I_{s,P}(0)=A\big[\operatorname{asinh}(b_s)-b_s/\sqrt{1+b_s^2}\big],\qquad
A=\frac{1}{8\pi^2 Z^2\alpha^{3/2}},\quad b_s=\frac{\sqrt\alpha P}{\mu_s}.
$$

The bracket is $\log(2b_s)-1+O(b_s^{-2})$. A Gaussian weight $\exp[-(|\mathbf k|/P)^2]$ on the rod integral gives the same coefficient of $\log P$. To obtain the finite difference, put $u=|\mathbf k|/P$. The rescaled radial integrand tends to $A/u$ and is bounded above by it. The difference of the weights is $O(u^2)$ near zero and exponentially small above one. The limiting Gaussian-minus-sharp difference is therefore $A\int_0^\infty [\exp(-u^2)-\mathbf 1_{u\leq 1}]\,du/u=-A\gamma_{\mathrm E}/2$, where $\gamma_{\mathrm E}$ is Euler's constant. Summing over the compact blocks, the coefficient of $\log P$ in $c_{6,\mathrm{loop}}$ is $9|g|^2/(256\pi^2 Z^2\alpha^{3/2})$. In the clock calculation without rods the corresponding integral is finite and gives $37|g|^2/1024$ at unit $Z$ and the same gaps. [Clock calculation](../verification/GFT-SIX-POINT-CLOCK.md)

Let $-c_{6,\mathrm{bare}}(P)$ denote the local six-point term in the same Euclidean action convention. Holding the lower-order data fixed at this order, cutoff independence imposes that $c_{6,\mathrm{bare}}(P)+c_{6,\mathrm{loop}}(0)$ tends to a finite value. This fixes the logarithmic term in $c_{6,\mathrm{bare}}$ and the compensating shift between schemes. The common physical matching value remains a free constant of this condition. A coefficient set to zero at every cutoff cannot yield a finite amplitude for the quadratic benchmark at fixed nonzero $g$.

Combining the propagators with a Feynman parameter $x$ and shifting the clock momentum replaces $\mu_s^2$ by $\mu_s^2+x(1-x)\Omega^2$ in the static integral. Subtraction then gives

$$
I_{s,\infty}(\Omega)-I_{s,\infty}(0)
=-\frac A2\int_0^1 \log\!\left[1+\frac{x(1-x)\Omega^2}{\mu_s^2}\right]\,dx.
$$

The directly subtracted radial integrand falls as $k^{-3}$ at high $k$, so the sharp and Gaussian limits agree. A frequency-independent finite six-point term drops out of this spectrum. Higher derivative six-point operators would affect the spectrum and would require their own matching if included.

#### Homogeneous cell and physical units

A constant mode normalized on a cell of rod-coordinate volume $\mathcal V_C$ is $u_C=\mathcal V_C^{-1/2}$. For a local density coefficient $\bar c_6$, the condensate field $z u_C$ gives the reduced coefficient $c_{6,C}=\bar c_6/\mathcal V_C^2$ by integrating the sixth power of $u_C$. The finite periodic box reproduces this factor when the local density is extracted in the continuum rod limit. Each vertex with three external backgrounds gives a factor $\mathcal V_C^{-3/2}$, and the pair yields $\mathcal V_C^{-3}\sum_{\mathbf k}$. Replacing the momentum sum per unit volume by its continuum integral gives the same $\mathcal V_C^{-2}$. At finite box size the summed density can have additional size dependence. For related work on the choice of homogeneous volume and its relation to refined geometry, see [2].

The local Lorentzian radial truncation uses $V=vR^2$, with $R=|z|$, volume per quantum $v>0$ and kinetic normalization $Z_L>0$. The canonical scalar clock has $\dot\chi=\pi_\chi/V$. In the normalization that matches the scalar-clock Friedmann term via $E^2=3\pi G$, the conditional asymptotic curvature is

$$
G\Lambda_\infty=\frac{4G\,\bar c_{6,L}}{3v^2Z_L}
\left(\frac{\pi_\chi}{\mathcal V_C}\right)^2.
$$

The subscript $L$ denotes a finite matched Lorentzian density. The Euclidean graph supplies no continuation rule here. For the same homogeneous state, changing the cell size by $n>0$ sends $R$ to $\sqrt n R$, $V$ and $\pi_\chi$ to $nV$ and $n\pi_\chi$, and $c_{6,C}$ to $n^{-2}c_{6,C}$. Thus $G\Lambda_\infty$ is invariant under cell choice. The equality uses fixed rod units and scalar normalization. A change of units must transform the density and fields together. The value of the scalar charge density of the physical state remains an input.

At fixed $G,v,Z_L,\pi_\chi/\mathcal V_C$, two positive physical choices $\bar c_{6,L}$ and $2\bar c_{6,L}$ reproduce the same lower-order data at this order. A finite local difference is allowed by the symmetry and drops out of the zero-frequency subtraction. They give a factor of two in $G\Lambda_\infty$ in the conditional local dynamics. A regulator change with the same matched physical coefficient leaves that prediction invariant. The finite quadratic spectator dynamics studied earlier exclude a positive constant proper-time Hubble rate under their separate hypotheses. The existence and stability of a full Lorentzian branch remain open. An interacting single-mode cosmology can use the observed dark-sector ratio to constrain microscopic combinations [3]. The question here is whether they can be fixed independently of that ratio.

#### Finite higher-derivative control

Consider a different Gaussian dispersion with $E_{s,\ell}^2=\mu_s^2+\alpha k^2+\alpha\ell^2 k^4$ for $\ell>0$. This preserves the assumed normalization, gap, quadratic rod slope and quintic coupling. Its zero-frequency loop converges since the radial integrand falls as $k^{-4}$. The integral is strictly decreasing in $\ell$ because it is positive and its integrand decreases at each nonzero $k$. Continuity follows by domination on every compact positive interval in $\ell$. As $\ell$ tends to zero, monotone convergence gives the divergent quadratic result. As $\ell$ tends to infinity, dominated convergence using a fixed positive $\ell$ bound gives zero. Thus fixing a vanishing bare sextic separately in each finite model still permits every positive Euclidean loop magnitude when the higher-derivative parameter is free.

For the compact gaps and weights above with $Z=\alpha=1$, the six sample values are

| Quartic length $\ell$ in benchmark rod units | Euclidean loop density divided by $|g|^2$ |
| ---: | ---: |
| 0.125 | 0.0044209398 |
| 0.25 | 0.0026687987 |
| 0.5 | 0.0014152397 |
| 1 | 0.00066074629 |
| 2 | 0.00027762967 |
| 4 | 0.00010833757 |

The first coefficient is 40.8 times the last. The parameters are illustrative model inputs.

The members of this family can differ in higher derivatives of the two-point function and in their frequency-dependent six-point response. Their purpose here is to isolate the dependence on independently unmeasured ultraviolet data. A microscopic prediction would need to fix this data or supply a physical condition for the finite neutral six-point coefficient. It would also need to specify the reference-clock state and show that the corresponding Lorentzian dynamics support the proposed expansion.

#### Reproduction

The independent clock quadratures reproduce the residue integral in 36 cases to at most 4.4e-16 relative error. The 9 sharp static integrals agree to 4.4e-16 relative error. For cutoffs 16384 and 32768, the maximum relative error in the log slope is 4.1e-07, and the maximum error in the finite regulator offset is 3.7e-07 in slope units. The 12 direct infinite-cutoff spectral integrals agree with the Feynman parameter expression to 1.9e-16 in slope units. The largest error in the finite-cutoff spectral comparisons is 2.4e-07 in the same units. Exact arithmetic verifies cell invariance at 5 cell sizes.

Run from the project research directory with SciPy and SymPy available.

~~~sh
python verification/python/gft_rod_scale.py /tmp/gft-rod-scale.json
~~~

[Measured controls and input grid](../verification/results/gft-rod-scale.json)

#### References

1. S. Gielen and L. Mickel, *Reconstructing the metric in group field theory*, Class. Quantum Grav. **41**, 165002 (2024). [arXiv:2312.10016](https://arxiv.org/abs/2312.10016)
2. S. Gielen and D. Oriti, *Quantum cosmology from quantum gravity condensates: cosmological variables and lattice-refined dynamics*, New J. Phys. **16**, 123004 (2014). [arXiv:1407.8167](https://arxiv.org/abs/1407.8167)
3. A. Calcinari et al., *Emergent dark sector in group field theory cosmology* (2026). [arXiv:2609.04328](https://arxiv.org/abs/2609.04328)

---

## Causal sectors and Lorentzian six-point matching

*Lorentzian microscopic action test.* [Source chapter](../verification/GFT-LORENTZIAN-MATCHING.md) · SHA-256 `1800addcb957280651c33f1e970b37674ecfaf46f1ca04ee59f72af206ea2048`.

### Causal-sector selection of the Lorentzian six-point vertex

#### Abstract

We test the six-point acceleration mechanism against the two-vertex Lorentzian Barrett–Crane action of Dekhil, Jercher and Pithis. Its $(4,1)$ interaction carries one spacelike tetrahedron and four timelike tetrahedra. Its $(3,2)$ interaction carries five timelike tetrahedra. The two-vertex one-loop graph therefore has zero projection onto six purely spacelike external legs. The first causally allowed perturbative graph in that channel uses six $(4,1)$ vertices and twelve timelike propagators, giving seven loops. We derive the mixed-sector one-loop terms and independently verify the first pure-sector combinatorics. The calculation determines which diagrams can contribute and isolates the physical matching data required for their evaluation.

#### Specified Lorentzian action

We use the real-field simplicial action in Section 4.1 of [1]. Its bare kinetic operator is diagonal in the tetrahedron sector, with the kernel in Eq. (16). Its two geometric vertices are Eq. (76). Write $+$ for a spacelike tetrahedron and $-$ for a timelike tetrahedron, following the paper's labels. The corresponding normal vectors have the opposite causal character. The interactions have species content

$$
(4,1):\ \lambda_{41}\,{\rm Tr}_{\gamma}(\Phi_+\Phi_-^4),
\qquad
(3,2):\ \lambda_{32}\,{\rm Tr}_{\gamma}(\Phi_-^5).
$$

Here $\gamma$ denotes the complete simplicial gluing pattern. The labels $(4,1)$ and $(3,2)$ count simplex vertices in adjacent spatial slices. The field multiplicities above count the tetrahedral boundary cells. The Lorentzian signature refers to the quantum geometry. The local Laplacian in Eq. (16) acts on the scalar variables in [1]. It supplies no choice of real-time contour for the relational clock in the calculation below.

The chosen action is a concrete member of a larger family. The complete model also allows other causal assignments [2], including vertices for which the bound derived below changes. A separate two-sector cosmology uses one clock, three rods and an additional matter scalar, and takes the spatial volume from the spacelike sector [3]. Its cosmological state includes timelike excitations. This motivates a pure spacelike projection for the external legs and a separate check of mixed-sector terms. We keep the published action in [1] and the cosmological construction in [3] distinct.

#### One-loop matching in the two sectors

Two quintic vertices that produce six external legs have two internal lines. A one-particle-irreducible contribution requires both lines to connect the vertices, since a single connecting line would be a bridge. Each vertex carries at most one spacelike leg. Their union therefore supplies at most two spacelike external legs. In particular, the coefficient of six external spacelike legs is zero at order two, before any spin, group or rod-momentum integral. This conclusion needs neither a low-spin approximation nor a choice of propagator magnitudes.

To calculate the surviving causal channels, reduce each sector to one real amplitude, $a$ for $+$ and $b$ for $-$. Let $g$ and $h$ be the projected $(4,1)$ and $(3,2)$ couplings, so the projected vertex polynomial is $P(a,b)=gab^4+hb^5$. This reduction absorbs the chosen mode overlaps into $g,h$. Let $C_+,C_-$ be the diagonal Gaussian covariances. The table gives the weights for equal propagators within a sector and a single factor per vertex. The full action retains separate strand and representation dependencies for each contraction.

| Vertex pair | Internal lines | External monomial | Wick weight |
| --- | --- | --- | ---: |
| $(4,1)$ and $(4,1)$ | $--$ | $a^2b^4$ | 36 |
| $(4,1)$ and $(4,1)$ | $+-$ | $b^6$ | 8 |
| $(4,1)$ and $(3,2)$ | $--$ | $ab^5$ | 120 |
| $(3,2)$ and $(3,2)$ | $--$ | $b^6$ | 100 |

An independent calculation expands the real Gaussian determinant $\tfrac12\log\det(C^{-1}+P'')$ in the Hessian $P''$. Its degree-six term is $-\tfrac14{\rm Tr}[(CP'')^2]$. With
$P''_{aa}=0$, $P''_{ab}=4gb^3$ and $P''_{bb}=12gab^2+20hb^3$, this term equals

$$
-\tfrac14 C_-^2(12gab^2+20hb^3)^2-8C_+C_-g^2b^6.
$$

The loop weights agree with the direct contraction count. At $b=0$ the interaction Hessian is zero and the Gaussian determinant is independent of $a$. In the one-mode local projection along $b=ra$, the lowest power in the sextic coefficient is $r^4$. A nonzero mixed background can contribute at one loop, with strength determined by its timelike component. This algebraic suppression at fixed covariances is a statement about the vertex projection. The dynamics and stability of a cosmological trajectory require their own calculation.

#### First allowed purely spacelike contribution

For an arbitrary connected diagram made solely from the two quintic bare vertices and bare two-point lines, let $N$ be the number of vertices, $I$ the number of internal lines and $L$ the number of independent loops. Six external spacelike legs require at least six $(4,1)$ vertices, since each supplies at most one. The degree identity is $5N=2I+6$ and $L=I-N+1$. Hence $N\geq6$ and $L\geq7$. At $N=6$, all vertices are of type $(4,1)$ and every internal line is timelike. The octahedral graph connects six vertices with degree four and twelve edges. It exhibits a permitted connected contraction at the causal-label level. The full noncompact group and strand integrals must still be evaluated for its physical weight.

This lower bound is independent of whether self-contractions are kept. In fact any connected graph at the first allowed order is one-particle-irreducible with respect to its timelike lines. Across a cut through a subset of its vertices, the number of crossing lines is even because every internal vertex degree is four. A bridge would give a cut of size one.

For an exact finite control, integrate a single real Gaussian timelike amplitude $B$ with variance $s>0$ and regard $a$ as external. The coefficient of $a^6$ from six insertions of $gaB^4$ in the formal connected action $-\log\langle \exp(-gaB^4)\rangle$ is

$$
-\frac{g^6}{6!}\kappa_6(B^4)=-418185216\, g^6s^{12}.
$$

Here $\kappa_6(B^4)=301093355520\,s^{12}$. Direct enumeration of labeled multigraphs finds 30,075 connected adjacencies and 301,093,355,520 distinct connected half-edge pairings at unit variance. There are also 61,557,719,040 connected pairings with no self-contractions. The moment-cumulant recursion and the series for the logarithm reproduce the same coefficient independently. This is the regulated Gaussian Wick normalization. The graph count supplies no Lorentzian value or sign for the continuum coupling.

If the projected scalar propagators were to fall as inverse momentum squared in four scalar coordinates, ordinary scalar power counting at fixed group labels would give superficial degree $4L-2I=4$ at the first allowed order. This conditional count omits group integrations and subgraph subtractions. The finite physical coefficient cannot be inferred from the loop order alone.

#### Inputs for an absolute prediction

The action in [1] specifies the vertex graphs and gives a family of kinetic kernels with masses $\mu_\alpha$ and functions $Z_\alpha^\phi,Z_\alpha^g$. The two interaction couplings are parameters. The study analyzes the Landau–Ginzburg regime and leaves the full renormalization-group calculation open. For the surviving loop channels, a physical matching calculation needs a normalized Lorentzian spectator covariance and prescription for its clock-frequency boundary values, the vertex overlaps and couplings, and a renormalization condition or continuum selection rule for the finite six-point amplitude. The one-loop zero uses none of those numerical inputs.

The clock and volume dictionary needs a separate physical state. The spacelike and timelike coherent states of [3] contain clock peaking parameters, for example the $\pi^+_0$ of Eq. (3.3). The peak momentum labels a state in that construction. A match to the physical clock charge density of the one-mode Friedmann map would need an independent state selection and normalization. With that map and a matched sextic density $\bar c_{6,L}$, the conditional curvature is

$$
G\Lambda_\infty=\frac{4G\bar c_{6,L}}{3v^2 Z_L}
\left(\frac{\pi_\chi}{\mathcal V_C}\right)^2.
$$

Here $v$ is volume per quantum, $Z_L$ is the Lorentzian kinetic normalization, and $\pi_\chi/\mathcal V_C$ is clock momentum per unit rod-coordinate volume. These are the inputs that connect the action to an absolute scale. The result excludes the leading projected mechanism in the pure spacelike sector of this two-vertex model. A mixed-state mechanism or an action with additional vertices needs a separate analysis, including a stable Lorentzian evolution.

#### Reproduction

Run from the project research directory with SymPy available.

~~~sh
python verification/python/gft_bc_matching.py /tmp/gft-bc-matching.json
~~~

[Numerical and exact graph results](../verification/results/gft-bc-matching.json)

#### References

1. R. Dekhil, A. F. Jercher and A. G. A. Pithis, *Phase transitions in TGFT: Landau–Ginzburg analysis of the causally complete Lorentzian Barrett–Crane model*, Sections 3 and 4.1. [arXiv:2407.02325](https://arxiv.org/html/2407.02325)
2. A. F. Jercher, D. Oriti and A. G. A. Pithis, *The Complete Barrett–Crane Model and its Causal Structure*, Phys. Rev. D **106**, 066019 (2022). [arXiv:2206.15442](https://arxiv.org/abs/2206.15442)
3. A. F. Jercher, L. Marchetti and A. G. A. Pithis, *Scalar Cosmological Perturbations from Quantum Entanglement within Lorentzian Quantum Gravity*, Phys. Rev. D **109**, 066021 (2024). [arXiv:2308.13261](https://arxiv.org/abs/2308.13261)

---

## Coupled Lorentzian condensates and Gaussian stability

*Homogeneous Lorentzian dynamics.* [Source chapter](../verification/GFT-COUPLED-DYNAMICS.md) · SHA-256 `a709f4e1460e111adf016027dc8160ec2fce4808ddbcd75725e06ae49d915796`.

### Coupled Lorentzian condensates and the limit of the one-loop acceleration mechanism

#### Abstract

We examine the proper-time evolution of the homogeneous two-mode projection of the Lorentzian Barrett–Crane action with the $(4,1)$ and $(3,2)$ vertices. With spatial volume proportional to the square of the spacelike amplitude and a conserved canonical scalar clock, the bare coupled dynamics exclude every late-time Hubble history bounded above and away from zero. The bound holds for arbitrary timelike growth and either sign of the constant kinetic coefficients. A local mixed sextic in the growth sign can generate an attracting constant-Hubble branch. Along every such mixed ray the two-mode Gaussian kernel used to generate the sextic loses positive definiteness at a finite radius. The result delimits the one-loop mechanism and identifies a fully interacting Lorentzian calculation as the test of its survival.

#### Projected dynamics and clock

The two vertices of the published Barrett–Crane action [1] reduce on one real homogeneous mode per sector to $P_5=gab^4+hb^5$. Here $a$ and $b$ are the amplitudes of the spacelike and timelike sectors. The spatial volume construction in [2] motivates $V=va^2$ with $v>0$. We use the canonical clock dictionary of the earlier condensate study [3], $\dot\chi=\pi_\chi/V$ with constant $\pi_\chi\ne 0$. Time reversal of the clock label lets us take $\pi_\chi>0$. This is a stipulated clock-local truncation with a constant, nonsingular diagonal second-order kinetic operator. Matching this reduction to a specific state with a normalized physical clock is a separate step.

With primes denoting derivatives in $\chi$, the most general bare equations in this projection have the form

$$
a''=m_a a+\gamma b^4,\qquad b''=m_b b+\beta a b^3+\eta b^4 .
$$

The coefficients include the projected kinetic normalizations and can have either sign. The argument below applies to any finite real values and does not use a positive energy. The proper-time Hubble rate is $H=\dot V/(3V)=\pi_\chi V'/(3V^2)$.

#### Exclusion for the bare two-mode system

Assume a solution is defined at arbitrarily late proper time and $0< H_{\min}\le H(t)\le H_{\max}< \infty$ thereafter. Its volume grows at least exponentially in $t$, so the scalar clock has a finite endpoint $\chi_*$ and $V\to\infty$. Write $\tau=\chi_*-\chi$. Integrating $(1/V)'=-3H/\pi_\chi$ up to $\chi_*$ gives positive upper and lower constant bounds on $V\tau$. Therefore $|a|$ grows as $\tau^{-1/2}$ up to constant factors, and $|a'|=3vH|a|^3/(2\pi_\chi)$ grows as $\tau^{-3/2}$ up to constant factors. The sign of $a$ is fixed sufficiently late and $a$ is integrable in clock time.

If $\gamma=0$, the linear equation for $a$ gives a finite limit at finite $\chi_*$. For $\gamma\ne0$, define the nondecreasing integral $J(\chi)=\int_{\chi_0}^{\chi} b(s)^4\,ds$. Integrating the spacelike equation shows that $J$ is bounded above and below by positive constants times $\tau^{-3/2}$ for sufficiently small $\tau$. This follows from the bounds on $|a'|$ and the bounded integral of $a$.

Young's inequality gives $|a b^3|\le |a|^4/4+3|b|^4/4$. Together with $|b|\le1+|b|^4$ it yields $|b''|\le C(1+|a|^4+|b|^4)$ for some finite $C$. The integral of $|a|^4$ is at most of order $\tau^{-1}$. Integration of the timelike equation therefore bounds $|b'|$ by a constant times $\tau^{-3/2}$ and $|b|$ by a constant times $\tau^{-1/2}$. Feeding this back gives $J=O(\tau^{-1})$, contradicting its lower bound. Thus a positive constant limit for $H$ is excluded, as is an indefinitely sustained oscillation confined to any fixed positive finite interval. The proof allows the unmeasured timelike amplitude to grow arbitrarily fast at the outset.

Acceleration with $H\to0$ is possible. As an exact control with unit kinetic coefficients, take $g>0$, $h=m_a=m_b=0$ and $b=2a$. The bare equations admit $a=(5/72g)^{1/3}\tau^{-2/3}$. In the chosen proper-time dictionary, the FLRW scale factor is proportional to $(t-t_0)^{4/3}$ and $H=4/[3(t-t_0)]$. Numerical integration reproduces this solution and the decay of $H$ under a nearby perturbation.

#### Attraction when a local sextic is present

Now stipulate canonical positive kinetic coefficients and the local acceleration sign $q''=\nabla W(q)$, where $q=(a,b)$. Let the highest term be

$$
W_6=Aa^2b^4+Bab^5+Cb^6,\qquad A>0,\quad C>0.
$$

This sign choice and the values of $A,B,C$ are conditional physical inputs. The preceding one-loop analysis fixes their monomials in a Gaussian projection. It supplies no Lorentzian matching condition for their magnitudes or sign.

Set $q=R(\cos\theta,\sin\theta)$, $\ell=\log R$, and $w(\theta)=W_6(\cos\theta,\sin\theta)$. Let $u=R'/R^3$ and $z=R\theta'/R^3$ be the normalized radial and tangential velocities. In the limit of large $R$ the equations are

$$
\frac{d\theta}{d\ell}=\frac{z}{u},\qquad
\frac{du}{d\ell}=\frac{6w+z^2-3u^2}{u},\qquad
\frac{dz}{d\ell}=\frac{w_\theta}{u}-4z .
$$

A strict angular maximum with $w_{\theta\theta}< 0$ and $w>0$ gives a fixed point $u_*=\sqrt{2w}$, $z_*=0$. The radial eigenvalue is $-6$. The angular eigenvalues solve $\lambda^2+4\lambda-w_{\theta\theta}/u_*^2=0$ and have negative real part. Adding $1/R$ as a variable gives an eigenvalue $-1$ and restores all lower polynomial terms as smooth decaying terms. The fixed point attracts an open set in the spatially homogeneous system. The proper-time rate for a mixed direction with $\cos\theta_*\ne0$ is

$$
H_\infty=\frac{2\pi_\chi\sqrt{2w(\theta_*)}}{3v\cos^2\theta_*}.
$$

Since $R'=uR^3$ and $V$ grows as $R^2$, proper time is infinite along the attracting solution. This stability is for the two homogeneous modes. Spatial perturbations require their own calculation.

Write $x=a/b$ along a mixed direction. The angular profile is $(Ax^2+Bx+C)/(1+x^2)^3$. Its derivative has numerator $-4Ax^3-5Bx^2+(2A-6C)x+B$. For $B>0$ the cubic has exactly one positive root, counted with multiplicity, by Descartes' rule. The profile rises before it and falls afterwards, and the value at any positive $x$ exceeds its reflected value. This gives a strict mixed maximum. Reflection handles $B< 0$. At $B=0$, strict mixed maxima exist precisely for $A>3C$, with $x^2=(A-3C)/(2A)$. For $A\le 3C$ the maximum is purely timelike and cannot supply this fixed-angle branch with spacelike volume. This determines which sign and ratio data can support the conditional local solution. Uniform rescaling of all sextic coefficients changes $H_\infty^2$ in direct proportion, leaving the direction fixed. The absolute scale also depends on the clock state.

##### A second attracting direction

For the illustrative projection with equal unit loop integrals, set $\xi=h/g$ and divide out the common $g^2$. Then $(A,B,C)=(36,120\xi,100\xi^2+8)$. The stationary equation is

$$
6x^3+25\xi x^2+(25\xi^2-1)x-5\xi=0.
$$

Its discriminant is $15625\xi^6-11250\xi^4-11975\xi^2+24$. As a polynomial in $\xi^2$ it has exactly two positive roots, since it changes sign on both $(0,1)$ and $(1,2)$ and Descartes' rule allows only two. For $\xi>0$, one root in $x$ is positive. The other roots, when distinct and real, are negative. Neither negative root can cross $x=-1$, where the cubic evaluates to $-5(5\xi^2-4\xi+1)< 0$. At small $\xi$ both negative roots have $|x|< 1$. For large $\xi$ they scale as $-5\xi/2$ and $-5\xi/3$, so both have $|x|>1$. The two negative roots reappear beyond the upper discriminant zero, $\xi\simeq1.14278$. The more negative root is a strict local maximum and gives a spacelike-dominant attracting branch in squared amplitudes. The positive root is the global angular maximum. Negative $\xi$ reflects these directions.

At $\xi=1.8$, the spacelike-dominant control gives $a/b\simeq-4.371$ and $a^2/b^2\simeq19.11$. The two nearby initial conditions converge to the same predicted rate. The existence of this second attractor makes it possible to retain spacelike dominance in the conditional local equations. The Gaussian boundary below applies to this branch as well.

#### Finite boundary of the generating Gaussian approximation

The bare Hessian in the two-mode Gaussian calculation satisfies

$$
(P_5'')_{aa}=0,\qquad (P_5'')_{ab}=4gb^3,\qquad
\det P_5''=-16g^2 b^6.
$$

For a mixed direction and $g\ne0$, it has one negative eigenvalue at every nonzero radius. Along a fixed ray write the local Gaussian stiffness as $K+R^3 M$, where $K$ is any fixed positive-definite free stiffness and $M=P_5''(\cos\theta_*,\sin\theta_*)$. The generalized Hessian $K^{-1/2} M K^{-1/2}$ has one strictly negative eigenvalue $\lambda_-$. The Gaussian kernel is positive until $R=(-1/\lambda_-)^{1/3}$, where it develops a zero eigenvalue, and is indefinite beyond that radius. The same limitation holds along a trajectory asymptotic to a mixed direction because the negative eigenvalue stays bounded away from zero in unit-radius variables. The one-loop expansion about this Gaussian therefore fails before the asymptotic local attractor is reached. The statement concerns the Gaussian that generates the term. It does not assert dynamical instability of a different non-Gaussian state.

The 14 mixed local trajectories reproduce their analytic Hubble limits to a maximum relative error of 1.9e-07. The bare power-law control agrees to 2.2e-16. In the five illustrative directions with free stiffness entries 1 and 2, the zero eigenvalue occurs at radii from 0.447 to 2.147. Direct generalized-eigenvalue and determinant calculations agree to a relative tolerance of $10^{-12}$. These numbers use illustrative dimensionless inputs.

The obstruction narrows the physical question to a nonperturbative Lorentzian evolution with a specified spectator state, or a different completion that supplies the sextic independently of the failing Gaussian. A positive asymptotic curvature would still need an independently normalized clock and independent control of spatial perturbations.

#### Reproduction

With NumPy, SciPy and SymPy available, run from the project research directory.

~~~sh
python verification/python/gft_bc_dynamics.py /tmp/gft-bc-dynamics.json
~~~

[Measured trajectories and thresholds](../verification/results/gft-bc-dynamics.json)

This is a mathematical and computational test of a specified truncation. The analytic bound and independent numerical and spectral controls are reported here. External reproduction remains open. The study makes no survey detection claim and does not draw on reserved Euclid or DESI measurements.

#### References

1. R. Dekhil, A. F. Jercher and A. G. A. Pithis, *Phase transitions in TGFT: Landau–Ginzburg analysis of the causally complete Lorentzian Barrett–Crane model*, Section 4.1. [arXiv:2407.02325](https://arxiv.org/html/2407.02325#S4.SS1)
2. A. F. Jercher, L. Marchetti and A. G. A. Pithis, *Scalar Cosmological Perturbations from Quantum Entanglement within Lorentzian Quantum Gravity*, Phys. Rev. D **109**, 066021 (2024). [arXiv:2308.13261](https://arxiv.org/abs/2308.13261)
3. [Acceleration scale with scalar reference coordinates](../verification/GFT-ROD-SCALE.md) and [causal-sector selection of the Lorentzian six-point vertex](../verification/GFT-LORENTZIAN-MATCHING.md), Imagined Cosmos research notes.

---

## Real-time quantum evolution

*Non-Gaussian interacting benchmark.* [Source chapter](../verification/GFT-QUANTUM-REALTIME.md) · SHA-256 `865cd890fb8ede9cc4b97dcc6194846b30a1477a299e0668392fb7f47afadbd7`.

### Quantum evolution through the Gaussian instability

#### Abstract

We evolve a non-Gaussian state in the homogeneous two-mode Barrett–Crane projection through the loss of positive Gaussian stiffness. Two self-adjoint Hamiltonians agree exactly on a neighborhood containing the crossing. They give closely agreeing quantum trajectories just beyond it and different later proper-time volumes. A conserved-energy bound excludes indefinitely sustained expansion with positive acceleration for any potential bounded below in the canonical clock model. An exactly solvable attractive quintic ray exhibits a separate obstruction to removing the outer boundary. With the local operator fixed, its two self-adjoint boundary conditions give different spectra and limiting Weyl functions. The two calculations separate real-time evolution through the crossing from the additional microscopic data needed to predict a unique late-time history.

#### Two-mode quantum Hamiltonian

Take one real mode in each of the spacelike and timelike sectors of the $(4,1)$ and $(3,2)$ Barrett–Crane action [1]. Write their amplitudes as $a,b$. Use canonical scalar-clock evolution with the stipulated dimensionless Hamiltonian

$$
\mathcal H_m=\frac{p_a^2+p_b^2}{2}
+\frac{a^2+2 b^2}{2}
-f_m(R)\big(gab^4+hb^5\big),\qquad R=\sqrt{a^2+b^2}.
$$

Here $f_m(R)=1$ for $R\le R_m$, decreases smoothly over width $0.32$, and vanishes beyond that interval. In the transition its value is $1-10s^3+15s^4-6s^5$, where $s=(R-R_m)/0.32$. Thus the difference between the two interactions is supported strictly outside the common matching region. The taper replaces the unstable large-amplitude potential by a confining completion. It is an input to this benchmark. The Lorentzian spin-foam action supplies no value for it in this projection.

Use $g=h=1$, $\hbar=0.04$, and an initially Gaussian packet centered at $(0.25,0.31)$ with independent position standard deviations $0.09$ and mean momenta $(0.35,0.83)$. These dimensionless inputs contain no dark-energy data. The two matching radii are $1.18$ and $1.53$. The positive kinetic terms and bounded interaction perturbation give a uniquely self-adjoint generator for each fixed taper. We use $V=v\langle a^2\rangle$ and proper time $dt/d\chi=V/\pi_\chi$, with $v=\pi_\chi=1$ in the replay. This choice implements a volume observable motivated by the spacelike sector and the canonical scalar-clock map used in the earlier analysis. It does not incorporate all relational observables of the continuum theory.

The Schrödinger state is evolved in scalar-clock time with the full coupled Hamiltonian on a sequence of Fourier grids. The proper-time rate is $H=\pi_\chi V'/(3V^2)$. Its numerator is evaluated from the quantum current, $V'=2v\,{\rm Re}\,\langle a\psi,p_a\psi\rangle$. Probability mass near the position edge and momentum cutoff is checked separately. The Gaussian boundary diagnostic is the lowest eigenvalue of the untapered potential Hessian at the instantaneous packet center. The Hessian is positive at the initial center and becomes indefinite. The timelike marginal's excess kurtosis measures departure from a Gaussian state independently of that Hessian diagnostic.

#### Shared evolution and distinct proper-time histories

The first sampled negative Hessian eigenvalue occurs at clock time 0.135 in both completions. At clock time 0.375, the timelike marginal has excess kurtosis 0.155 and 0.157, while the expected volumes differ by only 2.5e-07.

![Expected volume in proper time for the two completions, and timelike excess kurtosis immediately across the Gaussian crossing.](figures/quantum-real-time.png)

**Figure 1.** Both evolutions start from the same state and have identical local interactions through the matching region. A dotted line on the right marks the first sampled Gaussian crossing. The proper-time volumes on the left diverge at later times. All quantities are in the dimensionless benchmark units.

For any two such completions and the same initial state, Duhamel's formula bounds the norm difference of their evolved states by the time integral of $\lVert(U_1-U_2)\psi_2\rVert/\hbar$. Here $U_j$ denotes the potential for completion $j$. The integrand is supported outside their common interior. The measured quadrature of this integral at the early non-Gaussian sample is 0.0104. This number is an estimate of the bound from the sampled histories. The volume difference computed from the two trajectories is independently small there.

On a common proper-time interval, the maximum volume separation rises to 0.05554. The second momentum preparation gives a separation of 0.05212. The last spatial and temporal refinement changes the volume at matched clock time by at most 1.9e-07, and enlarging the box at the same spacing changes it by 1.8e-13. Across both finest trajectories the largest energy drift is 1.3e-05, and the largest probability near the Fourier edge is 1e-11.

This comparison establishes sensitivity to the large-amplitude completion at late times in the two-mode benchmark. It also verifies an interval of propagation beyond the Gaussian instability. The calculation uses two distinct potentials rather than two numerical discretizations of the same potential. A separate comparison at fixed potential and successive refinements supplies the numerical error scale.

#### Uniform volume bound at fixed completion

For each fixed $R_m$, its potential obeys $U_m\ge (a^2+2b^2)/2-C_m$, where $C_m=(|g|+|h|)(R_m+0.32)^5$ is one explicit bound. The conserved energy $E=\langle\mathcal H_m\rangle$ implies

$$
\frac{\hbar^2}{8(E+C_m)}
\le \langle a^2\rangle \le 2(E+C_m).
$$

The upper bound is the positive quadratic term in the Hamiltonian form. For the lower bound use $\langle a^2\rangle\langle p_a^2\rangle\ge\hbar^2/4$ and $\langle p_a^2\rangle\le2(E+C_m)$. Thus proper time extends indefinitely with the clock and the spatial volume stays bounded above and away from zero at finite energy. Its time-averaged Hubble rate,

$$
\frac{1}{T}\int_0^T H\,dt=\frac{\log V(T)-\log V(0)}{3T},
$$

tends to zero. This rules out a positive late-time limit for $H$ in any fixed confining completion in the class. The bounds depend on $R_m$.

##### General growth bound for lower-bounded potentials

The exclusion of sustained acceleration extends beyond confining potentials. Let $U\ge-C$ in any time-independent canonical two-mode Hamiltonian with positive kinetic terms $(p_a^2+p_b^2)/2$. On every finite-energy trajectory, $\langle p_a^2\rangle\le 2(E+C)$. For $X(\chi)=\sqrt{v\langle a^2\rangle}$, the quantum current and Cauchy–Schwarz give

$$
\left|\frac{dX}{d\chi}\right|\le \sqrt{v\langle p_a^2\rangle}\le \sqrt{2v(E+C)}.
$$

This bound also holds in the finite-energy form domain. Apply the current identity first to the bounded multiplication operators $a_M=M a/\sqrt{M^2+a^2}$, which have derivative bounded by one. The square roots of their second moments satisfy the same bound. Monotone convergence as $M\to\infty$ yields it for $a$, starting from a finite initial volume. The uncertainty inequality gives a positive lower bound on $V=X^2$ for the same finite-energy trajectory. Thus the clock map extends to infinite proper time.

Since $dt/d\chi=X^2/\pi_\chi$, the proper-time derivative of $X^3=V^{3/2}$ obeys

$$
\left|\frac{d}{dt} V^{3/2}\right|
\le 3|\pi_\chi|\sqrt{2v(E+C)} .
$$

Consequently a scale factor proportional to $V^{1/3}$ grows at most as $O(t^{2/9})$. An expanding scale factor with nonnegative acceleration for all sufficiently late times would grow at least linearly. The two statements are incompatible. The free one-mode case gives the sharp exponent: the second moment grows as $\chi^2$, proper time as $\chi^3$, and the scale factor as $t^{2/9}$. Thus boundedness of the potential below already excludes indefinitely sustained acceleration in the stated canonical clock dictionary, even when the potential does not confine the volume. For any finite set of canonical modes with unit positive kinetic normalization and a nonzero positive-semidefinite quadratic volume matrix $W$, replace $a$ by $W^{1/2}q$. The bound on $d\sqrt V/d\chi$ gains at most a factor $\sqrt{\|W\|}$. The uncertainty bound in any direction with nonzero volume weight gives the same proper-time conclusion. The growth exponent is unchanged. A surviving theory needs a way beyond these hypotheses, such as a different physical volume or clock map or a controlled interacting limit whose conserved energy does not bound the required kinetic moment.

#### Removing a large-amplitude boundary on the attractive quintic ray

A separate exact control isolates the boundary question without a two-dimensional grid. With $h=0$ and no quadratic terms, the classical mixed ray $b=2a$ of the homogeneous equations has an attractive quintic radial potential. We canonically quantize its outward half-line by itself, with a Dirichlet condition at $r=0$, and rescale units to write

$$
L=-\frac{d^2}{dr^2}-r^5,\qquad r>0.
$$

This is a quantization of the restricted radial benchmark. It does not assert that the transverse quantum motion in the two-dimensional problem can be omitted.

The two real zero-energy solutions are multiples of $\sqrt r\,J_{\pm1/7}(2r^{7/2}/7)$. Denote them $u_+,u_-$ and normalize at the origin by $(u_+,u_+')=(0,1)$ and $(u_-,u_-')=(1,0)$. Both decay in envelope as $r^{-5/4}$. The endpoint at infinity is therefore limit-circle in the Weyl classification [2]. The differential expression and the origin condition permit a family of self-adjoint realizations parametrized by one more boundary condition at infinity. For example, imposing vanishing limiting Wronskian against $u_+$ includes $u_+$ as a zero-energy eigenstate. Imposing the corresponding condition against $u_-$ excludes it since the Wronskian of the two functions is $-1$. No change in the local Hamiltonian or origin condition is involved.

For a numerical control use a Dirichlet wall at successive zeros of $u_+$ or $u_-$. At spectral parameter $z=i$, write the two solutions with the above initial data in that energy-zero basis with coefficient matrix $C(r)$. Its derivative is obtained by variation of parameters. Its coefficients are proportional to products $u_j u_k$ and are integrable at infinity, so $C(r)$ converges and $\det C(r)=1$. At a zero of $u_+$ the logarithmic derivative at the origin of the right solution normalized to value one, $m(z)$, is $-C_{--}/C_{-+}$. At a zero of $u_-$ it is $-C_{+-}/C_{++}$. The two limits are distinct from the unit determinant. Their denominators are nonzero at $i$, since a self-adjoint realization has no eigenvalue at a non-real parameter. This gives two wall-removal sequences selecting different resolvents.

In the two wall sequences extended to radius about 11, the measured separation in $m(i)$ is 0.41996. The last within-sequence differences are at most 0.0044. The largest transfer determinant residual is 2.2e-11.

The boundary result is exact in the radial control only. It identifies how identical local quintic data can permit different quantum evolutions even as a wall goes to infinity. It provides a reason to demand a physical domain and state for an independently normalized prediction by the continuum theory.

#### Reproduction and implications

~~~sh
python verification/python/gft_bc_realtime.py /tmp/gft-bc-realtime.json
python verification/python/gft_quintic_boundary.py /tmp/gft-quintic-boundary.json
~~~

The quantum evolution through the Gaussian threshold is possible in the tested finite-mode system. Canonical completions with a lower-bounded potential cannot sustain acceleration in this clock map, and the exact radial control allows inequivalent boundary choices. A viable route needs a Lorentzian domain and independently normalized state for which the volume can grow without violating the conserved-energy bound, followed by a controlled continuum and observational test. This mathematical study supplies no survey detection or fit. External reproduction remains open.

[Two-mode trajectories](../verification/results/gft-bc-realtime.json) · [Radial boundary controls](../verification/results/gft-quintic-boundary.json)

#### References

1. R. Dekhil, A. F. Jercher and A. G. A. Pithis, *Phase transitions in TGFT: Landau–Ginzburg analysis of the causally complete Lorentzian Barrett–Crane model*, Section 4.1. [arXiv:2407.02325](https://arxiv.org/html/2407.02325#S4.SS1)
2. D. R. Yafaev, *Semiclassical analysis in the limit circle case*. [arXiv:2106.04196](https://arxiv.org/abs/2106.04196)
3. [Coupled Lorentzian condensates and the limit of the one-loop acceleration mechanism](../verification/GFT-COUPLED-DYNAMICS.md), Imagined Cosmos.

---

## The conserved-current metric and late-time expansion

*Alternative relational metric.* [Source chapter](../verification/GFT-CURRENT-METRIC.md) · SHA-256 `7df2dc39f607481b5c8108f8fe7fd45ee75c2e4f36d202ac92a73bb5ae32f868`.

### The conserved-current metric and the condition for a future event horizon

#### Abstract

We test a homogeneous extension of the conserved-current reconstruction of the group field theory metric to local potential interactions. A flat Lorentzian metric with a canonical clock relates the scale factor to the homogeneous pressure of the group field. In this dictionary, any regular finite-field potential forbids a future event horizon on an unbounded expanding history. Attractive quintic and sextic interactions give decelerating proper-time power laws. A finite-field inverse-quartic pole can yield a constant Hubble rate classically. Its standard canonical quantum Hamiltonian is unbounded below and requires a boundary condition at the pole. The calculation identifies a necessary singularity for the proposed route to a cosmological constant and tests whether the finite-mode Gaussian threshold can supply it.

#### Homogeneous current reconstruction

Gielen and Mickel reconstruct an effective metric by identifying the scalar reference currents with a group field theory energy–momentum tensor [1]. In homogeneous coordinates with the reference scalars equal to the coordinates, the flat Lorentzian line element has lapse $N$ and scale factor $A$. The current is $j^{AB}=-\sqrt{-g}\,g^{AB}$. Thus $j^{00}=A^3/N$ and $j^{ii}=-NA$ for each spatial direction. We apply that dictionary to a stipulated homogeneous mode action with positive canonical kinetic term and an interaction without scalar derivatives,

$$
L=\tfrac12\lVert q'\rVert^2-U(q),\qquad
E=\tfrac12\lVert q'\rVert^2+U(q).
$$

Here $q$ can contain any finite number of homogeneous amplitudes and $'$ is the derivative with respect to the scalar clock. We choose the orientation in which the conserved clock current is $j^{00}=E>0$. The canonical Noether tensor gives the spatial diagonal $j^{ii}=-L$. The source paper analyzes a free action. The use of its dictionary with these local potential interactions is the extension tested here, with fixed normalization and no improvement term. The reconstructed scale factor, lapse and proper time satisfy

$$
A^4=E(E-2U), \qquad N=\frac{A^3}{E}, \qquad \frac{dt}{d\chi}=N.
$$

The Lorentzian region in this orientation has $E-2U>0$. Different state, density or spatial-current prescriptions require a new matching calculation.

#### Regular potentials exclude a future event horizon

Let $A(t)\to\infty$ in proper time. By the clock energy and metric identities,

$$
\left\lVert \frac{dq}{dt}\right\rVert
=\frac{E}{A^3}\sqrt{E+\frac{A^4}{E}}
=\frac{\sqrt E}{A}\sqrt{1+\frac{E^2}{A^4}} .
$$

If $\int_{t_0}^{\infty} dt/A(t)$ were finite, the total field-space distance traveled after $t_0$ would be finite. The fields would converge to a finite point $q_*$ in the canonical coordinates. For a potential continuous and finite at every finite field value, $U(q)$ would then remain finite. This contradicts $U=E/2-A^4/(2E)\to-\infty$. Thus the hypotheses forbid a future event horizon. They exclude a positive finite limit for the Hubble rate and asymptotic power-law expansion $A\propto t^p$ with $p>1$. They leave transient acceleration and a change in the metric reconstruction open.

For one mode and $U(q)=-Cq^d$ with $C>0$, the outgoing branch at large $q$ has $A\propto q^{d/4}$ and $dt/dq\propto A$. Thus $A\propto t^{d/(d+4)}$ for any fixed $d>0$. The attractive quintic gives exponent $5/9$ and the sextic gives $3/5$. These describe the current-reconstructed metric. For a canonical Hamiltonian with a potential bounded below by $-C_0$, the same homogeneous pressure identity gives $A^4\le E(E+2C_0)$. This bound also holds when the currents are defined by the corresponding finite-energy quantum expectations.

##### Finite duration of acceleration in the monomial benchmark

For the outgoing monomial branch put $\eta=Cq^d/E>0$ and define the proper-time deceleration $Q=-1-\dot H/H^2$. Direct differentiation gives $Q=4/d+1/(1+\eta)-2(d-1)/(d\eta)$. Accelerated expansion ends at the positive root of $4\eta^2+(6-d)\eta-2(d-1)=0$. The acceleration interval from $\eta=0$ lasts at most $\tfrac14\log(1+2\eta_{\rm end})$ in log scale factor. For the bare quintic and local sextic this gives 0.320 and 0.357, respectively.

With the pure even sextic as the complete expansion history, $A$ has its minimum at $q=0$ on the outgoing branch. If the branch is still accelerating today, its past redshift is bounded above by $(1+2\eta_{\rm end})^{1/4}-1\simeq0.428$. The public DESI DR2 BAO measurement at $z=0.706$ already lies outside that range [4]. This comparison tests the pure monomial as a full history and does not fit a new survey likelihood. An effective sextic that applies only after a transition would need a derived earlier cosmological phase.

#### A constant Hubble limit requires a finite-field pole

For one outgoing mode with $H(t)\to H_\infty>0$, $q(t)\to q_*$ and its velocity eventually has a fixed sign. Put $s=|q_*-q|$. The preceding speed formula implies $s\sim\sqrt E/(H_\infty A)$. This follows by integrating the speed to infinity and comparing with the derivative of $1/A$. Substitution into the metric identity requires

$$
U(q)\ \sim\ -\frac{C}{s^4},\qquad C=\frac{E}{2H_\infty^4}.
$$

For the exact illustrative potential $U=-C/s^\nu$ on $s>0$, the metric has $A\sim(2EC)^{1/4}s^{-\nu/4}$ and the remaining proper-time integral is proportional to $\int s^{-\nu/4}\,ds$. For $\nu< 4$, the scale factor diverges at finite proper time. For $\nu=4$, the Hubble rate tends to $(E/2C)^{1/4}$. For $\nu>4$, the expansion is asymptotically $A\propto t^{\nu/(\nu-4)}$, with $H\to0$. The derivative condition follows directly for these exact potentials. The coefficients in this illustration carry no independent calibration to observations.

The inverse-quartic pole also fails a canonical quantum stability requirement. A normalized wave packet supported at distances $s\in[\epsilon,2\epsilon]$ has positive kinetic energy proportional to $\epsilon^{-2}$ and negative potential energy proportional to $\epsilon^{-4}$. Its expectation tends to $-\infty$ for $\epsilon\to0$. The scaling applies to any smooth compactly supported packet on the scaled interval and to every self-adjoint extension that contains the local core. The two zero-energy solutions near a pure inverse-quartic endpoint are proportional to $s\cos(\sqrt{2C}/s)$ and $s\sin(\sqrt{2C}/s)$ in units $\hbar=1$. Both are square-integrable there. The endpoint is limit-circle and requires an additional boundary condition [2].

#### The Gaussian threshold gives a weaker singularity

The two-mode Gaussian kernel in the preceding study loses positivity through a simple eigenvalue zero [3]. In a finite fluctuation space and with analytic source overlap, its static inverse has at most a simple pole. The finite-dimensional determinant gives a logarithm. The instantaneous zero-point energy of the affected oscillator behaves as the square root of the eigenvalue and stays finite on the stable side. These singularities cannot supply the inverse-quartic behavior. Even a simple attractive pole would terminate at finite proper time in this metric. Infinite spectra, degenerate thresholds and nonlocal dynamics have to be evaluated in their own physical domains.

#### Reproduction and status

For 8 regular and singular benchmarks the clock and proper-time integration reproduces the predicted limiting exponent or Hubble rate to a maximum relative error of 6.2e-06. A separate scalar quadrature verifies the proper-time integrals to 1.5e-13. The inverse-quartic example gives $H_\infty=0.936514$, while the narrowest quantum endpoint packet has energy -7.6e+05. The calculated small Gaussian eigenvalue has local power 0.999997, consistent with a simple zero.

~~~sh
python verification/python/gft_current_metric.py /tmp/gft-current-metric.json
~~~

[Measured exponents, pole controls and Gaussian eigenvalues](../verification/results/gft-current-metric.json)

This calculation excludes a future event horizon for local regular potentials in the stated homogeneous metric reconstruction. The pole diagnosis constrains any proposed escape through a one-mode singularity. The study does not establish the current prescription of a full interacting continuum model or supply an observed dark-energy scale. It uses one published redshift as a history check and makes no survey detection claim. External reproduction remains open.

#### References

1. S. Gielen and L. Mickel, *Reconstructing the metric in group field theory*, Class. Quantum Grav. **41**, 165002 (2024), in particular Eqs. (37) and (45)–(46). [arXiv:2312.10016](https://arxiv.org/abs/2312.10016)
2. D. R. Yafaev, *Semiclassical analysis in the limit circle case*. [arXiv:2106.04196](https://arxiv.org/abs/2106.04196)
3. [Coupled Lorentzian condensates and the limit of the one-loop acceleration mechanism](../verification/GFT-COUPLED-DYNAMICS.md), Imagined Cosmos.
4. DESI Collaboration, *DESI DR2 Results II. Measurements of baryon acoustic oscillations and cosmological constraints*, Table IV. [arXiv:2503.14738](https://arxiv.org/abs/2503.14738)

---

## The conservative sextic equation of state

*Conservative mean-field benchmark.* [Source chapter](../verification/GFT-CONSERVATIVE-SEXTIC.md) · SHA-256 `0aa9fb82aadceae73659d61fbbefb7db989c36dfb058bebdbfead0aae0a5da68`.

### A one-sided equation of state in conservative sextic condensates

#### Abstract

We test a real local Hamiltonian completion of a published single-phase group field theory acceleration equation. After separating the stiff clock and the conserved-energy term, the effective dark-sector density in a homogeneous sextic model increases monotonically with expansion whenever it is positive. The derivative is a nonnegative multiple of the squared angular velocity. This yields an exact $w_{\rm DE}\le -1$ and forbids a crossing through $-1$ in this model class. Restoring the conjugate phase also changes the angular relaxation spectrum. The harmonic with $|m|=2$ is nonoscillatory in the real local theory but oscillates in the reduced single-phase equation. The result supplies a way to discriminate the effective equations through the shape of the expansion, while the acceleration scale and physical quantum completion remain open.

#### Real potential and asymptotic variables

Marchetti, Ladstätter and Oriti give a mean-field force with a selected angular phase and discuss the conjugate phase required for an interaction derived from a real monomial [1]. Tsedrik et al. compare the resulting selected-phase equations of state with cosmological data [2]. We examine the conservative counterpart at the same leading force degree five. Use one complex condensate with real coordinates $q=(q_1,q_2)$, $R=|q|$ and phase $\theta$. Its canonical homogeneous clock equation is $q''=\nabla W$ with

$$
W(q)=\frac{\mu}{2}R^2+R^6 w(\theta).
$$

A single real angular harmonic $w(\theta)=\lambda\cos(n\theta)$, with positive $\lambda$, represents the real completion of the degree-six interaction for $n=|m|\in\{2,4,6\}$. A phase shift absorbs any constant phase. The real polynomial is $R^{6-n}\operatorname{Re}[(q_1+\mathrm i q_2)^n]$ up to normalization. The exact density identity below needs only real $w$ and an isotropic quadratic term.

Use the number-based volume prescription $V=vR^2$ and an independent conserved canonical clock charge $\pi_\chi$. On the expanding branch set $\ell=\log R$, $u=R'/R^3$ and $z=\theta'/R^2$. The proper-time Hubble rate is $H=(2\pi_\chi/3v)u$. The autonomous sextic radial equation, with the lower mass retained, is

$$
\frac{du}{d\ell}
=\frac{6w+\mu e^{-4\ell}+z^2-3u^2}{u},
\qquad
\frac{d\theta}{d\ell}=\frac{z}{u},
\qquad
\frac{dz}{d\ell}=\frac{w_\theta}{u}-4z.
$$

The conserved mechanical energy $\mathcal E$ of the condensate has a separate role from the stipulated scalar-clock charge. In these variables its first integral is

$$
u^2+z^2=2w+\mu e^{-4\ell}+2\mathcal E e^{-6\ell}.
$$

The second and third terms on the right scale as $A^{-6}$ and $A^{-9}$, where $A$ is the FLRW scale factor and $A\propto R^{2/3}$. We subtract these two terms as explicit clock and mechanical-energy contributions in the definition of the effective dark-sector density. This subtraction makes no assumption about the physical identity of a matter component.

#### Exact one-sided effective equation of state

In units where $H^2$ has been divided by $(2\pi_\chi/3v)^2$, define the residual density

$$
D=u^2-\mu e^{-4\ell}-2\mathcal E e^{-6\ell}=2w-z^2.
$$

Differentiating and substituting the first integral gives the exact identity

$$
\frac{dD}{d\ell}=8z^2,\qquad
1+w_{\rm DE}=-\frac13\frac{d\log D}{d\log A}
=-\frac{4 z^2}{D}
$$

where $D>0$. Thus the real local sextic cannot cross to $w_{\rm DE}>-1$ in this homogeneous effective density. The argument does not depend on the strength of the angular harmonic or any small-angle approximation. A vanishing angular speed can give an instant with $w_{\rm DE}=-1$. A positive constant density is the fixed-angle solution. The result is conditional on the conservative local action and on the stated clock and volume dictionary. It is a statement about the reconstructed homogeneous equation of state, not a claim about the sound speed or the stability of spatial perturbations.

#### Angular response with the conjugate phase restored

At a positive strict angular maximum $\theta_*$ the radial solution has $u_*^2=2w(\theta_*)$. The two angular eigenvalues in log radius are $-2\pm\sqrt{4+w_{\theta\theta}(\theta_*)/u_*^2}$. For a real monomial of harmonic $n$ this becomes $-2\pm\sqrt{4-n^2/2}$. The corresponding result at negative $m=-n$ in the selected-phase force of [1] is $-2\pm\sqrt{4-3n}$. The discriminants for the three degree-six cases are

| Harmonic $n$ | Real local potential | Selected phase at $m=-n$ |
| ---: | ---: | ---: |
| 2 | 2 | $-2$ |
| 4 | $-4$ | $-8$ |
| 6 | $-14$ | $-14$ |

At $n=2$, the real model therefore relaxes with two real exponents where the selected-phase model oscillates. At $n=4$, both oscillate with different frequencies in log radius. At $n=6$, the force generated by a purely holomorphic monomial already has the selected phase and the spectra agree.

Nine trajectories cover the three harmonics and three initial phase preparations. The direct equations and the reduced energy equations agree to 4.4e-14 in normalized angular variables. The exact density derivative identity is reproduced to 2.6e-12. A finite difference of the density independently verifies the equation of state to 5.5e-05.

#### Public radial BAO sign test

For flat FLRW with separately conserved ordinary matter and radiation, positive $D$ and $w_{\rm DE}\le -1$ imply that the dark density is nonincreasing in redshift. We use this necessary condition after accounting for the non-dark terms. In particular any additional conserved $A^{-9}$ term in this model must be negligible for this comparison. The six public radial DESI DR2 measurements [3] directly give $D_H/r_d=c/(H r_d)$. In their units the density residual is

$$
S(z)=(D_H/r_d)^{-2}
-\left(\frac{100\,r_d}{c}\right)^2
\left[\omega_m(1+z)^3+\omega_r(1+z)^4\right].
$$

We compare every pair of the six radial redshifts, with the largest positive standardized increment as the test statistic. The reported DESI Gaussian covariance is propagated to the squared-rate variables. With fixed covariance the constant-density boundary makes each pair mean zero and maximizes the rejection probability under the linearized monotone null. A second reference simulation draws in the measured $D_H/r_d$ coordinates from a fitted constant residual and propagates each draw through the nonlinear transformation. The CMB calibration uses Planck's baseline CMB and lensing values for $\omega_m$ and $r_d$ [4], without the Planck-plus-BAO column. We also repeat the calculation with both calibrations moved jointly to the upper and lower endpoints of their separate three-standard-deviation intervals. This is a calibration sensitivity check, with standard radiation, rather than a new joint CMB–BAO analysis.

The 15 pairs span 6 measurements from redshift 0.51 to 2.33. The largest standardized increase is 0.27 between $z=1.321$ and $z=1.484$. Across 200,000 draws, the linearized global tail probability is 0.981. The nonlinear reference gives 0.980. The corresponding linearized probabilities at the lower and upper calibration endpoints are 0.742 and 0.987.

The radial subset does not require an increase of the dark density with redshift under these assumptions. This test supplies a necessary observational check of the sign, with neither a likelihood preference for the conservative sextic nor a determination of its normalization.

##### Joint radial and transverse consistency

We extend the sign test to the 13 public DESI DR2 BAO coordinates, using the full covariance. At the seven observed redshifts and at zero, we specify nonnegative residual densities, linearly interpolated between knots. For each resulting history we compute the radial distance, the flat transverse comoving integral, and the isotropic volume distance. The monotone profile has nonincreasing residual density between every knot. The unrestricted profile allows either ordering on the same knots. A third profile keeps the residual constant. We fit all three with the fixed CMB calibration and repeat the profiles at its two joint endpoints. The result is a shape comparison for this interpolation. It is neither a claim about arbitrary interpolation between points nor a fit to a detailed GFT source.

The constant, monotone and unrestricted fits give chi-squared values 10.62, 8.78 and 2.52. The monotonicity cost relative to the unrestricted shape is 6.26. Across 512 constant-density reference simulations, the tail fraction is 0.341. The endpoint calibration costs are 9.94 and 4.13. An independent finite difference verifies the likelihood Jacobian and doubling the quadrature order changes the central cost by 1.4e-14.

The calibration draws use a fitted constant residual as the reference and refit both shape profiles for each draw. The simulation is a reference check under that fixed null, not a global composite-null p-value. Neither the radial measurement comparison nor this full geometric profile fixes the quantum state or the physical acceleration scale.

#### Physical status and reproduction

A real local sextic with positive angular maximum in the growth convention has Hamiltonian potential $-W$, unbounded below along the attracting direction. The classical solution and exact $w_{\rm DE}$ identity leave quantum stability and the absolute rate undetermined. Absolute $H_\infty$ still contains the physical coefficient and clock state. This result limits which expansion histories a conservative completion of the published effective force can reproduce. The radial sign comparison uses the public DESI DR2 measurements already retained by the project. Independent external reproduction remains open.

~~~sh
python verification/python/gft_conservative_sextic.py /tmp/gft-conservative-sextic.json
python verification/python/gft_bao_monotonicity.py data/dr2-exact/bao.json /tmp/gft-bao-monotonicity.json
python verification/python/gft_bao_density_profile.py data/dr2-exact/bao.json /tmp/gft-bao-density-profile.json
~~~

[Trajectory and angular-spectrum controls](../verification/results/gft-conservative-sextic.json) · [Radial BAO controls](../verification/results/gft-bao-monotonicity.json) · [Joint BAO profiles](../verification/results/gft-bao-density-profile.json)

#### References

1. L. Marchetti, T. R. Ladstätter and D. Oriti, *Cosmic Acceleration from Quantum Gravity: Emergent Inflation and Dynamical Dark Energy*, Eqs. (3), (5) and (12). [arXiv:2512.11712](https://arxiv.org/abs/2512.11712)
2. M. Tsedrik, B. Bose, L. Marchetti and E. Ferreira, *Constraining quantum-gravity predictions for evolving dark energy*. [arXiv:2609.15969](https://arxiv.org/abs/2609.15969)
3. DESI Collaboration, *DESI DR2 Results II. Measurements of baryon acoustic oscillations and cosmological constraints*, Table IV. [arXiv:2503.14738](https://arxiv.org/abs/2503.14738)
4. Planck Collaboration, *Planck 2018 results. VI. Cosmological parameters*, Table 2. [arXiv:1807.06209](https://arxiv.org/abs/1807.06209)

---

## High-spin volume and the limits of the free energy bound

*Cutoff and stability benchmarks.* [Source chapter](../verification/GFT-HIGH-SPIN-VOLUME.md) · SHA-256 `f9cc921a5758da56c00b3647ee8d1beccc16085dfb4297a16331ae93113201cf`.

### Volume can outrun the mean free energy

The preceding finite-mode argument relies on a bound for volume per unit free energy. We test whether that bound is uniform in the spin cutoff. The compact control uses the exact four-valent equal-spin tetrahedron matrix of [Bianchi and Haggard, *Physical Review D* 86, 124010 (2012)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.86.124010), in units where volume is the square root of the absolute oriented triple product. The Lorentzian control uses the spacelike, monochromatic large-$\rho$ volume scaling of [Jercher, Oriti and Pithis, *JCAP* 01, 050 (2022), Eqs. (2.25)–(2.26)](https://doi.org/10.1088/1475-7516/2022/01/050). The latter is a reduced model. That paper identifies the diagonalization for general labels as an open problem. The Casimir in [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025), Appendix A](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014) motivates a test with $\omega(\rho)=\sqrt{1+\rho^2}$ and $v(\rho)=\omega^{3/2}$. The spin-dependent kinetic weights in their Eq. (16) permit other choices. The calculation fixes dimensionless units throughout.

For four equal compact spins write $L=2j+1$. The oriented-volume matrix has $L-1$ nearest-neighbour links
$$
 b_k=\frac{k^2(L^2-k^2)}{8\sqrt{k^2-1/4}},\qquad 1\le k< L .
$$
A diagonal change of phase gives a real symmetric tridiagonal matrix with entries $b_k$. Its largest eigenvalue is at most $2\max_k b_k\le L^3/9$. On dividing by $L^3$, the link profile converges to $x(1-x^2)/8$, with a maximum at $x=1/\sqrt3$. A normalized vector constant on $\lfloor\sqrt L\rfloor$ adjacent entries near this maximum gives the same limiting eigenvalue $1/(6\sqrt3)$ by the Rayleigh quotient. Thus $v_{\max}\sim L^{3/2}/\sqrt{6\sqrt3}$ while the free benchmark frequency at zero rod momentum is $L$. A separate computation of the magnetic singlet controls the link formula through $j=3/2$.

In the Lorentzian control, use normalized, disjoint radial shells at finite label and at $\rho\sim R$, with the corresponding normalized Plancherel wave packets. A superposition with high-shell probability $p_R=({E-\omega_{\rm low}})/({\omega_R-\omega_{\rm low}})$ holds the mean free energy at $E$. Since $p_R\asymp R^{-1}$, its mean volume grows as $R^{1/2}$ and its relative standard deviation grows as $R^{1/2}$. The same distinction appears for an individual normalized radial probability density proportional to $\rho^{-9/4}d\rho$ at $\rho\ge1$. Its first energy moment converges, while the mean volume truncated at $K$ grows as $K^{1/4}$. Here the specified radial density includes the measure. The replay measures logarithmic slopes $0.486$ for the shell mean, $0.514$ for its relative standard deviation and $0.256$ for the truncated tail mean. [Numerical evidence](../verification/results/gft-continuum-volume.json)

### A cutoff-independent bound for states with bounded fluctuations

Let $H_0=d\Gamma(\omega)$ and $V=d\Gamma(v)$ be commuting nonnegative free operators and suppose $\omega\ge c v^{2/3}$ for a fixed $c>0$. The concavity inequality $\sum_i v_i^{2/3}\ge(\sum_i v_i)^{2/3}$ gives $H_0\ge cV^{2/3}$ on every occupation configuration and hence as a quadratic-form inequality. With $\bar V=\langle V\rangle>0$, $E_0=\langle H_0\rangle$, and $\delta=\Delta V/\bar V$, Hölder interpolation gives
$$
 \bar V \le \langle V^{2/3}\rangle^{3/4}\langle V^2\rangle^{1/4},
 \qquad
 \bar V\le (E_0/c)^{3/2}\sqrt{1+\delta^2}.
$$
The interpolation is sharp for a probability distribution supported on zero and a single positive volume. A finite free-energy moment $\langle H_0^{3/2}\rangle$ gives a first-volume-moment bound directly. The fluctuation bound also applies to an interacting theory if a regulator-independent inequality $H\ge aH_0-B$ with $a>0$ has been proved. The odd quintic potential alone does not give such a bound. In the diagonal free examples $[H_0,V]=0$ and a volume selected at preparation stays fixed.

### Spatial scalar rods and stable projection

The signed kernel in [Gielen and Mickel, *Classical and Quantum Gravity* 41, 165002 (2024), Eqs. (9)–(18)](https://doi.org/10.1088/1361-6382/ad5bb6) allows a distinct free benchmark. In a $2\pi$ rod box, a compact equal-spin choice gives $\omega^2=L^2+1-|\mathbf k|^2$. Taking $\mathbf k=(L,0,0)$ keeps $\omega=1$ as $L\to\infty$, and a volume eigenmode has exactly zero fluctuation of the integrated volume. At fixed spin the same kernel also contains inverted modes of rate $\kappa_{\mathbf k}=\sqrt{|\mathbf k|^2-L^2-1}$. At a nonzero relational time $\chi$ their vacuum-mixing coefficient satisfies $|\beta_{\mathbf k}|\ge|\sinh(\kappa_{\mathbf k}\chi)|$ for any positive diagonal oscillator reference frequency. The sum of $|\beta_{\mathbf k}|^2$ diverges, violating the usual Fock implementability condition. The exponentially expanded one-mode eigenvectors also make the classical symplectic map unbounded in any fixed one-particle norm containing each such finite mode. This argument concerns the regular Fock representation. [Shale, *Transactions of the AMS* 103, 149–167 (1962)](https://doi.org/10.1090/S0002-9947-1962-0137504-6)

Projecting onto stable modes does not in general preserve the unprojected dynamics. In a two-sector local rod benchmark with $\Omega^2=M^2-k^2$ and $M^2=k^2+1$ at the seed, take a timelike seed $b=B\cos(kx)\cos\chi$. The mixed quintic term gives a spacelike source $g b^4$. Its $4k$ coefficient is $gB^4\cos^4\chi/16$ with inverted rate $\gamma=\sqrt{15k^2-1}$. At first order in $g$, the zero-initial-data driven response is
$$
 \frac{gB^4}{16}\int_0^\chi
 \frac{\sinh(\gamma(\chi-s))}{\gamma}\cos^4 s\,ds .
$$
For fixed $0< \chi< \pi/4$ it grows as $e^{\gamma\chi}/\gamma^2$ as $\gamma$ increases. Across seed wavenumbers $4$ to $256$, the first-order time to reach one tenth of the seed falls from $0.619$ to $0.0180$. The nonlinear Galerkin replay exercises the source over short evolution intervals and three harmonic cutoffs. Energy drift stays below $9\times10^{-17}$ in the tested dimensionless equations. These results establish leakage for this real local benchmark, without assuming that an exact tensor vertex yields the same nonlinear time scale. [Leakage replay](../verification/results/gft-stable-sector-leak.json)

Adding $+\ell^2|\mathbf k|^4$ gives a controlled free comparison. With a fixed positive $\ell$, the minimum frequency grows at large spin. With $\ell_L=1/(2L)$ and $M^2=L^2+1$, the dispersion is $1+(|\mathbf k|^2-2L^2)^2/(4L^2)$, so $(L,L,0)$ is an exact unit-frequency mode for every $L$. This stable benchmark still contains infinitely many orthogonal unit-frequency modes even in a fixed rod box. It has infinite one-particle heat trace at every positive inverse temperature. In the corresponding continuous benchmark, a fixed one-percent perturbation of the tuned coefficient's length restores a growing gap or yields an instability at large label. The stable soft modes establish kinematic freedom to store volume. They supply no dynamics that populate successively larger volume while retaining small fluctuations.

---

## Scalar-clock unitarity and sustained acceleration

*Spectral concentration theorem.* [Source chapter](../verification/GFT-CLOCK-CONCENTRATION.md) · SHA-256 `dd175f7335d33d8225539c9b9e5a32ce5fc92788a5e70d1ca82887c83c882a74`.

### A concentration obstruction at finite scalar time

Let $\hat V$ be a fixed positive self-adjoint volume operator in the Schrödinger picture. Write $\bar V(\chi)=\langle\psi(\chi),\hat V\psi(\chi)\rangle$ and $\delta(\chi)=\Delta V(\chi)/\bar V(\chi)$. Use a canonical homogeneous massless scalar clock with nonzero conserved charge $\pi_\chi$. Orient the clock to make $\pi_\chi>0$ and assume the effective proper-time map and scale factor are
$$
 \frac{dt}{d\chi}=\frac{\bar V(\chi)}{\pi_\chi},
 \qquad a(t)\propto\bar V(\chi(t))^{1/3}.
$$
Assume the normalized relational state has a norm limit at each finite clock value it approaches. A strongly continuous unitary group on the full scalar-time line guarantees this assumption. The argument below needs only the norm limit at the future endpoint.

If expansion has $\dot a>0$ and $\ddot a\ge0$ from some sufficiently late time on, $a(t)$ grows at least linearly. Hence $\bar V\to\infty$, but
$$
 \chi_*-\chi(t)=\pi_\chi\int_t^\infty\frac{ds}{\bar V(\chi(s))}<\infty.
$$
The same step holds for any asymptotic lower bound $a(t)\ge c t^p$ with $p>1/3$. Let $\psi_*$ be the normalized state at the endpoint. For each fixed $0< \theta< 1$, denote by $P_\chi$ the spectral projection of $\hat V$ onto $[\theta\bar V(\chi),\infty)$. The spectral theorem gives $P_\chi\psi_*\to0$. The triangle inequality then gives $\|P_\chi\psi(\chi)\|\le\|P_\chi\psi_*\|+\|\psi(\chi)-\psi_*\|\to0$. For finite second moment the Paley–Zygmund inequality bounds the same probability from below. Together they give
$$
 \frac{(1-\theta)^2}{1+\delta(\chi)^2}
 \le \operatorname{Prob}_{\chi}\big[V\ge\theta\bar V(\chi)\big]
 \le \big(\|P_\chi\psi_*\|+\|\psi(\chi)-\psi_*\|\big)^2
 \longrightarrow 0.
$$
Thus relative fluctuations must diverge if the mean-volume trajectory satisfies the late-time acceleration hypothesis. If second moments are undefined, the upper bound still implies tightness of the volume distributions near the endpoint. Any volume quantile at a fixed probability strictly less than one stays bounded. The result also holds for density operators converging in trace norm, using the trace-norm bound on the difference of spectral probabilities. The Hamiltonian may couple arbitrarily many modes. The proof uses no positivity or growth law for its energy.

### A unitary control with an expanding mean and a bounded median

On $L^2(\mathbb R)$ take a translation group with self-adjoint generator $-i\partial_x$, volume $(\hat V\psi)(x)=|x|^{-4}\psi(x)$, and endpoint packet $\psi_*(x)=\sqrt{30}\,x(1-x)\mathbf 1_{(0,1)}(x)$. At distance $\tau=\chi_*-\chi>0$, let $\psi_\tau(x)=\psi_*(x-\tau)$. The state lies in the translation generator domain and its momentum second moment is $10$. The volume moments are finite before the endpoint. With the substitution $x=\tau y$ in the moment integrals,
$$
 \bar V=30\int_0^1\frac{x^2(1-x)^2}{(x+\tau)^4}\,dx
 \sim\frac{10}{\tau},\quad
 \langle V^2\rangle\sim\frac{2}{7\tau^5},\quad
 \delta\sim\frac{\sqrt{2/7}}{10}\tau^{-3/2}.
$$
Differentiating the same integral gives $-\partial_\tau\bar V\sim10/\tau^2$. The assumed proper time diverges logarithmically and the Hubble rate inferred from the mean tends to $\pi_\chi/30$. The median is $(\tau+1/2)^{-4}\to16$. At $\tau=10^{-7}$ the replay gives a mean volume of roughly $10^8$, while only $1.65\times10^{-5}$ of the probability lies above half that mean. The measured relative fluctuation slope is $-1.4999$ to four decimal places. An apparently de Sitter mean can therefore come from a diminishing probability tail even in a normalized, strongly continuous quantum evolution. [Numerical and probability replay](../verification/results/gft-clock-concentration.json)

### Relation to published quantum cosmology

[Pawłowski and Ashtekar, *Physical Review D* 85, 064001 (2012)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.85.064001) exhibit the finite scalar-time endpoint of classical positive-$\Lambda$ expansion and study self-adjoint extensions in loop and Wheeler–DeWitt quantizations. [Gielen and Menéndez-Pidal, *Classical and Quantum Gravity* 39, 075011 (2022), Sections 4–5](https://eprints.whiterose.ac.uk/id/eprint/184316/7/Gielen_2022_Class._Quantum_Grav._39_075011.pdf) obtain quantum reflection in a scalar-clock minisuperspace model. They use a finite volume cutoff when evaluating an integral for the plotted expectation value that has a logarithmic divergence [Eq. (87) and Appendix A.4]. Their result gives a model-specific realization of departure from unlimited classical expansion. The proof here gives a different statement about spectral probabilities and fluctuations under explicit assumptions, without assuming reflection or interpreting cutoff means as true operator moments.

The conclusion applies to late-time acceleration under a canonical scalar reconstruction with a fixed volume and a normalized endpoint. Accelerated expansion over a finite observational interval is compatible with the bound. A physical model with a different conserved-current map, a time-dependent physical volume operator, or evolution that has no normal endpoint requires a separate derivation of its observable predictions. The analysis does not determine $\Lambda$ or claim a measured departure from $\Lambda$CDM.

---

## Noncanonical clocks and the stability of spatial reference fields

*Clock range and scalar characteristics.* [Source chapter](../verification/GFT-KINETIC-CLOCK.md) · SHA-256 `23194ccac7d832f6d3581ef4a67edf0c8517c88257f1f68055946e114fb72c51`.

### The clock range is controlled by the sound speed

Take flat FLRW spacetime in proper time $t$, with a shift-symmetric clock $\chi$, $X=u^2/2$, and $u=\dot\chi>0$. The classical action $P(X)$ has
$$
 J=a^3 u P_X,\quad \rho=2XP_X-P,\quad
 K=P_X+2XP_{XX},\quad c_s^2=P_X/K .
$$
The conserved current and the principal scalar coefficients use the standard k-essence normalization. [Garriga and Mukhanov, *Physics Letters B* 458, 219–225 (1999)](https://www.sciencedirect.com/science/article/pii/S0370269399006024)

Differentiating the conserved current where $P_X,K>0$ gives the exact clock-speed equation
$$
 \frac{d\log u}{d\log a}=-3c_s^2.
$$
If $H\ge H_{\min}>0$ and $c_s^2\ge c_{\min}^2>0$ at late times, then $u$ decays exponentially in proper time, and the clock has finite range. More generally, the range is controlled by the integral of the speed obtained by exponentiating this identity. A nonzero limiting speed with conserved $J$ instead requires $P_X\to0$. A regular kinetic minimum with $P_{XX}>0$ there keeps $K$ positive and suppresses $c_s^2$ to zero. This is the mechanism underlying the stationary branch of purely kinetic k-essence. [Scherrer, *Physical Review Letters* 93, 011301 (2004)](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.93.011301)

There is also a connectedness test. The flux function $F(u)=uP_X(u^2/2)$ has $F'(u)=K$. For a regular zero-gradient vacuum $F(0)=0$. If $K>0$ along $0< u\le u_*$, then $F(u_*)>0$ and a second stationary flux root at $u_*>0$ is impossible on that connected healthy interval. If $P_X\ge0$ on the same interval, the stationary energy difference relative to the vacuum value is $\rho_*-\rho(0)=P(0)-P(X_*)\le0$. A positive difference requires a region of negative $P_X$ between the zero-gradient vacuum and the kinetic minimum.

As a benchmark without an explicit additive constant, use $P=X-3X^2+X^3$ in dimensionless units. The upper stationary value gives $X_*=1+\sqrt6/3$, $P(X_*)< 0$, and $H_*^2=-P(X_*)/3$ for reduced Planck mass unity. On its local healthy branch with $J=1$, the clock advances by $54.57$ over 24 e-folds. A comparison clock with $P\propto X^2$ on fixed de Sitter has a total range of one in the chosen units. The cubic branch has a negative time-kinetic and gradient coefficient at $X=1/2$ on the interval from zero to $X_*$. Its Hubble scale is set by the coefficients and units assigned to $P$. Adding a constant changes $H_*$ without changing either flux or principal derivatives. [Numerical replay](../verification/results/gft-kinetic-clock.json)

### A longitudinal instability with the trace action

Gielen and Mickel match symmetric GFT stress-tensor components to the conserved currents of four reference scalars. Their Appendix A.2 allows a common action $P(X)$ with $X=-\tfrac12g^{\mu\nu}\sum_A\partial_\mu\chi^A\partial_\nu\chi^A$ and discusses restrictions from perturbing the metric. We test a kinetic minimum with the spatial rods retained. [*Classical and Quantum Gravity* 42, 225015 (2025), Appendix A.2](https://eprints.whiterose.ac.uk/id/eprint/233741/7/Gielen_2025_Class._Quantum_Grav._42_225015.pdf)

In the physical orthonormal frame let $u=\dot\chi^0$, $\chi^i=b x^i$ and $q=b/a$, with constant $b>0$. The background has $X=(u^2-3q^2)/2$. Write $p=P_X$, $s=P_{XX}$ and denote the perturbations by $\varphi^A$. The matter principal quadratic action is
$$
 \mathcal L_2=
 \frac p2\sum_A\big((\dot\varphi^A)^2-|\nabla\varphi^A|^2\big)
 +\frac s2\big(u\dot\varphi^0-q\nabla\cdot\boldsymbol\varphi\big)^2 .
$$
This statement concerns the local two-derivative characteristics. In minimally coupled Einstein gravity the linearized stress contains first matter derivatives, and the matter equation contains first metric derivatives. Thus the matter characteristic is also a principal characteristic of the coupled system in a hyperbolic metric gauge. Hubble damping and finite-frequency mixing are lower-order effects. Two transverse rod components have squared speed one and kinetic coefficient $p$. For the mixed clock and longitudinal rod, set $y=\omega^2/k_{\rm phys}^2$. The determinant factors as
$$
 \big[(p+su^2)y-p\big]\big[py-p+sq^2\big]-s^2u^2q^2y
 =p(y-1)\big[(p+su^2)y-p+sq^2\big].
$$
The two squared speeds are $1$ and $(p-sq^2)/(p+su^2)$. On an infinite-range branch with $u\to u_*>0$ and positive current $J$, one has $p\sim J/(u_*a^3)$, while $q^2=b^2/a^2$. If the clock kinetic coefficient stays bounded away from zero, $s$ is eventually positive and bounded below. Thus the non-luminal squared speed becomes negative at late times. In the cubic benchmark its ratio to $q^2$ tends to $-1/u_*^2$, as in the replay. Conversely, if the longitudinal mode is hyperbolic with $p+su^2>0$ and $p-sq^2\ge0$ throughout late times, then $p+su^2\le p(1+u^2/q^2)\to0$. Stability in this limit requires a degenerating clock kinetic term. The transverse rod normalization $p$ vanishes in both cases.

### A transverse obstruction for regular spectral actions

The requirement of symmetric conserved currents admits a wider class than the trace action if mixed scalar contractions are allowed. Define the symmetric kinetic matrix
$$
 X^{AB}=-\tfrac12 g^{\mu\nu}\partial_\mu\chi^A\partial_\nu\chi^B .
$$
Any differentiable $O(4)$-invariant action $P(X^{AB})$ has a matrix gradient $D$ commuting with $X$. In relational coordinates $X=-g^{-1}/2$ in matrix notation, making $Dg^{-1}$ symmetric as required by the current map. Multi-field actions with this kinetic matrix are established in the perturbation literature. [Langlois et al., *Physical Review D* 78, 063523 (2008)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.78.063523)

On the clock-and-rod background let $x_0=u^2/2$ and $x_s=-q^2/2$ be the clock and rod eigenvalues, and $p_0,p_s$ the corresponding eigenvalues of $D$. For a nondegenerate pair $i,j$, covariance under an infinitesimal internal rotation fixes the coefficient of $(\delta X^{ij})^2$ in the quadratic action to $(p_i-p_j)/(x_i-x_j)$. This follows by differentiating both $X\mapsto RXR^\top$ and $D\mapsto RDR^\top$ in the rotation parameter. The quadratic mixing coefficient in a degenerate rod block is bounded for a regular $C^2$ action. For a transverse perturbation of rod $2$ moving along axis $1$, the linear off-diagonal entries are $\delta X^{02}=u\dot\varphi^2/2$ and $\delta X^{12}=-q\partial_1\varphi^2/2$. Writing its kinetic term as $K_T(\partial_t\varphi^2)^2/2$ and its spatial-gradient term as $-G_T(\partial_1\varphi^2)^2/2$, the coefficients are
$$
 K_T=p_s+\frac{p_0-p_s}{x_0-x_s}x_0
     =\frac{p_0x_0-p_sx_s}{x_0-x_s},
 \qquad G_T=p_s+O(q^2).
$$
The exact current again gives $p_0=J/(a^3u)$. For $u\to u_*>0$ and bounded $p_s$, $K_T\to0$. If $p_s$ tends to a strictly positive limit, then $K_T\sim p_s q^2/u_*^2$ and the squared speed $G_T/K_T$ grows as $u_*^2/q^2$. If $p_s\to0$, changing the sign or scaling of the sound speed can leave the loss of transverse normalization in place. The alternative clock can therefore retain symmetric currents in this larger class only by losing uniform two-derivative control in the tested limit.

For $P=\operatorname{tr} f(X)$ with $f(x)=x-3x^2+x^3$, the spectral replay has $p_s\to1$. It exercises the divided difference directly and measures the coefficient of the divergent squared speed as $G_Tq^2/K_T\to3.633$. The reference fields have computable subleading density contributions. Their evolution need not be integrated to test the local characteristic limits as functions of $a$. The current and principal-symbol results do not test a completion with higher derivatives or a different microscopic current map.

A rescaling of the canonical scalar to send a finite endpoint to an infinite coordinate reading leaves the state and volume distributions unchanged along the same trajectory. It does not realize the noncanonical current used here. The kinetic-current construction changes the physical clock, but retains an unfixed acceleration scale and loses uniform perturbation control with symmetric rods. The separate question of whether a microscopic completion predicts both the clock and the observed density remains open.

---

## Quantum evolution and volume at the scalar-clock endpoint

*Quantum state and operator regularity.* [Source chapter](../verification/GFT-CLOCK-ENDPOINT-COST.md) · SHA-256 `81da5b19b4bbd0ed435752e576e1511a0ab7fcc62629bdd814eb687eb6d2e3e1`.

### Sustained expansion requires unbounded state-space length

Consider a fixed positive self-adjoint volume operator. Suppose normalized pure states have a continuous mean volume $\bar V(\chi)$, finite second moment and relative standard deviation at most $D$. Let $\bar V$ reach arbitrarily large values on the expanding branch. For the volume event $V\ge\bar V/2$ the Paley–Zygmund probability is at least $p=1/[4(1+D^2)]$.

Choose successive times $\chi_j$ at which the mean grows by a ratio $R=4/p$. At $\chi_{j+1}$, the probability of $V\ge\bar V(\chi_{j+1})/2$ is at least $p$. At $\chi_j$, Markov's inequality bounds the probability of this same event by $2/R=p/2$. The difference in the probability of any fixed projection is bounded by the trace distance of the two states. For normalized pure states that distance is $\sqrt{1-|\langle\psi(\chi_j),\psi(\chi_{j+1})\rangle|^2}$. Thus their separating angle in the Fubini–Study metric is at least $d=\arcsin(p/2)$. Count the disjoint intervals between successive crossings to get
$$
 L(\chi_0,\chi)\ge
 d\left\lfloor\frac{\log(\bar V(\chi)/\bar V(\chi_0))}{\log R}\right\rfloor .
$$
The bound also applies if one uses first crossings of the indicated means along a continuous trajectory.

For Schrödinger evolution differentiable on compact subintervals with finite generator variance, the Fubini–Study length is $\int\Delta H_\chi\,d\chi$ in units $\hbar=1$ and with distance $\arccos|\langle\psi_1,\psi_2\rangle|$. This follows by removing the phase component of $\partial_\chi\psi=-iH_\chi\psi$. [Anandan and Aharonov, *Physical Review Letters* 65, 1697 (1990)](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.65.1697)

With the canonical reconstruction $dt/d\chi=\bar V/\pi_\chi$, an asymptotic positive Hubble rate $\mathcal H_\infty$ gives $\bar V(\chi_*- \tau)\sim\pi_\chi/(3\mathcal H_\infty\tau)$. Indeed, $\tau\bar V/\pi_\chi\to1/(3\mathcal H_\infty)$ by taking the ratio of $\int_t^\infty ds/\bar V(s)$ to $1/\bar V(t)$. Thus a bounded-fluctuation de Sitter limit at a finite scalar-clock endpoint demands accumulated generator standard deviation that diverges at least logarithmically. This is stronger than demanding an endpoint discontinuity and applies to time-dependent Hamiltonians.

### A regular time-dependent observable obeys the same tightness constraint

Now let the positive volume $\hat V(\chi)$ vary with the scalar clock, on a fixed Hilbert space. Suppose it converges in the strong resolvent sense to a self-adjoint $\hat V_*$ at the endpoint, and the normalized states converge in norm. For each bounded continuous compactly supported function $f$, the expectation of $f(\hat V(\chi))$ converges to the endpoint expectation. The endpoint spectral measure is a probability measure. Choosing $0\le f\le1$ with compact support equal to one on successively larger intervals bounds the probability of volume outside a large interval uniformly as the endpoint is approached. This restores the spectral tightness argument. [Teschl, *Mathematical Methods in Quantum Mechanics*, American Mathematical Society, Chapter 6](https://www.mat.univie.ac.at/~gerald/ftp/book-schroe/index.html)

### Exact controls for both singular limits

Take a normalized Gaussian wavefunction on $L^2(\mathbb R)$ with position variance $\sigma^2$, and use the fixed volume $\hat V=e^x$. Translation by $-\log\tau$ is generated by $H_\chi=-i\partial_x/\tau$ on each interior slice. It gives
$$
 \bar V=\frac{e^{\sigma^2/2}}{\tau},
 \qquad \frac{\Delta V}{\bar V}=\sqrt{e^{\sigma^2}-1},
 \qquad \Delta H_\chi=\frac{1}{2\sigma\tau}.
$$
The Gaussian remains concentrated in relative volume. It translates arbitrarily far and has no norm limit at $\tau=0$. The same volume statistics are obtained in a fixed Gaussian state by instead taking $\hat V(\chi)=e^x/\tau$. In that representation the resolvents at $i$ converge strongly to zero and thus have no self-adjoint limit on the original Hilbert space. Dominated convergence gives this statement for every square-integrable wavefunction, since $e^x>0$ for every finite $x$.

Numerical quadrature checks three Gaussian widths, the translation overlaps and the resolvent norms. For unit scalar charge the mean-based Hubble rate is exactly $1/(3e^{\sigma^2/2})$ in the chosen units. Both constructions specify their singular scale dependence explicitly. They give criteria for evaluating a proposed microscopic model that produces this type of behavior. The translation law or volume normalization would have to be derived from that model together with a physical scale and observable predictions. [Numerical replay](../verification/results/gft-clock-endpoint-cost.json)

### An analytic rotation-invariant kernel retains the inverted modes

Consider a homogeneous quadratic continuation with Euclidean rotation symmetry in the four reference fields. Its scalar normal-mode kernel has an analytic symbol $F(k_0^2+|\mathbf k|^2)$. This is the coordinate symmetry of the free construction examined by Gielen and Mickel, and explains why perturbing only spatial derivatives requires changing the symmetry assumptions. [*Classical and Quantum Gravity* 42, 225015 (2025), Appendix A.1](https://eprints.whiterose.ac.uk/id/eprint/233741/7/Gielen_2025_Class._Quantum_Grav._42_225015.pdf)

With $\chi$ used directly as real evolution time, a simple zero $F(s_0)=0$ with $s_0>0$ gives oscillatory frequencies $\omega^2=s_0-|\mathbf k|^2$ below the root radius. The same zero gives exponential solutions for $|\mathbf k|^2>s_0$. Radial analytic higher-derivative terms can move $s_0$ or introduce more roots. Each finite propagating real-frequency branch still has its own inverted continuation at higher rod momentum. This statement assumes that the free modes given by the analytic characteristic equation are part of the initial-value problem. A projector or a prescription for a nonlocal operator's domain needs a separate invariance argument.

A Wick rotation of a Euclidean correlation function is a different quantization. Positive spectral representations of Euclidean two-point functions permit poles or cuts on the negative $s$ axis. A simple pole of the candidate covariance $1/F(s)$ at $s_0>0$ is incompatible with such a representation. Thus Wick rotation cannot convert the same low-momentum zero to a standard positive-mass particle while preserving that covariance. The route needs a different kernel and a verification of reflection positivity and of the relation between the reconstructed Lorentzian time and the physical clock. [Osterwalder and Schrader, *Communications in Mathematical Physics* 31, 83–112 (1973) and 42, 281–305 (1975)](https://doi.org/10.1007/BF01608978)

---

## Finite-resolution quantum clocks and large-volume conditioning

*Conditional geometry and clock resolution.* [Source chapter](../verification/GFT-CLOCK-CONDITIONING.md) · SHA-256 `13616361a512f8abbcbe762e163d119d614373615c11f2435161a610676ccea0`.

In a relational quantization, the geometry associated with a clock reading can be defined by conditioning a joint state on a clock effect. The free GFT construction by Calcinari and Gielen gives a case where changing to the Page–Wootters representation reproduces the canonical dynamics. The positive-operator-valued measurement framework also describes nonideal clocks. [Calcinari and Gielen, *Quantum* 9, 1610 (2025)](https://quantum-journal.org/papers/q-2025-01-27-1610/) · [Höhn, Smith and Lock, *Physical Review D* 104, 066001 (2021)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.104.066001)

Consider a normalized joint state $\Omega$ on a clock and geometry Hilbert space, a positive geometry volume $\hat V$, and any clock effect $0\le E_\chi\le I$. Let $r_\chi=\operatorname{tr}\Omega(E_\chi\otimes I)>0$ be the probability of the clock outcome. The conditional volume probability for its spectral projector $P_B$ is
$$
 \Pr(V\in B\mid E_\chi)=
 \frac{\operatorname{tr}\Omega(E_\chi\otimes P_B)}{r_\chi}.
$$
The positive operator inequality $E_\chi\otimes P_B\le I\otimes P_B$ gives
$$
 r_\chi\,\Pr(V\in B\mid E_\chi)\le \Pr_{\rm prior}(V\in B).
$$
If the conditional mean is $\bar V_\chi$, with bounded relative standard deviation $D$, set $B=[\bar V_\chi/2,\infty)$. Paley–Zygmund gives conditional probability at least $1/[4(1+D^2)]$. The unconditional probability in the same interval tends to zero as $\bar V_\chi\to\infty$. Thus $r_\chi\to0$, even if the clock effects have no operator limit. More quantitatively, if the prior geometry has a finite moment $M_m=\langle V^m\rangle_{\rm prior}$ for $m>0$, Markov's inequality yields
$$
 r_\chi\le 2^{m+2}(1+D^2) M_m\,\bar V_\chi^{-m}.
$$
For a de Sitter mean under the canonical clock reconstruction, $\bar V_\chi$ grows as $(\chi_*-\chi)^{-1}$, so every finite prior moment supplies a corresponding power of endpoint suppression. This test assumes a fixed normalized joint state and a fixed geometry volume. An idealized generalized history state without a normalized prior measure is outside the stated bound and requires its own probability construction.

The usual regular conditioning case gives a stronger statement. If $E_\chi\to E_*$ in operator norm and $r_*>0$, the unnormalized reduced states converge in trace norm. Indeed the trace norm of their difference is bounded by $\|E_\chi-E_*\|$ via duality with bounded geometry observables. Dividing by $r_\chi$ preserves trace-norm convergence. The normalized conditional volume distributions are therefore tight.

### A normalizable control with fixed and shrinking clock resolution

Let the true clock distance $s$ have density $3s^2$ for $0< s< 1$. Given $s$, take $V=R/s$ where $R$ is uniform on $[0.9,1.1]$. This specifies a normalized joint density on the two positive coordinates $(s,V)$. Its square root is an ordinary bipartite Hilbert-space vector. The prior has finite first and second volume moments. To register a reading at $y>0$, use a bounded Gaussian effect $E_{y,\epsilon}(s)=\exp[-(s-y)^2/(2\epsilon^2)]$.

At fixed resolution $\epsilon=0.02$, observations approaching the endpoint give a finite limiting mean volume of approximately $\sqrt{2/\pi}/\epsilon=39.89$ in the chosen units. The half-line approximation in this expression omits an exponentially small upper-boundary correction. If instead $\epsilon=y^2$, the clock window remains narrow relative to the distance from the endpoint. Then
$$
 \bar V_y\sim y^{-1},\qquad
 \frac{\Delta V_y}{\bar V_y}\to\frac{0.1}{\sqrt3},\qquad
 r_y\sim3\sqrt{2\pi}\,y^4.
$$
The replay resolves both cases down to $y=10^{-7}$. The moving narrow effect can maintain low relative fluctuations in this control, while its observation probability falls to roughly $7.52\times10^{-28}$. The inverse volume–clock correlation was specified explicitly. A cosmological model would need to derive that correlation and describe what physical clock readout supports its normalized probabilities. [Numerical replay](../verification/results/gft-clock-conditioning.json)

---

## What the quantum bounce fixes about the acceleration scale

*Bounce identifiability and observational comparison.* [Source chapter](../verification/GFT-BOUNCE-NORMALIZATION.md) · SHA-256 `1f9e648fba025ec24fc1842a7a45e09d7da0d19e0cdd958e9f61d9a9d0e05897`.

### Two bounce observables leave the sextic scale free

Pang and Oriti derive an asymptotic cosmological constant proportional to the sextic coupling in a dominant mode of group field theory. The same mode can have a nonzero minimum volume. We ask which measurements of that bounce would determine the late-time scale. The calculation uses the single-mode reduction in their Eqs. (20)–(24), (47)–(50), with the canonical scalar lapse and a constant quantum volume weight $v$. [Pang and Oriti, *Classical and Quantum Gravity* 42, 155003 (2025)](https://doi.org/10.1088/1361-6382/adecdb)

Let $r$ be the real positive condensate modulus, $m^2\ge0$ its quadratic coefficient, and $Q>0$ the conserved charge identified with the momentum of the canonical scalar clock. Primes denote scalar-time derivatives. The volume and proper-time map are $V=vr^2$ and $dt/d\chi=V/Q$. With sextic $\lambda< 0$, octic $\mu\ge0$, and conserved mechanical energy $E$,
$$
 (r')^2=m^2r^2+2E-\frac{Q^2}{r^2}
        -\frac{\lambda}{3}r^6-\frac{\mu}{4}r^8,
 \qquad H^2=\frac{4Q^2}{9v^2}\frac{(r')^2}{r^6}.
$$
Given a prescribed positive bounce radius $r_b$, the energy required by $(r'_b)^2=0$ is
$$
 2E=\frac{Q^2}{r_b^2}-m^2r_b^2+\frac{\lambda}{3}r_b^6+\frac{\mu}{4}r_b^8 .
$$
For $\mu=0$, $(r')^2$ is strictly increasing as a function of $r>0$, since $m^2\ge0$, $\lambda< 0$ and $Q>0$. The bounce is the unique turning point. Every negative $\lambda$ therefore has a valid expanding mean-field solution with the same $V_b=vr_b^2$ and clock energy density $\rho_{\chi,b}=Q^2/(2V_b^2)$. Knowing $v$ and calibrating $m^2$ from the intermediate scalar Friedmann regime adds no constraint on $\lambda$ as long as $E$ is free. The late-time curvature remains
$$
 \Lambda=3H_\infty^2=\frac{4Q^2(-\lambda)}{3v^2}.
$$
Four direct trajectory controls match the same bounce volume and clock density while their limiting $H^2$ spans a factor of $4\times10^7$. The code also checks conservation of $E$ and obtains the proper-time rate independently from the trajectory. [Numerical controls](../verification/results/gft-bounce-normalization.json)

### Bounce curvature is a third input, with a scale-separation cost

Set $x=V/V_b$ and define the nonnegative coefficients
$$
 A=\frac{4Q^2m^2}{9v^2r_b^4},\qquad B=\frac{4Q^4}{9v^2r_b^8},\qquad
 C=\frac{4Q^2(-\lambda)}{27v^2},\qquad D=\frac{Q^2\mu r_b^2}{9v^2}.
$$
Eliminating $E$ using the bounce condition gives
$$
 H^2=A(x^{-2}-x^{-3})+B(x^{-3}-x^{-4})
      +C(1-x^{-3})-D(x-x^{-3}).
$$
For spatially flat FLRW, $x\propto a^3$ and $\dot H=(3/2)x\,dH^2/dx$ on the expanding side. Its limit at the regular bounce gives the Ricci scalar $\mathcal R_b=9(A+B+3C-4D)$. When $D=0$, an independent measurement of $\mathcal R_b$ at fixed $A$ and $B$ could determine the cosmological constant from $\Lambda=\mathcal R_b/9-(A+B)$. This needs the subtraction of two bounce-scale quantities. If $A+B$ is of order one in Planck curvature units and the result is of order the base-$\Lambda$CDM reference value $\Lambda l_{\mathrm P}^2\simeq2.85\times10^{-122}$, the needed relative resolution is of order $10^{-122}$. This is a conditional scale comparison, using Planck's late-time inference only to set the reference magnitude. It is not a claim that the actual bounce, if any, is Planckian. The Planck spectra constrain the primordial perturbations. Inferring $\mathcal R_b$ for this condensate would require a model-dependent transfer calculation and independent normalization. [Planck Collaboration, *Astronomy & Astrophysics* 641, A6 and A10 (2020)](https://doi.org/10.1051/0004-6361/201833910) · [Primordial-spectrum analysis](https://doi.org/10.1051/0004-6361/201833887)

If $V$ represents a freely chosen comoving fiducial cell in a homogeneous geometry, multiplying its size by $s$ at fixed intensive state gives $V\mapsto sV$, $Q\mapsto sQ$, $r\mapsto\sqrt{s}\,r$ and $E\mapsto sE$. For the single homogeneous mode to give the same local expansion history, its normalized couplings must transform as $\lambda\mapsto s^{-2}\lambda$ and $\mu\mapsto s^{-3}\mu$. These powers also follow from a cell-local integrated interaction after writing its homogeneous amplitude in canonical normalization. The transformed $Q^2(-\lambda)$ is invariant. Simply making the cell larger therefore supplies no suppression of the physical acceleration scale. The test assumes a rescalable cell containing the same local physical state. A finite universe with a specified global state requires its own identification of the physical couplings.

### Positive octic stabilization supplies a finite accelerating window

For $\mu>0$ the large-radius radial mechanical potential is bounded below, and a branch that initially expands reaches a finite turnaround. The condition for an expanding nondegenerate bounce is $A+B+3C>4D$. Dividing the derivative of $(r')^2$ with respect to $r$ by $2r^7$ gives $m^2r^{-6}+Q^2r^{-10}+|\lambda|r^{-2}-\mu$, a strictly decreasing function. Thus the first integral has just one maximum and the outer turning point is simple. The ratio $C/D$ approximates the turnaround volume when it is large and the diluted terms are small. The replay gives a turnaround at $x=3703.7045$ for a case with $C/D=3703.7037$.

Subtract the specified clock, charge and mechanical-energy terms from the homogeneous $H^2$. The remaining effective dark term is $C-Dx$. With positive density and $0< Dx< C$, its reconstructed equation of state is
$$
 1+w_{\rm DE}=-\frac{d\log(C-Dx)}{d\log x}=\frac{Dx}{C-Dx}>0.
$$
A regular, finite phase can therefore accelerate on the $w_{\rm DE}>-1$ side. Here boundedness of the radial potential concerns the single-mode Hamiltonian. The calculation does not provide a stability test for the full spatial perturbations. A near-de Sitter episode with $1+w_{\rm DE}\le\varepsilon$, clock term $A/x^2\le\eta C$, and duration at least $N$ e-folds in $a$ needs
$$
 D \le \frac{\varepsilon}{1+\varepsilon}\,C
         \sqrt{\frac{\eta C}{A}}\,e^{-3N}.
$$
For the illustrative unit $A$ in Planck curvature units, the reference value of $C=\Lambda/3$, $\varepsilon=0.05$, $\eta=0.1$, and $N=1$ give $D/A\lesssim 10^{-186.16}$. These example tolerances specify the benchmark window. The required hierarchy follows from the assumed power-law terms and changes with a different bounce or completion.

### Public BAO profile of the finite phase

As a late-time distance comparison, include standard matter and radiation, and take the remaining bounce terms to be negligible throughout the survey redshifts. With $x/x_0=(1+z)^{-3}$, the octic residual above has the form
$$
 \frac{H^2(z)}{(100\ {\rm km}\,{\rm s}^{-1}{\rm Mpc}^{-1})^2}
 =\omega_m(1+z)^3+\omega_r(1+z)^4+d_0+d_1\big[1-(1+z)^{-3}\big],
 \qquad d_0>0,\quad d_1\ge0 .
$$
Here $d_0$ is the density at $z=0$ in these units, and $d_1/(d_0+d_1)$ is the present fractional octic correction to the sextic contribution. We fit the 13 public DESI DR2 radial, transverse and isotropic BAO coordinates and their full covariance with the Planck CMB-only baseline plus lensing calibration $\omega_m=0.1430$ and $r_d=147.09\,{\rm Mpc}$. The data and distances are those of the published surveys. Radiation and the calibration are fixed within each fit. [DESI DR2 galaxies, *Physical Review D* (2025)](https://doi.org/10.1103/tr6y-kpc6) · [DESI DR2 Lyman-alpha forest, *Physical Review D* (2025)](https://doi.org/10.1103/2wwn-xjm5)

| Fixed calibration | Constant-density $\chi^2$ | Octic $\chi^2$ | Best octic fraction | Upper fraction at $\Delta\chi^2=2.706$ |
|---|---:|---:|---:|---:|
| Central | 10.62 | 10.31 | 0.070 | 0.252 |
| Joint lower, three marginal standard deviations | 12.45 | 8.19 | 0.228 | 0.375 |
| Joint upper, three marginal standard deviations | 17.07 | 17.07 | 0.000 | 0.124 |

The central improvement is $0.306$ in $\chi^2$. The constant-density reference, fitted to the same distances and calibrated using 1024 Gaussian realizations of the public covariance, gives a tail fraction of $0.281$. Joint endpoint shifts are a sensitivity test and do not marginalize over the CMB calibration. The quoted upper profile crossing is a likelihood diagnostic. The calculation leaves a finite octic phase compatible with these data without establishing a preference for it. The ordinary matter terms are supplied to the distance comparison and have not been derived from the condensate. Neither the scale gap in the bounce calculation nor the need for controlled perturbations is removed by the background fit. [Likelihood replay](../verification/results/gft-stabilized-bao.json)

---

## Testing a finite accelerating phase with supernova distances

*Public distances and acoustic-scale test.* [Source chapter](../verification/GFT-STABILIZED-DISTANCES.md) · SHA-256 `35707e2eda4468b82fe5c70b064dac90325bc5f6ef393f7523bb3d3cc044d3f2`.

### A one-parameter shape beyond constant density

A positive octic term in the stabilized homogeneous model gives an effective late-time dark density proportional to $C-Da^3$ with $C,D>0$. Here the scale factor is normalized to one today, so $D$ includes the conversion from bounce to present volume. Its present fractional correction is $f=D/C$. In conventional equation-of-state notation,
$$
 1+w(a)=\frac{fa^3}{1-fa^3},
 \qquad
 w_a^{\rm local}=-\left.\frac{dw}{da}\right|_{a=1}
 =-3(1+w_0)(2+w_0).
$$
The density is positive and $w>-1$ throughout the observed past when $0< f< 1$. This relation fixes the slope at the present epoch from $w_0$. The CPL curve $w(a)=w_0+w_a(1-a)$ shares the value and the first derivative at the matching point but can cross $-1$ when extrapolated. The exact octic density retains the prescribed sign in the observed past. [Bounce and stabilization study](../verification/GFT-BOUNCE-NORMALIZATION.md)

We use the released 13-coordinate DESI DR2 BAO vector and covariance, with the supernova absolute magnitude marginalized. Pantheon+, the original DES-SN5YR, its DES-Dovekie recalibration, and Union3 enter as four separate likelihood comparisons. They share supernovae or calibration information and also share the BAO observations in our fits. In particular the two DES reductions must not be counted as two independent confirmations. [Pantheon+, *The Astrophysical Journal* 938, 110 (2022)](https://doi.org/10.3847/1538-4357/ac8e04) · [DES-SN5YR, *The Astrophysical Journal Letters* 973, L14 (2024)](https://doi.org/10.3847/2041-8213/ad6f9f) · [DES-Dovekie, *Monthly Notices of the Royal Astronomical Society* 548, stag632 (2026)](https://academic.oup.com/mnras/article/548/4/stag632/8653925) · [Union3, *The Astrophysical Journal* 986, 231 (2025)](https://doi.org/10.3847/1538-4357/adc0a5)

### Separate comparisons under fixed physical calibration

First fix $\omega_m=0.1430$, $r_d=147.09\,{\rm Mpc}$ and the radiation density used in the BAO-only comparison. The octic profile fits two nonnegative coefficients, the present density and its change in the distant past. The opposite-sign control has the same positive present and asymptotic densities but reverses the sign of the change. To check the interpolation in the compressed supernova likelihoods, we also repeat every observed fit with the original full covariance releases at the pinned checksums. The largest absolute difference in the octic likelihood gain is $1.5\times10^{-5}$.

The constant-density comparison uses importance sampling with 4096 Gaussian realizations per sample. The procedure tilts the Gaussian mean along the extra octic derivative after subtracting its projection along the constant-density derivative. We refit both models for each realization and restore the null measure with the exact Gaussian likelihood ratio. The resulting tail estimates condition on the fixed physical calibration, the survey covariances and the fitted null. They do not combine the surveys or marginalize over independent CMB parameters.

| Supernova likelihood | Octic $\Delta\chi^2$ | Best $f$ | Conditional null tail |
|---|---:|---:|---:|
| Pantheon+ | 3.36 | 0.079 | $0.0344\pm0.0008$ |
| DES-SN5YR | 11.38 | 0.137 | $0.000378\pm0.000011$ |
| DES-Dovekie | 5.15 | 0.092 | $0.0121\pm0.0003$ |
| Union3 | 6.04 | 0.155 | $0.00696\pm0.00018$ |

All four conditional fits prefer the positive correction. Their opposite-sign controls return the constant-density boundary to numerical precision. The fit to the original DES sample crosses a one-sided Gaussian-equivalent $3\sigma$ threshold under this conditional comparison. Its recalibration produces a smaller gain, and the conditional result varies substantially across the catalogs. [Fixed-calibration and covariance replays](../verification/results/gft-stabilized-supernova.json)

### Acoustic-scale and CPL comparisons

Next include the released DESI compressed CMB likelihood on $(\theta_*,\omega_b,\omega_{bc})$ with its covariance and fit those parameters through the model. We integrate the background, the sound horizon and the distance to last scattering with standard photons and neutrinos, using the calibrated recombination and drag redshift approximations of the existing early-sector replay. The $\Lambda$CDM limit reproduces that solver. Increasing the quadrature order and shifting the recombination redshift by $\pm0.1$ check sensitivity to those numerical ingredients. This is a compressed acoustic-scale analysis. It uses neither a full CMB perturbation likelihood nor an independent fit to the growth of structure. [DESI DR2 cosmological constraints, *Physical Review D* (2025), Eqs. (35)–(36)](https://doi.org/10.1103/tr6y-kpc6)

| Data paired with compressed CMB and BAO | Octic $\Delta\chi^2$ | CPL $\Delta\chi^2$ | Octic $w_0$ | Octic local $w_a$ |
|---|---:|---:|---:|---:|
| No supernovae | 0.01 | 7.95 | $-0.985$ | $-0.047$ |
| Pantheon+ | 3.00 | 7.53 | $-0.917$ | $-0.269$ |
| DES-SN5YR | 10.67 | 17.92 | $-0.843$ | $-0.544$ |
| DES-Dovekie | 4.79 | 10.73 | $-0.900$ | $-0.331$ |
| Union3 | 5.09 | 13.73 | $-0.831$ | $-0.595$ |

Each gain is compared with the constant-density fit for that same row. CPL has a second free equation-of-state parameter and gives lower minimum $\chi^2$ in each fit. The octic slope relation leaves a nontrivial signature to test, but here the sign preference is driven by the supernova comparisons and is weaker for the recalibrated DES sample. These are background fits to existing data and do not constitute independent validation of the projected quantum-gravity interaction. [Acoustic likelihood replay](../verification/results/gft-stabilized-cmb.json)

The same positive density history also admits a canonical scalar realization in GR on any observed interval where $\rho>0$. Energy conservation gives $\dot\phi^2=\rho+p=D_\rho a^3$ and a potential $U=C_\rho-\tfrac32D_\rho a^3$, where $C_\rho,D_\rho$ are the corresponding energy-density coefficients. Integrating $\dot\phi/H$ gives $U(\phi)$ on that interval. Its rest-frame sound speed is one. Thus distances alone cannot identify a quantum-gravity origin for the curve. A mechanism-specific perturbation prediction and an independently calibrated scale are separate tests.

---

## The growth of higher interactions in the weak bare-coupling limit

*Causal graph and resummation benchmarks.* [Source chapter](../verification/GFT-HIGHER-INTERACTION.md) · SHA-256 `f63428447ea47c022842bb66d90286a8217a805027df9b7b9bf8f0f19a08bd50`.

### The first allowed octic term has the wrong weak-coupling hierarchy

In the published two-vertex Lorentzian Barrett–Crane construction, a $(4,1)$ vertex contributes one spacelike and four timelike tetrahedra, and a $(3,2)$ vertex contributes five timelike tetrahedra. We extend the causal counting of the pure spacelike sextic to arbitrary even external degree $n\ge6$. An $n$-point diagram needs at least $n$ copies of the $(4,1)$ vertex. At this first possible order all internal lines are timelike, each internal degree is four, and there are $2n$ lines and $n+1$ independent loops. A cycle with links to the first and second neighbors gives a connected degree-four witness. There is no one-line bridge because every cut of a degree-four graph has even size. This determines which graphs may contribute before the full Lorentzian strand integrals. [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025), Eq. (76)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

Suppose the first finite nonzero rates in this projected channel are $C=c_6|g|^6$ and $D_n=c_n|g|^n$ for a weak dimensionless bare vertex $g$, with the clock normalization, bounce scales, other couplings and the finite coefficients held fixed. This is a conditional scaling hypothesis, allowing an arbitrary sign of $c_n$. In the canonically reconstructed Hubble rate, a radial potential monomial of degree $n$ contributes as $D_n x^{(n-6)/2}$, where $x=V/V_b$. Write $s=(n-6)/2>0$. When the stiff term $A/x^2$ first falls to the sextic term, $x_{\rm eq}\propto |g|^{-3}$. There
$$
 \frac{|D_n|x_{\rm eq}^s}{C}\ \propto\ |g|^{n-6-3s}=|g|^{-s}.
$$
Thus every nonzero leading coefficient at its first allowed order eventually overwhelms the putative sextic plateau as $|g|\to0$. A positive octic must be of order $|g|^9$ or smaller to remain subleading at stiff equality. Its first possible order is $|g|^8$. The octic correction becomes comparable to the sextic at $x\propto |g|^{-2}$, before the stiff term falls out. The same ordering holds for any one of these higher monomials, independently of its sign. Equivalently the field combination $gr$ grows without bound at the proposed onset, since $r/r_b=x^{1/2}$. This result allows cancellations, extra symmetry, running coefficients or a different quantum clock to change the hierarchy. It does not establish that a Lorentzian eight-point amplitude actually equals its first allowed projected coefficient.

### Gaussian signs and a finite static resummation

For a single regulated Gaussian timelike variable $B$ with unit variance and mixed interaction $gaB^4$, where $a$ denotes the external spacelike field, the formal effective potential is $-\log\langle e^{-gaB^4}\rangle$. Every connected scalar Wick contraction is positive. The coefficient of $(ga)^n$ at each even $n$ is $-\kappa_n(B^4)/n!$. Moment recursion and independent formal division of the logarithmic derivative give $-418185216$ at degree six and $-4602863812608$ at degree eight. In this benchmark the octic has the same destabilizing sign as the sextic. The result does not determine the sign after physical Lorentzian propagation and renormalization.

We also keep the spectator measure normalizable for both signs of the source by taking a finite static integral
$$
 I(\zeta)=\int_{\mathbb R} \exp[-B^2/2-\eta B^p-\zeta B^4]\,dB,
 \qquad \eta>0,\quad p=6,8,12.
$$
The exact induced action is $-\log[I(\zeta)/I(0)]$. For positive $\zeta$, the substitution $B=\zeta^{-1/4}u$ gives $\frac14\log\zeta+O(1)$. For $\zeta=-Z$ at large $Z$, the dominant saddle $B\sim[4Z/(p\eta)]^{1/(p-4)}$ yields a negative action proportional to $Z^{p/(p-4)}$. Asymptotic Laplace quadrature reproduces the powers $3$, $2$ and $3/2$. None produces a large-field sextic in this completion. The underlying static calculation omits the spatial and relational-time propagators. It illustrates specifically how resumming the finite spectator avoids the high-order polynomial extrapolation while losing the proposed plateau. [Exact counts and static integral replay](../verification/results/gft-higher-interaction.json)

---

## Galaxy growth for a canonical scalar with the octic background

*Canonical scalar and independent growth comparison.* [Source chapter](../verification/GFT-STABILIZED-GROWTH.md) · SHA-256 `a786d9ae6f83b442daf197f3a14c46d82815dda8f8a6ff0b12d2ea80308cbb56`.

### A canonical realization of the distance fit

The late-time density used in the distance comparison is $\rho_\phi=3M^2(C-Da^3)$, where $M$ is the reduced Planck mass and $C,D>0$ here denote coefficients of $H^2$ in physical units. With matter and radiation held separately conserved, a canonical scalar gives exactly this density history whenever $\rho_\phi>0$ if
$$
 \dot\phi^2=3M^2Da^3,\qquad
 U(a)=3M^2\left(C-\frac32 Da^3\right).
$$
On the expanding branch $\dot\phi$ has one sign, so integrating $\dot\phi/H$ with respect to $\log a$ specifies a potential $U(\phi)$ over the observed interval. Perturbations have the canonical positive gradient term and rest-frame sound speed one. That identifies a controlled fluid prescription for linear perturbations over the observed range. It leaves the ultraviolet completion and the physical value of $C$ unspecified.

When matter and radiation are omitted, the field history can be integrated in closed form. For $s=\sqrt3(\phi-\phi_0)/(2M)$, one obtains $\sin^2s=Da^3/C$ and
$$
 U(\phi)=3M^2C\left(1-\frac32\sin^2s\right).
$$
The potential stays finite at the turnaround. This expresses the same expansion as the octic density with conventional matter dynamics. It supplies a check against interpreting the fitted distance shape as evidence for an underlying quantum geometry.

### Predictions at fixed distance-fit parameters

We use the constant-density and positive-octic backgrounds from the five separate acoustic-scale analyses. The observable transfer calculation uses CAMB 1.6.5 with a flat geometry, one massive neutrino of $0.06$ eV, and $\ln(10^{10}A_s)=3.044$, $n_s=0.9649$ from the Planck baseline. The growth data enter only after these background and primordial parameters are fixed. The dependence of $f\sigma_8$ on $A_s$ is also evaluated at the two marginal three-standard-deviation endpoints. Those numerical variations hold the other parameters fixed. [Planck Collaboration, *Astronomy & Astrophysics* 641, A6 (2020)](https://doi.org/10.1051/0004-6361/201833910) · [Lewis, Challinor and Lasenby, *The Astrophysical Journal* 538, 473 (2000)](https://doi.org/10.1086/309179)

The exact function is $w(a)=-1+fa^3/(1-fa^3)$ for $f=D/C$. In the fluid integration we add $10^{-6}$ to $w$ to keep the early-time numerical system away from division by $1+w=0$. The analytic rate and numerical rate agree to within $5\times10^{-5}$ at all evaluated redshifts. For the DES-Dovekie fit, doubling the table resolution and increasing transfer accuracy changes $f\sigma_8$ by at most $1.17\times10^{-5}$. With the exact $w(a)$ and the parametrized post-Friedmann integrator, the largest difference from the refined fluid calculation is $2.11\times10^{-7}$. A standard Planck control gives $f\sigma_8(0.38)=0.47710$, compared with its published $0.4772$.

We compare our predictions to the published consensus likelihoods for the BOSS and eBOSS luminous red galaxy bins and the eBOSS quasar bin. The data include both distances and $f\sigma_8$. Results below use the marginal growth blocks of the released covariance. We also evaluate each joint distance-and-growth block separately. Shared survey volume and parameter calibration prevent treating these block scores as a new global discovery statistic. [SDSS-IV eBOSS, *Physical Review D* 103, 083533 (2021)](https://doi.org/10.1103/PhysRevD.103.083533) · [Released consensus likelihood files](https://github.com/CobayaSampler/bao_data/tree/bb0c1c9009dc76d1391300e169e8df38fd1096db)

| Background fit | LRG growth, constant | LRG growth, octic | QSO growth, constant | QSO growth, octic |
|:---|---:|---:|---:|---:|
| Acoustic scale and BAO | 0.98 | 1.02 | 3.73 | 3.82 |
| With Pantheon+ | 0.95 | 1.28 | 3.70 | 4.22 |
| With DES-SN5YR | 0.93 | 1.66 | 3.68 | 4.66 |
| With DES-Dovekie | 0.94 | 1.36 | 3.70 | 4.33 |
| With Union3 | 0.96 | 1.73 | 3.71 | 4.73 |

Entries are $\chi^2$ values for the fixed growth predictions. In the recalibrated DES case, the predicted $f\sigma_8(0.698)$ drops from $0.457$ to $0.446$, and at $z=1.48$ it drops from $0.376$ to $0.369$. The finite phase gives higher (worse) growth $\chi^2$ in every comparison, with differences well below the resolving power of this check. The growth data therefore provide no independent preference for the octic background. Neither this canonical perturbation calculation nor the distance likelihood determines the underlying vacuum-energy scale. [Boltzmann and covariance replay](../verification/results/gft-stabilized-growth.json)

---

## A quantum spectator test of the higher-interaction limit

*Normalized spectator energy and spectral estimates.* [Source chapter](../verification/GFT-QUANTUM-SPECTATOR.md) · SHA-256 `1397d0c95f9cdd8e92cbf0d4b6d40a3f4978fecd313dce8dc7795f478ac820d3`.

The previous static spectator integral tests one way to resum the high powers generated by a quartic timelike insertion. We now keep the spectator's kinetic energy and analyze a normalized ground state. For fixed external spacelike amplitude $r$ and source $\zeta=gr$, consider the real, self-adjoint one-dimensional Hamiltonian
$$
 H_b(\zeta)=-\frac12\frac{d^2}{db^2}+\frac{b^2}{2}+\eta b^p+\zeta b^4,
 \qquad \eta>0,\quad p\in\{6,8,12\}.
$$
The confining even term makes the spectator Hamiltonian bounded below for each finite real $\zeta$. Its domain, mass and stabilizer are specified in this benchmark. The response $E_0(\zeta)-E_0(0)$ is the local energy shift under ground-state elimination. The calculation does not assume that a cosmological state follows this ground state through a general time-dependent trajectory.

### Upper and lower bounds on the large-source response

For positive $\zeta$, set $b=\zeta^{-1/6}u$. The kinetic energy and quartic potential both scale as $\zeta^{1/3}$. The resulting ground energy is bounded below by $\zeta^{1/3}$ times the ground energy of the pure dimensionless quartic oscillator. An upper bound is obtained from the same normalized oscillator ground state by taking the expectation of the positive quadratic and higher terms. Their contributions are subleading. Thus $E_0(\zeta)\sim e_4\zeta^{1/3}$, with $e_4>0$. The variational principle also gives monotonicity for all real $\zeta$, because $b^4$ is nonnegative.

For negative $\zeta=-Z$, the minima lie at a radius $b_0\sim(4Z/p\eta)^{1/(p-4)}$. Writing the potential as $V_b(b)$, the kinetic operator is positive, so $E_0\ge V_b(b_0)$. Use a normalized Gaussian centered at one minimum with variance $1/[2\sqrt{V_b''(b_0)}]$. Its kinetic term, variance around the minimum, and higher moments give a variational upper bound. Since $V_b''(b_0)$ grows as a constant times $Z^{(p-2)/(p-4)}$, these terms have smaller powers than the leading depth. The two bounds squeeze the energy to
$$
 E_0(-Z)\sim
 -\left(1-\frac4p\right)
 \left(\frac{4}{p\eta}\right)^{4/(p-4)}Z^{p/(p-4)} .
$$
The positive branch is checked by rescaled tridiagonal Hamiltonian diagonalization and grid refinement. At negative source the code evaluates both energy bounds using exact Gaussian moments, and also solves the three lowest levels at a moderate source. At source $-0.8$ with $p=6$, the odd excitation gap is $0.0442$ and the lowest gap within the even sector is $1.526$. Because the inserted operator $b^4$ is even, those two gaps have different roles in an adiabatic treatment. [Ground-energy and spectral replay](../verification/results/gft-quantum-spectator.json)

In the canonical one-mode volume reconstruction, a dominant negative radial potential of degree $d$ contributes to $H^2$ as $r^{d-6}$. The largest negative-source exponent here is $d=3$, so the normalized ground-state response cannot support a large-field de Sitter plateau in this class. The physical Lorentzian group field theory still requires a prescription for the interacting state and real-time propagation. The published nonperturbative tensor flows act on different operator, group or symmetry choices. They therefore supply methods and comparison cases for the missing calculation. [Lorentzian Barrett–Crane phase analysis, *Physical Review D* 111, 026014 (2025)](https://doi.org/10.1103/PhysRevD.111.026014) · [Ward-constrained Abelian tensor flow, *Physical Review D* 100, 086009 (2019)](https://doi.org/10.1103/PhysRevD.100.086009)

---

## Spectral calibration of a quantum geometric interaction

*Canonical spectral and causal normalization.* [Source chapter](../verification/GFT-STATE-CALIBRATION.md) · SHA-256 `0bbe4be14c2090f5948ba1d53d6cc32e4b312d7ba212ce2a75f719b6644e7d90`.

The two-vertex Lorentzian Barrett–Crane model contains a spacelike field entering linearly against a quartic contraction of four timelike fields. We examine whether selecting an interacting ground state fixes the induced spacelike interaction, and what independent spectroscopy could supply. In the calculation below, two measured excitation gaps admit a continuous family of couplings. An additional spectral moment fixes the coupling magnitude within the stated canonical model. No late-time cosmological data enter the matching. [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025), Eqs. 16 and 76](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

### A state selected by the Hamiltonian

Set $\hbar=1$. The reduced system has two dynamical real coordinates, $s$ and $b$, with conjugate momenta and unit kinetic masses. A calibrated force $J$ couples to $s$. We use
$$
 H(J)=\frac{p_s^2+p_b^2}{2}+\frac{\Omega^2s^2+m^2b^2}{2}
       +\eta b^8+gsb^4-Js .
$$
The real mixed monomial retains the valence of the published $(4,1)$ interaction. We specify a positive timelike octic completion, set the timelike quintic to zero, and take canonical kinetic terms. These are benchmark inputs. Group labels, simplicial contractions and the microscopic relational clock are absent. In particular, an expansion about a real mean field can contain odd powers. Assigning its even coefficients to neutral group-field vertices requires a separate projection.

A canonical finite-mode Hamiltonian with the bare mixed vertex already illustrates the need for a state prescription. Minimizing a positive spatial quadratic form plus a linear coupling $s^{T}F(b)$ produces $-F(b)^{T}K^{-1}F(b)/2$. Along a timelike ray with a nonzero quartic $F$, this has degree eight and overwhelms a timelike quintic. Translated, fixed-width normalized packets on this ray have energies tending to minus infinity. This argument uses an unrestricted real configuration space, constant positive kinetic masses and a nonzero real projected vertex. It concerns the canonical potential interpretation of the bare action. A physical Hamiltonian for the noncompact Lorentzian group field requires its own construction.

For the specified completion, $\eta>g^2/(2\Omega^2)$ and $m,\Omega>0$ give a confining Hamiltonian by completing the square in $s$. Its ground state is unique and normalizable. Both coordinates fluctuate. We independently fix the lowest even-sector excitation dominated by $s$ at $g=0$ and the lowest odd-$b$ excitation. At $g=0$ their gaps are $\Omega$ and $E_{b,1}-E_{b,0}$. The latter increases strictly with $m$. On the positive half-line the ratio of the first odd to the even ground wavefunction increases because its Wronskian is $2(E_{b,1}-E_{b,0})\int_b^\infty\psi_0\psi_1\,du>0$. The odd state has larger mean $b^2$, so Hellmann–Feynman gives a positive mass derivative. With the even spatial excitation below the first even timelike excitation, the two-gap Jacobian in $(\Omega,m)$ is invertible. Form perturbation within the confining region and the implicit function theorem give a local continuous matched family through $g=0$.

### An independent coupling from two spectral measurements

Let $O=b^4$, let $\Delta_n=E_n-E_0$, and use the exact interacting zero-force ground state. The spatial equation of motion implies
$$
 (\Omega^2-\Delta_n^2)\langle n|s|0\rangle=-g\langle n|O|0\rangle,\qquad n>0 .
$$
The positive spectral weights $w_n=2\Delta_n|\langle n|s|0\rangle|^2$ sum to one by the canonical commutator. Their weighted mean of $\Delta_n^2$ is $\Omega^2$, since the energy-weighted cross sum is the equal-time double commutator of $s$ with $O$ and vanishes. The double commutator $[O,[H,O]]=16b^6$ then gives
$$
 \sum_n w_n(\Delta_n^2-\Omega^2)^2=16g^2\langle b^6\rangle_0 .
$$
Thus a normalized spatial spectrum and an independently normalized timelike sixth moment fix $|g|$. Retaining a subset of lines and centering the squared gaps at that subset's weighted mean gives a lower bound when the full $\langle b^6\rangle_0$ is known. Adding spectral lines increases the bound. A single line gives zero. For a canonical spatial eigenmode coupled linearly to a general real timelike composite $O$, the denominator becomes $\langle[O,[H,O]]\rangle$. The identity requires a known kinetic normalization and finite moments. Additional spatial forces or a frequency-dependent kinetic operator change it.

A second determination uses a weak force of complex frequency $z$ with positive imaginary part. Switching it on exponentially from the past defines the causal susceptibility $\chi_{XJ}$ of observable $X$. Then
$$
 (\Omega^2-z^2)\chi_{sJ}(z)+g\chi_{OJ}(z)=1 .
$$
Two frequencies with independent rows determine both $\Omega^2$ and signed $g$. In the examples the spectral-moment determination agrees with the known synthetic input to $5.4\times10^{-12}$ and the two-frequency determination to $2.4\times10^{-12}$. The unscaled response matrices have condition numbers 232 and 112. Numerical precision in this noiseless experiment confers no comparable precision on future measurements. [Spectra, moments and response matrices](../verification/results/gft-state-calibration.json)

### Local vertices and real-time response

An exact displacement of the spatial oscillator gives its ground energy under a force,
$$
 E(J)=-\frac{J^2}{2\Omega^2}+E_g(gJ/\Omega^2),\qquad
 E_g(\zeta)=\inf\operatorname{spec}\big[H(0)+\zeta O\big] .
$$
Four finite-force diagonalizations check the shift independently. We form the static one-particle-irreducible potential by Legendre transformation with $\bar{s}=-E'(J)$ and $\Gamma'=J$. The coefficients below multiply $(\bar s-\bar s_0)^n$ without factorials. The two models share target gaps 1.250000 and 1.565569 in the same oscillator units, with a maximum difference from target below $3.5\times10^{-10}$. We keep $\eta=1/8$ in both.

| $g$ | $\Omega$ | $m$ | Coefficient of degree six | Coefficient of degree eight |
|---:|---:|---:|---:|---:|
| 0.16 | 1.252165 | 1.016064 | $-1.4075\times10^{-7}$ | $-9.6353\times10^{-10}$ |
| 0.32 | 1.258799 | 1.063354 | $-1.0236\times10^{-5}$ | $-2.9058\times10^{-7}$ |

Doubling $g$ at matched gaps changes the two magnitudes by factors 72.73 and 301.58. Both local coefficients are negative. The analytic displacement includes full spatial backreaction in $E_g$. Because reversing $g$ is spatial parity at zero force, the dressed spectral coefficients are even functions of $g$. At weak coupling the first possible local powers are $g^6$ and $g^8$ respectively. The finite-coupling ratios include the dressing.

For a causal equal-frequency probe, displace the spatial oscillator along the solution of its forced equation, which generates a timelike drive $gD(z)J$, with $D(z)=(\Omega^2-z^2)^{-1}$. Let $R_k(z)$ be the connected order-$k$ response of $O$ to a positive drive multiplying $O$ in the interacting Hamiltonian. For $k\ge2$ the coefficient of $J^k$ in the spatial mean is
$$
 -g^{k+1}D(kz)D(z)^k R_k(z).
$$
We evaluated $k=5,7$ at $z=0.18+0.09i$ by driving the spatial coordinate directly and by transferring the dressed timelike response. The largest relative discrepancy was $1.6\times10^{-6}$. A separate density-matrix calculation reproduces the two dressed responses on a 70-state projection to $1.8\times10^{-15}$ relative. Reducing the switch rate from 0.060 to 0.015 brings the eight-leg response within 0.27 per cent of its static derivative on that projection. These are connected real-time functions on one frequency slice. The static columns above use the Legendre transform. [Primary treatment of causal nonlinear response](https://doi.org/10.1016/j.aop.2021.168523)

### Global stability and the physical scale

For any prescribed mean $q=\langle s\rangle$, minimizing the pointwise potential over $b^4\ge0$ after dropping the positive $b^2$ term gives the convex lower bound
$$
 L(q)=\frac{\Omega^2q^2}{2}-\frac{\min(gq,0)^2}{4\eta}\ \le\ \Gamma(q).
$$
The kinetic energy is positive and Jensen's inequality applies to $L$. Normalized product packets with spatial mean $q$ attain this leading term at large $|q|$. For $gq>0$ one can shrink a timelike Gaussian around zero. For $gq< 0$ center it at $[-gq/(2\eta)]^{1/4}$ and choose its variance from the local potential curvature. Each trial energy differs from $L(q)$ by $o(q^2)$. At $|q|=10^4$ the largest relative width of the four numerical brackets is $2.2\times10^{-5}$. Hence the exact static potential is asymptotically quadratic on both sides. Subtracting the free spatial quadratic can only leave a term of order $q^2$ or smaller. With the canonical single-mode volume and clock mapping, the induced potential divided by $q^6$ tends to zero. This excludes an asymptotic constant contribution from this ground-state mechanism. It leaves finite intervals and other microscopic state or clock constructions open.

For physical scale matching, the measured GFT quantities would need normalized operators, an independently calibrated clock, the appropriate continuum limits and a map to the condensate volume. The published Lorentzian interaction supplies the tensor structure. The condensate calculation relates the asymptotic curvature to the projected coupling. Neither of those two papers supplies the measured mixed spectrum used in this experiment. A later multimode preprint likewise leaves the projected coupling in its effective equation. The two oscillator reconstructions calibrate a deliberately specified Hamiltonian in oscillator units. They supply no value of the cosmological constant in physical units. [Pang and Oriti, *Classical and Quantum Gravity* 42, 155003 (2025)](https://doi.org/10.1088/1361-6382/adecdb) · [Granata and Oriti, preprint, Eq. 2.30](https://arxiv.org/html/2609.34917v2)

The numerical replay diagonalizes parity-resolved product bases with 156 and 378 states in each sector. Both fitted local coefficients change by less than $6\times10^{-8}$ relative under refinement. A complex-source contour on 75 states independently extracts the sixth and eighth energy coefficients, and a solvable oscillator checks the series through order eight. [Replay program](../verification/python/gft_state_calibration.py)

---

## Null-cone amplitudes and a curvature measurement with a clock

*Null boundary and causal-diamond comparison.* [Source chapter](../verification/NULL-DIAMOND-CALIBRATION.md) · SHA-256 `54dfd13b64d65e6220fe222479a80d4c876a9b2fbc0a4f25d87ae81f539811c5`.

Chandrasekaran proposes a quantization of four-dimensional vacuum gravity using data on intersecting null cones. The construction supplies a way to prepare normalized states and compare boundary observables at specified affine displacements. Just after Eq. (3.2), the trace of the multiplier in the action is fixed by $\epsilon^{\mu\nu\rho\sigma}\Phi_{\mu\nu\rho\sigma}=4\Lambda$. Appendix C.1 also holds $\Lambda$ fixed when varying the boundary data. Its normalization of a graviton pair observable is a concrete comparison for emergent geometry. The value of $\Lambda$ is an input in this construction. We treat the November 25, 2026 manuscript as a preprint. The arXiv record listed no journal reference on November 26. Earlier peer-reviewed work derives classical null-boundary charges. [Chandrasekaran, preprint, Sections 3–4 and Appendix C](https://arxiv.org/html/2611.34924v1) · [Chandrasekaran, Flanagan and Prabhu, *JHEP* 11, 125 (2018)](https://doi.org/10.1007/JHEP11(2018)125)

### A finite graviton overlap and the moments needed for matching

Fix a corner area $\mathscr A$, one real angular harmonic and one polarization. In the preprint's Gaussian state let $s=\mathscr A/(4G_N\hbar)$. Two quadratic insertions, with a specified relative boundary phase, give its Eq. (4.33),
$$
 \mathcal{P}(s)=\frac{1}{2s^2}\sum_{k=1}^{\infty}\frac{e^{-2ik/s}}{k^2}
             =\frac{\mathrm{Li}_2(e^{-2i/s})}{2s^2}.
$$
We summed 32,768 radial modes at each of five areas and independently integrated the logarithmic derivative of the dilogarithm. The difference was at most $1.22\times10^{-10}$ in absolute amplitude. Summation by parts bounds the absolute truncation error by $[2s^2(N+1)^2|\sin(1/s)|]^{-1}$ away from resonant phase. The absolute-sum bound $1/(2s^2N)$ holds at all areas. The large-area imaginary part obeys $s^3\operatorname{Im}\mathcal{P}+\log s\longrightarrow\log 2-1$. This verifies the stated example of a finite sum with a nonuniform weak-gravity expansion.

The spectral calibration of our condensate benchmark needs moments of a canonically normalized spatial coordinate. A possible identification can be tested directly. Assign the radial pair its source frequency $2k\omega_1$ and its squared matrix element $1/(2s^2 k^2)$. The first energy-weighted moment then grows as $\sum_{k\le N}1/k$ and the fifth grows as $\sum_{k\le N}k^3$. Thus the finite pair overlap alone cannot be inserted into our coupling sum rule. If a normalized observable weights each pair amplitude by $f_k=O(k^{-\beta})$, a falloff with $\beta>2$ suffices for the fifth moment. For $|f_k|$ asymptotic to a nonzero constant times $k^{-\beta}$ this threshold is necessary. The replay varies an exponential smearing and checks three moments against their exact sums. The actual boundary unitary prescribes phases. Identifying this generator with a cosmological clock and projecting the timelike composite require additional physics. The preprint's observable and the proposed moment match have different convergence requirements. [Pair sum and moment replay](../verification/results/null-diamond-calibration.json)

### What a classical causal diamond measures

Two timelike-separated events on a geodesic define a causal diamond. Its waist is the two-sphere where the future cone of the earlier event meets the past cone of the later event. For proper time separation $\tau$ in four-dimensional de Sitter space, a radial light ray in the static patch gives
$$
 R_*=\frac{\tanh(H\tau/2)}{H},\qquad
 \frac{A}{\pi\tau^2}=\left[\frac{\tanh(H\tau/2)}{H\tau/2}\right]^2,\qquad
 H^2=\Lambda/3.
$$
Consequently the relative area deficit is $\Lambda\tau^2/18+O(\tau^4)$. This is a classical result from causal-diamond geometry. It illustrates how fixed clock duration and a measured area could constrain curvature. Using it to assign an area in a specified de Sitter background already presupposes the curvature. The timelike proper clock here is distinct from the preprint's affine null clock. [Gibbons and Solodukhin, *Physics Letters B* 649, 317 (2007)](https://doi.org/10.1016/j.physletb.2007.03.068)

For a homogeneous, spatially flat Friedmann geometry let $a(0)=1$ and $t_\pm=\pm\tau/2$. In conformal time $\xi=\int dt/a(t)$, the waist occurs halfway between $\xi_-$ and $\xi_+$. Expanding the areal radius $a(t_*)(\xi_+-\xi_-)/2$ gives
$$
 \frac{A}{\pi\tau^2}=1-\frac{R\tau^2}{72}+O(\tau^4),
 \qquad R=6(\dot H+2H^2).
$$
The leading deficit measures the Ricci scalar and also responds to matter. The optical focusing of a shear-free radial beam measures $F=R_{ab}k^ak^b$, with its null tangent normalized by $-u\cdot k=1$ at the central epoch. In Einstein gravity with a perfect fluid and a cosmological constant,
$$
 R=4\Lambda+8\pi G(\rho-3p),\qquad F=8\pi G(\rho+p),\qquad
 \Lambda=(R-F)/4+8\pi Gp .
$$
Single-cone Ricci focusing vanishes for any vacuum $\Lambda$. Joint use of both observables separates dust from vacuum under these assumptions and requires knowledge of the fluid pressure in the more general case.

We integrated independent radial null rays for the two halves of each diamond and checked their intersection against conformal quadrature. A separate beam with a past vertex supplies $F$ through its second affine derivative. In matched examples de Sitter with $\Lambda=3$ and dust with $\Lambda=0$ both give $R=12$ in the chosen units. The focused beam gives $F=0$ and $12$ respectively. Radiation gives $R=0$, $F=4$ and $8\pi Gp=1$, recovering $\Lambda=0$ after including the pressure. At four clock durations the de Sitter relative area agrees with the exact result to $6.9\times10^{-15}$. The largest absolute error in the inferred $\Lambda$ across the three models is $1.3\times10^{-6}$ after small-duration extrapolation. These are geometric controls using known input spacetimes. No observational estimate or forecast is inferred.

For an independent quantum prediction, an interacting state selected without a late-time curvature input would have to provide the joint area and clock observable with its physical units and fluctuations. A concrete comparison with the preprint would require the same smearing, polarization, area normalization and generator on each side. A result for that observable at independently fixed inputs could calibrate a model. The published pair amplitude and these classical reconstructions alone supply no map to the GFT coupling. [Replay program](../verification/python/null_diamond_calibration.py)

---

## Which fluctuations determine the quintic interaction?

*Mixed fluctuations of a regulated quintic action.* [Source chapter](../verification/GFT-QUINTIC-RESPONSE.md) · SHA-256 `cd18f0be5aea4f14c2b99470dac036862a8fecd439cf3e981907f9bb019eee0f`.

The Neutral Sextic Condensate Model needs an independently normalized interaction strength before it can predict an absolute curvature. Two peer-reviewed Lorentzian group-field calculations address different parts of that problem. Jercher, Marchetti and Pithis derive scalar cosmological perturbations in a regime where the microscopic interactions are neglected. Dekhil, Jercher and Pithis retain both quintic vertices in an interacting mean-field phase analysis. We use the second action to derive a conditional matching observable and to test its sensitivity to higher operators. The numerical checks in this chapter use exact rational arithmetic. [Jercher, Marchetti and Pithis, *Physical Review D* 109, 066021 (2024)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.109.066021) · [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

### Two-point response has a common scaling freedom

Fix the regulator, kinetic kernel and normalization of the real field coordinates. Write the action as a quadratic form plus homogeneous quintic polynomials with couplings $\lambda_i$. At a stationary background $\bar\Phi$, rescale all couplings and both background fields by
$$
 \lambda_i\longmapsto t\lambda_i,\qquad \bar\Phi\longmapsto t^{-1/3}\bar\Phi,\qquad t>0 .
$$
The quadratic and quintic forces acquire the same factor $t^{-1/3}$. The new background is stationary. Every interaction contribution to the Hessian has degree three in the background and is invariant. Hence the Gaussian inverse propagator, including its mixed entries, is identical along this family at fixed kinetic normalization. This leaves dependence on the ratio of the two couplings. A calibrated background amplitude would supply extra information. The common rescaling and the two interacting fields are explicit in the published two-vertex construction in Eqs. (76)–(85). The matching argument here uses its polynomial action.

For the spatial and timelike homogeneous coordinates $s,b$, absorb the fixed group-volume factor $V_L^{10}$ into $g,h$. The zero-mode action and stationary equations are
$$
 S=\tfrac12\mu_s s^2+\tfrac12\mu_b b^2+g s b^4+h b^5 ,
$$
$$
 \mu_s s+g b^4=0,\qquad \mu_b b+4g s b^3+5h b^4=0 .
$$
The first mixed inverse response is $B=\partial_s\partial_b S=4g b^3$. A third-order vertex with one spatial and two timelike insertions gives $T=\partial_s\partial_b^2 S=12g b^2$. At nonzero $B,T$ these imply
$$
 b=\frac{3B}{T},\qquad g=\frac{T^3}{108 B^2},\qquad
 s=-\frac{Bb}{4\mu_s},\qquad h=-\frac{\mu_b b+B s}{5b^4}.
$$
Recovering the original $\lambda_{(4,1)}$ also requires the physical regulator-volume matching. $T$ is a derivative of the effective action in specified field coordinates. Using a measured connected three-point function would require the propagators needed to amputate its external legs and a map to those coordinates. The fluctuation of an observed galaxy density is a different operator.

The mixed fourth-order vertex $U=\partial_s\partial_b^3 S$ gives a further test, $BU/T^2=2/3$. The ratio is unchanged by separate linear normalizations of $s$ and $b$. On the nonzero branch, a tree fluctuation vertex with $d$ legs scales as $t^{(d-2)/3}$. In a connected diagram with $n$ external legs and $L$ loops, summing the vertex powers gives $(n-2+2L)/3$, with fixed Gaussian propagators and regulators. Loop corrections can therefore lift the two-point scaling freedom. This count supplies no convergence or continuum renormalization claim.

### When the inverse fails

At $\mu_s=-2$ and $\mu_b=-1$ the example $s=1$, $b=2$, $g=1/8$, $h=-1/40$ gives $(S_{ss},S_{sb},S_{bb})=(-2,4,1)$. The Hessian is indefinite. We use this stationary branch to test identifiability, with no assumption about a physical ground state. Four choices of the common scaling span a factor of 216 in $g$ with exactly this same Hessian. Their measured cubic vertices differ and recover each input coupling through the inverse above.

For a control beyond the quintic truncation, add $u s b^6+v b^6$ to the polynomial. These homogeneous controls illustrate sensitivity to extra operators. Their tensor structure in the full theory would require a separate derivation. At fixed $B$ and $T$ its mixed derivatives instead give
$$
 u=\frac{bT-3B}{12b^5},\qquad g=\frac{5B-bT}{8b^3}.
$$
The stationary spatial equation fixes $s$. The timelike stationarity and the measured $S_{bb}$ fix $h,v$ for any chosen $b\ne0$. Taking $B=4$, $T=6$ and $S_{bb}=1$ produces the following exact controls. Each row has the same full two-coordinate Hessian and the same mixed cubic vertex.

| Timelike mean $b$ | Mixed quintic $g$ | $BU/T^2$ |
|---:|---:|---:|
| 1 | $7/4$ | $-2$ |
| 2 | $1/8$ | $2/3$ |
| 3 | $1/108$ | $22/27$ |

The largest and smallest quintic couplings differ by a factor of 189. Measuring $U$ distinguishes these examples. Agreement with the pure-quintic ratio at one point would still be a necessary consistency check for that truncation. To avoid using the inverse formula to generate its own evidence, the replay reconstructs each derivative by interpolation of sampled action values. [Exact replay](../verification/results/gft-quintic-response.json) · [Program](../verification/python/gft_quintic_response.py)

### What the published perturbations can constrain

The 2024 perturbation calculation makes the negligible-interaction assumption explicitly in its derivation and Assumption DS4. The two causal sectors can still correlate through the chosen entangled state. At fixed state, kinetic data and clock, the retained equations contain neither quintic coupling. Varying a dropped coupling gives zero response within this truncation. A coupling-dependent state, an independently justified map to a physical observable, or interaction corrections would change that statement. The calculation therefore supplies no measurement of the normalized $B,T,U$ required here. The 2025 interacting calculation supplies an action and correlations under mean-field assumptions. Its parameters specify a phase analysis and have yet to be matched to such a measured triple. [Published perturbation calculation](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.109.066021) · [Published interacting model](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

The next physical test is to compute or constrain this triple for the same normalized group-field mode and clock, including the higher operators generated at that scale. Only after controlling those terms can the inferred coupling enter a cosmological scale prediction. No acceleration data enter the inversion. The source comparison, exact checks and conclusion in this chapter are independent of the null-cone preprint.

---

## Choosing experiments that distinguish dark-energy models

*Prospective discrimination and a three-dimensional replay.* [Source chapter](../verification/EXPERIMENT-DESIGN.md) · SHA-256 `87bd4d0012cac4cbb0e0cb4af4bd1d2efd6677b3c703be6e0db8d4a42172f435`.

A useful experiment can give different outcomes under competing explanations. We ask two questions with different physical inputs. Which feasible distance or growth measurement best separates two specified expansion histories? Which microscopic response distinguishes couplings that give identical two-point fluctuations? Both questions admit a numerical answer within a stated model and noise convention. The absolute cosmological constant still requires a physically normalized six-point interaction. [Cosmological survey design](https://doi.org/10.1103/PhysRevD.71.083517) · [Bayesian model-selection forecasts](https://academic.oup.com/mnras/article/378/3/819/1051543) · [Six-point matching](../verification/GFT-SEXTIC-MATCHING.md)

### Predict before measuring

For each candidate, specify a probability distribution for an observable, its independently fixed inputs and the conditions that would count against it. Keep a hypothesis with a free physical prediction on the list and record the missing input. A model with no probability law for that observable cannot receive a numerical forecast score. Freeze the observable, comparison, assumptions and decision rule before opening a reserved dataset. After the measurement, check whether all candidates fail on absolute goodness of fit, revisit calibration uncertainties, and seek an independent reproduction. A precise measurement can reject every model under consideration.

The first implementation reads existing CAMB predictions for constant dark energy and a canonical scalar with the octic background. Five public distance calibrations define five distinct scenarios. Each uses the published luminous red galaxy (LRG) and quasar (QSO) survey covariance matrices as noise templates for a hypothetical independent repeat. The program uses marginal covariance blocks for distances or growth and the complete within-sample covariance for their joint measurement. It takes no measured growth central value or observed goodness of fit as an input to its utility. It keeps the two samples separate because the calculation has no joint cross-sample covariance. These fixed model forecasts condition on fitted parameters. Parameter distributions, survey costs and a new observational likelihood would be needed to optimize an actual observing program. [eBOSS consensus cosmology](https://doi.org/10.1103/PhysRevD.103.083533) · [Public predictions and covariances](../verification/results/gft-stabilized-growth.json)

The separation of two Gaussian predictions with means $\mu_0,\mu_1$ and a common covariance $C$ is
$$
d^2=(\mu_1-\mu_0)^\mathsf{T} C^{-1}(\mu_1-\mu_0).
$$
The expected information gain is the mutual information between the chosen model label and a future outcome, in bits. The algorithm integrates the logarithm of the posterior-to-prior probability ratio over outcomes drawn under each model and averages over model priors. Equal prior odds give one bit of initial uncertainty and probability $\Phi(d/2)$ of classifying the two fixed models correctly in a fresh draw. This probability measures prospective discrimination. It gives neither model a posterior probability on the real sky.

### Where an observation buys information

With equal costs and equal model priors, the joint luminous red galaxy measurement ranks first in each of the five scenarios among the six tested designs. In the recalibrated DES scenario the output is

| Design | Separation $d$ | Expected bits | Correct choice |
|---|---:|---:|---:|
| LRG distances | 0.350 | 0.0218 | 57.0% |
| LRG growth | 0.404 | 0.0288 | 58.0% |
| LRG joint | 0.646 | 0.0716 | 62.7% |
| QSO distances | 0.079 | 0.0011 | 51.6% |
| QSO growth | 0.157 | 0.0044 | 53.1% |
| QSO joint | 0.220 | 0.0087 | 54.4% |

The incremental growth information after the LRG distances is 0.0498 bits. It uses the full cross-covariance. Across calibrations the LRG joint utility spans 0.0021–0.1803 bits. In the recalibrated DES example even this design selects the correct fixed forecast in only 62.7% of draws. Uniform standard errors would have to reach 0.252 times the published errors to reach 90%, under the same correlations and exact fixed predictions. Relative costs can change the choice. In this example a joint experiment costing over 2.48 times the growth-only experiment loses to growth alone per unit cost when other assumptions are held fixed. Identical forecasts give zero information at every noise level. [Experiment-design replay](../verification/results/experiment-design.json) · [Program](../verification/python/experiment_design.py)

### Which theory calculation comes first

We independently applied the same decision principle to six distinct homogeneous parameter points from the paper's microscopic controls. All six have identical two-point responses. Adding the mixed three-point response separates four classes and leaves a factor of 189 between the extreme couplings within the unresolved class. Adding the four-point response to the two-point data separates all six in this exact, noiseless set. Its information is $\log_2 6$ bits with equal weight per parameter point. No physical observing cost or measurement noise was assigned to these microscopic responses. This finite example supplies no new value of the cosmological constant. The theoretical priority is to derive an independently normalized physical six-point response and test its stability when the cutoff is removed. A separate observable prediction can advance even while that scale is open. [Exact controls](../verification/GFT-QUINTIC-RESPONSE.md) · [Published interaction model](https://doi.org/10.1103/PhysRevD.111.026014)

### Three-dimensional replay of Figure 1

The two expanding solutions share an initial Hubble rate, scale and arrangement of comoving tracers. Figure 1 fixes the illustrative normalized curvature terms at 0.20 and 0.40. We integrate $\mathrm{d}\ln a/\mathrm{d}(H_i t)=H/H_i$ from the same initial slice and draw each tracer at its physical position $a(t)\mathbf{x}$. At two initial Hubble times the tracer separations reach 2.839 and 3.861 times their initial values. The instantaneous Hubble rates are 0.449 and 0.633 times the initial rate. An independent proper-time quadrature checks the evolution. The same camera, time, seeded comoving coordinates and spatial ruler are used in both views.

These are homogeneous solutions in model units. The dots are tracers of the expansion. Galaxy formation and an observational galaxy distribution would require different physical inputs. Three.js draws 65,536 tracers per WebGL2 view or 1,536 per view in the software projection. Both rendering paths consume exactly the same numerical trajectory. The browser demo embeds its engine and needs no network once it is saved. Interactive 3D simulation (`public/condensate-expansion-3d.html`; `scripts/fetch_data.py films`) · [Paper equation and figure](../whitepaper/figures/neutral_sextic_matching.py) · [Trajectory generator](../verification/python/condensate_expansion_3d.py)


## What released distances can predict about a missing redshift

The constant-density background and the positive octic hypothesis each predict a relation between expansion and redshift. A model can improve a fit by spending an extra parameter. A prediction for an omitted slice asks a different question. We use the 13 DESI DR2 baryon acoustic oscillation (BAO) distance ratios and their released Gaussian covariance, divided into seven effective redshifts. All seven redshifts had previously entered the research program. This exercise therefore measures retrospective predictive performance. Independent future observations remain available for a prospective test. [DESI Collaboration, Physical Review D 112, 083515 (2025)](https://doi.org/10.1103/tr6y-kpc6)

### Distances without an absolute ruler calibration

For the positive octic background write $a=(1+z)^{-1}$ and $E=H/H_0$. Flatness and separate matter conservation give

$$
E^2(a)=\Omega_m a^{-3}+\Omega_r a^{-4}
+(1-\Omega_m-\Omega_r)\{1+\beta(1-a^3)\}.
$$

Here $\beta$ is the past increase in dark density relative to its present value. The earlier paper parameter is $f=\beta/(1+\beta)$. Constant density follows at $\beta=0$. We keep $\Omega_r/\Omega_m=4.18\times 10^{-5}/0.1430$. For a sound horizon $r_d$, the dimensionless acoustic scale $s=c/(H_0r_d)$ multiplies every distance prediction. The radial distance is $D_H/r_d=s/E(z)$, the transverse distance is $D_M/r_d=s\int_0^z dz'/E(z')$, and the isotropic distance is $D_V/r_d=[z(D_H/r_d)(D_M/r_d)^2]^{1/3}$. This likelihood alone cannot separate $H_0$ from $r_d$.

We integrate the common multiplicative scale analytically with a proper uniform prior on $[23,39]$. Numerical quadrature marginalizes a uniform matter fraction on $[0.16,0.48]$ and a uniform octic amplitude on $[0,b]$. The benchmark is $b=0.50$, with $0.25$ and $1.00$ as prior sensitivity tests. These priors define a geometric benchmark. A microscopic prior would require a physical measure for the underlying coupling.

### Seven conditional predictions

For each model $M$ and each redshift block $g$, the predictive score is $\log p(y_g\mid y_{-g},M)=\log p(y\mid M)-\log p(y_{-g}\mid M)$. Each evidence integrates its normalized Gaussian likelihood under the same priors, using the full covariance or its corresponding training submatrix. The conditional mean also accounts for cross-block measurement correlations. The displayed predictive standard deviation includes parameter variation and conditional observational noise. The overlapping training samples make the sum a cross-validation score. It has no interpretation as a log Bayes factor between the full-data models. [Geisser and Eddy, JASA 74, 153–160 (1979)](https://doi.org/10.1080/01621459.1979.10481632)

At the benchmark, the summed octic-minus-constant log score is **+0.451**. The largest positive contributions come from $z=0.510$ and $0.706$. The $z=0.934$ and $2.330$ slices favor constant density. Different redshift ranges therefore pull in different directions, and a free evolution amplitude makes the result sensitive to the range given to it.

| Maximum amplitude $b$ | Sum of octic minus constant log scores |
|---:|---:|
| 0.25 | +0.690 |
| 0.50 | +0.451 |
| 1.00 | -0.771 |

Changing the integration order moved every quoted score and the total by at most 1.9e-05. An independent direct quadrature recovers the predictive Gaussian density and moments on a control with nonzero cross-block covariance. At matched densities and acoustic scale, the dimensionless prediction reproduces the original physically calibrated distance code. [Calculation and complete covariance](../verification/results/survey-prediction.json)

### A growth measurement that could distinguish the histories

A prospective observable is $R(z)=[f(z)D(z)]/[f(0.10)D(0.10)]$, with $D$ the matter growing mode and $f=d\ln D/d\ln a$. This is also the ratio of $f\sigma_8$ at the two redshifts when the growth is scale independent. The unknown present fluctuation amplitude cancels. We assume general relativity, conserved pressureless matter and smooth dark energy on subhorizon scales. The gravitational field equations of the proposed microscopic interaction have yet to establish that completion. The forecast consumes no measured growth central values. [Hamilton, MNRAS 322, 419 (2001)](https://academic.oup.com/mnras/article/322/2/419/963632) · [eBOSS Collaboration, Physical Review D 103, 083533 (2021)](https://doi.org/10.1103/PhysRevD.103.083533)

We evolve the growing mode across each BAO-weighted parameter distribution and convolve the predicted log ratio with hypothetical independent Gaussian error of 0.01 or 0.02. Equal prior probabilities for the two models give at most one bit of expected information. We evaluate the Jensen–Shannon divergence of the two full posterior predictive mixtures. The scanned redshifts are 0.35, 0.50, 0.80, 1.10, 1.50 and 2.00. At both assumed precisions, $z=0.35$ ranks first for all three priors. At the benchmark its mean ratio is 1.0671 for constant density and 1.0456 for the octic hypothesis. The expected discrimination is 0.350 bit at 1% and 0.146 bit at 2%. These values condition on an independent ratio measurement, including its reference-bin uncertainty. An observing proposal must establish the attainable joint covariance and account for shared modes and sample selection. New interactions that alter the perturbation law can change the ranking.

An existing low-redshift pair illustrates the precision requirement. The 6dF Galaxy Survey gives $f\sigma_8=0.423\pm 0.055$ at $z=0.067$. The BOSS/eBOSS consensus gives $f\sigma_8=0.4974\pm 0.0451$ at $z=0.38$. For these two published errors, first-order propagation gives an uncertainty of 15.9% in their log ratio if their correlation is zero. Even at correlation $+1$ the uncertainty is 3.9%. Their effective redshifts differ from the proposed pair. This precision check uses these two releases only, without a joint likelihood or a covariance assumption for model selection. [6dFGS low-redshift growth measurement](https://academic.oup.com/mnras/article/423/4/3430/1747727) · [BOSS/eBOSS consensus](https://doi.org/10.1103/PhysRevD.103.083533) · [Precision calculation](../verification/results/public-growth-precision.json)

The largest change between the two integration resolutions was 1.2e-08 bit. Varying the growing-mode start from $z=29$ to $69$ moved the log ratio by at most 7.5e-06 across three control points. The independent matter-plus-vacuum growing-mode integral agrees within 4.5e-09 in log ratio when the radiation contribution is removed. [Forecast values](../verification/results/survey-growth-forecast.json)

![Conditional distance scores by withheld slice and prospective information from independent growth ratios](figures/survey-prediction.png)

**Distance prediction and growth forecast.** Panel A shows the contribution of each omitted public DESI redshift slice to the distance score for $b=0.50$. Panel B shows expected information under a hypothetical independent growth-ratio measurement with the stated precision. The forecast supplies a target for validation. The absolute acceleration scale and its microscopic cause remain open.

### A second growth redshift tests an ambiguity

The growth forecast assumes general relativity with smooth dark energy. To test how much of the prediction follows from that assumption, keep the constant-density expansion rate and change only the effective gravitational strength in the linear dust equation. Write $x=\ln a$, $D'=dD/dx$ and $\mu(a)=1+\gamma a^3$. Then

$$
D''+[2+d\ln H/dx]D'-\tfrac32\mu(a)\Omega_m(a)D=0.
$$

This is a phenomenological response with no action, lensing law or external gravity constraints assigned. The BAO distance likelihood and its posterior over background parameters stay fixed. We solve for one $\gamma$ in $[-0.5,0.5]$ that matches the octic hypothesis’s posterior mean of $R(0.35)$ computed under general relativity. For $b=0.50$, $\gamma=0.2329$ reproduces the octic mean of 1.0456. The two means can agree at that redshift even though the underlying expansion and growth laws differ. Agreement of full predictive distributions is a separate test.

Among the six redshifts examined, the largest remaining absolute log difference of the two means occurs at $z=2.00$. The growth ratios there, both relative to $z=0.10$, are 0.7126 for the matched effective-gravity response and 0.7502 for the octic background in general relativity. The absolute log gap is 0.0515. The same redshift ranks highest for the other two octic priors. This identifies a complementary target in this family. A forecast of actual joint discriminating power needs the two-bin covariance, uncertainties in the effective response, and gravitational-lensing constraints. [Response results](../verification/results/growth-response.json)

A separate nine-point check compares the smooth-fluid growth solver with the paper’s CAMB Boltzmann solver at $z=0.35$ and $0.10$. It spans three matter fractions and three octic amplitudes, with a 0.06 eV neutrino in CAMB. The largest relative change in the ratio is 0.037%. Numerical agreement under these assumptions leaves the uncertainty in the perturbation law intact. [Boltzmann controls](../verification/results/survey-camb-controls.json)

### How much of the signal comes from the assumed law of gravity?

A model can fit an integrated distance and still mispredict how quickly matter clusters. We asked the converse question. Can a constant-density expansion history imitate the Octic growth signal while preserving its own fit to distances? We registered the calibrations, redshift targets, admissibility bands and decision rule before fitting. The data entering the two background posteriors are the same thirteen published DESI DR2 BAO distances and their joint covariance used above. The new clustering calculation uses the public SDSS-IV DR16 catalogues. The reserved survey holdouts retain their original status. [Registered protocol](../verification/SAME-NOTE-PROTOCOL.md)

Write $\Omega_{m,i}(a)$ for the matter fraction at epoch $a$, $h_i=d\ln H_i/d\ln a$ and $f_A=D_A'/D_A$, with primes denoting derivatives with respect to $\ln a$. Model A is the effective Octic background with GR, conserved dust and smooth dark energy. Model B has constant dark density and a scale-independent source multiplier $\mu$ in the linear dust equation. For any fixed pair sharing the same matter fraction today and initial growing mode at $z=49$, substitution of $D_A$ into B's equation gives

$$\mu_{\rm req}(a)=\big[\Omega_{m,A}(a)+\tfrac23(h_B-h_A)f_A(a)\big]/\Omega_{m,B}(a).$$

With this response, $D_A$ solves B's equation. Uniqueness of the linear initial-value problem implies equality of the growth histories, their ratios and any common redshift projection. This construction fixes the source of matter growth only. It supplies neither a covariant action nor a law for light deflection. It also leaves the geometries distinct. The general degeneracy has precedents. Our contribution here is the size and cost of the degeneracy for the Octic forecast and these survey windows. [Kunz and Sapone, Phys. Rev. Lett. 98, 121301 (2007)](https://doi.org/10.1103/PhysRevLett.98.121301)

We first gave B two coefficients, $\mu=1+c_2a^2+c_3a^3$, and fitted its BAO-conditioned mean $R$ to A's mean at $z=0.35$ and $0.80$. The redshift-two target and the catalogue projections were excluded from the fit. The solution is $c_2=-0.9749$, $c_3=1.3017$. The following are **forecast means**. The two backgrounds have separately normalized posteriors. The comparison of coefficient counts is a sensitivity experiment with tuned central values, without a new Bayesian evidence assignment to either gravity response.

| Response on constant-density background | Mean $R(2)$ | $100\ln(\bar R_A/\bar R_B)$ at $z=2$ | Galaxy window | Quasar window |
|---|---:|---:|---:|---:|
| GR | 0.74660 | +0.48 | −1.75 | −0.27 |
| One coefficient | 0.71255 | +5.15 | +1.62 | +4.08 |
| Two coefficients | 0.75857 | −1.11 | +0.03 | −0.56 |

A gives $R(2)=0.75018$ (central 95% model interval 0.7234–0.7775). With two coefficients the forecast reverses order. The registered collapse threshold, a log gap below 0.01 and below one fifth of its former size, is passed separately by both catalogue projections. The point at $z=2$ misses the collapse threshold and also falls below our material-separation threshold of 0.03. The required $\mu$ spans 0.9190–1.3268. It exceeds the tight range 0.75–1.25 and fits the stress range 0.5–1.5. Thus the smaller gap comes at a measurable cost in the assumed freedom of gravity. A post-registration sensitivity calculation fixing $\mu(1)=1.25$ and refitting only the low anchor gives $R(2)=0.72029$. An independent fixed-step solver using $a$ as its time coordinate recovers the primary posterior means within $2.4\times10^{-7}$ fractionally. [Full experiment](../verification/results/same-note-growth.json) · [Independent controls](../verification/results/same-note-controls.json)

![Observed DR16 pair-redshift distributions and changes in the projected growth forecast](figures/same-note.png)

**Survey weighting and the gravity test.** The upper panel gives the empirical distribution of pair-midpoint redshifts after targeting and completeness corrections. The lower panel compares log gaps of posterior means. The shaded interval extends to one log-percent on either side of zero. The second, relative part of the registered collapse rule is evaluated in the table above.

The weighting calculation counts **253,108,558 distinct within-cap pairs** in four released catalogues at fiducial comoving separations 50–150 $h^{-1}$ Mpc. For the merged LRG+CMASS catalogue we used its official combined systematic weight times the FKP weight. For quasars we multiplied the four released weight factors. Normalized pair weights in redshift bins of width 0.01 give an empirical radial projection. These are observed-object weights for our chosen separation band. The full anisotropic survey response additionally involves random catalogues, angular masks, bias, window mixing and Alcock–Paczynski remapping. The published effective growth measurements are $0.4730\pm0.0443$ at $z=0.698$ and $0.4620\pm0.0449$ at $z=1.48$. Neither directly measures $R(2)$. [SDSS data release](https://www.sdss4.org/dr16/spectro/lss/) · [Ross et al., MNRAS 498, 2354 (2020)](https://academic.oup.com/mnras/article/498/2/2354/5900562) · [Gil-Marín et al., MNRAS 498, 2492 (2020)](https://doi.org/10.1093/mnras/staa2455) · [Neveux et al., MNRAS 499, 210 (2020)](https://academic.oup.com/mnras/article/499/1/210/5904764)

The observed log quasar-to-galaxy growth ratio is −0.0235. Its first-order error is $\sqrt{u^2+v^2-2\rho uv}$, with $u,v$ the fractional marginal errors. At cross-tracer correlations −0.5, 0 and +0.5, the log errors are 0.165, 0.135 and 0.096, respectively. These correlations are sensitivity choices. We have not measured a cross-tracer covariance from mocks. Common multiplicative calibration cancels at 0%, 2% and 5%. A 1% differential change shifts the log ratio by 0.0100, larger than the difference of 0.00594 between the A and two-coefficient forecasts for the mean log ratio. No detection significance follows from this comparison. [Window weights and sample hashes](../verification/results/same-note-windows.json)

A second exploratory calculation asks how much geometric information buys with the existing measurements. We projected the full published distance–growth covariance for each tracer onto three dimensionless quantities: the log transverse-to-radial distance ratio at $z=0.698$ and $1.48$, and the log quasar-to-galaxy growth ratio. The SDSS collaboration estimated the expected correlation of galaxies with quasars in their overlapping volume below 0.1 and used a zero cross-tracer block. We follow that approximation here and retain the within-tracer correlations. The three observed values are −0.11364, 0.82569 and −0.02354. For A versus the two-coefficient rival, the two predicted mean vectors lie **0.044 measurement standard errors** apart using growth alone, **0.303** using geometry alone and **0.304** using the joint covariance. The corresponding joint distance for the one-coefficient rival is 0.420. These are distances between forecast means measured in the survey error metric. No discovery significance or independent likelihood product is implied. Two hundred thousand Gaussian draws through the nonlinear compression gave marginal log errors 0.0324, 0.0432 and 0.1365, close to the Jacobian result 0.0324, 0.0432 and 0.1350. [SDSS consensus methodology](https://doi.org/10.1103/PhysRevD.103.083533) · [Joint covariance and forecasts](../verification/results/same-note-joint.json)

In nine fixed-parameter examples, integrating B independently with the reconstructed source reproduces A's growth velocity to a maximum relative error of $2.4\times10^{-8}$. In an exploratory Octic posterior integration, approximately 35% of its weight admits an exact paired match inside the tight band, and approximately 90% inside the wider band. These fractions depend on the stated priors and weight only A's background likelihood. They are neither relative model probabilities nor equalities of separately fitted posterior distributions. The calculation explains the loss of discrimination: changing the source term can compensate for changing the background friction in the growth equation.

An independent measurement of $R(2)=0.690\pm0.010$, for example, falls below the 95% predictive range of 0.717–0.784 for this Octic-plus-GR fit. It would challenge that specified fit. A complementary geometry test is the radial-to-transverse distortion $F_{\rm AP}=D_MH/c$. At $z=0.80$ the forecast means are 1.0255 (A) and 1.0176 (B), with respective 95% intervals 1.0150–1.0350 and 1.0090–1.0266. At $z=1.48$ the means are 2.3130 and 2.3175 and their intervals again overlap. Changing the linear force law alone cannot move this geometric observable in either fixed background. These BAO-conditioned forecasts need an independent geometry measurement or a joint model of lensing and clustering. The present calculation takes the absolute acceleration scale as an input. A microscopic derivation of that scale and an independently derived perturbation law remain the physical tests of the hypothesis.

The interactive film (`public/cosmic-flight.html`; `scripts/fetch_data.py films`) opens with the JWST/MIRI photograph of M74 and the founder’s words, follows the homogeneous model and the DESI acoustic ruler, and follows a prospective growth test through its dependence on gravity. It shows the uncertainty and source attached to each survey distance. [Opening image and credit](https://esawebb.org/images/potm2208a/)

The [prospective two-redshift protocol](../verification/GROWTH-VALIDATION-PROTOCOL.md) gives a contrast that cancels the common low-redshift normalization and identifies the joint covariance required for a prospective test.

## A gravity law that ties galaxy motions to light

Two backgrounds fit the released acoustic distances. An adjustable force law can make their predicted growth rates coincide at selected epochs. An action imposes a further condition. The same additional degree of freedom must govern the motion of matter and the deflection of light. We test whether that condition makes the Octic hypothesis distinguishable from a constant-density background. The criteria for the comparison, the calibration redshift and scale, and the range of gravity amplitudes were [registered before the fit](../verification/GRAVITY-BENCH-PROTOCOL.md).

### A sign test for identical growth histories

Model A is the effective Octic background with smooth dark energy in general relativity. Write $m=\Omega_{m0}$, $r=\Omega_{r0}$, $d=1-m-r$, $x=\ln a$, $X=H^2/H_0^2$ and $h=d\ln H/dx$. The reference expansion has $X_B=ma^{-3}+ra^{-4}+d$. Octic adds $\delta X=d\beta(1-a^3)$ with $0\leq\beta\leq0.5$. For growing-mode dust perturbations of amplitude $D$, let $f=D'/D$, with a prime denoting $d/dx$. Subtracting the two linear growth equations gives the source a rival with the same $m$ would require to reproduce $D_A(x)$ throughout the interval,

$$
\mu_{\mathrm{req}}(a)=
\frac{\Omega_{m,A}(a)+2(h_B-h_A)f_A/3}{\Omega_{m,B}(a)}.
$$

At $a=1/3$, $X_A>X_B$ for $\beta>0$, and $h_B-h_A=d\beta[(1-a^3)h_B+3a^3/2]/X_A< 0$ over the specified matter range. Since $f_A>0$, both terms drive $\mu_{\mathrm{req}}$ below unity. Across the distance posterior its mean is 0.9634, with a central 95% interval of 0.9381–0.9963.

For the rival, use the minimally coupled metric action $\mathcal F(R)$ and choose its regular, high-curvature solution to reproduce $X_B$. Write $F=d\mathcal F/dR=1+u$. Including background radiation gives $u''+(h_B-1)u'+2h_Bu=0$ and $R/H_0^2=3ma^{-3}+12d$. The regular mode starts as $u\propto a^4$ in radiation domination. Its amplitude is fixed by $F(1)=1+f_{R0}$. For linear subhorizon modes use $Q=k^2(dF/dR)/(a^2F)$ in units with $c=1$. Matter responds to $\mu$ and light to the Weyl response $\Sigma$,

$$
\mu=\frac{1+4Q}{F(1+3Q)},\qquad
\frac{\Phi}{\Psi}=\frac{1+2Q}{1+4Q},\qquad
\Sigma=\frac{\mu}{2}\left(1+\frac{\Phi}{\Psi}\right)=\frac{1}{F}.
$$

The high-curvature normalization $F\to1$ and $dF/dR>0$ imply $0< F\leq1$ on the stable branch studied here. Hence $\mu\geq1$ at every wavelength in the quasistatic limit. Its sign relative to unity at $z=2$ precludes copying the entire positive-$\beta$ Octic growing-mode history at equal matter density. The $\beta=0$ general-relativistic boundary is shared. The proof concerns equality of functions. A finite set of noisy growth observations can agree with both. [Designer backgrounds](https://doi.org/10.1103/PhysRevD.75.044004) · [Linear response in modified gravity](https://doi.org/10.1103/PhysRevD.76.023514)

### One calibration and a prediction across scales

We condition the two background ensembles separately on the archived distance likelihood. We then match their posterior means of $R_k(z)=D'_k(z)/D'_k(0.10)$ at $z=0.35$, $k=0.08\,h\,\mathrm{Mpc}^{-1}$. This anchor is itself a prediction. Within the registered primary range there is one matching amplitude, $f_{R0}=-8.098\times10^{-6}$. Extending the search to $|f_{R0}|=0.01$ yields the same root. A cap of $10^{-6}$ leaves a minimum absolute anchor residual of 0.01691. These amplitude ranges define model sensitivities. Local screening and independent cosmological bounds would require a separate fit.

At the pivot, the matched means at $z=2$ are 0.75018 for A and 0.70840 for B. Their absolute log gap of 0.05730 exceeds the registered 0.03 threshold. The central 95% parameter intervals, 0.7234–0.7775 and 0.6827–0.7346, overlap. Projection over the earlier SDSS pair-redshift windows gives 1.02901 against 1.00926 for the luminous red galaxies and 0.86462 against 0.82544 for quasars. These fixed-wavenumber predictions cannot be substituted for a scale-averaged redshift-space measurement.

The more selective prediction is their scale dependence. Define $T=R_{0.10}(2)/R_{0.03}(2)$ with wavenumbers in $h\,\mathrm{Mpc}^{-1}$. A gives unity throughout this pressureless, scale-independent treatment. For B the paired mean is 0.94233 and its central 95% interval is 0.94112–0.94358. Each draw uses the same background at both wavelengths. This narrow interval conditions on the specified action and on exact tuning to the anchor. At the $10^{-6}$ cap the mean is 0.98756 and the anchor already misses. A measurement concentrated near 1.00 with an uncertainty of 0.01 could challenge the tuned completion. A result near 0.94 at the same precision could challenge the stated Octic growth law. Neither forecast is an observation. Extracting $T$ requires joint velocity estimates at both scales and epochs, their covariance, survey windows, tracer and velocity bias, nonlinear evolution, and the scale dependence from massive neutrinos.

![Scale-resolved velocity growth in the two model universes and ACT lensing compared with BOSS galaxy velocities](figures/gravity-bench.png)

**Figure.** Left, the distance-conditioned central 95% intervals at fixed gravity amplitude. The lines mark means. Right, black marks show the published 68.27% observational intervals. Coloured marks show the means and central 95% background-parameter intervals at the effective redshift and pivot wavenumber. Their lengths represent different uncertainties.

### What the sky currently contributes

For minimally coupled matter the linear lensing–velocity statistic is $E_G=\Omega_{m0}\Sigma/f$. The ACT DR6 and BOSS measurement combines the microwave-lensing–galaxy cross-spectrum with galaxy clustering and redshift-space distortions. Wenzl et al. report $0.31^{+0.06}_{-0.05}$ at $z=0.555$ (CMASS) and $0.49^{+0.14}_{-0.11}$ at $z=0.316$ (LOWZ). The estimator reweights cross-correlation galaxies so that velocities and lensing sample a common redshift. The authors account for cross/auto covariance, including 400 simulations, and the asymmetric distribution of the ratio. Their estimated systematic budgets are 3% and 4%. We use the ACT-only lensing result to avoid duplicating the BOSS galaxies in an additional Planck comparison. [ACT and BOSS measurements, method and covariance](https://doi.org/10.1103/PhysRevD.111.043535) · [Estimator derivation](https://doi.org/10.1103/PhysRevD.109.083540)

At the pivot the effective-redshift means are 0.4205 (A) and 0.3818 (B) for CMASS. Both exceed the upper endpoint, 0.37, of the reported 68% data interval. For LOWZ the means are 0.4742 and 0.4276, both within the reported interval. The CMASS central value is closer to B. The model differences are smaller than the published one-sided statistical errors. Overlapping tracers, the survey's scale compression and its nonsymmetric likelihood preclude assigning model odds from these two numbers.

We reconstructed the radial matching kernel from 1,138,964 galaxies in the four released BOSS DR12 catalogues. Applying the published catalogue weights in redshift bins of width 0.005 gives effective redshifts of 0.5545 and 0.3158. For CMASS, 5 angular bands place at least 95% of this radial and multipole weight in the tested linear interval. Across those bands the model means span 0.4204–0.4218 for A and 0.3814–0.3883 for B. No LOWZ angular band meets the 95% support criterion. The best-supported band reaches 93.6%. We omit a band prediction for this sample. We use the galaxy auto-spectrum kernel with its radial Jacobian in the 2024 estimator paper (Eq. 23). Using the cross-kernel as printed in the 2025 summary gives 0.5518 and 0.3126. These are averages of the local statistic under the reconstructed radial kernel. The experiment does not reproduce the angular mask coupling, magnification correction, angular power-spectrum ratios or the scale response of the survey’s velocity fit. The observational comparison is descriptive. [SDSS DR12 source catalogues](https://data.sdss.org/sas/dr12/boss/lss/)

The reconstruction of the action satisfies the background Friedmann equation. The independent scale-factor solver agrees with the log-scale-factor solver to $1.4\times10^{-9}$ in the checked normalized growth and lensing observables. Changing the growth starting epoch from $a=0.02$ to $0.01$ changes the checked ratios by at most $2.6\times10^{-6}$. The field derivative and scalaron mass squared are positive at the sampled nonzero amplitudes. The matched action fixes relative growth and lensing given the expansion, while the absolute acceleration scale enters through $H_0$ and the stipulated constant-density background. The origin of that scale remains open. [Numerical predictions](../verification/results/gravity-bench.json) · [Independent controls](../verification/results/gravity-controls.json) · [Survey projection](../verification/results/gravity-lensing.json)

## Can light break the velocity degeneracy?

The previous chapter gave a two-wavelength prediction. After calibration, a stable designer metric gravity law on a constant-density background gives stronger late growth on short scales than on long ones. Smooth Octic dark energy in general relativity gives the same relative growth at both wavelengths in the linear dust limit. The difference is 5.77% in matter velocity at redshift two. Galaxies supply the observed velocities. This chapter asks what survives the change of tracer. We registered the [velocity experiment](../verification/VELOCITY-SPECTRUM-PROTOCOL.md) before opening the new survey vectors or running the neutrino calculation. Two subsequent registrations specify a [velocity-independent light test](../verification/LENSING-SCALE-ADDENDUM.md) and its [projection into ACT lensing](../verification/LENSING-PROJECTION-PROTOCOL.md).

### An explicit ambiguity in galaxy velocities

Let $V(k,z)$ denote the growing-mode matter velocity-divergence amplitude, with its sign chosen positive for growth. Write $y(k)=\ln[V(k,z_h)/V(k,z_l)]$ and $\ln T=y(k_s)-y(k_l)$, where $k_l=0.03$ and $k_s=0.10$ in $h\,{\rm Mpc}^{-1}$. Our A and B templates use their respective acoustic-distance posteriors. Model A is the smooth Octic hypothesis in general relativity. Model B has constant background dark density and $f_{R0}=-8.10\times10^{-6}$. The gravity amplitude and the normalization epoch were fixed in the preceding experiment. The statistic here takes a ratio of posterior-mean growth histories. Taking the mean of the within-draw ratios changes $T$ by $0.000011$.

A deterministic linear tracer with velocity response $b_v(k,z)$ measures $b_v V$. Its high-to-low log ratio adds $\Delta\ln b_v(k)$ to $y(k)$. A rescaling $V\mapsto V e^{g}$ accompanied by $b_v\mapsto b_v e^{-g}$ leaves the tracer velocity unchanged at every $k$ and $z$. The ambiguity persists when the measurement is averaged over a linear window. Multiple tracers with unconstrained responses share the same freedom. Independent calibration or a physical restriction on the common response supplies information that tracer velocities alone cannot provide. Halo simulations identify sampling effects as a systematic in velocity-divergence spectra. The differential response of the particular galaxy and quasar tracers used here remains unmeasured. [Jennings, Baugh & Hatt, MNRAS 446, 793 (2015)](https://doi.org/10.1093/mnras/stu2043)

For $z_l=0.10$ and $z_h=2$, $T_B=0.94232$ and $T_A=1$. A differential response $\Delta\ln b_v=c_2 k^2$ with $c_2=+6.528\,({\rm Mpc}/h)^2$ on B gives $T_{\rm tracer}=1$ exactly. With $b_{v,h}/b_{v,l}=1+c_2 k^2$, the corresponding coefficient is $+6.767\,({\rm Mpc}/h)^2$. The first coefficient with opposite sign on A can imitate B. An external prior contributing at most 1% to $T$ requires uncertainty in the differential $c_2$ below $1.093\,({\rm Mpc}/h)^2$. These coefficients specify a counterexample and a calibration target.

At $k_m=0.06$ use the curvature statistic

$$
I_3 = y(k_m)-(1-w)y(k_l)-wy(k_s),\qquad
w=\frac{k_m^2-k_l^2}{k_s^2-k_l^2}=\frac{27}{91}.
$$

A constant and any $c_2 k^2$ in log velocity cancel identically. We obtain $I_{3,B}=-0.00645$ and $I_{3,A}=0$. The exponential differs from one by $-0.64\%$, retaining 10.9% of the original absolute log split. At the actual effective survey redshifts 0.096 and 1.52 the two-scale ratio is 0.94469 and the curvature is $-0.00650$. Weighting the distant galaxies by the archived quasar radial distribution gives 0.94644 and $-0.00644$. This is a sensitivity calculation with the available radial weights. Across the full 0.03–0.10 interval, fitting a constant and $k^2$ to B in log velocity leaves a maximum absolute residual of 0.00478. Adding $k^4$ lowers it to 0.00079. The three-point cancellation is exact for the specified leading nuisance. Higher derivatives remain identifiable only through further measurements or restrictions.

### What the measured galaxies resolve

The 6dFGS DR3 sample supplies the nearby epoch. The northern and southern eBOSS DR16 quasar samples supply the distant epoch. We use the authors’ unreconstructed, renormalized spectra, wide-angle matrices $M$, window matrices $W$, and mock covariances. Each spectrum averages ten fine bins with the measured mode counts. The forward map $WM$ transforms 1,200 even plane-parallel multipole values into 200 observed bins, including the odd intermediate wide-angle multipoles. We select the measured $\ell=0,2,4$ bins with effective $0.02\le k< 0.12$ after applying this map. The primary vector has 90 entries. The survey authors’ own loaders reproduce all populated multipoles and the ACT team’s loader reproduces its selected spectra, binning and covariance. The three disjoint samples are treated as covariance blocks. Each sample uses its own finite-mock Hartlap precision correction. [Beutler & McDonald, JCAP 11, 031 (2021), data and matrices](https://fbeutler.github.io/hub/deconv_paper.html)

In the linear plane-parallel relation, the velocity-squared term contributes in proportions $(1/5,4/7,8/35)$ to $(P_0,P_2,P_4)$. The density and density–velocity terms have zero $P_4$ before convolution. We vary these last two functions independently for each sample in bands of width $0.02\,h\,{\rm Mpc}^{-1}$, including leakage bands outside the fit. We allow a common velocity-spectrum shape, an independent amplitude at each epoch and a separate velocity $k^2$ response per epoch. The signal injection uses the calibrated high-to-low growth on the fitted band and a common low-redshift velocity spectrum. We use $h=0.676$, total $\Omega_m=0.31$, $\omega_b=0.0224$, $A_s=2.1\times10^{-9}$ and $n_s=0.965$ for the reference power. Nominal density biases of 1.5 for the nearby galaxies and 2.4 for quasars define the expansion point. This construction isolates a differential growth signal. A comparison of complete cosmological likelihoods would also vary distances, nonlinear evolution, stochastic power and tracer properties. [Okumura, Seljak & Desjacques, JCAP 11, 014 (2012)](https://doi.org/10.1088/1475-7516/2012/11/014)

Let $C=LL^T$ be the effective covariance, $d$ the windowed model difference, and $\Pi$ the projector perpendicular to the whitened nuisance derivatives. The expected separation is $D=\|\Pi L^{-1}d\|$. If $D>0$, the observed scalar score is the projection of $L^{-1}(\mathbf{p}_{\rm obs}-\mathbf{p}_A)$ onto $\Pi L^{-1}d/D$. Its expected values are 0 for A and $D$ for B, and its noise standard deviation is one. All operations act on the measured signed multipoles.

| Allowed uncertainty | Fitted nuisance rank | Expected separation $D$ |
|:--|--:|--:|
| Reference velocity channel, all templates fixed | 0 | 0.32055 |
| Independent density and density–velocity responses | 54 | 0.05340 |
| Common spectral shape, leakage and epoch amplitudes | 68 | 0.00625 |
| Independent velocity $k^2$ per epoch | 70 | 0.00258 |
| Additional velocity $k^4$ per epoch | 72 | 0.00043 |

The primary hardened score is $-1.614$. The expected scores 0 and $+0.00258$ differ by one part in 388 of the single-mode noise. The profiled quadratic residuals are 16.037 and 16.046 for 20 residual degrees of freedom. Their difference supplies no discrimination. Independent pivoted QR reproduces the projected difference to $6\times10^{-16}$ in whitened norm. The shorter and longer $k$ cuts give $D=0.00160$ and $0.00261$. Widening the density and cross bands to 0.04 gives $0.00319$. At width 0.01 the full nuisance design spans the data space at the tested numerical tolerance, leaving no independent direction. The distance between the hypotheses depends on which tracer freedoms can be calibrated.

We reconstructed the three published covariance blocks from 600 nearby COLA catalogues and 896 northern and 1,000 southern quasar EZmocks. Their fractional Frobenius discrepancies are below $5\times10^{-16}$. For an independent check of the noise conditional on these mock families, we split each set by realization identifier, re-estimated the covariance and the weights on one half, and measured the scatter on the disjoint half. Interchanging the halves gives standard deviations of 0.965 and 0.987. The estimated signal-to-noise separation remains near 0.0025 in both fits. These tests validate the noise scale of this compression under its covariance assumptions.

### Freely streaming particles and deflected light

We propagated the cold dark matter and baryon velocities separately in CAMB, combining their auto- and cross-spectra with their mass fractions. Total matter, baryon density, primordial spectrum and $H_0$ are fixed as the sum of neutrino masses varies. In representative Octic general relativity with $\beta=0.277$, the massless-subtracted changes in $\ln T$ at redshift two are $+0.00057$, $+0.00159$ and $+0.00389$ for 0.06, 0.12 and 0.30 eV. Their sign opposes the frozen rival's negative velocity split. Even the largest case stays below the registered 20% threshold for the original two-scale signal. For the smaller protected curvature the corresponding changes reach $+0.00090$. In the constant-density GR control an independent CLASS Newtonian-gauge integration agrees with CAMB to a maximum absolute log-contrast difference of 0.00032. Increasing the CAMB accuracy settings from 1.4 to 2.0 changes the tested contrasts by less than $1.6\times10^{-7}$. A finite difference of the cold-plus-baryon density growth agrees with the directly propagated velocity contrasts to 0.00011. Separate GR controls do not determine a joint massive-neutrino modified-gravity posterior. [CAMB transfer definitions](https://camb.readthedocs.io/en/latest/transfer_variables.html) · [CLASS, Blas, Lesgourgues & Tram (2011)](https://doi.org/10.1088/1475-7516/2011/07/034)

Light responds to the Weyl potential $\Phi_W=(\Phi+\Psi)/2$. In the stable designer family the linear lensing coupling is $\Sigma=1/F$. Thus $k^2\Phi_W$ is proportional to $\Omega_m D/(aF)$ at fixed primordial normalization. Form a high-to-low ratio at each wavelength, then divide the short-wavelength result by the long-wavelength result. This removes the primordial scale shape and scale-independent factors. We calculate the transfer in two ways, from the product of the matter velocity with $E_G$ and from an independent scale-factor integration of $D/(aF)$. Their normalized histories agree to $8.0\times10^{-10}$ at the checked parameter points.

For the same two epochs the rival predicts $T_W=0.98628$, with a central 95% distance-conditioned interval of 0.98591–0.98666 for the within-draw ratio. Smooth massless Octic GR predicts unity. A clean measurement of this particular ratio with combined log uncertainty below 0.00460 could separate the fixed templates by three standard deviations. In the deliberately broad 0.30 eV Octic GR stress test the light ratio reaches 1.00334. Galaxy velocity bias drops out of $T_W$. Lensing reconstruction, distance calibration, massive-neutrino physics and line-of-sight support still matter. The published DES Y3 direct Weyl-evolution measurement has one amplitude at each of four effective redshifts between 0.295 and 0.771, with 5–10% precision. Its public compression does not resolve the two required wavelengths at both epochs. [Tutusaus, Bonvin & Grimm, Nature Communications 15, 9295 (2024)](https://doi.org/10.1038/s41467-024-53363-6)

We also exercised the published ACT DR6 lensing-only likelihood inputs. A microwave source plane integrates over foreground structure at many redshifts. On a common GR geometry we change only the relative Weyl growth at $0.03\leq k\leq0.10\,h\,{\rm Mpc}^{-1}$ and $0.10\leq z\leq2$, normalized to the long wavelength at each epoch and to the near epoch at each scale. All other power uses the collaboration's reference spectrum. For multipole $L$, the Limber wavenumber is $k=(L+1/2)/\chi$. We integrate the linear CAMB Weyl power against the squared CMB lensing kernel, multiply by the fractional change in Weyl power, then apply the ACT binning matrix and the primary-CMB-marginalized covariance. This measures sensitivity to the specific shape feature under the stated common geometry. Nonlinear changes and absolute power differences elsewhere in the two models require a different calculation. [ACT likelihood release at NASA LAMBDA](https://lambda.gsfc.nasa.gov/product/act/actadv_dr6_lensing_lh_info.html)

In the ten ACT-only baseline bands, the largest fractional change from this injection is 0.413%. With fixed reference power, $D=0.113$. Freeing angular amplitude and logarithmic tilt gives $D=0.0727$. The measured contrast score is +1.98 with unit noise, against predictions of zero and 0.0727. The taper replacing the sharp redshift and scale cuts gives $D=0.0655$. A second projection using the GR matter power and the subhorizon Poisson equation agrees to $1.8\times10^{-7}$ of the largest band shift. The ACT auto-spectrum has greater sensitivity to this feature than our velocity compression, but its radial averaging and present covariance still give $D< 1$. [Qu et al., ApJ 962, 112 (2024)](https://doi.org/10.3847/1538-4357/acfe06) · [Madhavacheril et al., ApJ 962, 113 (2024)](https://doi.org/10.3847/1538-4357/acff5f)

![Relative velocity and Weyl evolution with the dominant tracer freedom, and resolving power of the released spectra.](figures/velocity-spectrum.png)

*Left.* Each curve is normalized to the long wavelength. The orange curve shows matter velocity for the frozen rival. The blue curve gives the same matter history a differential tracer response calibrated at the two endpoints. Its open point is the protected middle wavelength. Light deflection samples a distinct transfer. *Right.* Each point uses the covariance and windows of its own experiment. The dashed line marks one standard deviation of expected separation.

### How many long waves are available?

The point prediction gives a precision requirement. Can our nearby reference supply enough independent long waves to attain it? We [registered a survey-design calculation](../verification/LENSING-VOLUME-PROTOCOL.md) before computing volumes or optimizing bin edges. We give an ideal observer the noiseless linear three-dimensional Weyl field over the entire sky. In the Gaussian independent-volume approximation a shell of volume $V$ supplies $N=V(k_+^3-k_-^3)/(6\pi^2)$ Fourier modes in a band. A log-amplitude estimate has variance $1/(2N)$. The four log-amplitude variances add for two disjoint shells and wavelengths. We volume-average the log transfer within each shell and use $k^2 dk$ within each band. Real shear projects over source redshift, has shape noise and sees a masked sky. Overlapping modes, co-spatial tracers or information from other scales require their own covariance. [Tegmark, Phys. Rev. Lett. 79, 3806 (1997)](https://doi.org/10.1103/PhysRevLett.79.3806)

In the nearby shell $0.05< z< 0.15$, the full sky supplies only **205 long modes** in $0.03< k< 0.04\,h\,{\rm Mpc}^{-1}$. With a distant shell at $1.7< z< 2.3$ and a short band at $0.09< k< 0.10$, the band-averaged signal is 1.16% while the expected fractional log uncertainty is 5.28%. The resulting separation is $D=0.22$. Searching 14,674 nonoverlapping shell pairs favors $0.05< z< 0.75$ and $1.55< z< 2.50$ on the registered grid. Broadening the nearby volume increases the mode count while averaging over part of the model difference. Even that pair gives only $D=0.81$.

We also use the complete linear shape from 0.03 to 0.10 over $0.05< z< 2.50$. With $g_{ik}$ the difference in log Weyl transfer and weights $N_{ik}$ proportional to shell volume times Fourier-band volume, the best shape-only score removes independent mean functions of scale and redshift. Write the residual as $g^\perp=g-\langle g\rangle_z-\langle g\rangle_k+\langle g\rangle_{z,k}$. The ideal squared separation is $2\sum_{ik}N_{ik}(g^\perp_{ik})^2$. A separate pivoted least-squares calculation reproduces this projection. Over 4.54 million modes, the full-sky benchmark gives **$D=1.57$**. Half-sky coverage gives $D=1.11$. If a free $k^2$ shape per epoch must also be calibrated, the full-sky result becomes $D=0.065$. Changing quadrature and gravity-transfer sampling shifts these separations by at most 0.11%. This limit applies to the frozen models and the specified shape-only, independent-volume measurement.

![Weyl transfer shape after removing primordial spectral shape and epoch amplitudes, and attainable significance in a Gaussian three-dimensional survey.](figures/velocity-volume.png)

*Left.* Residual log Weyl growth after removing arbitrary shared spectral shape and an independent normalization at each redshift. The zero contour divides wavelengths with opposite response. *Right.* The independent-volume design uses a perfect full sky. The dashed line marks the preregistered three-standard-deviation target.

### A test that can change the conclusion

The mode count changes the experimental priority. The isolated two-wavelength target is clean but has too few nearby modes. A more promising route compares light and velocities **in the same foreground volume**, where both respond to the same realization of the matter field. In the ideal deterministic limit the unknown realization cancels in a ratio of their transfers. With finite reconstruction noise, stochastic tracers and different windows, the measured cross-covariance determines how much cancellation survives.

For an explicit exploratory target, divide the calibrated Weyl double ratio by the matter-velocity double ratio. The result is 1.0467 for B and 1 for massless Octic GR. A combined log-ratio uncertainty below 1.52% would separate these frozen templates by three standard deviations. An uncertainty of 1.67 $({\rm Mpc}/h)^2$ in the differential tracer-velocity coefficient would already consume that entire one-sigma error allowance. This target requires a measured common-volume lensing–velocity response, a tracer-velocity calibration and a joint neutrino–gravity transfer. A ratio close to unity with those controls could disfavor the calibrated gravity rival. A ratio near 1.0467 could challenge the smooth, massless Octic realization. The present data and the ideal shape-only exercise select neither. Our absolute acceleration density still enters through the background normalization.

The [reproduction script](../verification/bin/reproduce-velocity-spectrum.sh) rebuilds both survey operators, neutrino transfers, mock splits, projected modes and the figure. The released data remain available from the original surveys. The frozen calculation, released-bin weights, signed data scores and fingerprints are archived with this manuscript.

## When do light and galaxy motions measure the same gravity?

The preceding study proposed looking for a mismatch between the potential that bends light and the velocity that gravity imparts to matter. Let $W$ denote the Weyl transfer and $V$ the matter-velocity transfer. For any field $X$ define $T_X$ as its short-to-long wavelength ratio at the far epoch divided by that ratio at the near epoch. Smooth Octic in GR predicts $T_W/T_V=1$ on the tested linear scales. The calibrated constant-density designer $f(R)$ predicts 1.04665 at $k=0.03$ and $0.10\,h\,\mathrm{Mpc}^{-1}$ and redshifts 0.10 and 2. Both share a distance calibration. The question here is whether an observer can recover both velocities and both deflection fields from the same structures.

### A bound from a joint measurement

KiDS-450 images background galaxies behind four spectroscopic lens samples. Joudaki et al. measured their tangential shear and the monopole and quadrupole of redshift-space galaxy clustering. Their final public release contains data, a covariance constructed using 930 SLICS lines of sight, source-redshift bootstraps and the multipole convolution matrices. We retain the marginal covariance of the two probes. The conservative cuts leave 48 shear measurements and 8 clustering measurements. The fiducial cuts give 64 and 16. The lens samples lie at effective redshifts 0.31, 0.56, 0.57 and 0.32. At 0.31 and 0.57 the rival predicts 1.01263 and 1.02523 relative to 0.10. Comparing just those two epochs already reduces the point contrast to 1.24%. [Joudaki et al., MNRAS 474, 4894 (2018)](https://doi.org/10.1093/mnras/stx2820) · [KiDS science data and CosmoLSS](https://kids.strw.leidenuniv.nl/sciencedata.php)

Write the covariance in shear and clustering blocks $C_L,C_R,C_{LR}$. Whitening each diagonal block gives the cross matrix $K=C_L^{-1/2}C_{LR}C_R^{-1/2}$. Its singular values are the correlations of pairs of measured linear combinations. In the joint whitened basis the eigenvalues are $1\pm r_i$ and unity. It follows that the ratio of joint to independent-block signal-to-noise lies between $(1+r_{\max})^{-1/2}$ and $(1-r_{\max})^{-1/2}$. The inequality survives minimizing the same squared residual over nuisance amplitudes on each side. Conditioning a signal in one block on the other can improve its precision by at most $(1-r_{\max}^2)^{-1/2}$.

| Released cuts | Largest $r_i$ | Maximum joint gain | Maximum conditional gain |
|:---|---:|---:|---:|
| Conservative | 0.1600 | 1.0911 | 1.0131 |
| Fiducial | 0.1757 | 1.1014 | 1.0158 |

These bounds apply to the two released summary vectors and their published covariance. The underlying matter and velocity fields can have much stronger correlations. Finite-mock selection also matters. In 600 Gaussian covariance simulations with 929 degrees of freedom, zero cross-probe signal and the same permitted cross-block entries, the conservative maximum ranged from 0.143 to 0.214 between the 2.5th and 97.5th percentiles. Selecting the most correlated direction can produce an apparent correlation near 0.16 on its own. The official joint release supplies the estimated covariance. Its 1,000 redshift bootstraps per source bin probe a different uncertainty.

![Canonical correlations and radial mode response](figures/common-volume.png)

*Left, singular correlations computed from the published shear and clustering covariance. Right, directional response computed from the Fourier transforms of the released foreground redshift distributions. The bars compare a broad foreground with an idealized narrow redshift slice. The geometric calculation holds tracer density and noise outside its scope.*

### Forward projection and a lost degree of freedom

For shear we integrate the four measured source distributions behind each lens distribution, apply the $J_2(k\chi\theta)$ tangential transform and average across logarithmic angular annuli with area weights. A common CAMB matter spectrum with Takahashi nonlinear corrections supplies the shear reference. For clustering we use a linear Kaiser response with fixed common geometry. Every input monopole, quadrupole and hexadecapole passes through the published $30\times30$ convolution. The authors' Fortran evaluates the input on $0,0.05,\ldots,0.45\,h\,\mathrm{Mpc}^{-1}$ and interpolates the convolved outputs at 0.075 and, for fiducial cuts, 0.125. Equating the reported output centres with the true input modes would change this test. The calculation varies angular averaging, spline boundary, integration density and foreground bias. It retains the same geometry and reference power when comparing the two force laws. [Authors' likelihood implementation](https://github.com/sjoudaki/CosmoLSS/tree/e3b2625d35cfdbda39f94f009dd4e5686adcc2e5)

For mean shift $d$, our unit-noise score projects $C^{-1/2}d$ perpendicular to the nuisance responses, normalizes it and takes its dot product with the whitened data residual. The norm before normalization is the expected model separation $D$. With both fields and foreground parameters fixed the conservative pair gives $D=0.2184$. The observed fixed-reference score is $+5.23$ standard deviations from A and about $+5.01$ from B. Both templates miss that conditional score. This baseline holds intrinsic alignment, velocity damping, nonlinear tracer response and galaxy bias fixed. It cannot support an absolute fit or model preference.

| Response allowed | Conservative $D$ | Fiducial $D$ |
|:---|---:|---:|
| Fixed isolated log light-to-motion shape | 0.08467 | 0.11929 |
| Common evolution, free epoch offsets, stationary six-bin shapes and shear calibration | 0 | 0.000593 |
| Also leading velocity bias and four source-redshift bootstrap directions | 0 | 0.000085 |
| Independent velocity offset and slope inside the tested band | 0 | 0 |

Zero denotes a projected norm below $10^{-11}$. The wider-cut measured score for the third row is $+0.42$ with unit noise. The expectations are zero and $+0.000085$. Cutting the stationary spectrum into twelve bins changes that separation to $0.0000042$. The score is conditional on the common reference, the Gaussian covariance metric and these foreground freedoms. The conservative cut leaves no normalized score for the projected template. An independent implementation in QR coordinates recovers the projected norms. The gauge choices that place the differential perturbation in either light or motion give the same answer after the common mode is fitted.

An explicit ambiguity explains the loss. At fixed common geometry, change the long-wavelength tracer velocity with a smooth positive multiplicative factor whose logarithm is supported within $|k-0.03|< 0.012\,h\,\mathrm{Mpc}^{-1}$. It vanishes at all ten input nodes. We chose the far-epoch factor at 0.03 to be 1.04665. The predicted data vector is identical before and after convolution while the underlying double ratio changes by exactly the target amount. This is a counterexample to recovering arbitrary scale dependence from this compression. For the unwindowed monopole and quadrupole, the stochastic power changes $(\delta P_{gg},\delta P_{gV},\delta P_{VV})=(3/35,-3/7,1)$ also cancel exactly. The hexadecapole changes by $8/35$. The released windows admit hexadecapole leakage. Explicit singular vectors of the windowed operator still have a nonzero velocity component in its null space for every lens. The deterministic Kaiser assumption, by imposing $P_{gV}^2=P_{gg}P_{VV}$, instead permits an inversion of $P_2/P_0$ for a positive velocity-to-density ratio.

The issue persists in a different form at high redshift. Zhang et al. measured $E_G=0.30\pm0.05$ at effective redshift 1.5 from Planck lensing and eBOSS quasars. Their redshift-space distortion factor $\beta$ is reused across the five angular bins. It cancels algebraically from the ratio of two such bins. A fresh fit to multipoles at independent wavelengths would provide information absent from that published statistic. [Zhang et al., MNRAS 501, 1013 (2021)](https://doi.org/10.1093/mnras/staa3672)

### The external measurement that would change the forecast

A point prediction overstates the contrast available in finite bins. In $k=[0.03,0.04]$ and $[0.09,0.10]\,h\,\mathrm{Mpc}^{-1}$ and redshift shells $[0.05,0.15]$ and $[1.7,2.3]$, the rival's ratio becomes 1.03951. A three-standard-deviation test needs combined log precision 0.01292. For $N$ common Gaussian Fourier modes, independent additive field-noise powers $n_W,n_V$ in signal units, and intrinsic correlation $\rho$, the log-amplitude ratio has variance

$$
\mathrm{Var}\!\left[\ln(W/V)\right]=
\frac{(1+n_W)^2+(1+n_V)^2-2\rho^2}{2N}.
$$

The near long band has 205 full-sky modes. With zero additive noise the four-cell ratio needs $\rho\geq0.9849$ over the full sky or $0.9962$ over a quarter of it. An 18,000-realization paired Gaussian test reproduces the variance at $\rho=0.98$ within 0.3%. A separate orientation check uses the radial Fourier window of each foreground. For CMASS at $k=0.10$, its projection-weighted $\langle\mu^4\rangle$ is 0.0010 times the isotropic value. A top-hat slice of width $\Delta z=0.02$ gives 0.468. The calculation omits the loss of galaxies and source signal when slicing. This comparison measures geometric response alone.

Moving the nearby reference trades a smaller physical difference for many more modes. We registered 8,855 shell pairs. For independent, full-sky, noiseless fields, $[0.05,0.75]$ against $[1.45,2.25]$ raises $D$ from 0.52 to 2.09 while reducing the contrast from 3.95% to 1.93%. For quarter sky, intrinsic correlation 0.90, each field's independent noise power 5% of signal, and a one-unit external error on differential $c_2$ in $(\mathrm{Mpc}/h)^2$, the best pair becomes $[0.05,0.65]$ and $[1.65,2.25]$. It gives $D=1.56$ against 0.48 for the original shells. No central observational values entered this optimization.

Using all tested scales and epochs gives a different experimental opportunity. Remove a free spectral shape common to all epochs and an amplitude at each epoch. In the same quarter-sky scenario, the resulting forecast gives $D=3.60$ if the scale-dependent velocity response is calibrated. Allow $\ln(V_{\rm tracer}/V_{\rm matter})=c_2(z)k^2$ with a free coefficient at every epoch, and it gives $D=0.307$. The leading response accounts for 99.28% of the squared separation.

![Redshift moment of velocity bias and its precision requirement](figures/common-calibration.png)

*Left, the redshift function that weights the required calibration. Its volume-weighted mean is zero and its volume-weighted mean square is unity. Right, the forecast for the specified quarter-sky experiment after one external calibration. The dotted threshold is three standard deviations. Independent per-epoch fourth-order velocity freedom gives $D=0.993$ even at perfect leading-order calibration.*

The lost signal specifies which external measurement matters. Let $p(z)$ be the normalized comoving-volume weight, $t(k)=k^2-\langle k^2\rangle$, and $a(z)$ the projection of the residual gravity shape onto $t(k)$. Define $u(z)=a(z)/\sqrt{\langle a^2\rangle_z}$ and $C_\parallel=\int p(z)u(z)c_2(z)\,dz$. An exact calibration of the mean $c_2$ leaves all the leading ambiguity. A signed redshift contrast targets it. The experiment has internal equivalent error $0.2210\,(\mathrm{Mpc}/h)^2$ against a gravity signal of $0.7934\,(\mathrm{Mpc}/h)^2$ in this direction. Combining these with an independent error $\tau$ gives

$$
D^2(\tau)=0.3067^2+
\frac{0.7934^2}{0.2210^2+\tau^2},
$$

where the numerical coefficients in the fraction use $(\mathrm{Mpc}/h)^2$. The required external one-standard-deviation precision is **0.1478** in these units. A direct least-squares fit to all epoch coefficients with one external measurement returns $D=3.0000$ at this threshold. An independent grid changes the required precision by 0.004%. If a freely evolving $k^4$ response is also allowed, perfect knowledge of the leading signed moment gives only $D=0.993$. A calibration across wavelengths must therefore measure higher-order residuals as well. The transfer-weight table provides the redshift nodes, volume weights and signed coefficients for an external analysis. [Numerical weights and independent fits](../verification/results/common-calibration.json)

### A control experiment with measured halo velocities

Chen et al. measured $P_{v_h v_m}/P_{v_m v_m}$ in a 1,200 $h^{-1}\,\mathrm{Mpc}$ periodic box containing $3072^3$ particles. Their halo selections follow fixed mass cuts through several snapshots. We recovered 91 velocity bands and their marginal errors from the vector coordinates of their published Figures 2–4. Axis tick positions set the physical scales. Across all 39 entries common to the plots and Table 2, both central values and errors agree to the table's rounding precision. This recovers the two long-wavelength bands separately. The table itself contains just one of them. [Chen et al., ApJ 861, 58 (2018)](https://doi.org/10.3847/1538-4357/aaca2f)

We interpolated the measured velocities between snapshots and projected them onto our signed calibration. With independent zero points at each epoch, the two lowest bands give $C_\parallel=-0.0408\,(\mathrm{Mpc}/h)^2$ in the lowest-mass sample A3, $5\times10^{11}< M/(M_\odot/h)< 10^{12}$. The reported marginal errors give an upper bound of $0.1103\,(\mathrm{Mpc}/h)^2$ on its statistical standard deviation for any admissible covariance. The leading-order requirement was 0.1478. With a fourth-order term and three calibration bands, the corresponding error ceiling rises to 0.2233. The authors' two-parameter fit yields $-0.0641$ for the same mass history. Agreement within the marginal uncertainties does not resolve the dependence on galaxy selection.

For a signed linear statistic with coefficients $w_i$ and marginal errors $\sigma_i$, the unknown correlations give the sharp upper bound $\sum_i|w_i|\sigma_i$. Regard each term as a vector of length $|w_i|\sigma_i$. Parallel vectors attain the upper bound. Closing the polygon gives zero when the longest side fits inside the sum of the others. The resulting lower bound is $\max(0,2\max_i|w_i|\sigma_i-\sum_i|w_i|\sigma_i)$. These bounds propagate statistical errors under the stated linear response. The remaining uncertainties include galaxy selection, interpolation in time, the band weights and the underlying cosmology. The source contains one gravity law and one realization.

The large increase in the error on $c_2$ suggests a different calibration. A joint fit can trade $k^2$ against $k^4$ while holding the combined velocity response on the gravity-sensitive wavelengths nearly fixed. We specified an exploratory compression after examining the simulation bands. Project the gravity signal onto the space spanned by the centered $k^2$ and $k^4$ at each epoch. Call this projection $q_\parallel$ and let $\psi=q_\parallel/\sqrt{\langle q_\parallel^2\rangle}$. The required external measurement becomes $B=\langle\psi\ln b_v\rangle$, with phase-space and volume weights from the forecast. All velocity directions orthogonal to $\psi$ can float. An explicit fit with a separate quadratic and quartic coefficient at each epoch verifies this statement and the three-sigma error budget.

The gravity signal along this direction has rms 0.1982%. The assumed survey supplies an equivalent internal uncertainty of 0.0550%. With both velocity terms free, the uncalibrated separation is $D=0.033$. Recovering three standard deviations requires an external error of **0.0366%** on $B$. This fractional precision belongs to one signed weighted average. Individual wavelength bins have larger errors.

| Simulated halo selection | Statistical error ceiling on $B$ | Redshift support |
|:---|---:|:---|
| A1, above $10^{13}\,M_\odot/h$ | 0.1197% | Last value held past $z=2$ |
| A2, $10^{12}$ to $10^{13}\,M_\odot/h$ | 0.0258% | Last value held past $z=2$ |
| A3, $5\times10^{11}$ to $10^{12}\,M_\odot/h$ | 0.0232% | Snapshots bracket the entire design |

A3 meets the statistical requirement for the combined calibration under these assumptions. In A3 the estimate is -0.0096%. Assuming independent errors would give 0.0099%. The upper bound in the table allows every correlation compatible with the published marginal errors. The calculation fits three broad simulation bands through $k=0.15\,h\,\mathrm{Mpc}^{-1}$ to a free offset, quadratic and quartic at each snapshot. Changing the assumed within-band weighting from phase volume to uniform or to bin centres gives A3 error ceilings of 0.0213% and 0.0192%, respectively. A four-band fit through $k=0.20$ gives 0.0192%. These variations expose the sensitivity to scale averaging and truncating the velocity expansion. Only 81.8% of the forecast volume has bracketing snapshots for A1 and A2. A3 has snapshots through redshift three. A galaxy sample, particularly one containing satellites, may differ from all three halo selections. Matched simulations spanning the gravity laws, tracer selection and redshift windows can test the transfer. [Recovered bands and calibration controls](../verification/results/common-halo.json) · [Joint signed weights](../verification/results/common-joint.json)

![Simulation velocities and error budgets for the combined calibration](figures/common-control.png)

*Left, published simulation measurements for the lowest-mass sample at two epochs, recovered from the vector figures. The horizontal ranges are the actual calibration bands, and the vertical bars are the authors’ marginal errors. Right, maximum statistical uncertainty in the signed calibration given those errors and the adopted Fourier-cell weights. The horizontal line is the independent target from the ideal quarter-sky experiment.*

These calculations identify a falsifiable conditional test of two effective models. The immediate physical measurement is the relative coherent velocity of a specified galaxy population and the underlying matter as a function of redshift and scale, measured with joint covariance and an estimate of the fourth-order residual. The observational result here is that existing shear and clustering compressions lose this information under the stated freedoms. The quarter-sky thresholds describe a hypothetical experiment. Neither the survey result nor the forecast fixes the microscopic magnitude of the cosmological constant.

### What would refute each prediction?

A direct observation needs two independently reconstructed fields on a common foreground, a measured angular and radial response for each, and the covariance of their shared modes. The first calibration to transfer is the lightest simulated halo sample. Repeat it at fixed selection in independent phases, then populate the same haloes with central and satellite galaxies and repeat the velocity measurement. The relevant velocity is the coherent cross response with the common matter realization. Internal galaxy velocity dispersion contributes a different redshift-space signal. AbacusSummit releases halo velocities and matter-particle subsamples suitable for the independent GR control. A simulation of the calibrated designer force law is required to test how the calibration transfers to the rival. [Maksimova et al., MNRAS 508, 4017 (2021)](https://doi.org/10.1093/mnras/stab2484) · [Simulation fields and public access](https://abacussummit.readthedocs.io/en/latest/data-products.html)

Three sensitivity checks have distinct outcomes. If the combined error in the external signed velocity moment exceeds 0.0366% for the specified experiment, its projected three-standard-deviation separation is lost. If the reconstruction windows or added noise lower the measured separation, the required calibration precision must be recomputed with that covariance. If both checks succeed, freeze the final normalized score before evaluating the galaxy observations. Write its expected means as zero for A and $D$ for B, with unit noise verified on held-out realizations. For $D\geq3$, a score near zero challenges the tuned constant-density rival, while a score near $D$ challenges the specified smooth Octic model. A significant residual relative to both templates would require revisiting their shared assumptions or considering another model. The shape test and the microscopic origin of the acceleration scale are distinct questions.

The analysis uses the KiDS-450 public release, including KiDS imaging, SDSS/BOSS and AAOmega 2dFLenS spectroscopy, and its published SLICS-based covariance. We acknowledge the KiDS collaboration and the data products of Joudaki et al. and Hildebrandt et al. Based on data products from observations made with ESO Telescopes at the La Silla Paranal Observatory under programme IDs 177.A-3016, 177.A-3017 and 177.A-3018. The KiDS shear and redshift calibration use work by Kuijken et al. (2015), Hildebrandt & Viola et al. (2017) and Fenech Conti et al. (2017), image processing with THELI and Astro-WISE, and lensfit shape estimates. [KiDS-450 acknowledgment](https://kids.strw.leidenuniv.nl/acknowledgements.php) · [Hildebrandt et al., MNRAS 465, 1454 (2017)](https://doi.org/10.1093/mnras/stw2805) · [Reproduction script](../verification/bin/reproduce-common-volume.sh)

## How accurately do haloes trace the matter velocity?

A galaxy survey follows luminous objects. The gravity test in the preceding chapter needs the velocity of the underlying matter. A pilot calculation using the published J6620 halo bands gave a statistical error ceiling of 0.0232% on a particular signed moment of the tracer response. The forecast asks for 0.0366%. The closeness of those numbers makes the definition of a tracer consequential. We repeated the calibration directly from particle and halo velocities in an independent simulation suite.

The two Sahyadri boxes share their initial phases. Both evolve collisionless matter in general relativity. Their present matter densities are $\Omega_{\rm m}=0.3137721$ and $0.3294607$. We used five outputs from each box at $z=0,\ 0.4992,\ 0.9967,\ 1.5015,\ 2.2559$. Each output contributes 85,899,346 matched particle positions and velocities. We selected distinct ROCKSTAR haloes with $5\times10^{11}\le M_{\rm vir}/(h^{-1}M_\odot)< 10^{12}$. Their number ranges from 19,549 to 32,646 per output. The two boxes are independent of J6620 and provide one common phase realization between them. The registered first-choice time-varying equation-of-state variant had no matched public files at these epochs. We therefore used the specified matter-density variant. The collaboration describes the integration and halo finder in its [simulation paper](https://doi.org/10.1088/1475-7516/2026/07/028). The released inputs and reader are identified in the [data catalogue](https://sahyadri.tifr.res.in/downloads.html).

### A velocity comparison at the same locations

Let $\boldsymbol u$ be the ratio of particle momentum to particle mass assigned by cloud-in-cell interpolation to a periodic mesh. In the primary analysis the mesh has $96^3$ nodes. For each wavevector $\boldsymbol q$ we form the longitudinal residual

$$
y_{\boldsymbol q}=\frac{1}{N_h}\sum_i e^{-i\boldsymbol q\cdot\boldsymbol x_i}
\,\hat{\boldsymbol q}\cdot [\boldsymbol v_i-\boldsymbol u(\boldsymbol x_i)] .
$$

We apply the same sum at the same halo positions to three filtered matter fields. Their Fourier multipliers are $1,x^2,x^4$ within the registered band, where $x=k/(0.10\,h\,{\rm Mpc}^{-1})$. Their multipliers vanish outside the band. We fit the real and imaginary residuals jointly. The fitted response is $b(k,z)=1+c_0(z)+c_2(z)x^2+c_4(z)x^4$. The subtracted reference retains the full mesh bandwidth. This construction accounts for halo positions sampling the matter field unevenly. Its physical interpretation requires that the remaining velocity residual have zero conditional mean along the fitted templates. The observable is a longitudinal catalogue momentum. J6620 inferred a volume-weighted halo velocity with a different estimator, halo finder and velocity definition in a box 216 times larger by volume. [Chen et al., *Astrophysical Journal*](https://doi.org/10.3847/1538-4357/aaca2f).

The statistic is $B=\langle\psi\ln b\rangle$, with the signed weight $\psi$, survey forecast and accuracy budget fixed in the preceding chapter. We interpolate the log response between the five epochs. The box side of $200\,h^{-1}{\rm Mpc}$ gives only 73 distinct conjugate mode pairs on nine shells in $0.03\le k/(h\,{\rm Mpc}^{-1})\le0.10$. Each deletion removes one pair at all five epochs and in both boxes. Its dispersion measures sensitivity to the available modes within this realization. Across the two backgrounds the matter-mode coherence exceeds 0.99996 at every epoch.

| Tracers in the mass interval | Fiducial $B$ (%) | Higher-density $B$ (%) |
|:---|:---:|:---:|
| Distinct hosts, present virial mass | 0.0253 ± 0.0866 | 0.1157 ± 0.0839 |
| Hosts and subhaloes, present virial mass | 0.0655 ± 0.1022 | 0.0240 ± 0.0976 |
| Hosts and subhaloes, peak mass | 0.0276 ± 0.1020 | 0.1843 ± 0.1003 |
| Subhaloes, present virial mass | 0.6306 ± 0.7588 | -1.0375 ± 0.8371 |

The errors are paired mode-deletion diagnostics. For distinct hosts the background change is 0.0904% with an internal uncertainty of 0.0652%. Its approximate two-sided interval spans zero and values larger than the required calibration accuracy. The change of cosmology therefore supplies neither an exclusion nor a verified transfer at 0.0366%. Moving the fiducial matter mesh from $96^3$ to $64^3$ or $128^3$ changes $B$ by about 0.02 percentage points in each case. A directly injected polynomial transfer is recovered at the actual halo positions. An independent calculation with complex normal equations and the original cosmological quadrature reproduces the primary value and its mode-deletion error.

![Signed halo velocity measurements and the external accuracy budget](figures/sahyadri-precision.png)

### Which part of the simulation limits the test?

We repeated the matter reconstruction on two disjoint random halves of the released particles while retaining every selected host. Half the absolute difference in $B$ was 0.00095%. We then held the full matter field fixed and divided the hosts into 16 random groups at each epoch. The 6,435 complementary balanced partitions gave a root-mean-square half difference of 0.1113%. Those partitions share the same catalogue. The first number measures one particle split and the second samples the sensitivity to the finite host list. They are diagnostics with different sampling distributions. Their sizes direct attention to halo statistics and selection. Increasing the particle density alone would leave this experiment's main uncertainty untested.

A galaxy sample also weights hosts and satellites differently. At epoch $j$, let $f_j$ be the fraction of tracers drawn from the subhalo population. For number-normalized Fourier momenta, both the data and each template obey $Y(f_j)=(1-f_j)Y_{\rm host}+f_jY_{\rm sub}$. Combining them at the catalogued fraction reproduces the direct all-object measurement. We then refit the transfer at each fraction. The interpolation in redshift makes $B$ a sum of five epoch contributions. This permits a direct search for the largest displacement when each $f_j$ can move within an interval of specified width.

In the fiducial box an explicit set of changes of at most **5.53 percentage points** in satellite fraction shifts $B$ by the entire forecast budget. The corresponding perturbation in the higher-density box is **3.29 percentage points**. These are finite changes in synthetic tracer mixtures. Their values depend on the realized halo population and the allowed independent changes with redshift. The simulation does not measure the satellite fractions of a survey. The record contains both five-component perturbations so that an independent catalogue can test them.

![Satellite selection and two disjoint sampling controls](figures/sahyadri-mixture.png)

### Consequence for the dark-energy comparison

The two single-box host uncertainties exceed the forecast budget by 2.37 and 2.29 times. If the fiducial internal error obeyed inverse-square-root scaling across independent equal volumes with identical selection, six such volumes would reach the statistical target. This is a planning estimate. The next physical test must measure the actual scatter between phases, verify the response for the selected galaxy population, and repeat the calibration under the competing gravity law. Semi-analytic satellite assignments can be varied at fixed haloes to measure their contribution separately. Larger phase ensembles and matched particle velocities exist in [AbacusSummit](https://doi.org/10.1093/MNRAS/STAB2484).

The redshift coverage of an ensemble also matters. The small AbacusSummit phase boxes have particle-velocity outputs from $z=0.2$ to $1.4$. Even granting continuous, perfect calibration throughout that interval, it contains 69.78% of the squared weight of our template. 22.67% lies above 1.4 and 7.55% below 0.2. These percentages describe the forecast weight. They do not measure a cosmological signal. [AbacusSummit simulation specifications](https://abacussummit.readthedocs.io/en/latest/simulations.html).

There is a simple counterexample to a low-redshift calibration. Let $S(z)$ be zero through $z=1.4$, rise as a half cosine to unity at $z=1.55$, and remain unity thereafter. Set

$$
\delta\ln b(k,z)=0.00442618\,S(z)\left(\frac{k}{0.10\,h\,{\rm Mpc}^{-1}}\right)^2 .
$$

This smooth perturbation vanishes as $k^2$ on large scales. Its largest change in the velocity response is 0.4436%, and its effect on $B$ is exactly the required 0.0366%. Refining the redshift quadrature changes the predicted shift by 0.011%. Every low-redshift tracer measurement can be perfect and still miss it. The calculation identifies a direct replication target at $1.55 \lesssim z \lesssim 2.25$. The perturbation is constructed from the forecast. Whether real tracers develop such a response is an empirical question.

Only after that calibration can the signed light-versus-motion score adjudicate our specified smooth Octic hypothesis and the tuned constant-density gravity model. The quantitative result here is a failed independent precision test and a measured sensitivity to tracer selection. The observed scale of cosmic acceleration continues to enter the models as an input.

The reproducible release contains checksums for 30 bulk files, snapshot headers, complex mode measurements and disjoint-sample controls. We converted stored GADGET velocities using the actual header scale factor at each output. Using scheduled output times can change the particle conversion by 0.0913%. The numerical comparison uses the [GADGET-4 snapshot convention](https://wwwmpa.mpa-garching.mpg.de/gadget4/06_snapshotformat/) and the [authors' pinned reader](https://github.com/a-paranjape/sahyadri-sandbox/tree/2d9cbf0ca701fe1e7a3b20bb53c615a27fbb7723).

## Which redshifts distinguish an evolving velocity bias?

The proposed gravity test compares how light bends with how matter moves. The last chapter constructed a quadratic change in the response of galaxy velocities that would use the test's full calibration budget while leaving every observation below redshift 1.4 unchanged. That calculation identifies a high-redshift sensitivity. Measuring only epochs after the change has saturated leaves a second ambiguity. An evolving term at its plateau has exactly the same scale dependence as a stationary quadratic response.

### New particle and halo velocities

We repeated the existing catalogue and particle measurement at the newly released Sahyadri outputs $z=1.6898$ and $1.9821$. The release provides 85,899,346 matched dark-matter particles per output. At these times the signed, gravity-weighted velocity moment $B$ was recomputed in both cosmologies using the same 73 conjugate Fourier pairs throughout. The added redshift information shifts $B$ by -0.0454% in the fiducial simulation and -0.0564% in the background with 5% more matter. The paired internal errors on the changes are 0.0416% and 0.0300%. The central shifts exceed the forecast allowance on $B$ of 0.0366%. This quantifies sensitivity to the previously interpolated epochs, with substantial uncertainty from the single pair of simulation phases. The new redshifts and clocks come from the data headers. [Sahyadri data release](https://doi.org/10.1088/1475-7516/2026/07/028).

### Measure the onset as well as the plateau

Let $x=k/(0.10\,h\,{\rm Mpc}^{-1})$ and write the linearized response as

$$
\delta b(k,z_j)=c_{0,j}+[c_{2,\rm stat}+\alpha S(z_j)]x^2+c_{4,j}x^4 .
$$

Here $S$ is the archived half-cosine turn-on between redshift 1.4 and 1.55. The value $\alpha=0.00442618$ would exhaust the calibration budget. We fit the coefficients simultaneously in the complex, longitudinal catalogue modes. The null and the constructed signal use the same matter and halo positions. When all $S(z_j)$ are equal, the two quadratic columns are proportional and the independently fitted $\alpha$ is unidentified. With weighted quadratic estimates of variance $\sigma_j^2$, the ideal inverse variance of $\alpha$ after removing the stationary term is $\sum_j [S_j-\overline S]^2/\sigma_j^2$. We used the projected Fourier templates for the actual calculation.

The four initially tested high-redshift outputs lie at or close to the plateau. Their internal uncertainties on the shape amplitude are 3.426% and 3.497% after allowing the stationary quadratic term. Adding the new Sahyadri anchor at $z=\text{1.3352}$ reduces these uncertainties to 0.944% and 0.856%, improvement factors 3.63 and 4.09. Allowing a different quartic coefficient at every epoch leaves uncertainties 4.613% and 3.648%. These are fractional log-velocity amplitude uncertainties expressed in percent, at $k=0.10\,h\,{\rm Mpc}^{-1}$. The 0.0366% forecast allowance is on the integrated moment $B$, while the constructed amplitude used to test that allowance is approximately 0.443%. The two percentages describe different quantities.

![Redshift support and measured precision. The bars allow a stationary quadratic. The short horizontal marks allow a separate quartic in each epoch.](figures/high-redshift-anchor.png)

A Gaussian window of width $\sigma_z=0.12$ centered near the onset mixes times where the response is changing. We integrated the full response through a specified set of Gaussian windows, including the stationary nuisance. This provides a design calculation alongside the measurements. It does not assign an observational covariance. The redshift near one supplies an alternative pre-onset estimate. Comparing the two anchors tests the price of observing nearer the proposed transition, with the expected gain depending on both the actual window and the independent modes available. At width 0.12, the inferred shape amplitude under equal independent per-window errors is 10.5 times less precise with plateau-only coverage than when the setup includes a window centered at 1.35. In that design the window centered at redshift 1.00 gives 1.19 times better precision than the 1.35 window. In the fiducial simulation with the quartic nuisance, inverse-square-root scaling would need about 109 independent equal volumes to bring the internal error on the constructed amplitude down to one signal amplitude. Under the same scaling, a three-standard-deviation test of the fixed template corresponds to a cube of side 1.98 Gpc/h. This is about the side length of an AbacusSummit base box. We also verified the public 1.91 Gpc/h FLAMINGO fields at redshifts 1.0, 1.5 and 2.0. Those metadata identify a second route to the required volume. This scale estimate assumes the tracer, sampling and reconstruction accuracy carry over. [AbacusSummit simulations](https://doi.org/10.1093/MNRAS/stab2484).

### A larger volume needs spatially distributed particle velocities

The independent FLAMINGO L1_m9 gravity-only box is 1 cGpc on a side. Its public service returns selected rows of the particle and halo datasets. At redshift 2 we obtained 4,194,304 dark-matter position–velocity pairs in contiguous blocks, 694,811 distinct lower-mass hosts, and 313,097 distinct higher-mass hosts. We measured 2,615 independent conjugate pairs. The particle rows are spatially ordered. This sampling left 92.8% of the 96³ mesh nodes empty before interpolation. The lower-mass, distinct-host log velocity response at k = 0.10 h/Mpc changed by -6.67 percentage points between the 96³ and 128³ meshes. The fixed particle count and a larger number of Fourier modes were insufficient for a valid absolute calibration. [FLAMINGO data release](https://doi.org/10.1016/j.ascom.2026.101159).

We isolated the cause using the original dense Sahyadri snapshot at redshift 2.2559. At exactly the same particle count, we drew three random samples of individual particles and three samples of contiguous blocks. Individual rows gave at most one empty node out of 884,736. The blocks left 7.7–8.3% of nodes empty. With the halo sites, velocities and Fourier estimator fixed, the response at k = 0.10 h/Mpc shifted by -0.308% to +0.170% when we sampled individual particles. The corresponding shift was +1.271% to +1.745% for blocks. The result separates spatial clustering from particle count in this controlled case.

![Particle order changes the recovered velocity field at fixed particle count](figures/particle-sampling.png)

### A paired halo measurement removes the particle reference

We identified mutually nearest host centres in matched-phase gravity-only and hydrodynamic FLAMINGO catalogues and compared the longitudinal velocity differences at the common gravity-only positions. The cross-power of this difference with the gravity-only halo velocity, divided by the gravity-only velocity power, gives a differential transfer for the matched sample. It requires no particle interpolation. The table reports the band 0.085–0.10 h/Mpc for hosts with gravity-only M200c from 5×10¹¹ to 10¹² h⁻¹ solar masses and mass ratios within a factor of two.

| Redshift | Matched hosts at 0.20 h⁻¹ Mpc | Relative transfer (%) at 0.20 h⁻¹ Mpc | Relative transfer (%) at 0.10 h⁻¹ Mpc |
|:---|---:|---:|---:|
| 2.00 | 659,708 | -0.035 ± 0.036 | -0.022 ± 0.032 |
| 1.45 | 803,511 | -0.025 ± 0.026 | -0.017 ± 0.024 |

The uncertainty removes one angular Fourier block at a time. The direct result keeps the volume and the selected halo populations fixed across the two physics runs. It quantifies a shift in matched halo momenta. The absolute Galaxy-to-matter transfer and physical biases across independent phases remain separate measurements.

Across the two epochs, the paired change in the upper-band relative transfer is -0.010% ± 0.046% from redshift 1.45 to 2.00. Both epochs contribute to the same angular deletion. The comparison tests the change due to including hydrodynamics under the matched selection. The explicitly constructed 0.443% response and the signed B forecast describe a different, absolute tracer calibration.

Substituting the updated within-box errors for the external calibration error in the earlier optimistic quarter-sky forecast gives separations of 2.13 and 1.98 standard deviations for the two controls. This substitution describes the scale of the precision gap. An external covariance must be measured for the forecast to apply to real survey data. The current simulations constrain how to perform this calibration. A comparison of the Octic hypothesis with its tuned modified-gravity rival still needs independently measured high-redshift tracer velocities, the actual survey kernels and a test of calibration transfer under the rival force law. The observed acceleration scale remains an input.

## Can a large volume supply the required velocity field?

The preceding study identified a sampling bias in the halo-to-matter velocity calibration. Contiguous file blocks can contain millions of particle rows with little spatial coverage. We now test whether a spatially distributed selection of the public FLAMINGO redshift-2 snapshot can satisfy the reconstruction part of the velocity budget. This is a test in one simulation at one epoch. The full signed calibration $B$ is still an integral across epochs.

### Two disjoint particle references

We used the gravity-only L2p8_m9 realization in a periodic cube $1906.8\,h^{-1}{\rm Mpc}$ on a side. The native particle cells form a $64^3$ grid. We divided it into $16^3$ equal macrocells. Within every macrocell, we drew several distinct native cells for each split. Within each chosen cell, one randomly drawn start selects 256 contiguous coordinate and velocity rows. These rows characterize a local velocity sample. Their number does not multiply the spatial resolution. The median of the maximum within-site radius was 3.04 $h^{-1}{\rm Mpc}$. Uncertainties computed by angular or spatial deletion condition on the same FLAMINGO phase realization. [FLAMINGO release paper](https://doi.org/10.1016/j.ascom.2026.101159).

The principal run used 16,384 distinct sites in each split and 8,388,608 particle position–velocity pairs in total. The independently selected SOAP halo sample used 6,291,456 catalogue rows spread across 256 index strata. The lower-mass selection contains 508,015 distinct hosts, with masses from $5\times10^{11}$ to $10^{12}\,h^{-1}M_\odot$. The secondary mass interval extends to $2\times10^{12}\,h^{-1}M_\odot$. We sample the three matter velocity templates at the selected halo positions and use a shared Fourier convention. The published receipt fixes both populations and the spatial and archive-row selections.

At $96^3$ resolution, the combined cloud-in-cell grid initially left 73.4% of its nodes empty. Split correlation was 0.472 in $0.03\le k/(h\,{\rm Mpc}^{-1})< 0.05$ and -0.001 in $0.085\le k/(h\,{\rm Mpc}^{-1})\le0.10$. We retained the full signed response, the independent references, a change in grid resolution and an estimator that uses one independently reconstructed matter field to instrument the other. The latter removes independent predictor noise in a controlled calculation. Both reconstructions can share an attenuation or an error from unresolved modes.

### Compare with a known velocity response

We fit the same constant, quadratic and quartic Fourier templates as before. The primary error statistic perturbs only the $z=2$ node of the archived redshift quadrature. If $s_2(z)$ is that node's piecewise-linear interpolation function, the statistic is

$$
\Delta B_2=\int dk\,dz\,W(k,z)\,\psi(k,z)\,s_2(z)
\ln\left[\frac{b_{\rm estimated}(k,2)}{b_{\rm reference}(k,2)}\right].
$$

The other nodes are held fixed at redshifts 0, 0.5, 1.0, 1.5 and 2.255948. The adopted full external tolerance is 0.0366% in $B$. A single-epoch comparison can exceed that full budget and disqualify a reconstruction. It cannot establish the rest of the calibration.

We committed the hash of a hidden response, fitted it using real sample geometry and opened the answer only after recording the fitted statistics. The known $z=2$ response contributes +0.0669% to $B$. We tested a prescribed periodic velocity field, the same field with an added higher-wavenumber component, and patches of the existing dense Sahyadri reference sampled with the FLAMINGO site geometry. The control reports biases relative to a dense field, in addition to agreement between sparse fields. For methods using a Fourier prior, the fit uses observed three-component velocities directly at the irregular sites. We also reverse the regression and calibrate the halo mesh against velocities at the particle sites to test whether the low-dimensional response is accessible without a free matter reconstruction.

All 12 estimators failed the registered numerical criterion. The smallest finite bound with the added short-wavelength power was 6.089% of signed $B$ for the more strongly regularized Fourier fit, or 166.4 times the full budget. The fixed decision therefore defers extension of this reconstruction to redshifts 1 and 1.5. A separate known-response test used the first particle pair and kept the halo count fixed. Its signed error moved from +10.457% at the selected halo positions to -0.301% at spatially uniform mock positions. This isolates a catalogue-window sensitivity under the specified mock. A real equal-row comparison changed the number of empty halo macrocells from 2,138 to 1,727 when we increased the number of archive strata from 256 to 1,024. The same injected response moved the signed error from +10.457% to +6.466%. Holding 8,192 sites per split fixed, the median within-site radius changes from 3.05 to 1.30 h⁻¹ Mpc when reducing the prefix from 256 to 16 rows. The shortest-band correlation stays below 0.004 throughout the width comparison.

The official 1% downsample also contains matched positions and velocities at this redshift. A consecutive read of 1,048,576 rows covered just 20 of the 4,096 macrocells. Achieving the required spatial coverage therefore needs reads distributed over the native cells, even for the downsample. At 256 matched native cells, 256 consecutive rows in the downsample span a median radius of 12.92 h⁻¹ Mpc versus 3.06 h⁻¹ Mpc in the full snapshot. A fixed row count thus averages over a different physical volume in the two archives.

![Split correlation and recovery of a known response. The dotted line marks the previously fixed external error budget.](figures/large-z2-reconstruction.png)

### Which measurements are still needed?

The box contains 56,901 conjugate Fourier pairs in the tested band. A longitudinal field has two real degrees of freedom per pair. Each site-average velocity supplies at most three real constraints. For the deeper split, this counting argument allows arbitrary recovery only through approximately $k=0.0749\,h\,{\rm Mpc}^{-1}$ even under ideal geometry. It constrains the reconstructed site-mean field. A targeted low-dimensional response can be better determined when its assumptions hold.

The cutoff retains 58.9% of the squared gravity-template weight in the earlier forecast, so discarding the remaining short wavelengths would cap ideal separation below 2.80 standard deviations in that forecast. This upper bound gives the filtered data perfect calibration and retains the full residual outside the fitted quadratic and quartic shape. Reaching three standard deviations by that strategy therefore requires modes at least through $k=0.0915\,h\,{\rm Mpc}^{-1}$. Dimension counting then calls for at least about 30,000 separated site averages per split if the field is reconstructed without additional assumptions. These are necessary conditions in the specified geometry. Selection, high-$k$ leakage and the real survey covariance can raise the requirement.

Counting dimensions also misses aliasing in a regular sampling scheme. An ideal regular grid with 32,768 sites leaves 25,352 null directions in the full band. We evaluated all 35 complementary four-offset partitions of the native lattice. The best pair uses 131,072 sites per split. Its smallest ratio of singular values within a Fourier alias group is 0.528, with zero null directions below $0.10\,h\,{\rm Mpc}^{-1}$. The rank calculation assumes point samples at ideal cell centers. It motivates measuring the actual particle-window and out-of-band response on a denser staggered design.

The specified Octic hypothesis and the tuned constant-density modified-gravity rival remain viable in these comparisons. The observations used for the eventual comparison, the absolute velocity of the survey tracer population and the microscopic origin of the acceleration scale are separate experiments.

## Can staggered sampling separate overlapping velocity modes?

The previous study found that the permitted velocity error can be exceeded by a single epoch. Staggering the particles across more native cells removes the rank deficit when velocities are assumed to be band-limited. We now test that assumption and measure how the real particle aperture and tracer sampling affect it.

### A physical sample with exact particle apertures

We read both registered four-offset lattices in a fixed 16-cell cube per side of the redshift-two FLAMINGO gravity-only snapshot. The subcube side is 476.7 $h^{-1}{\rm Mpc}$. Each split contains 2,048 sites, and each site supplies the mean velocity of 16 position-matched particles. We verified 65,536 particle records for the full-snapshot sample and the same number in the 1% archive control. The native cells match between these measurements. Particles in the downsample come from the same realization. The numerical transform treats the subcube as periodic. This approximation can change the measured spectrum near the cut boundaries. [FLAMINGO data release](https://doi.org/10.1016/j.ascom.2026.101159).

For each measured site we evaluate the Fourier phase at the ideal center, at the measured centroid, and at each constituent particle. In the final case the observed mean and the fitted basis use the same physical aperture. The median full-snapshot centroid displacement from its native center was 14.68 $h^{-1}{\rm Mpc}$ and the median maximum radius within the particle block was 1.30 $h^{-1}{\rm Mpc}$. The corresponding 1% values were 14.06 and 4.70. At the same number of rows, the two archive products smooth the field on different spatial scales.

The exact-aperture matrices have full rank on the assumed band in both physical splits. Their smallest normalized singular-value ratios are 0.354 and 0.364. An independent least-squares solution reproduced the aperture solve. At $0.085\le k/(h\,{\rm Mpc}^{-1})\le0.10$, split correlation improves from 0.223 with the ideal-center operator to 0.324 with exact particle apertures. The aperture-corrected estimator's disjoint-split bound is 1.7683% in the signed $z=2$ contribution. Changing the halo window gives 4.0116%, and changing the mesh gives 0.1269%. These exceed the adopted 0.0366% tolerance. The full snapshot and 1% archive controls cleared the complete criterion for 0 and 0 of their three methods, respectively.

Combining the previous halo samples leaves 1,447,414 distinct hosts in the two selected mass intervals after removing 26,166 repeated catalogue rows. At the lower mass cut it reduces the count of empty full-volume macrocells from 1,727 to 873 of 4,096. The small subcube still has a highly uneven tracer window. Repeating one acquisition method on the subcube took 255.8 seconds for the full snapshot, including verified reuse, and 20.1 seconds for the 1% snapshot. An extrapolation from those measured rates is 4.5 and 0.4 hours for the remaining full-box reads, respectively. Overlapping native offsets and server load can change those estimates.

### Which low modes survive unknown short wavelengths?

Let $A_{\rm lo}$ and $A_{\rm hi}$ map the low and high longitudinal modes into three-component velocities at the sampled sites. If the high modes are free, the low-mode data are

$$
P_\perp y = P_\perp A_{\rm lo} v_{\rm lo},\qquad
P_\perp = I-A_{\rm hi}A_{\rm hi}^{+}.
$$

Here $+$ denotes the Moore–Penrose pseudoinverse. Distinct modes can generate the same sampled velocities. Projecting the high-mode column space out of the sampled data shows precisely which low directions overlap it. With numerical band limitation at $0.10\,h\,{\rm Mpc}^{-1}$, the two ideal grids each identify all 116,920 real nonzero low degrees of freedom. Allowing arbitrary longitudinal power to $0.18\,h\,{\rm Mpc}^{-1}$ removes 116,890 of those directions in each split independently. The complete joint layout loses 2,290. Its null directions contain 1.57% of the low-mode shape weight used in the archived forecast. This weighting describes overlap of mode directions and supplies no external survey significance.

![Velocity calibration in the physical subcube and low-mode identifiability of the ideal full-box layout. The dashed threshold marks the existing signed calibration budget.](figures/staggered-z2-calibration.png)

### Transfer through an uneven halo window

We tested two constructed periodic phases with 0%, 3% and 12% unresolved velocity rms relative to the in-band field. The comparison uses the same sealed quadratic and quartic response and actual halo positions. In the full 1.9068 $h^{-1}{\rm Gpc}$ idealized box, the joint inverse explicitly projects out high modes through $0.182\,h\,{\rm Mpc}^{-1}$. It recovers each supported low coefficient to numerical precision. The halo velocities vary under the same constructed fields. The ordinary joint fit has a finite injected-error bound of 0.017–0.276% across the available nonzero-power controls. The nuisance-projected fit with the original halo velocities gives 0.035–0.075%. When the control halo velocities and their reference are both generated in the recoverable subspace, every known transfer meets the budget. This demonstrates exactly which tracer constraint the proposed measurement must supply. Varying the unresolved amplitude at fixed phases puts the first budget crossing for the ordinary joint fit at 3.77% and 4.57% of the in-band rms. A separate 6% calculation verifies the analytic interpolation of the normal equations. These thresholds apply to the two constructed fields and their halo window. A further fit at the measured particle apertures included modes to 0.14 h/Mpc. The control whose power was wholly within the fitted support recovered the expected response to 1e-16 in signed $B$. The measured disjoint-split fit was unidentified under this wider basis.

The physical result supports using real particle positions and the mathematical result identifies how shared short-wavelength signals can defeat split agreement. The joint reconstruction still needs the actual large-box velocities and a demonstrated treatment of their halo window. These experiments leave the Octic hypothesis and its distance-matched gravity rival viable. The observed acceleration scale remains an input.

### Full-volume particle measurement with the 1% archive

We read every one of the 262,144 native cells in the public gravity-only FLAMINGO 1% snapshot at redshift two. Across the two disjoint staggered lattices, this supplies 4,194,304 matched position and velocity samples. The transfer took 10.7 minutes from the first matched request to receipt of the final bank, using four concurrent requests on the existing worker. The median centroid displacement and maximum local particle radius are 14.06 and 4.77 $h^{-1}{\rm Mpc}$, respectively.

We compared an exact inverse for ideal native-cell centers with an iterative Fourier solution that averages its real-space operator over the 16 measured particle positions per cell. A degree-9 periodic spline on a 128$^3$ oversampled grid accelerates the transform. Direct evaluation of plane waves on 512 actual particle sites near the top of the fitted band agrees in relative rms to 1.5e-06, and the forward and adjoint operators agree to 4.3e-16 in their paired dot product. 5 of 5 normal-equation solves met their numerical residual tolerance. The low-field fit uses longitudinal modes through $0.10\,h\,{\rm Mpc}^{-1}$. The halo fitting interval and signed redshift-node definition are unchanged.

At the shortest tested wavelengths, the measured split correlation changes from 0.347 at ideal centers to 0.518 with particle apertures. With the aperture model the internally paired bounds for the real particle split, halo-window choice and mesh change are 0.3141%, 0.1200% and 0.5755%. The joined fit has a 0.0000% bound against a known band-limited field, and a 0.4229% bound when 12% unresolved velocity rms is added. Both controls generate the particle means by explicitly evaluating their Fourier phases on the measured locations. The halo control uses 1,447,414 real host positions in the two mass bins. 0 of 2 estimators meet the full 0.0366% criterion.

![Velocity-field agreement and recovery of a hidden response across the physically measured full box.](figures/staggered-z2-full-volume.png)

The full measurement gives a direct test of the staggered layout and its actual particle aperture. The calibrated tracer response still depends on the short wavelengths and on the spatial halo window. Its transfer under an independently specified competing gravity law remains to be measured.

### Interpolation and the halo mesh

Holding the joint particle coefficients fixed isolates the numerical origin of part of the real halo-mesh discrepancy. The original halo fit gives a paired 96³–128³ calibration bound of 0.5755%. Evaluating the matter templates with a fifth-order interpolant on a fixed 192³ mesh moves this bound to 0.0196% with cloud-in-cell assignment. Interlacing the fourth-order halo assignment and dividing by its analytic Fourier window gives 0.0000131%. The direct trigonometric audit gives relative rms errors of 2.3e-05 for the matter interpolation and 0.00039 for the Fourier assignment at the smaller halo mesh. The alternate halo selection still gives a bound of 0.1198% with the corrected estimator. The original particle split and unresolved-mode controls remain the tests of the primary reconstructed fields. [Interlaced Fourier assignment](https://doi.org/10.1093/mnras/stw1229).
 Repeating the hidden-response calculation on the corrected halo window gives a 0.4260% bound with the extra short wavelengths. The physical split difference gives 0.3279%. The new numerically stable mesh removes one failure mode and leaves those physical calibration checks in place.

## Can particles and halos share the short-wavelength velocity field?

The realized large-box study removed the halo mesh-change error and exposed a short-wavelength bias. A correction applied only to the particle field leaves shorter waves in the observed halo window. We therefore fit both measurements through their actual locations.

### A joint field with a tracer response

Let $u$ denote a periodic longitudinal field and let $P$ and $H$ denote the particle-aperture and halo-position operators. Let $D_j$ keep the science band and multiply its modes by $(k/0.10)^{2j}$. In the shared fit, the measured velocities are represented as

$$
\begin{aligned}
y_p &= Pu+e_p, \\
y_h &= H\left[u+\sum_{j=0}^{2}\beta_{2j}D_j u\right]+e_h.
\end{aligned}
$$

We fit the common field and the halo response together. The particle operator averages over the 16 measured positions at each site. We compare a band-limited fit through $0.10\,h\,{\rm Mpc}^{-1}$, a shared fit through $0.182\,h\,{\rm Mpc}^{-1}$, and a fit that allows the halo short modes to vary independently. Halo macrocells receive equal total weight, and each measurement role has unit total weight. The response is scored using the archived signed redshift-two moment and its 0.0366% error budget. Projected curvature removes the latent-field directions from the three response tangents. A clustered score covariance measures internal uncertainty conditional on the simulation, operator and weighting.

The particle and halo operators agree with direct trigonometric evaluation. A separate dense least-squares implementation reproduced the fitted signed moment within 8.8e-11 in a numerical control. A two-shell case has only two independent radial response directions, which verifies the curvature rank check. The main physical profiles use the M200c host interval $5\times10^{11}$–$10^{12}\,h^{-1}M_\odot$.

### Independent initial conditions at the same redshift

The L2p8_m9 volume contributes 4,096 sites in a 476.7 $h^{-1}{\rm Mpc}$ cube. We independently measured 10,648 sites and scanned 8,654,549 catalogue rows for the L1_m9 gravity-only snapshot at redshift two. Its fixed 22-cell crop is 468.19 $h^{-1}{\rm Mpc}$ on a side. The registered Panphasia regions are disjoint when expressed at the same octree level. The two runs share the cosmological simulation suite. The physical velocity fit treats each cropped region as periodic. [FLAMINGO initial phases](https://doi.org/10.1093/mnras/stad2419) · [Public archive](https://doi.org/10.1016/j.ascom.2026.101159).

The sealed 12%-rms shared-shortwave control on the independent geometry gives 0.1553% with the band-limited fit and 6.88e-07% with the shared fit. Adding an independent halo-only component to that control gives 0.0218% under the shared field and 8.07e-07% under separate high-wave freedom.

The measured velocities provide independent evidence about calibration stability. With the solver-refined shared model in the independent box, the disjoint particle comparison gives 0.7142% and the halo-window change gives 0.4100%. Both error bounds use aligned spatial blocks. There is one realization per volume, with different tracer windows. The sparse halo window in the large realization gives 14 affected registered fits at the original linear iteration cap. We retained those certificates and ran a separate stronger-ridge sensitivity on that data. The adjacent halo mass bin is recorded as a portability check.

![Joint response calibration in a distinct FLAMINGO realization and a measured Sahyadri field. The dotted line indicates the fixed allowable calibration error.](figures/joint-halo-calibration.png)

### Extending the short-wave cutoff

The dense, independent Sahyadri output at redshift 2.2559 has short-wave longitudinal rms 55.1% of its in-band rms over 0.114–0.182 $h\,{\rm Mpc}^{-1}$. The modes from 0.182 through 0.24 $h\,{\rm Mpc}^{-1}$ add 37.4% relative to the same in-band rms. These ratios describe a 200 $h^{-1}{\rm Mpc}$ simulation. We construct a known halo response from its measured velocities, sampled on rescaled physical particle apertures and real Sahyadri halo positions. The calibration bound is 6.92e-07% with the field cut at 0.182. Retaining the extra measured modes gives 0.1454% when fitting only through 0.182 and 7.21e-07% when fitting through 0.24. [Sahyadri simulation suite](https://doi.org/10.1088/1475-7516/2026/07/028).

0 of the three registered methods passed the complete physical and controlled criteria in both redshift-two volumes. The Octic hypothesis and the tuned gravity rival remain viable. The velocity calibration requires a measured short-wave and tracer model before this comparison can select between them.

## Do shorter waves or the crop boundary dominate the velocity error?

The shared particle–halo fit recovered a constructed response that used its own wavelength support. It still missed the allowance on original simulated velocities. We now keep both FLAMINGO particle apertures, halo windows, weights and responses fixed and change two assumptions independently. The Fourier support ends at 0.182 or 0.240 $h\,{\rm Mpc}^{-1}$. Each fit either enforces a periodic crop or includes a symmetric affine velocity gradient in the common velocity field. The affine term represents a uniform expansion and tide across the region, allowing different mean velocities on opposite faces. It adds six coefficients to the shared fit. The halo response still acts only in the 0.03–0.10 $h\,{\rm Mpc}^{-1}$ longitudinal Fourier band.

Each variant uses the same 0.0002 quadratic ridge. The earlier weak-ridge fits are reported in the preceding study and provide context for the sparse-volume convergence problem. The registered allowance for signed $B$ is 0.0366%. The same 64 spatial blocks supply paired errors throughout. Equal macrocell weights concentrate the 2.8 Gpc main halo sample from 8,495 raw positions to an effective count of 698, using the inverse sum of squared normalized weights. The 1 Gpc window has uniform weight across all 16,384 hosts. A low-rank numerical preconditioner treats high-weight halo rows without changing the loss. The numerical verification compares a direct Fourier and affine calculation with the matrix-free solve. The signed moment agrees to 9.6e-11 and the largest relative forward aperture residual near the new cutoff is 3.7e-07.

### Hidden response and original velocities

The hidden-response challenge adds two independently drawn ingredients. The shorter wavelength band has 37.4% of the in-band velocity rms, following the measured Sahyadri ratio. A common affine gradient has a 45 km/s rms over the uniformly sampled cube. Those amplitudes stress the fit under a precisely known transfer. They are conditional constructions on the measured FLAMINGO geometry. In the independently phased 1 Gpc crop the combined injection gives 0.7358% with the narrow periodic fit and 0.0021% when both terms are admitted.

In the 1 Gpc crop, the following pairs give the particle-split and halo-window bounds. **0.182 with a periodic crop** gives 0.7143% and 0.4100%. **0.182 with a common gradient** gives 0.6988% and 0.4084%. **0.240 with a periodic crop** gives 1.0478% and 0.5787%. **0.240 with a common gradient** gives 1.0261% and 0.5774%. 21 of 21 profiles converged and identified the response.

The 2.8 Gpc crop has no certified measured pair at these settings. 2 of 21 optimizer profiles converged and identified the response.

The sparse narrow periodic fit hit the outer limit on the combined injection. Mixing the four most recent accepted updates only when the loss decreased converged in 17 updates and gave a 0.7503% bound. This check uses the original objective and thresholds. The primary result retains the unresolved certificate.

The full independently phased sample gives the following paired contrasts. Cutoff with periodic faces gives -0.0618% ± 0.2147%. Gradient with the narrower cutoff gives -0.0059% ± 0.0286%. Cutoff-by-boundary interaction gives -0.0011% ± 0.0185%. The uncertainties are approximate 95% internal half-widths.

![Combined injection and measured split and halo-window bounds relative to the fixed allowance. Open markers indicate unresolved profiles.](figures/window-cutoff-calibration.png)

### What the comparison can distinguish

The independent dense Sahyadri velocity mesh gives transverse-to-longitudinal rms ratios of 0.0568% in the science band and 0.5856% in the extended band at 128 cubed resolution. The latter is 1.5913% at 64 cubed. This diagnostic samples the deposited matter velocity. Its mesh dependence limits any inference about physical circulation, and it does not measure the corresponding error in the halo response.

None of the four variants clears the combined requirement in both phases. The longer-wavelength response therefore remains sensitive to how simulated velocities are measured. The crop comparison specifically tests a common affine flow. More complicated boundary leakage, transverse velocity structure and differences between the halo and matter velocity fields remain available explanations. The numerical bounds condition on the fixed sampling geometry and ridge. The Octic hypothesis still supplies the absolute acceleration scale as an input. [Peculiar velocities and survey geometry](https://academic.oup.com/mnras/article/463/4/4083/2646482) · [Velocity divergence and curl in simulations](https://doi.org/10.1093/mnras/stv2179) · [Sahyadri simulation suite](https://doi.org/10.1088/1475-7516/2026/07/028).

## Can halo sampling explain the redshift-two velocity error?

The preceding cutoff and boundary experiment recovered a controlled response. Its original velocities still missed the precision required of the growth test. We now change halo weights while keeping the particle apertures, halo coordinates and periodic model fixed. For a halo in a cell with occupancy $n$, compare the preceding raw weight $1/n$ with $1/\max(n,32)$. Normalize each halo weight vector to one. The Fourier limit remains 0.182 $h\,{\rm Mpc}^{-1}$ and the signed allowance remains 0.0366%. Direct trigonometric fitting verified both objectives to 4.4e-10 in the signed moment.

In the original 2.8 Gpc crop, the same 8,495 halos give effective counts of 697.7 and 6,667.4. The effective count is the inverse sum of squared normalized weights. The earlier likelihood gives each nonempty macrocell the same total weight. The floor reduces the leverage of cells represented by only a few halos. The 2.8 Gpc particle-split bound is unresolved at equal cell weight and unresolved with the floor. The alternate halo-window bound with the floor is unresolved. The two fits certify 2 and 2 of five required numerical profiles. Neither weighting rule meets the fixed test in both original phases.

### The same halo count can give different coverage

The dense window gives a particle-split bound of 0.7143%. Uniformly thinning to the sparse window's total count and total overlap gives 0.7936%. Matching all 64 block occupancies, including unoccupied blocks, gives 1.1197% with equal cell weight and 1.1230% with the occupancy floor in the first draw. The second draw gives 1.0753% with equal cell weight and 1.0537% with the occupancy floor. The matched selections share one simulation phase. Their contrast with the uniform selection measures sensitivity to the arrangement of sites at fixed halo count. Weight and coverage effects both use paired spatial scores. [Sampling effects in halo velocity bias](https://doi.org/10.1103/PhysRevD.91.123512).

![Effective halo count and the original particle-split bound under matched weight and coverage changes. Open points indicate unresolved fits.](figures/halo-weighting-calibration.png)

### What remains in the held-out halo velocities

Two disjoint matter-only aperture reconstructions predict velocities at held-out central halos in common spatial blocks. Fit the response in three wavelength bands after allowing bulk and longer-wavelength terms. In the 0.075–0.10 $h\,{\rm Mpc}^{-1}$ band, the higher-minus-lower mass response is +7.35 percentage points (+0.60 to +14.10) in the dense phase and +6.21 percentage points (-14.94 to +27.37) in the sparse phase, with approximate 95% paired block intervals. The same dense geometry gives an absolute difference of 0.0020 percentage points in the common-response injection. The physical contrast conditions on the matter reconstructions and the deposited halo windows. Missing modes and sampling effects can contribute alongside tracer motion. An interval spanning zero in the independent sparse phase leaves the mass dependence without a replicated detection.

### What light and acceleration could decide

Use conformal Newtonian-gauge scalar potentials $\Psi$ and $\Phi$. Minimally coupled pressureless matter obeys the linear Euler equation. Taking its divergence in Fourier space gives $\theta' + \mathcal{H}\theta=k^2\Psi$. Primes denote conformal-time derivatives. Lensing measures a projection of $\Phi+\Psi$. A matched 3D reconstruction of both sides therefore tests the ratio $R=(\Phi+\Psi)/(2\Psi)$. With a calibrated matter density contrast and background geometry, write $A=-k^2\Psi/(4\pi Ga^2\bar{\rho}_m\delta_m)$ and $W=-k^2(\Phi+\Psi)/(8\pi Ga^2\bar{\rho}_m\delta_m)$. The two potentials imply $W=AR$. General relativity with smooth dark energy and negligible anisotropic stress predicts $A=W=R=1$ in this regime. [Lensing, growth and observability](https://doi.org/10.1103/PhysRevD.88.124035).

The identity proves a useful bound. For any positive $W,R$, the difference $\log W-\log R$ is $\log A$. At least one of $|\log W|$ and $|\log R|$ is therefore at least half of $|\log A|$. The bound is sharp at $W=\sqrt{A}$. The two observables share information. In a Gaussian comparison with freely profiled $W$, the squared separation is $(\log A)^2$ divided by the variance of $\log W-\log R$, including its covariance. A shared lensing map cannot provide two independent measurements of the same information. Lean checked the logarithmic identity, the sharp bound and the simultaneous-null condition. [Kernel-checked derivation](../verification/lean/PotentialClosure.lean).

Using the archived gravity amplitude and a fixed illustrative $\Omega_{m0}=0.31$, the model gives $A=1.1955$ and $R=0.8365$ at redshift 0.10 and $k=0.10\,h\,{\rm Mpc}^{-1}$. The same scale gives $R=0.9894$ at redshift two. A finite-difference calculation recovers $A$ independently from the sampled growing mode. The lower-redshift node has greater theoretical separation and a smaller available volume. Comparing its experimental power requires a forward model for the shared lensing and velocity windows, Euler derivative, density normalization and their joint covariance. A complete physical mechanism must also predict the absolute acceleration scale.

The velocity of a tracer has its own evolution. If $\theta_h=b_v\theta_m$, the force inferred from the uncorrected tracer is $b_v A + [2f/(3\Omega_m)]\,d b_v/d\log a$ in the linear subhorizon regime. A numerical adversarial check enforces $b_v=1$ at $z=0.70$ in general relativity and solves for the time evolution that exactly mimics the rival's force on the same background. At $z=0.10$ and the short scale above, that trajectory has $b_v=1.0545$. This sets a concrete demand on the experiment. Recovering the matter force requires separate knowledge of the tracer response and its time derivative, or a direct probe of $\Psi$. One route to an independent time-potential measurement uses the gravitational-redshift contribution to the odd part of a cross-correlation between two galaxy populations, with the velocity and selection terms forward modeled. [Gravitational redshift and the time potential](https://academic.oup.com/mnrasl/article/519/1/L39/6760004).

![Theoretical light-to-acceleration potential ratio for the archived gravity rival. The smooth-GR line is unity.](figures/potential-closure.png)

## Can two views of a moving clock distinguish the universes?

Einstein compared physical systems that an observer could confuse. An accelerating enclosure and a small laboratory held up against gravity provided the starting point for comparing identical clocks. He brought that comparison to a measurable prediction for the frequency of light. In his later lecture on method, he warned that physicists can mistake their own constructions for realities. Both habits matter here. We construct a rival that preserves what the telescope sees and work out which observation could force us to give it up. [Einstein's 1911 paper](https://sites.pitt.edu/~jdnorton/teaching/Einstein_graduate/pdfs/Einstein_GR_1911.pdf), [Einstein's Spencer lecture](https://doi.org/10.1086/286316).

### Two observers and one clock

Imagine one atom on a moving galaxy emitting two photons in opposite local directions at the same event. The two observers are static at equal lapse $N_o$ in a stationary idealization. The local static lapse at the emitter is $N_e$. In units with $c=1$, the emitted line gives $1+z_\pm=(N_o/N_e)\gamma(1\pm v_\parallel)$. For purely radial motion $\gamma^2(1-v_\parallel^2)=1$. The geometric mean of the two observed redshift factors is exactly $N_o/N_e$, even at finite radial velocity. A transverse speed produces the extra factor $\sqrt{(1-v_\parallel^2)/(1-v^2)}$. This is a controlled thought experiment with fixed atomic standards and counter-propagating rays at the emission event.

A second construction makes the lensing ambiguity explicit. For fixed source and observer events and the same coordinate trajectories, $g_{\mu\nu}\mapsto e^{2\omega}g_{\mu\nu}$ preserves the unparameterized light paths. Proper times along the trajectories rescale by $e^\omega$. The frequency along a fixed ray is $-u\cdot k$. The emitted-to-received frequency ratio gains the factor $e^{\omega_o-\omega_e}$. In first-order conformal Newtonian gauge, $\Psi\mapsto\Psi+\omega$ and $\Phi\mapsto\Phi-\omega$, so the lensing potential sum agrees. The source distances, magnifications and free-fall histories require their own calculations. The construction does not specify field equations for the two metrics. [Conformal optics in perturbed cosmology](https://academic.oup.com/mnras/article/497/2/2078/5870120).

### A survey can weight the same velocities twice

We see each galaxy from one direction. Let $P=3\hat I/2$ be the density-correlated time-potential term in the normalization of Sobral Blanco and Bonvin, and let $G$ denote their $\hat G$, the velocity term from the even multipoles. Strip off the known prefactors at each $(z,k)$ and initially consider the corrected odd component $Q=P+(1+z)\partial_zG$. Their construction uses a finite difference across adjacent redshift bins to constrain the velocity slope. For a tapered, matched weight $w(z,k)$, integrate by parts at fixed $k$. Then
$$
  \int wP\,dz\,dk=\int wQ\,dz\,dk+\int \partial_z[(1+z)w]\,G\,dz\,dk .
$$
The boundary term is zero when $w$ vanishes there. The derivative weight can be realized as a difference of two positive-weight velocity measurements with known normalization. The same identity holds for arbitrary differentiable $G(z,k)$. It changes the observable required from the even multipoles. A wide- or large-angle dipole still needs its own geometrical subtraction. [Published dipole estimator and forecast](https://doi.org/10.1093/mnrasl/slac124), [Survey geometry and angle kernels](https://doi.org/10.1088/1475-7516/2017/01/032).

A known Doppler or linear selection coefficient $b(z,k)$ multiplying $G$ changes the signed weight to $\partial_z[(1+z)w]-bw$. A term proportional to $G^2$ requires its own calibration and covariance. The magnification and evolution coefficients depend on the observed tracer samples. If the signed weight lies outside the row space of the measured even kernels, a smooth perturbation of $G$ can leave those data and the odd signal fixed while shifting $P$. The two count-based examples have rank 2 and 4 before including the signed row. In each example it adds one along a smooth velocity perturbation. Measuring both signed lobes closes that gap in the controlled test. Injections with known Doppler and selection terms preserve the raw dipole to floating-point precision while changing the projected clock term by 0.0462 and 0.0501 in units of the normalized smooth reference. The finite-difference, analytic and exact discrete checks are in the release. Known geometric subtraction, a common tracer velocity, matched scale response, and independently calibrated selection remain conditions of the example. [Algebra checked in Lean](../verification/lean/ClockPotential.lean).

### What wavelengths the instruments can compare

For the archived designer amplitude and a fixed illustrative $\Omega_{m0}=0.31$, the strongest quoted point has $R=0.8365$ at $z=0.10$ and $k=0.10\,h\,{\rm Mpc}^{-1}$. Smooth GR with negligible anisotropic stress predicts unity. Project both fields onto the same positive weight derived from the public SDSS BOSS DR12 number counts and the published ACT angular range. Use $H n^2/\chi^2$, radial edge tapers, and an angular-to-Fourier projection constrained to $0.03$–$0.10\,h\,{\rm Mpc}^{-1}$. Apply the common Weyl normalization as a conditional thought experiment. The projection moves both model ratios closer to unity. These weights diagnose the radial and angular coverage. At the fixed 95% support criterion, zero of eight existing LOWZ bands and five of eleven CMASS bands pass. A LOWZ analysis would need newly selected scale weights. The observed angular masks, distinct tracer selections, and joint cross-correlations require a fit in estimator space. [ACT DR6 and BOSS measurements](https://doi.org/10.1103/PhysRevD.111.043535).

| BOSS sample | Effective redshift | Matched $R_w$ | Required $\sigma_{\log R}$ for $3\sigma$ | Bias allocation | Optimistic reference separation in $\sigma$ |
| :--- | ---: | ---: | ---: | ---: | ---: |
| LOWZ | 0.340 | 0.908 | 3.22% | 1.07% | 0.57 |
| CMASS | 0.557 | 0.946 | 1.84% | 0.61% | 0.25 |

The last column pairs the published per-bin projected SKA clock errors at a $32\,h^{-1}\,{\rm Mpc}$ minimum separation with an illustrative 10% Weyl error and the most favorable allowed noise correlation. The Gaussian first-order variance of the logged ratio is $\sigma_W^2+\sigma_P^2-2\,{\rm Cov}(W,P)$ when $\sigma_W$ and $\sigma_P$ refer to the logged amplitudes. Finite fractional errors are used as approximate log errors in the reference. Even this favorable benchmark gives a separation below one standard deviation in each window. It uses two distinct survey summaries and supplies no likelihood for observed data.

A configuration-space dipole shell covers many Fourier modes. In the controlled CAMB kernel, 39%–61% of the absolute $kP(k)j_1(kd)$ weight is in the retained band over the six registered separations between 32 and $160\,h^{-1}\,{\rm Mpc}$. The fraction measures kernel support and is neither a probability of signal detection nor a likelihood weight. Phase cancellation means that a single $k=\pi/d$ assignment cannot give the response.

![At left, the conditional potential contrast under the ideal point and two count-derived windows. At right, the absolute dipole kernel weight in the three Fourier regions.](figures/time-potential-windows.png)

### What would make us change our minds

The BOSS large-angle detection is a geometric combination of even correlations. The smaller-scale CMASS shell analysis reports a 2.7-standard-deviation asymmetry driven by scales around $10\,h^{-1}\,{\rm Mpc}$, where nonlinear halo dynamics matter. DES Year 3 measures four compressed Weyl amplitudes. The reviewed releases do not supply a jointly covaried direct time-potential amplitude on the registered common support. This collection cannot choose between the two fixed responses. An observation with the required precision, masks, velocity weights and calibration can reject either fixed prediction under the same preregistered rule. An independent sample must then reproduce the difference. [BOSS dipole geometry](https://doi.org/10.1088/1475-7516/2017/01/032), [CMASS small-scale shell](https://doi.org/10.1093/mnras/stx1421), [DES Year 3 Weyl amplitudes](https://doi.org/10.1038/s41467-024-53363-6).

In a separate check of the present-normalized Octic background, take two universes with the same dimensionless matter fraction and Octic coefficient. Let one have $H_0=60$ and the other $H_0=80$ km s$^-1$ Mpc$^-1$. Change each acoustic ruler inversely to $H_0$. The 15 synthetic radial, transverse and volume-distance ratios agree to floating-point precision. The present $\ddot a/a=-q_0 H_0^2$ differs by a factor of 1.7778. Independently fixing the physical matter density or the ruler removes this freedom. The existing shape calculation has no equation determining that dimensional input.

Einstein's 1917 cosmological term frames a second thought experiment. Imagine keeping all laboratory force and mass measurements fixed while adding a constant to the energy density. In general relativity the constant shifts the effective cosmological term unless a change in the bare term or a new mechanism compensates it. An explanation of cosmic acceleration must give the observed absolute scale from independently fixed inputs and survive another observation it did not use. The fixed perturbation response studied here leaves that scale as an input. [Einstein's 1917 paper](https://einstein-virtuell.mpiwg-berlin.mpg.de/VEA/SC79182752_MOD1044538897_SEQ1550488920_SL993646326_en.html), [Weinberg's review of the cosmological constant problem](https://doi.org/10.1103/RevModPhys.61.1).

## Can a different observer break the dark-energy tie?

The scientific work behind *Interstellar* began with an observer's camera. James, von Tunzelmann, Franklin and Thorne propagated bundles of light rays through Kerr geometry and calculated what the camera received. The same discipline applies here. Place a clock and a lens at the same location, then follow which modes the instruments can recover. Next imagine two universes with identical laboratory couplings and a different constant vacuum energy. Ask how much their curvature must change. [Interstellar's published ray-bundle method](https://doi.org/10.1088/0264-9381/32/6/065001).

### Look at the same galaxies with a different camera

We combine the public SDSS DR7 flux-limited table of 583,362 galaxies, the archived NYU angular random catalogue, and the actual Planck PR3 and PR4 (2018-like) lensing masks and convergence harmonics. The angular random catalogue describes the parent footprint. The estimated weighted intersection is 16.20% of the sky for PR3. In $0.07\le z< 0.13$, it contains 243,460 galaxies. With an absolute $r$ magnitude cut of $-20.5$, the bright and faint median redshifts are 0.1080 and 0.0912. This is a measured difference in radial selection. The released table gives rounded comoving distances and absolute magnitudes. Recovering the odd velocity and clock terms requires the apparent-magnitude selection, spectroscopic completeness, and common multipole covariance. [Galaxy catalogue](https://doi.org/10.1051/0004-6361/200913687), [Planck lensing data](https://doi.org/10.1051/0004-6361/201833886).

On the actual mask, 16.8% of the computed mixing weight into $\ell=9$–28 comes from input multipoles outside that range, within the analyzed mixing matrix. We compute raw convolved galaxy–convergence cross-spectra as a diagnostic using both releases. The public PR4 map variant gives a separate geometric check. The numerical noise forecast uses the released PR3 minimum-variance convergence reconstruction noise table. [PR4 map reconstruction](https://doi.org/10.1088/1475-7516/2022/09/039).

### How much gets through the lens

Spherical Bessel functions integrate the response across wavelengths at each sky multipole. In the fixed-geometry scalar approximation the difference transfer is
$$
\Delta T_\ell(k)=
\frac{3\Omega_{m0} H_0^2 \ell(\ell+1)}{2 c^2 k^2}\int_{\chi_1}^{\chi_2}
d\chi\,\left(\frac1\chi-\frac1{\chi_s}\right)\frac{D(k,\chi)}{a(\chi)}
\,j_\ell(k\chi)\,[R(k,\chi)-1].
$$
Here $\chi_s$ is the background source distance. The target matter modes and the gravitational time potential are supplied exactly to the ideal observer. By conditioning on the common $\Psi$, the lens difference has the factor $R-1$. The CMB path uses the recombination distance and the optical diagnostic uses a single plane at $z_s=0.70$. The score, $\sum_\ell (2\ell+1) C_\ell^{\Delta\kappa\Delta\kappa}/N_\ell$, is the expected squared separation with known modes and diagonal map-noise covariance. Assigning the rest of the line of sight to the observer makes the test more favorable. The shared-area column uses the geometric mode-count approximation. The score uses an instrument-noise model and treats the measured cross-spectra as a projection check.

| Redshift shell | Planck full-sky $\sigma$ | Shared-area $\sigma$ | Optical $\sigma$ | Optical area (deg²) |
| :--- | ---: | ---: | ---: | ---: |
| 0.07–0.13 | 0.44 | 0.18 | 1.00 | 3,874 |
| 0.02–0.22 | 0.99 | 0.40 | 2.08 | 902 |
| 0.02–0.30 | 1.42 | 0.57 | 2.72 | 528 |

For the measured catalogue shell to $z=0.22$, the favorable Planck calculation reaches 0.99 standard deviations over the whole sky or 0.40 on the observed overlap. The $z=0.30$ shell is a geometric stress test. The catalogue supplies the same selected objects in that range as it does through $z=0.22$. Two quadrature grids and scalar adaptive integration agree. The published HSC Year 3 source density of 19.9 arcmin$^{-2}$ gives a pure shape-noise threshold of about 902 deg$^2$ for three standard deviations in the $z=0.02$–$0.22$ shell. The optical calculation assumes complete overlap, all sources at one redshift, and a known unrelated foreground and clock signal. It is a requirement for survey design. [HSC source catalogue](https://doi.org/10.1093/pasj/psac006), [radial shear nulling](https://doi.org/10.1093/mnras/stu1861).

![Conditional sensitivity and finite curvature response. Separate markers show the two Planck footprints and the optical shape-noise example. The shaded region is excluded by the fixed-action stable metric bound.](figures/nearby-vacuum.png)

### Add vacuum energy while keeping the same action

In general relativity and a smooth Octic stress component, a constant shift with $\Delta p=-\Delta\rho$ changes $\ddot a/a$ by $\kappa\,\Delta\rho/3$ at fixed other densities, where $\kappa=8\pi G$ in units with $c=1$. The Octic expansion law needs a physical scale in its input.

For metric $f(R)$, keep the action and $\kappa$ fixed. The constant-curvature field equation is $Q(R)=2f-RF=4\kappa\rho_{\rm vac}$, where $F=df/dR$. Its derivative is $B=F-RF_R$. On a smooth positive-curvature branch with $F>0$, $F_R\ge0$, and $B>0$, the local curvature response is $dR/d\rho_{\rm vac}=4\kappa/B$. The spin-two coupling at this same background is $\kappa/F$. Relative to that normalization the response is $F/B\ge1$. The conditions restrict the result to the healthy branch adjoining the chosen constant-curvature solutions. [Metric stability conditions](https://doi.org/10.1103/PhysRevD.75.083504).

The same obstruction has a finite form. Let $\lambda=R_2/R_1$ and $\beta=F(R_2)/F(R_1)$. Since $F$ is nondecreasing and $(F/R)'=-B/R^2< 0$, $1\le\beta\le\lambda$ and $F(R_1 x)/F(R_1)\le\min(x,\beta)$. Integrate the identity
$$
Q(R_2)-Q(R_1)=2\int_{R_1}^{R_2}F(R)\,dR -R_2 F(R_2)+R_1 F(R_1).
$$
Writing $x=4\kappa\,\Delta\rho/[F(R_1)R_1]$, the upper cap is $x\le\beta(\lambda-\beta)$. Maximizing over $\beta$ gives $x\le\lambda-1$ for $1\le\lambda\le2$ and $x\le\lambda^2/4$ for $\lambda\ge2$. Thus a stable branch within a doubling of its curvature responds to a positive vacuum shift at least as strongly as GR calibrated at the initial spin-two coupling. At large positive shifts the bound still forces growth of curvature if the branch remains healthy. The theorem applies along a stable branch of constant-curvature solutions with a fixed action. [Lean verification](../verification/lean/VacuumOffset.lean).

### The fate of the two proposed mechanisms

The archived designer response is more specific than the preceding class result. In its prescribed flat future, the regular homogeneous mode obeys $u''=(1-e)u'-2eu$ where $e=d\log H/d\log a< 0$ and primes denote derivatives in $\log a$. Positive $u,u'$ imply $u''>u'$ on this branch. Integration gives $u(a)\ge1+u'(1)(a-1)$. The tensor coefficient $F=1-\alpha u$ must therefore lose positivity at finite $a\le 51,544$ when continued at the fixed positive amplitude. A solver in $\log a$ and a separate solver in $a$ put the zero of the scalaron trace slope at $a=10.4507$ and the zero of $F$ at $a=35,389$. The first is a change in the sign of the local constant-curvature stability expression. The second is a loss of the positive tensor kinetic coefficient. These are future properties of the exact archived extension, beyond the domain tested by the survey.

The logarithmic braiding branch passes a different test. A change in the constant vacuum term at fixed action changes the scalar velocity and keeps $H=h$ in the homogeneous equilibrium. Its defining relation is $\log u=s-(\rho-3h^2)/(2\alpha)$. Repeating the calculation with one bare vacuum value and three allowed choices of $h$ yields three different de Sitter curvatures. The classical cancellation evaluated here leaves the acceleration scale among the action parameters. The next real test of a proposed mechanism is to fix all its inputs from independent physics and obtain both the scale and a second prediction. [Bernardo’s self-tuning branch](https://doi.org/10.1088/1475-7516/2021/03/079) and [verified braiding scale freedom](../verification/lean/SolutionBraidingScale.lean).

## Can the strong interaction set the acceleration scale?

The proposed QCD explanation of cosmic acceleration requires a particular vacuum response at very low curvature, a **positive term linear in $H$**, with the coefficient fixed by the particle theory. The flat-space subtraction sets the zero for this response measurement. The gravitational mechanism would also have to keep the acceleration scale stable when other fields shift the vacuum energy. We tested both claims within the response laws that can be written down explicitly. [Klinkhamer and Volovik, Phys. Rev. D 79, 063527](https://doi.org/10.1103/PhysRevD.79.063527).

### The infrared origin of the published term

Take $H>0$ on a sequence of weakly curved de Sitter geometries and define $C(H)=[\rho(H)-\rho(0)]/(\Lambda_{\rm QCD}^3H)$. With the prescription of Appendix A, $N_c^2-1=8$ and the change in the radial integral with an ultraviolet cutoff $K$ is
$$
C_{\rm glue}(H;K)
= -\frac{N_c^2-1}{4\pi^2}\arctan(K/H).
$$
At any fixed $K>0$ this tends to $-1/\pi$. The integrand uses a gauge-fixed effective gluon energy and a stipulated infrared replacement. This reproduces the published negative sign. The microscopic proposal of a positive contribution still needs the quark and nonlocal dynamics that change the sign.

The dependence on a singular infrared denominator can be made precise. Replace it by a superposition of $(k^2+m^2+H^2)^{-1}$ with finite signed measure $\nu(dm)$ on $m\geq0$, subtract at $H=0$, and integrate the radial momentum to infinity. Then
$$
C_\nu(H)=-\frac{1}{\pi}\int\frac{H}{\sqrt{m^2+H^2}+m}\,d\nu(m).
$$
The weight is between zero and one. It tends to zero at every positive $m$ and to one at zero. Dominated convergence with respect to the total variation of $\nu$ gives **$C_\nu(0^+)=-\nu(\{0\})/\pi$**. In this family, a gapped distribution or an integrable gapless continuum gives zero slope. A gap $m_\star>0$ gives the bound $|C_\nu(H)|\leq H\,|\nu|([0,\infty))/(2\pi m_\star)$. A positive slope would require a negative net weight at zero, which a nonnegative superposition cannot supply. The quantities $m$ and $\nu$ belong to this kernel representation. Their relation to the gauge-invariant spectrum of full QCD is an independent question. The statement concerns this family of responses. [Lean verification](../verification/lean/QCDCurvature.lean).

The calculation passes 42 comparisons with independent radial and spectral quadrature. A regular covariant local curvature expansion has zero slope by $R=12H^2$. As another control, a free compact four-form on a round four-sphere has nonzero topological susceptibility in the flat limit and exponentially small residual stress as $H\to0$, after fixing the constant flat term. Write $x=q^2V_4/2$ for the flux spacing $q$. Poisson summation equates the magnetic-flux sum to $Z(x,0)=\sum_n e^{-xn^2}$. The energy density from $-\partial_{V_4}\log Z$ in units of $q^2/2$ is the weighted mean of $n^2$, asymptotic to $2e^{-x}$, with $x=4\pi^2q^2/(3H^4)$. The susceptibility follows from shifting $n\mapsto n-\theta/(2\pi)$. It tends to $q^2/(4\pi^2)$. Both sums and their volume derivatives agree in the numerical replay. This exact example shows that nonzero topological susceptibility alone permits a zero linear slope. Deformed QCD with a finite spatial region supplies a separate example of an inverse-size response, so a general exclusion of global effects would require stronger premises. [Flux quantization](https://doi.org/10.1088/1126-6708/2000/06/006) · [Deformed QCD](https://doi.org/10.1103/PhysRevD.86.065029).

![Vacuum slope as curvature is reduced for the specified gluon and control kernels, and the expanding branch response to a fixed-action vacuum shift. The superposition with a negative massless weight is a mathematical control.](figures/qcd-curvature.png)

### What the lattice measurement determines

Yamamoto measured a fermion current in a quenched Euclidean expanding lattice with an imaginary Lorentzian Hubble parameter. The current varies linearly in that setup. Lee et al. cite this result in a peer-reviewed cosmological model with $\rho_{\rm DE}=C\Lambda_{\rm QCD}^3 H\beta(z)$ and a phenomenological transition function $\beta$. Their inference uses the late-time expansion to constrain the model. The microphysical question is the sign and magnitude of $C$ in the same theory's invariant stress tensor. [Curved-spacetime lattice calculation](https://doi.org/10.1103/PhysRevD.90.054510) · [Lee et al., ApJ 1012, 172](https://doi.org/10.3847/1538-4357/aeb9cc).

On a round Euclidean four-sphere $V_4=8\pi^2/(3H^4)$, the current is obtained by varying $W=-\log Z$ with respect to its source, whereas the invariant stress is obtained by varying the volume. A source-independent term proportional to $V_4^{3/4}$ leaves all normalized current measurements unchanged and shifts the stress by a term proportional to $H$. The numerical control gives identical current readouts for three different slopes, including both signs. This establishes the identifiability limit of that measurement. A metric variation or an independent identity relating the two derivatives is needed. Nine named primary products were reviewed, including the recent phenomenology, the original lattice paper, spherical lattice methods and publicly released thermal and topological results. The curved vacuum stress needed for this test appears in none of those products. [Source audit and measurement protocol](../verification/QCD-CURVATURE-EVIDENCE.md).

A direct calculation can combine the stresses at $H,2H,4H,8H$, taken with common renormalization and state prescriptions, with weights $(-64,84,-21,1)/(28\Lambda_{\rm QCD}^3H)$. The weights remove constant, $H^2$ and $H^4$ terms and preserve a linear contribution. For equal independent stress errors this multiplies $\sigma_\rho/(\Lambda_{\rm QCD}^3H)$ by **3.85**. Actual correlated ensembles require their measured covariance. At $H/\Lambda_{\rm QCD}=0.01$, the reference signal requires per-geometry precision of about **$2.3\times10^{-6}$** $\Lambda_{\rm QCD}^4$ for a three-standard-deviation sign measurement under that idealized noise model. These are design values for a future calculation.

### Acceleration, vacuum shifts and local conservation

Put $b=C\Lambda_{\rm QCD}^3$ and fix $b$ and $M_{\mathrm{red}}=(8\pi G)^{-1/2}$. The equation $3M_{\mathrm{red}}^2H^2=bH+\Delta\rho$ has a positive vacuum root $H_*=b/(3M_{\mathrm{red}}^2)$ for $b>0$ at zero offset. The negative gluon coefficient computed for the prescribed kernel admits only $H=0$ on the nonnegative branch. Using 200 MeV in the convention of the original paper, an independent reference of 2.24 meV would require $C=0.00265$ if other constant terms cancel. This conversion follows the fixed-input calculation. It is the required value, and its microscopic derivation remains open.

Even with a positive coefficient, differentiation at the positive root gives $dH^2/d\Delta\rho=2/(3M_{\mathrm{red}}^2)$, twice the GR response at the same $M_{\mathrm{red}}$. Adding vacuum density equal to the baseline density changes $H^2/H_*^2$ to $(3+\sqrt{5})/2$. The fixed-coefficient linear term can neither keep the curvature unchanged under a shift nor supply the missing cancellation. These results concern the homogeneous background and admit an additional adjustment mechanism only if independently specified. The corresponding metric $R-M\sqrt R$ truncation is a different model. At its positive-curvature vacuum, its response is $4/3$ of GR when normalized at equal spin-two coupling. [Fixed-action theorem](../verification/lean/VacuumOffset.lean).

For a comoving region with physical volume $V\propto a^3$, local conservation gives $d(\rho V)=-p\,dV$. With $p=-\rho$, the density stays constant and the energy in the region grows in proportion to $V$. For a separately conserved component with density $bH$, the pressure is $-bH-b\dot H/(3H)$. The dust example checks pressure work directly and its effective equation of state approaches $-1$ as $H$ approaches its positive constant. The energy is finite for a finite region at finite $a$. A generic expanding spacetime has no global time-translation symmetry that would give this region a conserved total energy. The model's fractional contribution $b/(3M_{\mathrm{red}}^2H)$ decreases with $H$ at fixed $b$. A much faster inflationary expansion would dilute this fraction if the same low-curvature law applied. Its validity at inflationary curvatures is a separate question.

The next quantitative condition is a directly matched stress calculation of the signed slope with dynamical quarks, or an independently derived nonlocal action giving that stress. The local covariant control, the spectral superposition, and the homogeneous background identify distinct conditions such a completion has to pass. [Registered conditions](../verification/QCD-CURVATURE-PROTOCOL.md) · [Numeric replay](../verification/results/qcd-curvature.json).

## Can early inflation set the late acceleration?

If the same curvature-squared term produced early inflation and responded to the electroweak crossover, the primordial fluctuations give an independent way to set its strength. The electroweak plasma then supplies a measured-input source through the departure of its pressure from $\rho/3$. The question is whether the theory actually keeps enough of that response to accelerate the present universe. We tested a single fixed local action and gave a separate retention mechanism the most favorable evolution consistent with its assumed rate bounds. [Electroweak proposal](https://doi.org/10.1103/PhysRevD.80.083001) · [Primordial spectrum](https://doi.org/10.1051/0004-6361/201833887).

### What the two freely falling observers would measure

Let $M=(8\pi G)^{-1/2}$ in natural units. At fixed four-form integration constant, take the Legendre energy to be $\rho_i+\epsilon_2 x^2/2$ and the curvature coupling to be $K_0+K_1x$, where $x=q-q_i$, $\epsilon_2>0$, and $K_0=M^2/2$. Write $\mathcal A=K_1^2/\epsilon_2$. The auxiliary equation at constant curvature gives $\epsilon_2 x=K_1R$. Eliminating $x$ gives the action density
$$
\mathcal F(R)-\rho_i-\Delta\rho
 = K_0R+\frac{\mathcal A}{2}R^2-\rho_i-\Delta\rho .
$$
For a maximally symmetric vacuum the metric trace is $2\mathcal F-R\mathcal F'=K_0R=2(\rho_i+\Delta\rho)$. The same result follows by substituting the auxiliary equation directly into $(K_0+K_1x)R=2(\rho_i+\Delta\rho+\epsilon_2x^2/2)$. Thus **the fixed local action selects zero permanent vacuum acceleration at $\rho_i+\Delta\rho=0$**. A freely chosen $\rho_i$ restores the free cosmological-constant input. Stability of the massive scalar degree of freedom for positive $\mathcal A$ leaves this algebraic result intact. An excited small-amplitude scalaron oscillates about its quadratic minimum. Its cycle-averaged pressure approaches zero in the regime $H\ll M_s$, so such oscillations dilute as matter. The proof concerns constant-curvature endpoints and this specified local action. [Lean verification](../verification/lean/ElectroweakCrossover.lean).

Release two neighboring freely falling observers in each universe with the same initial separation and zero relative velocity along their separation vector. In the local limit they measure $\ddot L/L=\ddot a/a$. For the two vacuum endpoints, $R=12\ddot a/a$, so their measured tidal accelerations differ by
$$
\Delta(\ddot L/L)=\frac{\Delta\rho}{3M^2}.
$$
Both universes have the same Einstein coupling in the action. The residual change in the local tensor kinetic coefficient for the stated Higgs-scale offset is $3.01\times10^{-56}$. A direct geodesic-deviation solve reproduces growth of the separation as $\cosh(\sqrt{\ddot a/a}\,\tau)$ on the shifted branch and constant separation in the unshifted vacuum. In the smooth GR realization of the Octic hypothesis the same additive vacuum stress changes its tidal acceleration by the same amount at fixed matter and Octic state. That realization still needs its own absolute normalization. [Previous fixed-action test](../verification/NEARBY-VACUUM-REPLAY.md) · [Replay and data](../verification/ELECTROWEAK-CROSSOVER-REPLAY.md).

### How much can the thermal trace leave behind?

With $\Theta=\rho_{\rm SM}-3p_{\rm SM}$, the radiation-dominated background gives $R_{\rm SM}=\Theta/M^2$ and the tracked vacuum term is $S(T)=\mathcal A R_{\rm SM}^2/2$. Separate evaluations from the tabulated pressure and energy and from $w$ agree within tabulation rounding. We retain the whole Standard Model trace, which gives the proposed mechanism credit for the smooth thermal contribution as well as the crossover. The independently computed crossover is $159.5\pm1.5$ GeV with about 5 GeV width. [Standard Model thermodynamics](https://doi.org/10.1088/1475-7516/2015/07/035) · [Lattice crossover](https://doi.org/10.1103/PhysRevD.93.025003).

In the inflation-normalized test the local coefficient satisfies $\mathcal A=M^2/(6M_s^2)$. The single-field $R^2$ potential and $A_s$ give $\mathcal A$ between $9.33\times10^8$ and $1.326\times10^9$ across $N=50$–60. This uses the primordial amplitude and an explicit e-fold sensitivity range. It assumes the same coefficient at both epochs. The measured late acceleration is excluded from this normalization. [Inflation model](https://doi.org/10.1016/0370-2693(80)90670-X) · [Planck amplitude](https://doi.org/10.1051/0004-6361/201833887).

For the phenomenological history $\dot r=\Gamma(S-r)$ with $r=0$ initially and $\Gamma\ge0$, the integrating factor gives a nonnegative weighted average of earlier $S$ and the initial value. Thus $r$ cannot exceed the peak drive even with perfect retention. For a pointwise rate cap $\Gamma_{\max}$, the fastest possible increase at fixed $r$ is obtained by using the cap while $S>r$ and zero while $S\le r$. Scalar ODE comparison makes its final value an upper bound over all admissible schedules. Two integrators agree across nine combinations of window and cap. The cap $2H(T_c)$ is an illustrative inverse radiation-era age, independent of the observed late-time scale. The table uses the upper e-fold case $N=60$ at the central primordial amplitude. [Published passive response](https://doi.org/10.1103/PhysRevD.80.083001).

| Active window (GeV) | Peak-drive scale (meV) | Upper bound with cap $2H(T_c)$ (meV) |
| --- | ---: | ---: |
| 157–162 | 1.433 | 0.705 |
| 150–170 | 1.454 | 0.950 |
| 100–300 | 1.799 | 1.295 |

![The thermal trace gives the drive in the conditional $R^2$ normalization. Even the broad window and exact optimal nonnegative retention remain below the late-scale benchmarks.](figures/electroweak-crossover.png)

These are fourth roots of energy density. The broad-window maximum occurs near 270 GeV in the full thermal table. The physical electroweak crossover is near 160 GeV. Including that broader maximum and adding the one-standard-error upward variation in $\mathcal A$ still yields only 42.1% of the 2.24 meV reference density. The independent late check is Pantheon+ with the SH0ES Cepheid calibration. Its flat $\Lambda$CDM parameter summary implies a density fourth root of 2.325 meV. A low-density corner formed from the two marginal errors gives 2.258 meV, with no joint probability interpretation. The unfrozen local action at the same matter density gives deceleration. The thermal window near the crossover is too weak even for positive present-day acceleration at that matter density. [Pantheon+ and SH0ES, Table 3](https://doi.org/10.3847/1538-4357/ac8e04).

Extending the single-field slow-roll comparison to larger $N$ illustrates the size of the normalization change required. Under perfect retention the central five-GeV window needs $N\ge150.2$ to reach just the 2.24 meV reference. The resulting tilt is $n_s=0.9869$ using the same potential and amplitude. Its distance from the Planck tilt center is 5.24 of the reported marginal errors. This is a sensitivity calculation, with no joint likelihood or combined significance claim. The fixed local action still has the same zero-offset trace equation at larger $N$. [Planck inflation](https://doi.org/10.1051/0004-6361/201833887).

### The measurement that could change the verdict

An alternative response must determine the low-curvature susceptibility and the amount retained after the crossover in the same microscopic dynamics. In the central window their product must be about $7.92\times10^{9}$ in the dimensionless normalization $\mathcal A\eta$, with $\eta$ the fraction of the peak drive retained. A 10% density prediction needs that product at about 10% precision if the thermal trace is known accurately enough. At the cap $2H(T_c)$ the susceptibility would need to be about $1.35\times10^{11}$. These numbers are requirements, not fitted values assigned to the model.

The paired-universe test adds a separate requirement. For the reference constant offset of the tree-level Higgs-well depth, the transferred fraction would have to be below $2.13\times10^{-55}$ to shift the late density by less than one observed-density unit. A passive decay of a preexisting offset on a common thermal history would need integrated damping $\int\Gamma\,dt\gtrsim125.9$. The same five-GeV window at the central rate cap supplies at most 0.0636. Applying the offset after freeze leaves the fixed-action tidal response exactly additive. The open input is a microphysical vacuum stress response with a measured or independently calculated normalization and retention along the thermal history, along with a mechanism that cancels a constant offset. [Registered conditions](../verification/ELECTROWEAK-CROSSOVER-PROTOCOL.md) · [Numerical comparison](../verification/results/electroweak-late-comparison.json).

## Can the past light cone set the acceleration?

Barrow and Shaw proposed varying the bare cosmological constant in the gravitational action restricted to an observer's past light cone. A classical history must make this action stationary. A constant change of the matter vacuum can be absorbed by the varied bare constant. The remaining effective curvature might then be fixed by measurable matter and geometry. We tested both claims and used a stellar clock to check how much additional information is required. [Causal variation proposal](https://doi.org/10.1103/PhysRevLett.106.101302) · [Homogeneous calculation](https://doi.org/10.1103/PhysRevD.83.043518).

### What the clocks measure after a vacuum shift

Write $\Lambda_{\mathrm{eff}}=\lambda+8\pi G\rho_{\mathrm{vac}}$. A uniform increase $\Delta\rho$ translates a stationary history to $\lambda-8\pi G\Delta\rho$ at unchanged $\Lambda_{\mathrm{eff}}$. This is a change of integration variable when the measure and support permit the translation. The stationary equations require the translated saddle to remain admissible. Full equality of the weighting of histories also needs a compatible measure. A fixed truncated interval can exclude the translated saddle.

With the physical matter, radiation and boundary data fixed, the paired histories have the same $H(a)$ and local tidal acceleration. Two neighboring observers released in free fall measure $\ddot\ell/\ell=\ddot a/a$ in the limit of small separation. It is unchanged in both signed tests. Smooth Octic with an unchanged field state and fixed-bare-constant Einstein gravity are additive-offset controls. For the positive hypothetical Higgs-well-magnitude offset they change the tidal acceleration by $1.53\times10^{19}$ $\mathrm{s}^{-2}$. The offset is a thought experiment. [Registered conditions](../verification/CAUSAL-PAST-PROTOCOL.md).

### Inverting the causal constraint

Set $a=1$ at the same photon temperature. Let $H_u=100\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ be a unit and normalize the physical vacuum density to $L=\Lambda_{\mathrm{eff}}/(3H_u^2)$, spatial curvature to $K=k/H_u^2$, and the matter, baryon and radiation densities to $M$, $B$ and $R$ in units of $3H_u^2/(8\pi G)$. Then $E(a)^2=R a^{-4}+M a^{-3}-K a^{-2}+L$, where $E=H/H_u$. The freely falling observable today is $H_u^2(L-M/2-R)$ and $\Omega_k=-K/E(1)^2$.

In dimensionless conformal time $u$ let $r=u_0-u$ and let $A=\partial_L\ln a$ at fixed $u$. The leading homogeneous equation takes the form
$$
2K\int_0^{u_0} a^2[(2/3)r^3+u r^2]A\,du
=
S\int_0^{u_0} a r^3 A\,du,\qquad S=\zeta_{\mathrm b} B
$$
in the paper's matter prescription. Both kernels are positive for the expanding histories here. Matching the observation temperature after taking the conformal-endpoint derivative specifies the event at which histories are compared. Varying the endpoint to hold temperature fixed during the action derivative adds a separate term. Finite differences of the conformal-time action independently recover the fixed-endpoint derivative and confirm the extra term to $1.39\times10^{-10}$ and $6.76\times10^{-8}$, normalized to the larger action term. The legacy setup reproduces $\Omega_k=$ $-0.005538$ when its measured late vacuum fraction is inserted. [Field equations](https://doi.org/10.1103/PhysRevD.83.043518) · [Replay](../verification/CAUSAL-PAST-REPLAY.md).

For the inverse calculation we withheld the measured acceleration and $H_0$. With the same exact physical densities and curvature $K=$ $0.0027961$, the stationary relation admits both $L=0.04$ and $L=0.30$ when $\zeta_{\mathrm b}$ is 0.5349 and 0.500, respectively. These histories give opposite signs for today's tide. The variation in the baryon coefficient is within the original chiral-bag estimate. At fixed $\zeta_{\mathrm b}=0.50$, varying the physical curvature also admits both acceleration signs. The conformal curvature expansion parameter for the two illustrated histories is below 0.08. The example is an identifiability result for the leading homogeneous model. [Baryon density from primordial deuterium](https://doi.org/10.3847/1538-4357/aaab53) · [Blackbody temperature](https://doi.org/10.1088/0004-637X/707/2/916).

The homogeneous stress tensor fixes the pressureless energy source in the Friedmann equation. The fully matched on-shell matter action and its boundary terms supply an additional input to the causal constraint. For example, replacing the baryon term with a pressureless particle worldline action changes the inferred curvature while preserving the same matter stress. If the dark matter also supplies a worldline term, the leading source combination becomes $S=\zeta_{\mathrm b}B+\zeta_{\mathrm{dm}}(M-B)$. These replacements are controls with specified matter actions. The all-particle control reaches $K u_0^2=$ 0.88, outside the range for a precision prediction using only the leading-curvature expression. [Microscopic fluid action](https://doi.org/10.1103/PhysRevD.97.064018) · [On-shell ideal gas](https://doi.org/10.1103/PhysRevD.105.104005).

### A stellar clock and independent survey geometry

The oldest metal-poor globular cluster population gives $13.39\pm0.10_{\mathrm{stat}}\pm0.23_{\mathrm{sys}}$ Gyr since formation. At formation redshift 20 the additional delay is 0.178 Gyr. With the same early physical densities the causal model gives $\rho_{\mathrm{DE}}^{1/4}=$ 2.318 meV and $\Omega_k=$ $-0.005691$. Flat GR with a constant vacuum term gives 2.307 meV using the same clock. Varying formation redshift from 11 to 30 changes the causal central estimate over 2.255–2.339 meV. The matter density here is a conditional Planck physical-density input. The late supernova and Cepheid benchmark inferred under flat $\Lambda$CDM is 2.325 meV. [Stellar age and systematics](https://doi.org/10.1088/1475-7516/2025/10/030) · [Pantheon+ and SH0ES](https://doi.org/10.3847/1538-4357/ac8e04).

![The left panel shows the common physical curvature for two stationary histories whose local accelerations have opposite signs. The right panel compares the frozen, stellar-age-calibrated geometry predictions with the correlated BOSS measurements.](figures/causal-past.png)

At redshift 0.61 the Alcock–Paczynski ratio $F_{\mathrm{AP}}=D_MH/c$ is 0.724999 for the causal model and 0.726683 for the age-matched flat model. This observable cancels the common acoustic ruler. Across the three actual BOSS DR12 BAO bins, the predicted difference is 0.074 standard deviations even at fixed calibrated ages. For a three-standard-deviation separation from this one bin with the two central curves fixed, the required total fractional precision is 0.077% against 3.54% in the published covariance. General curved GR can reproduce the same background with its curvature and vacuum parameters chosen accordingly. [BOSS DR12 consensus measurements](https://doi.org/10.1093/MNRAS/stx721) · [Stellar-clock comparison protocol](../verification/CAUSAL-PAST-CLOCK-PROTOCOL.md).

### What would make this an absolute-scale prediction?

To predict the density to 10% by inverting this relation near the project reference requires an uncertainty of $1.61\times10^{-5}$ in $K$ if the matter action is known. At fixed $H_0$ this means $3.58\times10^{-5}$ in $\Omega_k$. If the physical curvature is known, the effective matched matter-action source must be known to 0.57%. The primordial baryon-density uncertainty alone contributes approximately 14.9% relative uncertainty in the predicted density if the other inputs are fixed. The stellar-clock alternative would need an uncertainty of about 0.21 Gyr under the same early-density and homogeneous-history conditions. These single-input targets are local sensitivities of the leading-curvature equation. An observational error budget would require the higher-curvature corrections and the covariance of the independent inputs. The present evidence verifies the constant-shift saddle property under its domain assumptions and leaves the absolute prediction undetermined. The following chapter tests the published leading kernel against the full correlated curvature data and examines its explicit null-boundary reduction.

## Which matter action does the sky permit?

Consider two clocks that fall freely a small distance apart. In a homogeneous universe the acceleration of their separation measures $\ddot a/a$. An expansion history determines that observable, yet several microscopic descriptions can generate the same history. We work backward from geometry to the matter response required by a proposed causal action. This gives an empirical constraint on the response and an elementary check on the gravitational boundary term. [Original causal proposal](https://doi.org/10.1103/PhysRevD.83.043518) · [First decision rule](../verification/MATTER-BOUNDARY-PROTOCOL.md).

### Reading a matter coefficient from the microwave sky

Let $\zeta_{\mathrm b}$ multiply the nonrelativistic baryon contribution to the causal action per unit rest-mass density. Shaw and Barrow estimated $\zeta_{\mathrm b}\simeq0.50$ in a chiral-bag model, with a rough 30% spread. We transformed each weighted draw of the Planck 2018 nonflat cosmological posterior through their leading homogeneous equation. Each draw supplies its own curvature, Hubble rate and physical matter densities. The registered dust-plus-radiation baseline sets the cold dark matter action source to zero. We also propagated one massive thermal neutrino with pressure contributing to the causal source. The table uses this thermal calculation and the chiral-bag band $[0.35,0.65]$. In the joint chains, the registered baseline changes both 95% limits by less than 0.0001 and gives the same posterior weight in the chiral-bag interval. [Planck Collaboration VI, Eq. 47b](https://doi.org/10.1051/0004-6361/201833910) · [Curvature test protocol](../verification/MATTER-BOUNDARY-CURVATURE-PROTOCOL.md).

| Geometry used | Median $\zeta_{\mathrm b}$ | 95% interval | Weight in band |
|:--|--:|:--|--:|
| Planck temperature, polarization and lensing | 0.742 | $[-0.108,1.461]$ | 22.1% |
| Same CMB data plus pre-DESI BAO | $-0.057$ | $[-0.370,0.228]$ | 0.227% |

The shift comes with the BAO distance information. The joint chains reproduce $\Omega_k=0.00073\pm0.00192$. Nine of their 4,688 stored draws fall in the chiral-bag interval. Their weights supply the quoted 0.227%, with a contiguous-block jackknife uncertainty of 0.078 percentage points. The largest sampled coefficient is 0.458. This finite tail supports no extrapolation to a discovery significance. Each probability refers to the indicated observable combination and the Planck nonflat $\Lambda$CDM sampling prior. A physical mechanism with a different cosmological likelihood or prior would require its own analysis. [Original Planck archive](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/) · [Draw-level calculation](../verification/python/matter_boundary_planck.py).

Allowing a constant cold dark matter source $\zeta_{\mathrm c}$ constrains the linear combination $\zeta_{\mathrm b}\omega_b+\zeta_{\mathrm c}\omega_c$. At fixed $\zeta_{\mathrm b}=0.50$, the joint chains require $\zeta_{\mathrm c}=-0.104$ with a 95% interval $[-0.160,-0.052]$ in the published leading equation. A positive cold-particle term increases the discrepancy. A negative coefficient here describes a contribution to the variational action. The measured cold matter density remains positive. Changing the massive-neutrino prescription to a fixed-particle action moves the baryon interval to $[-0.399,0.200]$. [Matter-source sensitivity](../verification/results/matter-boundary-backwards.json).

![Left, spatial-curvature information projected onto the required baryon coefficient under the published causal equation. Right, curvature-response integrands in a unit-depth homogeneous universe with a scale factor linear in conformal time. The shaded area on the right integrates to one sixtieth in the common action units.](figures/matter-boundary.png)

### A boundary benchmark with an exact answer for each prescription

We compared the published reduced action to a direct evaluation of the Einstein–Hilbert, cosmological and null-boundary terms with a pressure reference for the on-shell matter action. Write $T$ for the conformal depth of the observer, $\eta$ for the integration time, $r=T-\eta$, and $S_K(r)$ for the comoving angular distance. Define $V_K(r)=\int_0^r S_K(x)^2\,dx$. We choose the null chart $u=f(\eta+\chi)$, $w=f(\eta-\chi)$ with $S_K(\chi)f'(\chi)=f(\chi)$ and $f'(0)=1$. This sets the initial conformal two-sphere area to $4\pi r_{\rm chart}^2$. For closed spatial slices $f(x)=2\tan(\sqrt K x/2)/\sqrt K$. Its open-slice continuation uses the hyperbolic tangent.

In units of $4\pi/\kappa$, integrating the comoving bulk once by parts and adding the angular expansion and inaffinity on the null face gives a geometric action $\int a^2 W\,d\eta$, where

$$
W_{\rm face}=2K V_K(r)+S_K(r)^2\,\frac{f''(2\eta-T)}{f'(2\eta-T)}.
$$

A second computation took the Ricci scalar directly from the conformal metric in the null chart and integrated both the bulk and surface terms there. Nine closed, flat and open controls agree in total action within $1.1\times10^{-14}$ of the sum of the absolute bulk and null actions. The initial York contribution and the regulated corner area times the logarithm of the lapse tend to zero for the radiation-like controls. With $\mathcal L_{\rm m}=p$ the bulk curvature used in the comoving check is the rest-frame spatial Ricci component. The derivation and the precise boundary data are recorded for independent examination. [Null-boundary prescription, section III](https://doi.org/10.1103/PhysRevD.83.043518) · [Null-boundary normalization and joints](https://doi.org/10.1103/PhysRevD.94.084046) · [Action audit](../verification/MATTER-BOUNDARY-ACTION-AUDIT.md).

The published first-order weight is $W_{\rm pub}=K(2r^3/3+\eta r^2)$. Expanding our explicit face calculation gives $W_{\rm face}^{(1)}=K(r^3/6+\eta r^2/2)$. Their difference has the simple form

$$
W_{\rm pub}-W_{\rm face}^{(1)}=\tfrac12 K T (T-\eta)^2.
$$

For $T=1$ and $a(\eta)=\eta$, the two action slopes with respect to $K$ are $1/36$ and $1/90$, respectively. The difference is the integral of $\eta^2(1-\eta)^2/2$, equal to $1/60$. At fixed $K$ and $T$ this term also changes when the effective vacuum density changes. In the positive-curvature benchmark the extra vacuum derivative is $8.1734\times10^{-4}$ in our action units. A centered finite difference of the unreduced action independently confirms the directly evaluated derivative to better than $2\times10^{-10}$ relative on the three physical benchmarks.

This is an unresolved boundary-prescription discrepancy under our reading of the primary paper. A contribution equivalent to this integrated null-sphere area at first order would reconcile the two kernels. An independently derived state functional, generator normalization or matching condition could supply it. An independent derivation can test the missing contribution with the single integral above before committing to a cosmological simulation. The explicit face action gives a joint 95% baryon interval $[-0.171,0.106]$. Adding $K T S_K^2/2$ as one specified finite-curvature continuation recovers $[-0.370,0.228]$. These are sensitivity calculations on the same draws. [Independent coordinate implementations](../verification/python/matter_boundary_audit.py) · [Fixed-endpoint derivatives](../verification/results/matter-boundary-backwards.json).

### Can one history satisfy the causal rule at every observing time?

Return to the published leading equation. Let $A=\partial_L\ln a$ at fixed conformal time, $F=a^2A$ and $G=aA$. Write $S_{\partial}$ for the coefficient of the variation of the matter action, in physical density units. Requiring one classical history to be stationary on each nested past cone gives

$$
G(T)S_{\partial}(T)=2K\,[F(T)+T F'(T)/3].
$$

Four endpoint derivatives recover this local source from the cubic causal integral. Conversely, integration by parts reproduces the original integral because $u(T-u)^3F(u)$ vanishes at both ends. The usual dust coefficient is constant. In the fixed $L=0.30$ benchmark, the required constant source for one cone is 0.010830 today and 0.005757 when $a=0.5$. The latter is 46.8% smaller. Under smooth expanding radiation-plus-matter FLRW evolution with a constant vacuum, the local response is analytic for positive time on its connected expanding branch. In the radiation limit it approaches $6Ka$, which precludes a nonzero constant on an open interval of that analytic solution. The matter-dominated asymptote is $26Ka/3$. A single term adjusted to the radiation coefficient falls short by $4/13$ in the matter scaling limit. These asymptotes concern the specified homogeneous action kernel. Radiation-era particle microphysics would require its own matching.

For a local bulk effective pressure $P_{\rm eff}=p-\mathcal L_{\rm m}$ the relevant response is proportional to $d(a^4P_{\rm eff})/da$. An integration constant in $a^4 P_{\rm eff}$ is invisible in this variation. This is a precise example of a physical input the expansion history alone cannot recover. Shaw and Barrow explicitly allow different histories to dominate for observers at different times. Applying the classical stationarity condition to one shared history adds a requirement to their proposal. Redshift labels in this test identify modeled events. A clock at present observes one history. [Shaw and Barrow, discussion of observer times](https://doi.org/10.1103/PhysRevD.83.043518) · [Exact kernel tests](../verification/results/matter-boundary-exact.json).

### Physical cross-checks at two scales

For a fixed occupied free rest mode the vacuum-normalized amplitude is $e^{-im\int d\tau}$. We recovered it from a number-projected fermion determinant and from evolution of the state. A field redefinition can remove the phase from every bulk time step. Transforming the endpoint state restores the measured relative phase. Similarly, summing the proper times of comoving particles cut by a null cone agrees with a conserved-fluid action when both entry and exit flux are included. These examples distinguish a zero on-shell bulk integrand from the phase of a prepared particle. They leave the appropriate quantum state of the cosmological boundary open. [Relativistic fluid actions](https://doi.org/10.1088/0264-9381/10/8/017) · [Canonical sector projection](https://doi.org/10.1103/PhysRevD.95.094506).

A laboratory check comes from the OffSpec neutron interferometer. Its measured vertical phase coefficient was $10.619\pm0.009$ rad nm$^{-3}$ against $10.618\pm0.024$ from its calibrated geometry. The horizontal control was $-0.037\pm0.015$ against zero, and its value moved with the Sagnac correction. Both cosmological prescriptions can share this laboratory limit. [de Haan et al., sections III–V](https://doi.org/10.1103/PhysRevA.89.063611).

At $z=2.334$, three stellar-age-calibrated histories predicted $F_{\rm AP}=D_M/D_H$ of 4.488, 4.472 and 4.456 for $\zeta_{\mathrm b}=0,0.5,1$. The eBOSS Lyman-alpha auto- and cross-correlation grids give a best ratio of 4.166 and a unit profile-likelihood interval $[3.988,4.347]$ after profiling one common acoustic ruler. The respective $\Delta\chi^2$ values from the survey optimum are 2.96, 2.69 and 2.40. A single ratio would need about 0.240% total fractional precision to separate the two most distant fixed histories by three standard deviations. Current stellar-age uncertainty also moves the forecasts farther than their separation. Curved GR can reproduce any of these metrics exactly if its geometric parameters are free. [Survey measurement](https://doi.org/10.3847/1538-4357/abb085) · [Frozen prediction and replay](../verification/MATTER-BOUNDARY-REPLAY.md).

The next chapter derives the coefficient for a specified microscopic state, locates the discrepancy within the geometric formulas and tests it by varying the full action. The empirical tension already warrants revising the status of this restricted rival in our paper. Both the origin and the absolute magnitude of dark energy remain open.

## What fixes the light-cone boundary term?

A freely falling observer can normalize the frequency of a photon at reception. The field equations then determine its redshift along the ray. A quantum amplitude for the observer's past also needs a prescription for its phase on the boundary. Two phase prescriptions can assign different vacuum energies to the same candidate spacetime even when every clock and photon on that spacetime agrees. We ask which choices are already fixed by the Shaw–Barrow action and where additional matter physics enters. Throughout this chapter $\mathcal I=\kappa I/(4\pi)$, $K$ is spatial curvature, $L=\Lambda/3$, and $T$ is a fixed ordinary conformal depth. The numerical universes in this chapter are constructed controls. [Shaw and Barrow, accepted manuscript, Sec. III](https://arxiv.org/abs/1010.4262v2) · [Journal article](https://doi.org/10.1103/PhysRevD.83.043518).

### Which boundary data determine the generator?

Write $S_K(\chi)$ for the comoving angular distance, with $S_K(0)=0$, $S_K'(0)=1$ and $S_K''=-K S_K$. A central regular double-null chart has $u=f(\eta+\chi)$ and $w=f(\eta-\chi)$. Matching the central worldline and the initial slice fixes the odd extension of $f$. The initial conformal two-sphere area condition gives $S_K f'=f$. This first-order equation leaves a constant choice of coordinate unit. Taking $f'(0)=1$ yields $f(\chi)=2\tan(\sqrt K \chi/2)/\sqrt K$ for positive curvature, its hyperbolic continuation for negative curvature and $f(\chi)=\chi$ in flat space. In all three cases $f''/f'=Kf/2$. The remaining constant rescaling drops out of this logarithmic rate when expressed in the original coordinate.

On a single cone let $q=2\eta-T$. Changing the rate by $KT/2$ reproduces precisely the area contribution identified in the preceding chapter. It requires replacing $f'(q)$ by a multiple of $f'(q)\exp(KTq/2)$. This changes the initial conformal area and fails the regular odd extension for $KT\ne0$. More directly, two observers with different conformal depths require different rates at the same $q$. A single relabeling of their common chart cannot supply the term. A new state phase proportional to $KT\int a^2 S_K^2\,d\eta$ could supply it if physics specified its coefficient and the clock defining $T$. [Generator and endpoint checks](../verification/results/null-state-generators.json).

A conventional alternative is to make the null action invariant under changes of generator parameter. For the orientation used here, the expansion counterterm contributes $-\int\ln(\ell|\Theta|)\,dA$, with area per unit solid angle $A=a^2 S_K^2$. Its change cancels that of the null segment and the two joints. The arbitrary constant length $\ell$ drops out between zero-area endpoints. We verified the cancellation on full and truncated cones, including an affine photon generator whose frequency at reception is one. Those tests compare parametrizations of the same completed action. Adding the counterterm changes the action itself. [Lehner et al., Appendix B](https://doi.org/10.1103/PhysRevD.94.084046).

The distinction is measurable in the mathematics. In a unit-depth universe with the profile $a(\eta)=\eta$ held fixed as $K$ varies, the direct curvature slope is $1/90$. The counterterm adds exactly $1/60$, giving $1/36$, the value of the long paper's leading formula. Instead fix a radiation field's early conserved charge, so its solution changes with curvature. The completed slope is now $1/30$. The bare and leading slopes stay $1/90$ and $1/36$. Holding the profile fixed and holding the particles fixed happen to agree for the bare action in this example. They distinguish the completed action.

### Where the two reductions separate

In the area-normalized chart the metric is $C^2(-dt^2+dr^2+r^2 d\Omega^2)$. Set $\sigma=\ln C$. On the cone $r+t=f(T)$, the null integrand is $-d(C^2r^2)/dt-C^2r^2(\sigma_t-\sigma_r)$. The second term is the outward flux of the vector density with components $(-C^2r^2\sigma_t,C^2r^2\sigma_r)$. Combining its divergence with the angular Einstein equation in the pressure reference gives the integrated density $-2C^2r\sigma_r$. The endpoint areas and the fluxes through the cutoff slices were kept in the calculation. The finite-cut and full-cone checks agree within $7.1\times10^{-15}$ on the scale of the separate bulk and surface actions. [Tensor derivation](../verification/python/null_state_tensor.py) · [Finite-curvature tests](../verification/results/null-state-geometry.json).

Evaluating instead the geometric scalar defined in Eq. (8) of the accepted manuscript gives a local difference. In its notation the volume scalar from the oriented flux is $C^{-2}(-2\sigma_{rr}+2\sigma_r^2)$. Equation (8) gives $C^{-2}(-\sigma_{rr}-4\sigma_r/r-3\sigma_r^2)$. The difference survives integration on the same cone. In addition, the first-order evaluation preceding Eqs. (22)–(25) and the geometrical definition in Eq. (8) agree on a radiation power law but separate on a dust power law. The following slopes are derivatives of $\mathcal I$ with respect to $K$ at zero curvature and unit depth in the pressure reference.

| Expansion at zero curvature | Direct null surface | Geometric scalar, Eq. (8) | Leading source reduction |
|:--|--:|--:|--:|
| $a=\eta$ | $1/90$ | $1/36$ | $1/36$ |
| $a=\eta^2$ | $1/280$ | $1/112$ | $1/120$ |

This identifies a specific equality for an independent derivation to challenge. The angular normalization, the orientation of the flux, the initial cap, the radial stress in the transformed chart and the data held fixed are stated in the replay. A microscopic state contribution could change the total phase. Its form would have to work on both histories and on variations of the vacuum parameter. [Derivation and source versions](../verification/NULL-STATE-REPLAY.md) · [Published stationarity equation, Eq. (3)](https://doi.org/10.1103/PhysRevLett.106.101302).

### A sign theorem for a specified matter state

Choose a local scalar with action density $P(X)=X^2$ and $X=-\nabla_\mu\phi\nabla^\mu\phi/2$. It has pressure $P$, energy density $3P$ and a conserved shift charge. In units $\kappa=1$, choosing $\phi'=\sqrt{2}$ makes the expanding solution obey $a'^2=1-Ka^2+La^4$. The observer depth, initial charge and curvature are fixed when $L$ varies. The matter phase on the boundary carries no extra term. This is a particular field with the radiation equation of state. [Scalar stress tensor](https://doi.org/10.1016/S0370-2693(99)00602-4) · [Fixed-charge protocol](../verification/NULL-STATE-FIXED-CHARGE.md).

**Proposition.** For the direct homogeneous action in this state, the sign of $\partial_L\mathcal I$ is the sign of $K$ throughout the connected, strictly expanding branch before the first conjugate point. At $K=0$ every admissible $L$ is stationary. At nonzero $K$ no admissible $L$ is stationary.

To see this, let $r=T-\eta$ now denote the ordinary comoving distance along the face. Write the direct action as $\int a^2 W_K\,d\eta$. Its exact angular kernel satisfies

$$
\frac{W_K}{K}=\int_0^r (r-x)S_K(x)\,dx
+\frac{S_K(r)^2}{2}\,[f(\eta-r)-f(-r)] .
$$

The first term is strictly positive in the cone interior. The second is nonnegative because $f$ increases. At fixed $\eta$, differentiating the Friedmann time integral gives

$$
a_L=\frac{\sqrt{D(a)}}{2}\int_0^a\frac{x^4\,dx}{D(x)^{3/2}}>0,
\qquad D(x)=1-Kx^2+Lx^4 .
$$

It follows that $\partial_L\mathcal I=2\int a a_L W_K\,d\eta$ has the stated sign. At $K=0$ the bare kernel vanishes identically. An independent variation of the unreduced gravitational and scalar action reproduces the derivative in 30 expanding histories. At $K=L=0$ its mixed derivative $\partial_K\partial_L\mathcal I$ is $1/3150$ for the direct face and $1/1400$ for the source's leading reduction. Thus the discrepancy affects the equation that selects a vacuum. The expansion counterterm also changes that equation. At the same flat fixed-charge point it contributes $\partial_L\mathcal I=-3/1400$. [Full-action finite differences](../verification/results/null-state-charge.json) · [Formal sign lemmas](../verification/lean/NullBoundaryState.lean).

### A particle contribution restores a branch

Introduce a conserved population of massive comoving particles with action minus mass times proper time. The local stress is pressureless. Its on-shell action makes a definite contribution to the boundary problem. Let $s$ be the early radiation slope and let $4m$ multiply $a$ in the conformal Friedmann equation. In dimensionless variables $d=mT/s$, $k=KT^2$ and $\lambda=L s^2T^4$, the expansion $y=a/(sT)$ obeys $y'^2=1+4dy+\lambda y^4-ky^2$, with the prime now taken in $\eta/T$. The particle term in the action is $-12d\int y V_k\,d(\eta/T)$, where $V_k$ is the comoving sphere volume per unit solid angle. [Particle-state protocol](../verification/NULL-STATE-DUST.md) · [Relativistic fluid actions](https://doi.org/10.1088/0264-9381/10/8/017).

At $\lambda=0$ the two derivatives of the direct stationarity equation with respect to $k$ and $d$ are $1/3150$ and $-1/1260$. The implicit-function theorem gives a local branch through $k=d=0$. For small $d>0$ and small $|\lambda|$,

$$
\frac{k}{d}=\frac52-\frac{3}{22}\lambda+O(\lambda^2)+O(d).
$$

The long-paper reduction instead gives $k/d\to10/9$ at $\lambda=0$ for the same particles. The limiting curvature predictions differ by a factor $9/4$. In a synthetic test with $d=0.02$ we generated the curvature $k=0.04894693$ by varying the unreduced action. Inverting with the separate response integral recovered the input $\lambda=0.13$ to $6\times10^{-9}$. In the dilute limit, the ratios for $\lambda=0$ and $0.1$ differ by 0.01365. With all other inputs fixed, a Gaussian standard error of 0.00455 in $k/d$ would separate those two controls at three standard deviations. This precision belongs to the constructed model.

![Vacuum derivative in controlled expanding universes. Left, its sign follows curvature at fixed radiation charge. Right, a positive particle component produces a zero whose location depends on the boundary reduction. Open circles evaluate the unreduced gravitational and matter action. All plotted quantities are dimensionless.](figures/null-state.png)

Freely falling comoving pairs on any one of these histories measure $\ddot a/a=L-s^2/a^4-2m/a^3$ in proper time. A boundary prescription affects which history is selected. The local clock experiment reads the same value for every prescription evaluated on the same history. The dimensionless inverse still uses $T$, $s$, $m$ and the matter action. The scale of acceleration in our Universe remains to be explained. A decisive extension would derive the baryon and cold matter contribution $Q(a)=\kappa a^4(P-\mathcal L_{\rm m})$ from independently specified particle and boundary data, and test $2\int a a_L W_K=\int a_L V_K Q'(a)$ on a realistic history. [Numerical particle test](../verification/results/null-state-dust.json) · [Reproduce this chapter](../verification/NULL-STATE-REPLAY.md).

## What does one proton fix?

A proton is a bound state. The energy needed to propagate that state includes its quarks, gluons and binding energy. Which part of that energy enters a cosmological action evaluated on our past light cone? This question matters in the proposal of Shaw and Barrow. Their leading estimate assigns about one-half of the baryon rest energy to the action. At the curvature studied in the preceding chapters, changing that coefficient from 0.5000 to 0.5349 changes which of two histories can be stationary. Two nearby freely falling test masses would separate at an accelerating rate in one history and at a decelerating rate in the other. [Shaw and Barrow, *Physical Review D* (2011)](https://doi.org/10.1103/PhysRevD.83.043518).

### The phase of the whole proton

Consider a stable nucleon at rest. Fix its spin and baryon number at the ends of the experiment and divide its propagation amplitude by the vacuum amplitude in the same metric. In QCD the Euclidean two-point function of a nucleon operator has the spectral representation

$$
 C(\tau)=\sum_n |Z_n|^2 e^{-(E_n-E_\mathrm{vac})\tau}, \qquad
 -\partial_\tau \ln C(\tau)\ \longrightarrow\ m_N .
$$

The interpolating operator must have nonzero overlap with the ground state. Changing that overlap changes the early approach to the limit. The real-time ground-state phase for slow motion in a smooth metric is $-m_N\int ds$ in units $c=\hbar=1$. A lapse perturbation $\delta N$ along a resting trajectory, supported away from both endpoints, therefore gives $\delta S=-m_N\int\delta N\,dt$. Equivalently, the integral of the conserved total stress tensor generates translations. With relativistically normalized states its forward matrix element is $2p^\mu p^\nu$. The rest-energy coefficient is one in units of the measured inertial mass. Pure QCD supplies the stable bound-state argument. For the physical proton we use its measured mass as the low-energy input and neglect soft-photon radiation. CODATA gives $m_pc^2=938.27208943(29)$ MeV. [CODATA 2022 adjustment](https://doi.org/10.1103/RevModPhys.97.025002).

We tested propagation using the public CalLat nucleon correlators from 1,000 gauge configurations of the a12m130 ensemble. A correlated joint exponential fit to two sink operators at lattice times 8–12 gives $aE=0.5758\pm0.0053$ and $\chi^2=3.72$ for seven degrees of freedom. Resampling adjacent configurations in groups of five gives $0.5758\pm0.0050$. Moving the window one time slice earlier or later gives 0.5825 or 0.5704. This spread is comparable to the quoted statistical error and is consistent with residual excited-state sensitivity. A second minimization fitted both operator amplitudes and the energy simultaneously. The values here are in lattice units and come from a single ensemble. [Chang et al., *Nature* (2018)](https://www.nature.com/articles/s41586-018-0161-8) · [Released correlation functions](https://github.com/callat-qcd/project_gA) · [Analysis and uncertainties](../verification/results/one-baryon-correlator.json).

A different collaboration computed the proton's gravitational form factors. Its dipole fit gives $A(0)=1.011(37)$ and $J(0)=0.506(25)$, compared with the conserved total momentum and spin values of 1 and $1/2$. The alternative $z$ expansion gives 1.079(44) and 0.520(55) on the same ensemble. The finite-momentum response is more informative about internal structure. With $Q^2=-t$ in the Breit frame and $m$ the ensemble nucleon mass, the spin-averaged energy form factor divided by $m$ is

$$
 \mathcal{E}(Q^2)=A(-Q^2)+\frac{Q^2}{4m^2}\big[A(-Q^2)-2J(-Q^2)+D(-Q^2)\big].
$$

At $Q^2=0.25\ \mathrm{GeV}^2$ we recover 0.6734 and 0.6651 from the two fitted forms. A direct contraction of external Dirac spinors gives the same result throughout the reported range to numerical precision. The dipole energy radius is about 0.726 fm from the rounded published parameters. These quantities describe a lattice calculation with one spacing, a pion mass near 170 MeV and an approximate scale. The finite-momentum values are evaluations of the published fits. Our reconstruction preserves the reported marginal errors and supplies a linear upper envelope for unknown parameter correlations. [Hackett, Pefkou and Shanahan, *Physical Review Letters* (2024)](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.132.251904) · [Numerical reconstruction](../verification/results/one-baryon-pole.json).

### What a boundary clock would have to do

Shaw and Barrow define a vacuum-subtracted phase using a path integral at fixed particle charges. They estimate it by integrating the on-shell chiral-bag Lagrangian. The free-quark bulk term vanishes in that prescription, giving $\zeta_b=1-M_q/M_N\simeq 1/2$ at their chosen bag radius. A projected one-nucleon propagator retains the quark contribution through the full energy eigenvalue. Identifying these two operations requires a derivation of the states imposed at the boundary. The proton momentum fraction carried by quarks is a different observable from the phase assigned to this boundary.

Let $J_B^\mu$ be a conserved baryon number current and $\tau_\star$ the reading of a specified material clock. Take positive flux as outgoing. A possible extra joint clock and matter phase is

$$
 B_\alpha=\alpha m_N\int_{\partial\mathcal{M}}\tau_\star J_B^\mu d\Sigma_\mu .
$$

For a single worldline this contributes $\alpha m_N(\tau_\mathrm{out}-\tau_\mathrm{in})$. It vanishes in the zero-baryon sector, adds when regions are joined and conserves particle number. Holding both boundary readings fixed gives the same endpoint contribution on both arms of a closed interferometer. A passive change of basis also cancels when the initial state, final state and readout are transformed consistently. A *physically applied* phase can be distinguished with a different experiment. Prepare two coherent branches with the same baryon number and different final clock readings, fix a readout that mixes the branches, and measure their interference. The relative phase shifts by $\alpha m_N\Delta\tau_\star$. Tracing over both outcomes gives the same total probability for every $\alpha$.

Summing over unobserved final matter states gives a sharper check. Pair two histories and form the influence functional $F=\mathrm{Tr}(U_+\rho U_-^\dagger)$. With a common final readout and a single proton, $F=\exp[-i m_N(\tau_+-\tau_-)]$. It equals one on the diagonal. Its phase derivative with respect to the proper-time difference there is still $-m_N$. For a stationary mixture the derivative gives the mean energy and the leading loss of visibility gives its variance. We checked both against explicit evolution in a finite Hamiltonian with an arbitrary common final unitary. A phase physically applied in proportion to each history's clock reading shifts the derivative. This distinction survives the sum over final states. [Feynman and Vernon, *Annals of Physics* (1963)](https://doi.org/10.1016/0003-4916(63)90068-X).

Within a restricted class this example exhausts the freedom. Suppose the unwrapped phase for one baryon depends continuously only on elapsed clock time, is invariant under a shift of the clock origin, and adds under gluing. The real function $b$ satisfies $b(t+s)=b(t)+b(s)$. Additivity first gives $b(t)=t\,b(1)$ on the rationals. Continuity extends the equality to every real $t$. Independent copies add in proportion to the conserved number. There is one undetermined constant, which we write as $\alpha m_N$ in natural units. Additional fields, gradients, interactions between worldlines or weights that change amplitudes extend the class. The formal proof checks the continuous additive law and the exact degeneracy between the two dust species.

The cosmological calculation introduces a further assumption. Assign each comoving baryon a clock that advances in proper time on each candidate history, and hold the phase law fixed as histories are compared. Number conservation then turns the boundary integral into $\alpha m_N\int n_B\,dV_4$. The effective coefficient is $\zeta_b=1-\alpha$. Counting the same endpoint readings on individual shells reproduces the four-volume result on both truncated and full cones. Reading a prescribed clock value on every history and letting the clock follow each history are physically different conditions. This example exhibits an ambiguity between possible preparations. To assign it to our Universe requires a physical law for the joint state. [Phase and interference controls](../verification/results/one-baryon-phase.json) · [Formal identities](../verification/lean/OneBaryonPhase.lean).

### A conditional test on the sky

Write $B=\omega_b$ and $C=\omega_c$ for the physical densities of baryons and cold dark matter. In homogeneous expansion both species are treated as conserved pressureless dust. Every light-cone kernel in this calculation sees the same combination $Q=B\zeta_b+C\zeta_c$. Changing $(\zeta_b,\zeta_c)$ by $(C\epsilon,-B\epsilon)$ leaves every such integral invariant, including integrals at additional redshifts. Measuring $Q$ ever more precisely leaves one combination undetermined. The signs of the local tides follow from a separate equation. At $a=1$, nearby freely falling bodies measure $\ddot a/(aH_u^2)=L-M/2-R$, with $H_u=100$ km s$^{-1}$ Mpc$^{-1}$.

For $M=0.1424$, $R=0.0000418$, $B=0.02166$, $K=0.0027961102$ and $\zeta_c=0$, the two benchmark values $L=0.04$ and 0.30 give tides of $-0.0312418$ and $+0.2287582$. The required baryon coefficients, in that order, are 0.53491 and 0.50000 in the published leading geometry and 0.24729 and 0.23186 in the directly integrated null geometry. An independent fixed-endpoint action variation agrees within $1.2\times10^{-10}$ in the inferred coefficient. With matched proton endpoints and no extra clock phase, $\zeta_b=1$ makes neither benchmark stationary at this curvature. At the same two vacuum densities the resulting required curvatures are 0.00523 and 0.00559 for the leading prescription and 0.01121 and 0.01198 for the direct one. These are conditional predictions at specified vacuum densities. Neither the vacuum scale nor the observed curvature was predicted from the proton. [Benchmark inputs and geometry](../verification/results/one-baryon-sky.json).

![Released proton effective energies and the minimum boundary clock response under two geometry prescriptions.](figures/one-baryon.png)

*Left.* The point and smeared sink operators probe the same ground-state energy. Error bars are shared-configuration bootstrap standard errors. The band is the two-channel fit over lattice times 8–12. *Right.* For a nonnegative cold coefficient each public Planck geometry draw sets a lower bound on $\alpha$. Points and bars are the weighted median and central 95% interval of that lower bound, with the pressure-only thermal-neutrino convention. The dotted line is the fixed-proton choice $\alpha=0$.

On the 19,837 retained nonflat Planck temperature, polarization and lensing draws, a nonnegative cold coefficient with $\alpha=0$ is possible on 4,886 draws in the published leading prescription (24.26% of their weight) and four draws in the direct prescription (0.0179% of their weight). Adding legacy baryon acoustic oscillations gives zero such draws among 4,688 in either prescription, also when we vary the neutrino treatment. In the direct calculation the central 95% interval of the **minimum** $\alpha$ becomes $[0.894,1.171]$. If $\alpha$ is fixed at zero, the corresponding required cold coefficient lies between $-0.215$ and $-0.170$ in that central interval. These are transformations of previously inspected Planck nonflat $\Lambda$CDM posteriors. No probability for the causal model follows from a missing tail in a finite chain. [Planck Collaboration VI, *Astronomy & Astrophysics* (2020)](https://doi.org/10.1051/0004-6361/201833910) · [Chain transformations, controls and draws](../verification/results/one-baryon-geometry.json).

For the two specified histories, an independent estimate of $\zeta_b+(C/B)\zeta_c$ would need a one-standard-deviation uncertainty below 0.01164 in the leading prescription or 0.00514 in the direct prescription for a three-standard-deviation separation, holding the geometry and early densities fixed. Those targets apply to the effective source, including its covariance. A more precise proton mass cannot supply it. The next calculation is to derive the outgoing matter and clock state from the causal proposal's own boundary conditions, with the cold sector carried separately. An independently fixed state that gives a unique saddle would change the paper's conclusion. A freely chosen phase fitted to the observed sky leaves the acceleration scale as an input. [Registered test](../verification/ONE-BARYON-PROTOCOL.md) · [Reproduction instructions](../verification/ONE-BARYON-REPLAY.md).

## Can cold matter reverse the sign?

Imagine closing the same detector twice. The first time a massive field has completed less than half an oscillation. The second time the signal has propagated to a cosmological observer. Can both measurements have opposite signs even when the particle mass, energy and local equations of motion agree? The distinction matters for the causal rival to Octic. With the ordinary proton phase fixed, the preceding study found a negative cold coefficient in all 4,688 retained Planck plus legacy BAO geometries. Its median was $-0.1921$ in the direct null-action calculation. Here we ask which microscopic preparations can supply that sign. [Conditional geometry](../verification/results/one-baryon-geometry.json) · [Main decision rule](../verification/COLD-CHARGE-PROTOCOL.md).

### Starting from the action

Shaw and Barrow define a vacuum-divided matter amplitude at fixed conserved quantities. Their explicit matter surface term lives on the initial hypersurface. An outgoing matter flux can still arise when the bulk field varies. To determine a phase one must specify which final amplitudes are compared. We test a canonical homogeneous field, projection onto net charge, a trace over outgoing field coordinates, and projection back onto a specified particle number. The last two admit exact Gaussian calculations in this homogeneous quadratic model. The original prescription does not uniquely identify these detector choices at a finite cut. [Shaw and Barrow, *Physical Review D* (2011), Sections III and IV](https://doi.org/10.1103/PhysRevD.83.043518) · [Feynman and Vernon, *Annals of Physics* (1963)](https://doi.org/10.1016/0003-4916(63)90068-X).

The measured quantity in the calculation is the response of the integrated pressure minus the effective matter action to the vacuum parameter $L$. We use a positive dust clock to set the units. Writing $V$ for comoving shell-interior volume, the denominator per unit rest mass is $\int V\,\partial_L a\,d\eta$ at fixed conformal endpoints. This definition retains the change of the pressure along each solution. The response is dimensionless. A negative value describes a derivative of a phase. The local energy of the massive field stays positive.

For a free collisionless particle with mass $m$, comoving momentum $q$ and $\epsilon=(q^2+m^2a^2)^{1/2}$, let $v=q/\epsilon$. In the proper-time worldline gas the contribution to $a^4(P-\mathcal L)$ is $\epsilon-2q^2/(3\epsilon)$. In the momentum-projected phase it is $\epsilon+q^2/(3\epsilon)$. Differentiating with respect to $a$, then dividing by $m$, gives
$$
h_{\rm world}=(1+2v^2/3)\sqrt{1-v^2},\qquad
h_{\rm mom}=(1-v^2/3)\sqrt{1-v^2}.
$$
Both are nonnegative for every allowed speed. The first has maximum 1.01430 at $v^2=1/6$. The second has maximum one at rest. For an expanding solution $a'=\sqrt{F(a,L)}$ with $F_L=a^4$, the response $z=\partial_L a$ obeys $z/a'=z_i/a_i'+\frac12\int_{a_i}^{a} x^4 F(x,L)^{-3/2}dx$. Positive occupations, $z_i\geq0$ and positive volume therefore preserve the sign even as particles slow. Fourier transformation removes $q\Delta x$ exactly once when comparing two representations of the same amplitude. [Particle-action derivation and checks](../verification/results/cold-charge-particles.json) · [Avelino and Azevedo, *Physical Review D* (2018)](https://doi.org/10.1103/PhysRevD.97.064018).

### A source with a microscopic clock

We evolve a massive free complex field together with the Friedmann equation. On the primary initial slice $a_i=0.35$ we fix the initial expansion and both canonical field coordinates under a vacuum variation. Separate controls move the cut and hold its scale factor fixed. Each pair of histories ends at the same conformal time, chosen so the reference observer has $a=1$. Two benchmark vacua, $L=0.04$ and $0.30$, are specified inputs. Masses span $m/H_i=4,12,36,108$. Mixing a counterrotating amplitude $e=0$ or $\pm1/3$ holds the initial total energy constant while changing net charge per unit rest mass from one to 0.8. The evolution includes radial kinetic energy and the backreaction on expansion. [Registered states and inputs](../verification/COLD-CHARGE-STATES.md) · [Li, Rindler-Daller and Shapiro, *Physical Review D* (2014)](https://doi.org/10.1103/PhysRevD.89.083536).

For the unprojected homogeneous classical field, $P=\mathcal L_{\rm bulk}$ on every history. Its reduced cold source is exactly zero even though the derivative of the complete matter action has a nonzero metric term and a nonzero outgoing matter flux. With net charge fixed, Fourier transformation of the outgoing angle gives the same semiclassical action as elimination of that angle in polar coordinates. For the inclusive experiment we propagate the same incoming quantum state on two geometries and trace over the outgoing coordinates, dividing by the corresponding vacuum trace. An independent Gaussian integral reproduces the action calculation to $3.1\times10^{-7}$ in dust units over 14 checks. This treats independent homogeneous comoving cells. A field with spatial correlations across the light cone requires an additional calculation. [Action and flux](../verification/results/cold-charge-field.json) · [Independent quantum comparison](../verification/results/cold-charge-overlap.json).

All 42 full-duration field cases give positive net-charge and inclusive responses. The smallest values are 0.4175 and 0.8847 respectively. At $m/H_i=108$ the inclusive result spans 0.99985–1.00019 as the net-charge result approaches either 0.8 or one according to the incoming state. We also propagated a definite, like-charged particle number on a single history. Its one-particle, vacuum-divided return amplitude is $1/u^*$, where $u$ is the positive-frequency Bogoliubov coefficient for the chosen final oscillator basis. The amplitude for $n$ like charges is its $n$th power. Projection into the inherited basis or into a common reference instantaneous basis gives positive responses in all eight full-duration cases per detector. Direct radial integrals for one and two particles agree within $5.9\times10^{-14}$. [Number-state return and detector choices](../verification/results/cold-charge-number.json).

### The half-period experiment

A circular mode on a flat static reference admits an exact result. Set $a=1$ on the reference and hold the initial canonical coordinates fixed under a constant variation of $a$. For a past cone of duration $T$, a shell at time $t$ contributes its area $(T-t)^2$. The angular and inclusive endpoint variations both supply the integrand $t-3\sin(2mt)/(2m)$. In units of the dust response their integral is
$$
D(x)=1-\frac{9}{x^2}+\frac{9\sin^2 x}{x^4},\qquad x=mT .
$$
It begins at $-2$ and crosses zero at $x=2.996506$, or 0.47691 of a cycle. There is only one crossing. For $0< x< \pi$ the sign of $D'$ is that of $h=x^2+x\sin x\cos x-2\sin^2x$. Both $h$ and $h'$ vanish at zero and $h''=4\sin x(\sin x-x\cos x)>0$ on this interval. For $x\geq3$ the inequality $D\geq1-9/x^2$ suffices. Increasing the duration erases the sign reversal. [Closed-form and numerical controls](../verification/results/cold-charge-window.json).

We shortened the coupled expanding cone to a prescribed initial mass frequency times duration $x=2.7$. At $m/H_i=108$ the net-charge response was $-0.1993$ and the inclusive value was $-0.1670$ at both vacua to the precision shown. The single-branch number detector gave $-0.1810$ in its inherited basis and $-0.1905$ in its instantaneous reference basis. The numerical proximity to the conditional sky target is instructive. Extending the very same preparation to the present yields a positive response near one. Nothing in the model singles out $x=2.7$ as the age of our causal past. For scale, the conservative combined Lyman-alpha result of Iršič et al. gives a two-sigma mass floor of $2\times10^{-21}$ eV in their all-fuzzy-dark-matter model. At that mass the **static circular** crossing occurs in 11.41 days. Applying this illustration to a different dark component would require its mass and abundance. [Iršič et al., *Physical Review Letters* (2017)](https://doi.org/10.1103/PhysRevLett.119.031302).

The change is visible for each detector on the same reference universe. The entries below are dimensionless model responses for the circular state at the lower vacuum benchmark and $m/H_i=108$.

| Outgoing measurement | Short cone, $x=2.7$ | Cone ending at $a=1$ |
|:---|---:|---:|
| Project onto net charge | −0.19932 | +0.99950 |
| Trace over the field | −0.16698 | +1.00001 |
| Return to the inherited number state | −0.18097 | +0.99965 |
| Return to the reference instantaneous number state | −0.19046 | +0.99964 |

### Which times could overturn the sign?

For a circular mode on a static background a nonuniform positive deformation $z(s)$ has an exact transfer function. Write $r=T-s$. Its local coefficient relative to dust is $1-[9/(2m^2r^2)]\{1-\sin(2mr)/(2mr)\}$. Hence the signed response is at least $1-9/(m^2T_{\rm eff}^2)$, with $T_{\rm eff}^2=\int zr^3ds/\int zr\,ds$. This bound allows arbitrary nonnegative profiles and identifies the duration that matters for a given weight. A geometry change concentrated immediately before the observer can have a short effective duration even when the total interval is long.

On the expanding backgrounds we propagated the response backwards from each outgoing shell. Let $P_+$ and $N_-$ be the integrated positive and absolute negative contributions under the actual vacuum deformation. If an imposed positive time weight ranges from $w_{\min}$ to $w_{\max}$, the integrated response stays positive whenever $w_{\max}/w_{\min}< P_+/N_-$. The threshold is attained by assigning the extreme weights to opposite signs. This is a sensitivity test at fixed metric, initial field and detector. The reconstructed integral agreed with forward propagation within $6.8\times10^{-10}$ across 14 cases. [Signed expanding-cone weights](../verification/results/cold-charge-kernel.json).

![Finite response as the light cone lengthens, and the time selection required to change its sign.](figures/cold-charge.png)

*Left.* The curve is the exact circular static response. Symbols are expanding-cone solutions at $m/H_i=36$ and $L=0.04$. *Right.* Each point gives the smallest ratio between the largest and smallest positive time weights that could cancel the integrated response at fixed reference geometry. The dotted line is the analytic high-frequency limit for the specified mixed inclusive state. Both panels show model calculations.

An analytic calculation explains the least robust high-mass cases. For a static mixed mode define $d=2e/(1+e^2)$. Far from the closing tip, its inclusive time density oscillates around one as $1+3d\cos(2ms)$. For $e=\pm1/3$ the amplitude is 1.8. The phase-averaged negative contribution is $[\sqrt{1.8^2-1}-\arccos(1/1.8)]/\pi=0.163897$ in dust units. Thus the critical weight ratio is **7.1014**. The four expanding mixed-state benchmarks at $m/H_i=108$ give 7.0941–7.0986. A nonnegative sinusoidal weight at this frequency cannot reverse this limiting example. It would require fractional modulation greater than one. This analytic explanation followed the numerical time-density experiment. [Exact mixed-mode integral and independent checks](../verification/results/cold-charge-mixing.json).

### Does joining histories choose the quantum state?

The two number detectors suggest a further consistency test. Split propagation at an arbitrary intermediate surface, then sum over all particle–antiparticle pairs compatible with the conserved charge. If $C$ changes the canonical coordinates on that surface, $S_{21}C^{-1}$ and $CS_{10}$ multiply to the same full propagator. A detector $D$ applied on the final surface survives in the product $DS_{21}S_{10}$. We tested this identity with two positive quadratic Hamiltonians. In sectors with zero, one and two units of charge, a sum over 256 intermediate pair terms reproduced direct Fock-space propagation. Changing the intermediate chart preserved the amplitude. Changing the final detector moved the phase gradient from $-1.37662$ to $-1.38184$ radians per unit imposed perturbation. The difference, 0.00522, fell below the numerical experiment’s 0.01 effect-size criterion. The rule for joining histories therefore allows both detectors. The microscopic theory still has to say which outgoing state the Universe supplies. [Composition and direct Hilbert-space check](../verification/results/cold-charge-gluing.json).

The result changes what a viable explanation must supply. Ordinary particle speeds cannot give a negative cold source under the stated conditions. Coherence can do so, but the model must select the state and which phases count over the actual past light cone. A satisfactory mechanism would derive that selection from its boundary dynamics, retain the negative response under independent changes of the initial cut, and predict the acceleration with its vacuum scale fixed independently. The present calculation supplies a counterexample to universal positivity and a quantitative test of proposed boundary laws. The absolute acceleration scale and the status of Octic remain open. [Reproduction instructions](../verification/COLD-CHARGE-REPLAY.md) · [Formal sign identities](../verification/lean/ColdCharge.lean).

## How many universes have the same bounce?

A freely falling clock reads proper time along its own history. Two nearby regions can each reach a minimum volume at the same proper time and leave it at different rates. If we see only their total volume, how much can we infer about the law governing the regions? Our homogeneous Octic inverse determines two interaction coefficients from the curvature at the bounce and its second proper-time derivative once the clock and lower-order parameters are fixed. The inference depends on spatial uniformity and the assumed highest interaction order. Neither follows from the two measurements.

### A sign test across many regions

Let $X(t)$ be the sum of the regional proper volumes divided by their total at the bounce. Define $R=2\ddot X/X-2(\dot X/X)^2/3$ for the spatially flat expansion history associated with that volume. This scalar measures the curvature of the effective homogeneous metric. The underlying construction assumes synchronous regular bounces, negligible spatial gradients and independent regional equations. The separate-universe formulation of Gerhardt, Oriti and Wilson-Ewing motivates the use of local volumes and clocks. Their perturbative derivation does not establish the nonlinear patch model at arbitrary contrasts. [Published separate-universe construction](https://doi.org/10.1103/PhysRevD.98.066011)

In region $i$ write $s_i=A_i+B_i+3C_i-4D_i>0$ for the bounce slope, $K_i=A_i+2B_i$ for its lower-order clock calibration and $D_i$ for the coefficient of the stabilizing octic interaction. Averages use the volume fractions at the bounce. If $D_{\rm fit}$ is the octic coefficient inferred by fitting the two aggregate curvature measurements as if they came from one region, then
$$
2\langle s\rangle D_{\rm fit}-{\rm Cov}(s,K)=2\langle sD\rangle .
$$
For $D_i\ge0$ the right-hand side is positive exactly when an occupied region has a positive octic coefficient. Variation in the clock calibration can mimic that signal in the aggregate fit. The covariance can in principle be determined from regional curvatures and independent clock calibrations. No measurement of these primordial quantities is available in this study.

We checked the signed identity in 120 sampled families. On a further grid of 450 states with two to six regions and linearly varying input profiles, 14 had a distinct stabilizing-octic partner at the same two curvature measurements. All 14 were in the two-region subset and all separated at the fourth curvature derivative. The grid carries no cosmological probability measure.

### Two exact rivals and an infinite family

We constructed two model universes with identical local masses, volume quanta, initial sizes and clock charges. One has a sextic interaction alone. The other has a stabilizing octic term as well. Both give $R_b=78$ and $\ddot R_b=-15862$ in the same synthetic clock units. The dimensionless quantity $R_b^{(4)}/R_b^3$ is 32.683 for the first and 31.096 for the second. A total absolute error below 0.793 in this quantity separates the two predicted intervals. These numbers concern the specified states and equations. A full quantum calculation connecting the bounce to an accessible observable is still needed.

![Independent radial evolution separates the two exact rivals at sixth order in the normalized volume. With a tenth-power interaction, a continuum of homogeneous universes agrees at the bounce and separates at larger volume.](figures/bounce-mixture.png)

Even exact spatial uniformity leaves another ambiguity. Allow a local interaction proportional to the tenth power of the condensate amplitude, with expansion coefficient $E$. All models with coefficients $(C-5E/3,D-5E/2,E)$ match the two original bounce measurements. For $x=V/V_b>1$ on a common expanding branch the change in squared expansion rate relative to $E=0$ is
$$
H_E^2-H_0^2=-\frac{E(x-1)^3(6x^2+3x+1)}{6x^3}.
$$
At twice the bounce volume this is $-31E/48$. Thus a single independent rate at a known volume fixes $E$ within this three-interaction family. Other higher interactions or different initial states require their own tests. The underlying scale of cosmic acceleration remains open. [Derivation, proof and numerical inputs](../verification/BOUNCE-MIXTURE.md)

Two complementary calculations delimit the physical alternatives. A periodic scalar potential can reproduce the homogeneous dust solution if its energy offset is specified. A separate reconstruction of five published string compactifications reproduces all five positive leading-order vacuum energies, with the first exceeding the reference dark-energy density by a factor of $2.70\times10^{101}$. These studies identify quantities that independent microscopic physics would have to fix. [Periodic potential](../verification/OCTIC-PERIODIC-POTENTIAL.md) · [String vacuum energies](../verification/STRING-VACUUM-SCALE.md)

## What can a freely propagating wave tell us?

Suppose a universe expands slightly more slowly after a bounce. A gravitational wave then spends longer crossing a given change in volume. Can a detector tell that history apart from one in which the wave started with a different phase or travelled at a different speed?

Write $x=V/V_b=a^3$, choosing $a_b=1$, and $F(x)=H^2(x)$ on the expanding branch. Consider a freely propagating tensor polarization with kinetic coefficient $q_T>0$ and speed $c_T>0$ measured against a matter clock. Different initial phases and amplitudes can be described by a positive definite covariance for strain and its conjugate momentum. At any one epoch an invertible transfer carries a suitable initial covariance into any specified positive final covariance. Even perfect knowledge of the final wave statistics leaves this freedom.

### Four epochs and two wavelengths

Consider four measurements of the same ensemble of waves at known, equally spaced volumes. Independent gains at each epoch are allowed. If $D_{ij}$ is the determinant of the two-epoch strain covariance, the statistic $R_k=\sqrt{D_{12}D_{34}/(D_{13}D_{24})}$ cancels both the initial covariance and all four gains. The two times in each covariance must refer to the same modes. With volume spacing $s$ near a regular point on the branch, the difference between two calibrated wave numbers obeys
$$
\lim_{s\to 0}\frac{R_{k_2}-R_{k_1}}{s^2}
=\frac{(k_2^2-k_1^2)c_T^2}{36x^{8/3}H^2}.
$$
This local formula assumes smooth dispersionless propagation and sufficiently close epochs for the signed cross ratio to stay positive. In general relativity the tensor speed is fixed. In that case the ratio measures the expansion in units set by the wave numbers.

![Finite-volume measurements converge toward distinct squared expansion rates in the synthetic fixed-speed calculation. Each expansion history can reproduce every point of the observed BICEP/Keck likelihood when its initial tensor covariance is free.](figures/tensor-inverse.png)

At $x=1.6$, the reference rate is $0.858311$ and the matched $E=0.04$ rate is $0.850871$ in model units. Numerical propagation in both microscopic scalar time and volume gave the same wave transfer. The finite-spacing contrast at $s=0.04$ differs by only $1.04\times10^{-6}$. Resolving it at three standard deviations requires a combined standard error below $3.48\times10^{-7}$ for these exact templates. The determinant is particularly sensitive to additive noise. Leaving independent noise with rms $10^{-4}$ of the signal rms in each screen covariance already changes the sign of the reference reconstruction at this spacing.

### Which clock measures the expansion?

For any smooth positive function $\lambda(x)$, take $H\mapsto\lambda H$, $c_T\mapsto\lambda c_T$ and $q_T\mapsto q_T/\lambda$. Both coefficients in the wave's first-order evolution in volume are unchanged. Every initial state produces the same strain history at every wavelength and every volume. A proper-time measurement by matter supplies an independent relation, $dt/dx=1/(3xH)$. Such an independent clock or a microscopic derivation of the tensor sector is essential to interpret the reconstructed rate. Related frame freedom in the primordial tensor sector is established in the literature. [Creminelli et al., *Physical Review Letters*](https://doi.org/10.1103/PhysRevLett.113.231301)

A matter clock answers a different question. Between $x=1.2$ and $x=2$, two independent integrations give elapsed times $0.190519$ and $0.191418$ for $E=0$ and $0.04$. Their difference is $0.472\%$ of the reference interval. With the two dimensionless backgrounds fixed exactly, a calibrated measurement of this interval with total one-standard-deviation uncertainty below $0.157\%$ would separate their means by three standard deviations. Translating this requirement to seconds requires a microscopic length and clock calibration and a physical tracer of both volume surfaces.

The choice of two particular histories serves a mathematical purpose. One exact pair establishes that the two bounce curvatures cannot select a unique interaction. For every finite set of additional stabilizing terms with nonnegative coefficients, we further prove that refitting those curvatures lowers the later squared expansion rate on the common expanding branch. Allowing a signed lower term and a stabilizing higher term can restore even the rate at $x=2$. The timing integral still distinguishes our explicit signed example. [All-order result and signed counterexample](../verification/TENSOR-INVERSE.md)

The BICEP/Keck collaboration measures sky polarization and publishes a likelihood for the primordial tensor-to-scalar ratio. We replayed its 100 tabulated values with the same downstream spectrum for each history. The relative likelihoods coincide to numerical precision. That equality follows from the free initial state. The published measurement contains no four-epoch strain covariance for this experiment. No physical length or proper-time calibration of the bounce has been derived, and the cosmological acceleration scale remains an input. [BICEP/Keck measurement](https://doi.org/10.1103/PhysRevLett.127.151301) · [Derivation, controlled rival and reproduction files](../verification/TENSOR-INVERSE.md)

## Can a particle clock determine whether we accelerate today?

A photon from a source at a known redshift measures a distance. A massive particle can, in principle, carry a second clock. For an ultrarelativistic neutrino, the relative propagation phase between two mass eigenstates weighs the expansion history by an additional factor $(1+z)^{-2}$. Even with the mass splitting and the two endpoint expansion rates known exactly, do these two integrals determine the acceleration today?

Let $U(z)=H_0/H(z)$, $s=0.3365$, and $y=z/s$. A reference universe has $U_0=1-0.8z$. Set $B=y^3(1-y)^4$ and form a second history
$$
U_1=U_0-\frac{0.09}{6}\frac{d}{dy}\left[(1+sy)^3\,\frac{dB}{dy}\right].
$$
The boundary values of $B$ and its first two derivatives cancel the change in both path integrals and both endpoint rates exactly. The derivative at the observer changes. The present deceleration parameters are $q_0=-0.2000$ and $+0.06746$. Both histories admit a minimally coupled canonical scalar and pressureless matter in flat general relativity. An exact polynomial bound keeps the density, kinetic energy and potential positive for every redshift in the interval. Independent evolution of the reconstructed scalar potentials reproduces the two histories.

![Left, two exact expansion histories have identical source distance and leading massive-particle propagation phase. Right, the ability of 1,179 observed supernova light curves to distinguish a smooth scalar transient from the flat cosmological-constant template declines as its duration decreases.](figures/matter-clock.png)

For the proposed blazar counterpart of IceCube-170922A, the measured reactor-neutrino splitting and the reconstructed 290 TeV energy give a conditional phase of $1.94\times10^{13}$ radians. Resolving even one radian would require fractional energy precision of $5.17\times10^{-14}$ with the other inputs exact. Source association, wave-packet coherence and the projection onto flavor add further requirements. We have no phase measurement for this event. [KamLAND measurement](https://doi.org/10.1103/PhysRevLett.100.221803) · [IceCube observation](https://doi.org/10.1126/science.aat1378)

### What short distance changes can a supernova survey resolve?

We compared the two fixed histories with 1,179 noncalibrator light curves from 1,065 Pantheon+ supernova identifiers. We used the total released covariance and profiled one magnitude offset in each model. Their respective $\chi^2$ values are 1141.00 and 1135.12. Flat $\Lambda$CDM with $\Omega_m=0.30$ gives 1091.47 on the same data. A pair can demonstrate an exact ambiguity and still give substantially poorer fits than a third model. [Pantheon+ analysis](https://doi.org/10.3847/1538-4357/ac8e04)

That comparison motivated a sharper challenge. In units of the present critical density, set
$$
\rho_X(z)/\rho_{\rm crit,0}=0.70+\frac{1.30\,d\,z}{d+z},\qquad 0< d\le1 .
$$
Keep today's matter fraction and Hubble rate fixed. This canonical scalar has $q_0=+0.10$ for every width $d$, whereas its constant-density limit has $q_0=-0.55$. Its density excess is everywhere below $1.30d$. Its expansion and luminosity distances therefore approach the reference uniformly as $d$ shrinks, even though its present acceleration has the opposite sign. For $d=0.0003$ the magnitude difference stays below 0.000424 mag at every positive redshift in the flat dust-plus-scalar model. On the measured subset the separation after profiling the offset is $0.00270$ standard deviations.

The short transition carries a physical cost. The reconstructed potential has present curvature $V_{,\phi\phi}/H_0^2=4+0.1/d-2/d^2$ in natural units. At the narrowest width the model crosses into deceleration 365,000 years ago. Its present curvature time is 2.96 million years, with negative mass squared. Positive kinetic energy alone cannot establish that perturbations stay small. A microscopic bound on this curvature would restrict how brief a hidden transition can be. The observations in this study do not favor a recent transition, and neither scalar potential predicts the input density $0.70\,\rho_{\rm crit,0}$.

Our homogeneous Octic hypothesis makes a sharper prediction about shape. With an optional conserved dust term, multiplying its squared rate by $u=(1+z)^3$ gives a polynomial of degree at most five. The rational transient above lies outside that family for $0< d< 1$. Exact $H_0$ and five expansion rates therefore fix the present acceleration within the Octic family. For the five redshifts from 0.0850 to 0.3365 specified in the protocol, an independent standard error of 0.00332 in each $H^2/H_0^2$ separates the two illustrative acceleration values at three standard deviations if $H_0$ is exact. [Proofs, likelihoods and independent checks](../verification/MATTER-CLOCK.md)

## Can every region change acceleration at the same time?

The preceding construction lets the universe enter deceleration 365,000 years ago while its supernova distances approach those of an accelerating cosmological constant. It assumes a perfectly homogeneous scalar field. Real matter has primordial fluctuations. If these advance the scalar in one region and delay it in another, the model's background sign of acceleration may cease to describe typical regions even while its distances still fit.

Let $D$ be the fractional matter density perturbation in the dust rest frame, $X$ the field perturbation on the same proper-time slices and $f=\dot\phi$. Set $T=X/f$, a relative clock displacement, and $J=\dot D-3f^2T/2$. We use $c=M_{\rm Pl}=H_0=1$. For wave number $k$, the coupled Einstein, matter and scalar equations give
$$
\ddot T+\Gamma\dot T+\left(k^2/a^2+3\rho_m/2\right)T=J,\qquad
\dot J+2HJ=(\rho_mD+f^2\dot T)/2 .
$$
For our model $\Gamma=2H[1+(1+z)/(d+z)]>0$. The large negative curvature $V_{,\phi\phi}$ cancels when the differentiated background field equation is used. A positive perturbation energy for $D,J,T,\dot T$ admits a finite-time bound independent of the width $d$ for bounded initial energy at fixed wave number. The energy in the unforced clock decreases. Matter can still drive a clock offset.

The cancellation does not extend to every observable. The local scalar density and pressure perturbations in the dust frame are $\delta\rho_\phi=f^2(\dot T-3HT)$ and $\delta p_\phi=f^2(\dot T+\Gamma T)$. Near the observer $\Gamma$ grows inversely with $d$. A finite offset can therefore give a large change in pressure and in the acceleration of freely falling matter. Synchronous and Newtonian gauge evolutions agree to better than $2.5\times10^{-9}$ in the normalized cross-check of the long modes. [Equations, proofs and independent solvers](../verification/TRANSIENT-RESPONSE.md)

![Left, the root-mean-square local acceleration fluctuation rises when the transition becomes shorter. The dashed line marks the homogeneous q of 0.10. Right, the nonlinear patch distribution at fixed proper age. The dot marks the median, the thick interval the 16th to 84th percentiles and the thin interval the 2.5th to 97.5th percentiles.](figures/transient-response.png)

### What can the observer receive?

With a Planck-normalized primordial spectrum, Gaussian smoothing over $100\,h^{-1}$ Mpc gives an rms relative clock offset of 382,000 years at $d=0.0003$. The rms linear fluctuation in local $q$ is 0.121, larger than the background $q_0=+0.10$. At $300$ and $1,000\,h^{-1}$ Mpc it is 0.080 and 0.031. At the smallest widths the linear rms at 100 $h^{-1}$ Mpc approaches $3.55\times10^{-5}/d$. It crosses $q_0$ at $d=0.000364$. Beyond this point a linear extrapolation of the local sign requires a nonlinear check.

We evolved curved homogeneous patches from four correlated perturbations in the dust density, expansion, field position and field velocity. Each patch obeyed the nonlinear Friedmann and scalar equations to the same final proper age. In two sets of 4,096 Gaussian draws smoothed over $100\,h^{-1}$ Mpc, the fractions with $q< 0$ were 17.53% and 17.48%. Starting the patch evolution later gave 17.72% and 17.53%. At the earlier start, the rms difference between the linear patch response and the solution including spatial gradients was 0.073% of the full response. Nonlinear coupling across patch boundaries and the evolution of structure below the smoothing scale remain open. These fractions describe a specified model ensemble.

The sign change in the homogeneous example is so recent that light has since crossed only 0.112 Mpc in comoving distance. A present-day observer cannot see the simultaneous state of all these large regions. At $z=0.067$, the model predicts the growth statistic $f\sigma_8=0.43273$, compared with 0.43285 for our cosmological-constant reference. The 6dF Galaxy Survey measured $0.423\pm0.055$. In a separate calculation we projected the change in microwave temperature contributed by evolving potentials over $0< z< 0.003$, using the same spatial smoothing. The quadrupole power of the difference map is $8.71\times10^{-15}\,\mu{\rm K}^2$. This term gives no practical handle on the predicted equal-age variation in the Planck temperature spectrum. [6dF growth measurement](https://academic.oup.com/mnras/article/423/4/3430/1747727) · [Planck temperature data](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/)

The transition width, energy density and Hubble rate enter the action as inputs. The model supplies a falsifiable description of how an assumed late transition would respond to known fluctuations. An independently predicted acceleration scale and a discriminator observable on our past light cone are still required. [Protocols, inputs and full response](../verification/TRANSIENT-RESPONSE.md)

## What can the Octic pressure law support?

A smooth expansion history can conceal a catastrophic instability. Imagine a small compression of the medium responsible for cosmic acceleration. Ordinary matter responds with extra pressure that pushes back. One simple interpretation of the Octic expansion law gives exactly the opposite response.

Let $n$ denote a conserved number density proportional to $a^{-3}$. The late Octic residual is $\rho(n)=C-D/n$ with $C,D>0$. Assume that it is an isentropic perfect fluid in Einstein gravity, so that its density is determined by the local value of $n$. The first law then fixes both pressure and sound response,
$$
p=n\rho_{,n}-\rho=C-2\rho,\qquad
\rho+p=D/n,\qquad
c_a^2=\frac{n\rho_{,nn}}{\rho_{,n}}=-2.
$$
In units where light speed is one, a negative squared sound speed gives exponential growth at short wavelengths. At a comoving wavenumber of $0.1\,h\,{\rm Mpc}^{-1}$, the local linear e-folding time today is about 33 million years for $h=0.7$. This estimate assumes the perfect-fluid equation still applies on that scale. The result specializes the established stability conditions for barotropic dark energy to our hypothesis. [Linder and Scherrer](https://doi.org/10.1103/PhysRevD.80.023008)

The full normalized bounce provides a separate check. Its benchmark density has negative curvature with respect to $n$ everywhere. Where the enthalpy is positive, the squared sound speed is negative. Adding a dust density proportional to $n$ leaves that curvature unchanged. Other choices of the bounce couplings can support a stable interval. We give an explicit rational example in the research note.

A scalar field can give precisely the same expansion. If its pressure depends independently on the field and on its kinetic energy $X$, the expansion fixes the pressure and its first kinetic derivative on the trajectory. Its second kinetic derivative determines the physical response to compression. A family of single-field actions realizes every constant squared speed $0< c_s^2\leq1$ on the positive-enthalpy late branch. This is a statement about classical perturbations. Deriving the kinetic terms from microscopic physics remains open. [Garriga and Mukhanov](https://doi.org/10.1016/S0370-2693(99)00602-4)

We also perturbed a spatial condensate equation directly. Two choices of its gradient coefficient give identical uniform evolution. At the same volume, the inhomogeneous volume response of one mode differs by a factor of 2.64. Integrating the full nonlinear periodic field and taking the difference between opposite perturbations reproduces the linear response. Turning a simulation coordinate into a physical length requires a common ruler supplied by the matter sector.

Finally, imagine two freely falling observers who prepare identical matter locally, with a uniform vacuum density added in one universe. In Einstein gravity their instruments give the same material sound response. A pair of nearby freely falling masses does acquire a different relative acceleration. Predicting that tidal difference requires the absolute vacuum density.

### Where can the two sound speeds be measured?

Four scalar models have identical expansion and different predicted clustering. We compared their lensing of the microwave background with the ten baseline ACT DR6 bandpowers, using the published band windows and covariance. For the previously fitted Octic background, the separation between $c_s^2=1$ and $10^{-6}$ is only $0.043$ standard deviations. Allowing the common spectral amplitude to float leaves $0.016$. [ACT measurement](https://doi.org/10.3847/1538-4357/acfe06)

![Left, the measured ACT uncertainty and the predicted shift in each band as fractions of canonical power. The likelihood includes the correlations between bands. Right, predicted change in the lensing-to-velocity statistic at fixed expansion in the specified benchmark and annular projection.](figures/octic-fluid.png)

The effects are larger nearby. In a flat benchmark with present matter fraction 0.30, a second integration of the linear Einstein and matter equations recovers the change in the gravitational potential independently of the Boltzmann calculation. At $z=0.067$ and $k=0.03\,{\rm Mpc}^{-1}$, the extra lensing source relative to clustered matter differs by 1.50 percentage points. At $z=0.698$ the difference is 0.12 percentage points.

A more accessible observable combines galaxy velocities and lensing in an annulus. At $z=0.067$ and projected radius $20\,h^{-1}$ Mpc, the two predictions for $E_G$ are 0.54748 and 0.55449. Their separation would require an absolute standard error of 0.00234 for a three-standard-deviation test at these fixed parameters. Galaxy bias, survey geometry and gravity itself affect this inference. The published RCSLenS errors at $z=0.32$ and 0.57 are 0.10 and 0.07. [Blake et al.](https://doi.org/10.1093/mnras/stv2875)

A forecast with overlapping three-dimensional maps exposes a further limitation. With independent noise power in each tracer equal to one tenth of the matter power, an idealized half-sky experiment gives a separation of 4.20 standard deviations if relative calibration is known. Fitting one relative calibration reduces it to 1.17. Allowing a linear redshift drift gives 0.19. Testing the models requires independent control of how the apparent strength of lensing changes with redshift.

The homogeneous equation leaves both the rest-frame pressure response and the absolute vacuum density to be supplied. A microscopic theory would gain a new test by predicting either from independently measured inputs. [Derivations, model comparisons and reproducibility](../verification/OCTIC-FLUID.md)

## Can the same microscopic motion give opposite cosmic tides?

Two nearby freely falling masses can measure acceleration as a change in their separation. A proposal for emergent gravity has to say how its microscopic fields determine this reading. Gielen and Mickel identify a conserved current in four scalar reference coordinates with $J^{AB}=-\sqrt{-g}\,g^{AB}$. On a flat expanding background write $J^{00}=E$ and $J^{ii}=-P$, where $E$ is constant and $P$ is the spatial stress in reference coordinates. The physical scale factor and lapse obey $a^4=EP$ and $N=a^3/E$. [Current reconstruction](https://doi.org/10.1088/1361-6382/ad5bb6) · [Perturbed metric](https://doi.org/10.1088/1361-6382/ae134e)

A uniform shift of the microscopic potential leaves its field equations unchanged and sends $(E,P)$ to $(E+J,P-J)$. The reconstructed metric changes. A subtler ambiguity survives even after fixing the clock charge. A curvature coupling can add a term to the current that is identically conserved and vanishes in the integrated charge. On a homogeneous field it changes $P$ by the second clock derivative of a local function $F$. This coupling specifies how the microscopic system responds when its auxiliary reference metric is curved. [Improved energy–momentum tensors](https://doi.org/10.1016/0003-4916(70)90394-5)

With primes denoting derivatives in reference time, the physical deceleration is
$$
q=-\frac{a\ddot a}{\dot a^2}=6-\frac{4PP''}{(P')^2}.
$$
Two explicit choices of $F$ on the same charged Octic trajectory leave the charge, ruler, proper clock and present expansion rate identical. The fourth derivative changes the tide. One choice gives $q=-1$, the other $q=+1$. Integrating proper time and taking finite differences of the physical ruler recovers the opposite accelerations. The comparison varies the coupling that defines the current. A microscopic theory selecting a unique physical stress tensor could resolve it.

A radial quantum calculation identifies one independent input that would distinguish these choices. The response of an excited-state energy gap to externally prescribed curvature differs by $1.98\times10^{-8}$ per unit of reference curvature in the normalized model. Two spectral methods and a direct perturbation of the Hamiltonian agree. An additive constant shifts every energy level equally and leaves all gap measurements unchanged. No physical conversion from this calculation to the cosmic acceleration has been fixed.

### Which wave follows the physical light cone?

A photon traveling on the reconstructed metric moves at $a^2/E$ in the microscopic coordinates. A tensor wave assigned a constant speed in those coordinates would therefore have physical speed $c_T(z)/c=C(1+z)^2$, where $C$ is its present value. With positive time kinetic energy, requiring two coupled modes to share the photon cone fixes their entire spatial kinetic matrix to the time kinetic matrix multiplied by $P/E$. Coupling their highest-derivative terms to $J^{AB}$ realizes precisely this relation. This is an explicit propagation law for an added tensor sector.

![Left, actual photon counts in three Fermi detectors with the independent pulse fit. The dashed line marks gravitational coalescence and the shaded interval is the published onset uncertainty. Right, the present speed required for simultaneous arrival if propagation in the reference coordinates has fixed speed.](figures/current-cones.png)

GW170817 and GRB 170817A arrived $1.74\pm0.05$ seconds apart. Our fit to archived photon events gives 1.67 seconds. At the host's cosmological redshift of $0.00980\pm0.00079$, the locally luminal fixed-speed model gives a 1.34 million year separation. Letting $C$ float fits this one event at $C=0.99027$. At $z=0.05$ the same model then gives a 28.1 million year separation. A securely associated second prompt event at a different redshift would test that freedom. [Joint observation](https://doi.org/10.3847/2041-8213/aa920c) · [Host measurement](https://doi.org/10.3847/2041-8213/aa9110)

An explicit example mixes a metric-coupled tensor with a heavy tensor that travels at fixed speed in the reference coordinates. When their speeds agree locally, the observed delay limits the heavy sector’s low-frequency kinetic fraction to $4.32\times10^{-14}$ at the central host redshift. This bound assumes a prompt gamma-ray source, positive mixing and both signals probing the low-energy mode.

The double pulsar provides another check. Its measured radiation damping is $0.999963\pm0.000063$ of the relativistic prediction. A minimal tensor sector with the usual spatial radiative coupling and the fitted speed predicts 1.00982. A change in the coupling can absorb that discrepancy. These comparisons constrain how gravity propagates. The two opposite-tide examples can both share the metric light cone. An independent law fixing the vacuum response is still required. [Double pulsar timing](https://doi.org/10.1103/PhysRevX.11.041050) · [Full derivations and reproduction](../verification/CURRENT-CONES.md)

## Can quantum geometry supply the missing vacuum scale?

A gravitational path integral can generate an expanding geometry and predict its fluctuations. The absolute scale of acceleration asks a more demanding question. If the model is given only dimensionless couplings and a clock calibrated independently of cosmic expansion, which dimensional curvature does it select?

We first counted causal triangulations in two dimensions, where the transfer matrix is known. Write its one-step fugacity as $g=\frac12\exp(-a^2\Lambda/2)$ at lattice spacing $a$. The marked transfer operator has energies $E_k=2k\,\operatorname{arcosh}(1/2g)/a$. As the cutoff is removed they tend to $2k\sqrt{\Lambda}$. Three finite spectra and an independent enumeration of closed histories recover this law. Every positive $\Lambda$ has the same critical fugacity $1/2$. Comparing geometries of different volumes can measure a supplied $\Lambda$. The common critical value alone leaves its finite part free. [Exact two-dimensional construction](https://doi.org/10.1016/S0550-3213(98)00692-0)

Four-dimensional causal simulations contain additional information. The amplitude of spatial-volume fluctuations gives access to Newton’s constant relative to the simulated curvature scale. From six volumes in the extended part of the simulated spacetime, we recover a scaling exponent of 0.537. The published value is $0.54\pm0.04$. We also find a normalization discrepancy. For the Einstein–Hilbert action printed in the paper, stationary variation of a round four-sphere gives $\Lambda r^2=3$. Its printed radius gives $\Lambda r^2=9$. This changes the conversion coefficient from $1.633$ to $4.899$ and leaves the fitted exponent intact. An independent Ricci-tensor calculation gives the same normalization. None of these finite-volume measurements fixes today’s infrared trajectory. [Four-dimensional causal simulations](https://doi.org/10.1103/PhysRevD.110.126006)

A different four-dimensional calculation, using Euclidean dynamical triangulations, offers a more direct rival to Octic. Dai and collaborators measure a logarithmic change in the coefficient of $H^2$. They explicitly supply the observed cosmological constant to evaluate that coefficient today. We asked whether the running could itself sustain late acceleration if we set the constant term to zero. In units $y=H^2/M_{\rm Pl}^2$, their proposed continuation gives a dimensionless source
$$
 F(y)=y\left[1-\frac{A}{\ln(K/y)}\right],\qquad A=0.146,\quad K=1.283 .
$$
For a positive vacuum solution with no source, $F(y)=0$ forces $y=K e^{-A}$. The central fit gives $y=1.109$, near the Planck scale, and $F'(y)=-1/A$ at that root. Reaching the root requires extending the fit to a coupling of order one. Near our universe’s curvature the coupling is about $0.00052$, leaving $F(y)$ positive. The proposed running supplies no positive low-curvature vacuum root. [Euclidean simulations](https://doi.org/10.1103/PhysRevD.111.034514)

### What do the supernovae decide?

![Left, measured Pantheon magnitudes with marginal bin uncertainties and both profiled distance laws. The calculation uses the full covariance. Right, the published running form and an illustrative infrared threshold extrapolate from nearly coincident lattice predictions to different present coefficients.](figures/volume-gravity.png)

With the additive vacuum term removed, the low-curvature branch of the running model expands almost like a matter-only universe. A full-covariance fit to the 40 published Pantheon bins gives $\chi^2=532.21$ after fitting one common magnitude offset. A flat model with a fitted cosmological constant gives $\chi^2=39.30$. Restoring the constant to the running model also gives $39.30$. The supernovae reject the zero-intercept extension under the flat, separately conserved matter assumptions. They leave the published model with a fitted present vacuum scale viable. [Pantheon supernovae](https://doi.org/10.3847/1538-4357/aab9bb)

The logarithmic running creates a smaller distinction once the constant and the apparent matter fraction can be fitted. At redshifts 0.1, 0.8 and 2, a combination of three squared expansion rates cancels any constant term and any term proportional to the dust density. The running law gives a residual of $1.43\times10^{-5}$ in units of $H_0^2$. Three independent clocks of equal precision would each require fractional uncertainty $1.34\times10^{-7}$ for a three-standard-deviation separation in this idealized calculation. Radiation, spatial curvature and joint calibration would also have to be constrained. The missing physical input remains a law for the absolute vacuum term and an independently tested continuation from lattice to cosmic scales. [Derivations and replication files](../verification/VOLUME-GRAVITY.md)

Across 22 sets of fixed bare couplings, the measured correction to the critical volume coupling has a negative slope in inverse square root of volume. Extending this form all the way to small volumes, with a constant entropy prefactor, gives a critical mean of 15 to 256 simplices. Every such mean lies below the smallest simulated volume for its couplings. The derivation identifies a missing measurement. Counts of reversible moves between volumes, taken with one action and a known volume bias, can test the continuation directly.

## Can a field inside spacetime detect its global shape?

Imagine that two observers can count every building block of their model universes. In each universe there are 26 four-dimensional simplices. The observers obtain the same total volume and the same integrated Regge curvature. Even the distributions of how many simplices meet at each vertex, edge, triangle and tetrahedron agree. Could either observer distinguish the two geometries with a matter experiment?

A freely propagating scalar can. Its discrete kinetic operator is $Q=(5+s)I-A$, where $A$ joins adjacent four-simplices and $s$ is the squared mass in lattice units. The determinant of $Q$ sets the change in statistical weight when the scalar is included in the gravitational path integral. At $s=1$, the ratio of the matter-induced weights is 1.00034006. The sign of this distinction is the same for every $s>0$. Closed walks show where the first difference arises. Walk counts agree through length five. At length six one universe admits 32,104 closed walks and the other admits 32,068. A Lean proof checks these counts directly from the lists of simplices. An independent exact determinant calculation verifies both spectral polynomials at 27 arguments. An observer inside each model can sample the field at individual sites. At unit squared mass the predicted mean local variances are 0.2305230 and 0.2304882 for the same scalar normalization.

Does measuring a scalar also determine how much the universe curves? We enumerated the component of four-spheres accessible from the boundary of a five-simplex, allowing all elementary reversible moves with at most eight vertices. It contains 11 shapes, represented by 23,646 labelled states. An independent scalar propagation length on a flat coordination-five lattice supplies a model ruler. At fixed scalar mass, changing the physical bare volume term moves the ensemble mean curvature in these units from 8.17 to 16.86 across the chosen scan. There is also an exact convention freedom. Multiplying the scalar measure by the same factor at each site can be absorbed into the bare volume term, leaving every probability invariant. The scalar resolves geometry while the uniform vacuum term still needs a physical normalization.

The published four-dimensional binding study lets us test the transfer of a matter ruler. We recovered 204 scalar-mass measurements in four target volumes from its original figure. At bare mass 0.02, the measured propagator mass ranges from 0.129 to 0.181 in dual-link units, against 0.0253 on our flat reference. These simulations change the bare gravitational coupling between volumes and omit scalar backreaction. Their propagators give independent evidence that the choice of physical ruler matters. [Newtonian binding from lattice quantum gravity](https://doi.org/10.1103/PhysRevD.103.114511)

### Which part of gravity grows near a horizon?

Place three test masses around a freely falling observer. In a spherical vacuum with a black hole and a positive cosmological constant, write $K=GM/r^3$ and $B=\Lambda c^2/3$. The three relative accelerations per unit separation are
$$
 2K+B,\qquad -K+B,\qquad -K+B .
$$
Their sum is $3B$. The difference between the first two is $3K$. Moving inward increases the distortion of the cloud. Its vacuum volume-acceleration signal stays constant. For the mass of M87*, the ratio $B/K$ at three gravitational radii is $9.03\times10^{-26}$ for the cosmological benchmark. The observed precession of the star S2 provides a separate comparison. Its published one-standard-deviation uncertainty corresponds to about 139 arcseconds per orbit. The benchmark cosmological contribution is $1.92\times10^{-14}$ arcseconds. We verified the orbital response by integrating the perturbed orbit. [Event Horizon Telescope mass measurement](https://doi.org/10.3847/2041-8213/ab1141) · [GRAVITY stellar-orbit measurement](https://doi.org/10.1051/0004-6361/202037813)

There is an ideal observation that would determine the constant. If an observer knew both the black-hole horizon radius $r_b$ and the cosmological horizon radius $r_c$ in the same Schwarzschild–de Sitter spacetime, the field equations give
$$
 \Lambda=\frac{3}{r_b^2+r_b r_c+r_c^2}.
$$
The second horizon supplies genuinely independent information. A single horizon radius admits a continuous family of masses and vacuum curvatures. The ratio of the two horizon temperatures in the ideal static patch encodes $r_c/r_b$, with the normalization of static time cancelling in the ratio. For every pair of distinct positive radii in the neutral model, the black-hole horizon is hotter. At the benchmark curvature, the horizon radii coalesce at a mass of $2.16\times10^{22}$ solar masses. Neither horizon thermometry nor the global cosmological event-horizon radius has been measured for the M87 system. [Gibbons and Hawking](https://doi.org/10.1103/PhysRevD.15.2738)

### Does a quantum vacuum effect grow near the hole?

![The scalar distinguishes geometries with matching local incidence counts. The first unequal closed-walk term controls the heavy-mass limit. For one conformal scalar the Weyl-induced Ricci curvature at three gravitational radii grows toward lower black-hole mass. The reference line is the scalar curvature of the cosmological benchmark.](figures/matter-measure.png)

A calculable quantum effect does grow inward. The trace anomaly of one conformally coupled massless real scalar induces the leading Ricci-scalar correction $\delta R_W=-\ell_{\rm Pl}^2 C^2/(360\pi)$, where $C^2=48(GM/c^2)^2/r^6$ for the black-hole contribution. At three gravitational radii its magnitude matches the cosmological Ricci scalar $4\Lambda$ at a mass of $3.27\times10^{21}$ kg. This is a theoretical crossover. The correction there is tiny compared with the curvature caused by the hole itself. The trace alone also leaves the quantum stress tensor undetermined. [Christensen and Fulling](https://doi.org/10.1103/PhysRevD.15.2088)

Could many such exteriors add up to the measured curvature? Integrating the one-scalar correction over the exterior of each hole gives a signed contribution proportional to the inverse black-hole mass. For a conservative mass budget that puts everything outside the vacuum component into holes of the crossover mass, the mean magnitude reaches only $4.50\times10^{-63}$ of $4\Lambda$. The sign of the Ricci correction is negative. For a mixture of masses the upper bound scales with the inverse square of the smallest gravitational radius. This calculation concerns the exterior quantum trace. The interiors and the dynamical averaging of the spacetime geometry remain separate physical questions.

In homogeneous de Sitter space the Weyl tensor vanishes. With the independent vacuum term set to zero, the remaining anomaly gives $x=Nx^2/(360\pi)$ for $N$ identical free conformal scalars and $x=H^2t_{\rm Pl}^2$. For one field the positive solution lies beyond the regime of the semiclassical calculation. Putting the positive solution at the observed scale requires about $1.19\times10^{125}$ such fields. This gives a quantitative reason why the effect that increases near a black hole fails to set today’s expansion for the matter model tested here. [Anomaly-driven cosmology](https://doi.org/10.1016/0370-2693(80)90670-X)

A different finite vacuum effect survives subtraction of the common local terms. Periodic spatial identifications in a cubic universe give the conformal scalar an energy density $-0.83754\hbar c/L^4$ for physical side $L$. Its pressure is one third of its energy density. With the Planck cubic-topology limit, its magnitude is at most $1.1\times10^{-124}$ of the present vacuum-density benchmark. The two geometric effects give observers ways to detect structure. An independent selection rule for the absolute vacuum term remains the outstanding requirement. [Planck topology search](https://doi.org/10.1051/0004-6361/201525829) · [Derivations, assumptions and replication files](../verification/MATTER-MEASURE.md)

## Can curvature absorb a change in vacuum energy?

Imagine two universes with the same particle masses, gravitational action and scalar couplings. In the second, add a small constant energy density $\delta\rho$ to the matter vacuum. Give the fields time to settle. An array of freely falling test bodies can compare the resulting curvature. At a de Sitter equilibrium a separation vector of length $\ell$ acquires relative acceleration $\Lambda\ell/3$ in units $c=1$. Can the fields adjust so that the second array measures a smaller change than Einstein gravity would predict?

We considered any finite number of healthy scalar fields in four dimensions with action density $F(\phi)R/2+f(\phi)\mathcal G-U(\phi)-\rho$ and a positive scalar kinetic metric. The Euler density $\mathcal G$ couples the fields directly to curvature. Ordinary matter defines the common measuring frame. The functions $F>0$, $f$ and $U$ may vary freely with the fields. Holding those functions fixed, follow a differentiable branch of expanding, constant-field de Sitter equilibria. Define $v=d\phi/d\rho$. The stationary equations and the homogeneous perturbation equations imply the identity

$$
 F\,\frac{d\Lambda}{d\rho}=1+\frac{\Lambda F}{2}\,v^{T}K v ,
$$

where $K$ is the restoring matrix for scalar perturbations after imposing the gravitational constraint. Its kinetic matrix is positive. Stability against homogeneous perturbations therefore requires $F\,d\Lambda/d\rho\geq1$. With constant $F=M_{\rm Pl}^2$, this is an absolute lower bound relative to Einstein gravity with the same Planck mass. With variable $F$, the comparison uses the local frozen-field gravitational coefficient. Translating that coefficient into a measured laboratory Newton constant can require a separate scalar-force measurement.

The geometry and matter obey $F\Lambda=\rho+U$ and $U_i=2\Lambda F_i+(8/3)\Lambda^2 f_i$ at equilibrium. These equations admit many accelerating roots. The perturbation calculation distinguishes them. With $q_i=F_i+(8/3)\Lambda f_i$, eliminating the Hubble perturbation gives $Kv=2q/F$. Contracting with the actual shift of the fields yields the identity above without assuming an invertible restoring matrix. A negative value of $v^T K v$ guarantees a homogeneous instability. This test applies along a continuous equilibrium branch and allows any number of cross-coupled scalar fields.

An independent implementation perturbed 150 equilibria with one to six fields and solved the original nonlinear equations. All 56 stable cases obeyed the bound. Of 94 unstable cases, 80 reduced the gravitational response. A reduced response on a stationary branch costs a growing homogeneous mode. The theorem alone places no age limit on that mode. Time-dependent fields can evade the equilibrium hypothesis. Gauss–Bonnet de Sitter stability and time-dependent adjustment have substantial precedents. [Stability analysis](https://doi.org/10.1103/PhysRevD.100.083527) · [Self-tuning to de Sitter](https://doi.org/10.1103/PhysRevD.91.084029)

### What does a clock between two horizons measure?

Place a freely falling clock at the radius where inward attraction balances cosmological acceleration. In Schwarzschild–de Sitter spacetime this is a geodesic that can remain at rest. Let a canonical test field roll down a locally constant potential slope $V'$. At the future black-hole horizon its disturbance must propagate inward. At the future cosmological horizon it must propagate outward. Integrating the radial field equation between the two radii gives the coordinate drift, with $r_b< r_c$,

$$
 \partial_t\phi=-V'\frac{r_c^3-r_b^3}{3(r_c^2+r_b^2)} .
$$

At fixed positive $\Lambda$, the coordinate drift tends to zero as the horizons approach. The lapse at the geodesic vanishes at the same order. The clock measures a finite proper drift. For every mass in this family the normalized rate obeys the sharp bounds

$$
 \frac{1}{\sqrt 3}\ \leq\ \frac{\sqrt{\Lambda}\,|\partial_\tau\phi|}{|V'|}\ \leq\ 1 .
$$

The lower endpoint is empty de Sitter space. In the limiting Nariai geometry, a direct calculation on the product of two-dimensional de Sitter space and a two-sphere gives $\partial_\tau\phi=-V'/\sqrt{\Lambda}$. The greatest possible increase at fixed curvature is a factor of $\sqrt 3$. The boundary conditions determine a response to an independently specified potential slope. Supplying the absolute curvature remains a separate physical requirement. [Slow roll between horizons](https://doi.org/10.1007/JHEP10%282017%29118)

The bounds can be read backwards. If another experiment fixed the potential slope and measured this clock's proper drift, their ratio would bound $\Lambda$ within a factor of three without knowing the central mass. The present calculation lacks both an independently identified cosmological scalar and a measurement of its local drift. The comparison nevertheless specifies exactly which quantity would falsify the test-field model.

![Left, proper and coordinate drift at fixed curvature. Right, stationary solutions of the scalarization example on the following page. Points show the three branches followed in full nonlinear time evolution.](figures/hole-exchange.png)

### Does a curvature-triggered field produce stable acceleration?

Consider $F=M_{\rm Pl}^2$, $f=\eta\phi^2/2$ and $U=m^2\phi^2/2+\lambda\phi^4/4$ with positive $\eta$ and $\lambda$ and $m^2\geq0$. A field at $\phi=0$ has effective mass squared $m^2-\eta\mathcal G$. At the same $\Lambda$, $\mathcal G=8\Lambda^2/3$ in four-dimensional de Sitter space and $8\Lambda^2$ in the Nariai throat. An interval of parameters therefore destabilizes the throat while leaving the homogeneous de Sitter vacuum stable. This provides a physical distinction between two geometries with the same Ricci scalar. [Curvature-induced scalarization](https://doi.org/10.1103/PhysRevLett.120.131104)

On a constant-field branch with $\phi\ne 0$, eliminating the field gives a scale-setting equation,

$$
 M_{\rm Pl}^{2}\Lambda-\frac{16\eta^2}{9\lambda}\Lambda^4
       +\frac{m^4}{4\lambda}=\rho .
$$

A positive root exists even at $\rho=0$. Every such physical root has a negative restoring eigenvalue. In a dimensionless example with $M_{\rm Pl}^2=\eta=\lambda=1$ and $m^2=0.1$, the root is $\Lambda=0.826313$. Its fastest perturbation grows at $0.7430 H$. Integration of the unexpanded homogeneous field and metric equations enlarged an initial displacement by a factor of 45.6. At $\rho=0.30$ the stable root gives $d\Lambda/d\rho=1.286$. The other root gives $-0.797$ and a growing mode.

For a single field, let $\beta^2$ denote the fraction of its reduced kinetic coefficient induced by metric mixing. If $S=F\,d\Lambda/d\rho< 1$, the growing exponent obeys $s/H=(\sqrt{9+16\beta^2/(1-S)}-3)/2$. Weak mixing permits long transients. In the low-curvature branch of the published Batra–Hinterbichler–Hui–Kabat model, the same curvature response admits growing modes with e-folding times of 1.21 or 19 million Hubble times when its couplings are changed together. A model can remain close to a saddle for many Hubble times. Distinguishing such a lifetime from an attractor requires a finite-age dynamical test. [Published low-curvature model and perturbation analysis](https://doi.org/10.1103/PhysRevD.78.043507)

We tested whether a long-lived saddle could absorb a real change in the vacuum. At fixed microscopic parameters, convert vacuum energy equal to ten percent of the initial curvature density into radiation. The total energy and expansion rate are continuous at conversion. After one expansion e-fold, the weakly mixed solution gives 1.00000002 times the change in freely falling relative acceleration predicted by ordinary gravity, although its static response is $-0.00508$. With stronger mixing the same ratio is 0.483 after one e-fold and 10.50 after three. With weak mixing, releasing twice the curvature density reverses the expansion after 0.393 initial Hubble times. The exact frozen-field solution turns around at $\pi/8$ in these units. These comparisons are predictions for a specified thought experiment.

### Which black-hole measurements could change the argument?

For a stellar black hole with orbital mass $M\propto a^k$, $k=3$ keeps the mass density of an already formed comoving population constant. Its pressure depends on which component supplies the energy. Two conserved examples with the same $M(a)$ and present $H$ give deceleration parameters $+0.50$ and $-0.55$. A minimally coupled rolling scalar delivers positive inward flux through a Schwarzschild horizon. At the independently measured mass of Gaia BH3, using $H_0=67.4$ km/s/Mpc, $\Omega_\phi=0.7$ and $w_\phi=-0.95$ as an explicit benchmark gives $k=7.39\times10^{-23}$. Rotation reduces the axisymmetric flux at fixed mass. The benchmark tests ordinary scalar absorption. Stronger couplings would require a different source of flux. [Black-hole response](https://doi.org/10.1103/PhysRevLett.83.2699) · [Cosmological coupling proposal](https://doi.org/10.3847/2041-8213/acb704)

Gaia measured BH3 at $32.70\pm0.82$ solar masses. If the hole formed at least 13 billion years ago, universal cubic growth in a flat reference cosmology would imply a birth mass of $0.070$ solar masses. For a stellar remnant born above 2.2 solar masses the maximum age is 9.43 billion years. An independent clock for the remnant itself would change the case. The age estimate currently dates its associated stellar population. A later companion exchange can obscure the remnant's provenance. The separate, more conservative age ceiling using only a known conserved matter component is 12.76 billion years at the central mass. [Gaia BH3 mass](https://doi.org/10.1051/0004-6361/202449763) · [ED-2 stellar population](https://doi.org/10.1051/0004-6361/202450425)

Integrating the reported star-formation rates from $z=0.02$ to 15.5 and assigning every measured stellar birth mass to an immediately formed remnant yields 13.6 percent of the reference vacuum density after cubic growth. Keeping every progenitor above 20 solar masses in an illustrative broken power-law mass function yields 1.55 percent. These are inventory calculations with explicit assumptions. Faint or obscured star formation, accretion, earlier seeds and a different initial mass function change the answer. No absolute cosmic acceleration follows from the closed inventory. [Low-redshift census](https://doi.org/10.1093/mnras/stx2728) · [HST luminosity functions](https://doi.org/10.1088/0004-637X/803/1/34) · [JWST luminosity functions](https://academic.oup.com/mnras/article/533/3/3222/7742178)

An ideal timing test avoids dating the remnant. Cubic growth predicts about 2.6 seconds of accumulated orbital timing shift over twenty years for Gaia BH3, conditional on an independently fixed ephemeris and either of two angular-momentum prescriptions. A useful clock would have to resolve that residual while fitting the binary orbit and foreground acceleration. With the present data the birth history and the source of any mass gain remain open.

## Can a laboratory length predict cosmic acceleration?

A one-metre ruler sits 34.79 decades above the Planck length and 26.64 below the present radius of the observable universe. An atomic ruler reverses that ordering. There is, however, a length that does not depend on the observer's choice of ruler. In the flat Planck 2018 reference cosmology the logarithmic midpoint between the Planck length and the proper particle horizon is $84.0\,\mu{\rm m}$. The independently defined length associated with the inferred vacuum energy density is $\ell_\rho=(\hbar c/\rho)^{1/4}=88.1\,\mu{\rm m}$. Could these two lengths be proportional by a law of nature?

The answer has an observational consequence. Let $D_p$ be the proper distance today’s observer assigns to the present position of the most distant comoving emitter from which a signal could have arrived since the initial epoch. It obeys $\dot D_p=H D_p+c$. A constant ratio $\ell_\rho/\sqrt{\ell_P D_p}$ requires $\rho\propto D_p^{-2}$. For a separately conserved component its pressure ratio becomes $w=-1/3+2c/(3HD_p)>-1/3$. Its active gravitational density $\rho(1+3w)$ is positive. In Einstein gravity, adding ordinary matter and radiation to this component gives deceleration. This obstruction and the distinct future-event-horizon construction have antecedents in holographic dark energy. [Li (2004)](https://doi.org/10.1016/j.physletb.2004.10.014)

![Figure. Left, the evolving horizon midpoint and the fixed density length in the reference cosmology. Right, Pantheon's forty released magnitudes relative to coasting. Blue and orange mark the preselected low- and high-redshift bins. The baseline removes a common intercept. Point errors are marginal, and the uncertainty on the difference includes their covariance.](figures/rolling-vacuum.png)

The experiment uses only the shape of the distance curve. In flat, always-decelerating expansion, $D_L/[(1+z)\ln(1+z)]$ cannot increase with redshift. Pantheon's high-minus-low contrast is instead $+0.1570\pm0.0219$ mag, a $7.17\sigma$ discrepancy with that sign. Repeating the measurement on 125 nearby and 475 more distant individual supernovae from the same survey gives $+0.1563\pm0.0214$ mag. These results use supernova standardization, distance duality and the survey covariance. Changing the absolute luminosity cancels from both. [Pantheon observations](https://doi.org/10.3847/1538-4357/aab9bb)

### Can the future light boundary select an acceleration?

A particle horizon counts the light that has had time to arrive. A future event horizon counts the light an observer could receive over the rest of its history. In an eternally expanding spacetime with such a horizon its proper radius obeys $\dot D_e=H D_e-c$. This reverses one sign in the conservation calculation. A density proportional to $D_e^{-2}$ can therefore exert sufficiently negative pressure. In the reference cosmology the geometric midpoint with this horizon is $50.5\,\mu{\rm m}$, appreciably smaller than the value for the particle horizon. [Davis and Lineweaver](https://doi.org/10.1071/AS03040) · [Li](https://doi.org/10.1016/j.physletb.2004.10.014)

Exact equality of lengths fixes the coefficient. With the unreduced Planck length, $\rho=\hbar c/(\ell_P D_e)^2$ becomes $\rho=3c_H^2 M_P^2/D_e^2$ in natural units, with $c_H=\sqrt{8\pi/3}=2.8944$. For an expanding flat universe containing pressureless matter, radiation and this separately conserved component, $\Omega_e\le1$ gives a global bound $q\ge-1/c_H=-0.3455$. An arbitrary coefficient of proportionality would change this prediction.

We tested the most rapidly accelerating expansion permitted by that bound using the preselected Pantheon redshift intervals. The signed high-minus-low residual is $+0.0615\pm0.0219$ mag, or $2.81\sigma$. It falls below the specified $3\sigma$ rejection threshold. A fit to the full forty-bin shape, with an independently optimized matter fraction and common magnitude intercept for each model, gives $\chi^2=46.97$ at $\Omega_m=0.0166$ for the exact midpoint law and $39.30$ at $\Omega_m=0.2963$ for flat $\Lambda$CDM. Both fits use 38 nominal residual degrees of freedom. The difference is descriptive for these two models. An independent low-redshift matter inventory and its cosmology dependence now matter more than a finer numerical integration.

The future boundary itself leaves a freedom. Integrating to $\ln a=32$ and adding the asymptotic tail recovers the event-horizon condition for present matter fractions 0.15, 0.30 and 0.50. These give $q_0=-0.196,-0.052,+0.128$, respectively. The microscopic constants and the future boundary used in each calculation are identical. Specifying which cosmic history we inhabit requires additional physical information.

### Can an oscillation measurement set the radius of space?

A compact fifth dimension supplies an entirely different physical length. Periodic quantum fields contribute vacuum energy through paths that wind around it. Cui and Ning compute a potential for the radius $R$ with eight massless bosonic modes and three Dirac neutrinos, each with four modes. In units $\hbar=c=1$, write $V_E=r^2 U$ in the Einstein frame. For the spectrum they specify, with a possible constant brane energy $\tau$,

$$
U(R)=\frac{2\pi\Lambda_5}{R}+\frac{\tau}{R^2}+\frac{C Q(R)}{R^6},
\qquad C=\frac{3}{64\pi^6}.
$$

Here $r$ fixes the reference metric, $\Lambda_5$ is the renormalized bulk energy density, and $Q$ is the signed sum over windings. Using their printed masses, $\tau=0$, $\Lambda_5=3\times10^{-12}\,{\rm eV}^5$ and $r^2=107\,{\rm eV}^{-2}$, we recover $R=16.760\,{\rm eV}^{-1}$ and $V_E=3.297\times10^{-11}\,{\rm eV}^4$. The authors explicitly chose their normalization to recover a cosmological density. [Cui and Ning (2026)](https://doi.org/10.1007/JHEP02%282026%29156)

Oscillations measure differences of squared masses. With $m_1=0$, their two quoted splittings imply $m_3=\sqrt{\Delta m_{21}^2+\Delta m_{32}^2}=0.050123\,{\rm eV}$. Equation (3.6) instead uses $0.058044\,{\rm eV}$. Correcting just this input moves the minimum to $19.051\,{\rm eV}^{-1}$ and the energy to $5.271\times10^{-11}\,{\rm eV}^4$ with the same reference metric. The positive minimum survives. Its quoted numerical agreement changes substantially. Direct Bessel summation and differentiation of a polylogarithmic potential reproduce twelve stationary energies and curvatures to fractional differences below $2\times10^{-14}$ in this run.

Eliminating the bulk density by stationarity gives $\rho=C(DQ-5Q)/R^4-\tau$ for matter clocks normalized at the minimum, with $D=d/d\ln R$. At $\tau=m_1=0$, using NuFIT's normal-ordering spectrum, the Planck density requires $R=3.6201\,\mu{\rm m}$. Replacing just the solar splitting with JUNO's first published measurement gives $3.6193\,\mu{\rm m}$. This inverts cosmology to design a laboratory test. At fixed exact splittings the local radius precision corresponding to the cosmological $1\sigma$ error is $0.52$ nm. JUNO's solar-splitting error alone moves the target by about $10$ nm. The absolute lightest mass and the brane energy also enter the inference. [NuFIT 6.0](https://doi.org/10.1007/JHEP12%282024%29216) · [JUNO Collaboration (2026)](https://doi.org/10.1038/s41586-026-10538-z)

### What survives two unknown vacuum energies?

At the same radius, different bulk and brane energies can have identical force balance and different vacuum energy. There is another observable. The curvature of the potential gives the mass $m_\chi$ of the radion, the scalar field that changes the size of the compact dimension. At a stationary point the log-derivative operator $(D+1)(D+2)$ removes both unknown terms. Normalizing the metric to the same matter rods there gives

$$
2\rho+\frac32 M_P^2 m_\chi^2
=\frac{C}{R^4}(D-4)(D-5)Q.
$$

Here $M_P$ is the reduced tensor Planck mass. The result uses a canonically normalized radion and the stated one-loop spectrum. An extra interaction with a different radial dependence contributes to the right-hand side. Simultaneous measurements of the radius, scalar mass and density could test the relation without fixing either vacuum subtraction. On the zero-tension reference branch, at fixed radius and spectrum, a fractional scalar-mass precision of $1.44\times10^{-4}$ propagates to the current cosmological density uncertainty.

The winding kernel on the right falls from 20 to zero for every massive mode and every positive winding. Counting the eight bosons and twelve fermions gives $2\rho+\tfrac32 M_P^2 m_\chi^2\le80 C\zeta(5)/R^4$. At the observed positive density, stability therefore requires $R< 18.68\,\mu{\rm m}$ for any nonnegative masses in this spectrum. Inserting the measured splittings at $m_1=0$ sharpens the bound to $4.494\,\mu{\rm m}$. For every $R\ge1\,\mu{\rm m}$ the scalar range exceeds $7.70$ Mpc, even allowing both vacuum subtractions to vary.

A universal unscreened radius field gives a scalar force one third as strong as the tensor force, corresponding to $\gamma=1/2$. Cassini found $\gamma-1=(2.1\pm2.3)\times10^{-5}$. At the matched zero-tension point a constant-density solar sphere retains 0.99999915 of its bare scalar charge. The published paper itself identifies a problem with screening by the radion alone and discusses adding an axion. An additional screening sector would need its own couplings, cosmological spectrum and force calculation. [Cassini time delay](https://doi.org/10.1038/nature01997) · [Cui and Ning](https://doi.org/10.1007/JHEP02%282026%29156)

### What does a falling observer see after the vacuum changes?

A rolling field can evade the stationary-field argument in the preceding chapters. We integrated Appleby and Linder's explicit well-tempered model while transferring a finite vacuum energy into radiation. The transfer conserves total energy and holds all action parameters fixed. Freely falling neighbours measure relative acceleration $(\ddot a/a)\ell$. The initial change divided by that in Einstein gravity is

$$
S_{\rm instant}=\left[1+\frac{b(u-1)^2}{2\mu h}\right]^{-1}.
$$

Here $h=H/M$, $\mu=M_P^2/M^2$, $u$ is the dimensionless rolling velocity and $b=c_1/(9\kappa^2)$. For $\mu=10^4$, $c_1=\kappa=h=1$, three initially different velocities give responses of 0.99999, 0.50000 and 0.00281. Each was run with three release sizes. Two integrators and a separately evolved scalar current check the response. A radiation-to-matter history with $\mu=10^6$ also passes through $q\simeq0.99$, $0.50$ and $-0.52$. These are simulated backgrounds at selected epochs.

On the exact constant-$H$ solution, $u\propto a^3$. The sign of the scalar gradient term follows $4u-1-A(u-1)^2$, where $A=c_1/(18\mu\kappa^3)>0$. Its two roots bound the stable interval. At $\mu=10^4$ the interval spans 4.96 expansion e-folds, or 93.99 for $\mu=10^{120}$ with the other inputs fixed. For the finite releases in the first benchmark, the homogeneous solutions can be continued beyond the first gradient instability. Their subsequent return to the target expansion rate cannot establish a healthy attractor. The target $H_*=\kappa M$ is a parameter of the action. [Appleby and Linder (2018)](https://doi.org/10.1088/1475-7516/2018/07/034)

A physical explanation of the observed acceleration still needs an independent scale. Two avenues now have explicit failure criteria. A horizon prescription has to give the observed sign of the supernova distance contrast. A compactification with this spectrum has to satisfy the radion mass relation and Solar System gravity simultaneously. Neither numerical proximity to the human scale nor recovery of a chosen expansion rate can supply the missing measurement.

## Can a horizon absorb a constant vacuum energy?

The fixed horizon rule now faces two independent difficulties. Measured matter leaves too little freedom for it to reproduce a previously specified supernova contrast. Adding a permanent positive vacuum energy from a second sector makes its global definition inconsistent. The observational calculation uses supernovae, clusters, deuterium and geometric galaxy distances. The mathematical result holds without any of them.

Let the universe expand for arbitrarily long proper time in flat general relativity. In units with the speed of light equal to one, write the proper future event horizon as $D(t)=\int_0^\infty a(t)/a(t+s)\,ds$. The proposed equality between the Planck–horizon midpoint and the dark-energy length fixes $C=\sqrt{8\pi/3}=2.8944$ in $\rho_D=3C^2\bar M_P^2/D^2$, where $\bar M_P$ is the reduced Planck mass. This coefficient choice is the empirical target. The broader holographic horizon model originated with Li. [Li (2004)](https://doi.org/10.1016/j.physletb.2004.10.014)

![Supernova brightness and the vacuum-energy bound](figures/horizon-inventory.png)

*Left.* The observed interval is the 95% Gaussian interval using the survey covariance. The prediction intervals contain 95% of the independent raw matter-calibration distributions and omit supernova measurement noise. The tail test includes both uncertainties. *Right.* A positive density floor $3\bar M_P^2v$ demands $H^2\ge v/(1-C^2)$ when $0\le C< 1$. The shaded region admits no finite, future-complete expansion under the stated assumptions.

### How many baryons can this universe hold?

The original forty-bin Pantheon fit preferred a total matter fraction of 0.0166. Primordial deuterium and the LUNA nuclear reaction give $\Omega_b h^2=0.02233\pm0.00036$ for standard early radiation. At the central abundance, fitting those baryons into the supernova point would require $H_0\ge115.9$ km/s/Mpc. Six geometrically measured megamaser galaxies instead gave $73.9\pm3.0$ km/s/Mpc. Refitting with ordinary matter as the minimum total matter moves the horizon fit to $\Omega_m=0.0408$, with zero nonbaryonic matter. The supernova $\chi^2$ rises only from 46.97 to 47.94. The floor alone excludes the original point and leaves nearby backgrounds viable. [Mossa et al.](https://doi.org/10.1038/s41586-020-2878-4) · [Pesce et al.](https://doi.org/10.3847/2041-8213/ab75f0)

Gas measured in six relaxed X-ray clusters supplies the stronger test. We propagated the gas-mass data through the angular distances of each trial cosmology, the correlated mass and gas errors, the weak-lensing mass calibration $K_0=0.93\pm0.11$, and the published hydrodynamic depletion range $0.71\le\Upsilon_0\le0.87$. We reconstructed the six maser distance distributions from their reported intervals. Against the cluster team's C++ engine, 32 parameter choices agreed to $1.4\times10^{-12}$ in deviance. These are two implementations of the same cluster measurements. [Mantz et al.](https://doi.org/10.1093/mnras/stab3390)

The measured high-minus-low brightness residual relative to coasting is $0.1570\pm0.0219$ mag. With the supernovae excluded from calibration, the fixed horizon predicts a mean of $0.0085$ mag and constant vacuum predicts $0.1293$ mag. Integrating the Gaussian measurement tail over the cluster, deuterium and maser uncertainties gives one-sided probabilities $4.03\times10^{-10}$ and $0.167$, respectively. An independent uncertainty propagation using the cluster authors' published compressed combination gives $2.15\times10^{-10}$ and $0.161$. The former hypothesis crosses the prespecified threshold of $0.00135$ in both calculations. The result depends on the cluster calibration and reuses previously studied Pantheon data. [Scolnic et al.](https://doi.org/10.3847/1538-4357/aab9bb)

Profiling all forty bins together moves the exact law to $\Omega_m=0.1264$ and $K_0=0.492$, almost four published calibration standard deviations below its centre. Against constant vacuum the joint deviance increases by 40.84. The two families have different expansion histories, so this difference has no simple Gaussian significance. Freeing $C$ gives a fit near 0.833. Allowing unrestricted depletion down to 0.05 drives the best fit to $\Upsilon_0=0.120$. Both changes identify assumptions carrying the tension.

![Maser distances and the matter dependence of the supernova likelihood](figures/horizon-anchors.png)

The grey band is the central 95% independent matter interval for the horizon model. Each marked minimum uses supernovae alone.

### What the future boundary requires

Add a constant $v>0$ in expansion-rate-squared units and permit any further sectors whose combined density is nonnegative. Write $b=\inf_{t\ge0}H(t)$. The Friedmann equation gives $b\ge\sqrt v>0$. Over every future interval $s$, $a(t+s)\ge a(t)\exp(bs)$. The defining light integral therefore gives $D(t)\le1/b$. Applying Friedmann a second time gives the necessary condition

$$ b^2\ \ge\ v+C^2 b^2. $$

Every $C\ge1$ contradicts $v>0$. The proof uses the entire future null integral and makes no assumption that $H$ is monotone or approaches a limit. For $0< C< 1$ the bound is sharp. A de Sitter solution has $D=1/H$ and $H^2=v/(1-C^2)$. Two nearby freely falling observers measure a relative acceleration per separation of $H^2$. Adding $\delta v$ changes that acceleration by $\delta v/(1-C^2)$. A smaller positive coefficient amplifies a constant vacuum shift relative to the Einstein response with $C=0$.

This distinction matters when integrating the familiar local equation $\dot D=HD-1$. Adding $Ba(t)$ to a local solution preserves that equation. The physical future integral requires $D/a\to0$ and fixes $B$. Hu et al. classified a local branch on which positive vacuum dominates and the horizon density fraction tends to zero. In its flat, future-complete sector, a finite de Sitter expansion has $D\to1/H$ and the exact horizon fraction instead tends to $C^2$. Numerical quadrature exposes the integration constant directly. For $v=1$, $C=2.8944$, present additional dust 0.2 and a trial $D(0)=1$, the actual future null integral is 0.54876. [Hu et al., Section 2.4](https://doi.org/10.1088/1475-7516/2015/08/012) · [Kim, Lee and Lee](https://doi.org/10.1209/0295-5075/102/29001)

A wider class admits a concise test. If its horizon contribution to $H^2$ is a nonnegative nondecreasing function $F(1/D^2)$, some $x=b^2>0$ must satisfy $x-F(x)\ge v$. Along a differentiable family of de Sitter solutions, $(1-F'(x))\,dx/dv=1$. A choice of $F$ that leaves no positive gap fails before any observational fit. A finite vacuum stage may end. Signed contributions, modified gravity or a finite proper-time future change the assumptions. With zero residual vacuum the exact law admits accelerating power laws with arbitrary clock scale. Its measured absolute acceleration still requires independent physics.

![Local and global horizon distances](figures/horizon-boundary.png)

The two curves on the left approach positive comoving distances. Subtracting the spurious integration constant gives the remaining travel distance on the right. Both panels use $v=1$, initial candidate radius 1 and additional dust 0.2.

### Could primordial waves supply the missing clock?

As a conditional extension, apply the same horizon law during inflation with a constant inflaton potential that subsequently decays into radiation. In units with the speed of light equal to one, let $D_{\rm post}$ be the comoving light-travel distance from reheating to the infinite future. The two dimensionless variables $u=a H_I D_{\rm post}$ and $y=H_I D$ obey $d\ln y/d\ln u=1-1/\sqrt{y^2+C^2}$, where $H_I$ is the expansion contributed by the inflaton alone. The early limit has $\epsilon=-\dot H/H^2\to1-1/C$. A standard Einstein tensor mode in the adiabatic state then has spectral tilt $n_T=-2(C-1)=-3.78881$. Direct evolution gave $-3.78858$. Two tensor mode formulations agreed to $4.6\times10^{-8}$ in relative power across the sampled scales. [Abbott and Wise](https://doi.org/10.1016/0550-3213%2884%2990329-8)

The two-dimensional sky filters these long waves. A regular superhorizon tensor contributes to the temperature quadrupole at order $k^2$. The corresponding power per logarithmic interval varies as $k^{6-2C}$. Its integral at zero wavenumber is finite precisely for $C< 3$, under the assumed primordial asymptote and transfer law. For the exact coefficient its exponent is only 0.21119. Each decade farther into the infrared retains 61.5% of the preceding decade's contribution in the asymptotic regime. Any physical estimate must supply the onset of inflation or the transition to quantum gravity. For illustrative $H_I/\bar M_P=10^{-5}$ the extrapolation already reaches Planckian expansion at $kD_{\rm post}=0.00536$. [Zaldarriaga and Seljak](https://doi.org/10.1103/PhysRevD.55.1830)

A direct transparent-sky calculation gave quadrupole slope 2.00000. Two CLASS photon-hierarchy runs including neutrinos and scattering gave 1.9999. One used constant vacuum, the other matched the present value and first derivative of the horizon equation of state. The native CAMB transfer table on the exact tabulated background gave 1.799 over its sampled long-wave interval and failed the independent slope criterion. These tests support the asymptotic exponent and leave the absolute sky amplitude unverified.

The predicted tensor power doubles its short-wave plateau at $kD_{\rm post}=2.37286$. Using the cluster-only matter fit together with masers and deuterium gives $D_{\rm post}=26.71$ Gpc and a characteristic projected multipole near 1.14. This lies below the first tensor temperature multipole, $\ell=2$, and the projection is broad. With the conformal distance to reheating known exactly, a 1% horizon-density measurement would require about 0.255% fractional precision on that turnover. Its amplitude, primordial duration and late-time distance are independent uncertainties. No measured turnover enters the calculation. The horizon rule already fails the separate matter-calibrated supernova test. [Planck Collaboration](https://doi.org/10.1051/0004-6361/201833887)

![Conditional tensor power and two independent temperature calculations](figures/horizon-tensors.png)

The orange point marks twice the short-wave power. At right each code is normalized at its own largest plotted wavenumber to display departures from quadratic scaling. The codes use different transfer conventions and sampled intervals.

## What survives a change in vacuum energy?

Imagine sealing a gravitational experiment inside a freely falling laboratory. Outside it, change the constant energy density assigned to empty space. In general relativity with a fixed cosmological term, the laboratory can detect a change in relative acceleration between two freely falling bodies. A mechanism that makes this change unobservable must preserve both the local tidal tensor and gravity as measured by ordinary masses. We tested a covariant proposal in which two four-form fields impose integral constraints. A four-form in four dimensions can have a flux through spacetime while carrying no propagating wave. [Kaloper, Padilla, Stefanyszyn and Zahariade](https://doi.org/10.1103/PhysRevLett.116.051302)

Write $K=(8\pi G)^{-1}$ for the gravitational coupling, $\Lambda_b$ for a vacuum **density**, $V$ for the spacetime four-volume, and $J=\int R\,dV$ for its integrated Ricci scalar. In units with $\hbar=c=1$, the stationary action gives

$$ K G^\mu{}_\nu=T^\mu{}_\nu-\Lambda_b\delta^\mu{}_\nu,\qquad
 V=\frac{\sigma' c_F}{\mu^4},\qquad J=-\frac{2\hat\sigma'\hat c_F}{M^2}. $$

The derivatives are evaluated at $\Lambda_b/\mu^4$ and $K/M^2$, respectively. The two fluxes are fixed boundary data. Subtracting a constant $w$ from each diagonal entry of the mixed stress tensor changes its averaged trace by $-4w$. The trace-subtracted source is exactly invariant. Preserving the metric also requires $\Lambda_b\mapsto\Lambda_b-w$. The first flux constraint then tests the slope of $\sigma$ at two different arguments. For a fixed nonzero flux, invariance under every constant shift forces a differentiable $\sigma$ to be affine. An injective slope forbids any nonzero exact shift. A periodic slope admits its periods. The published claim concerns radiative stability of a residual fixed by observation. Our stronger condition compares identical metric, measured gravity and fluxes.

![Flux response and finite cosmic histories](figures/fourform-flux.png)

For an exponential slope, adding 0.70 in the action's density units can keep tiny curvature tiny while increasing the tide by 42% and Newton's constant by 21%. For the affine control, a conserved fluid passing smoothly between two densities retains its original tidal history under a constant shift and compensating $\Lambda_b$. Moving the transition itself changes the spacetime average. These trajectories test distinct physical changes.

### Can topology choose the acceleration?

A geometry and a flux quantum provide a possible clock. Consider real oriented periods on a closed Euclidean Einstein four-manifold with $R=12X>0$ and $V=A/X^2$. Here $A$ depends on its shape. For compact Abelian gauge groups, impose integer windings $n,m>0$ on that same cycle. Let $g_1=\sigma'/e$ and $g_2=\hat\sigma'/\hat e$ be slope-to-charge ratios. These ratios survive a rescaling of the corresponding gauge potential. The two period equations require

$$ \frac{X}{M^2}=\frac{3A}{\pi m g_2},\qquad
 18 A n g_1=\pi m^2 g_2^2(\mu/M)^4. $$

On the round sphere $A=8\pi^2/3$. On a smooth positive Kähler–Einstein del Pezzo surface of degree $d$, the Ricci form represents $2\pi c_1$ and $A=2\pi^2d/9$. We checked the round and product volumes directly, the Euler characteristic through integrated curvature, and the projective-plane volume in a Fubini–Study chart. Degrees 1 through 9 bound the family considered. The argument applies whenever the assumed smooth metric exists. [Odaka, Spotti and Sun](https://pure.au.dk/portal/en/publications/compact-moduli-spaces-of-del-pezzo-surfaces-and-k%C3%A4hlereinstein-me/)

For equal microscopic scales and unit ratios, the two periods require $48\pi n=m^2$ on the sphere or $4\pi d n=m^2$ on the surfaces. Irrationality of $\pi$ excludes every positive integer pair in these benchmarks before any observation is consulted. A different fixed normalization, $g_1=1/(48\pi)$ with $g_2=1$, admits every $m$ on the sphere with $n=m^2$. Its curvatures are $X/M^2=8\pi/m$. The observed value, expressed in reduced Planck units, is approximately $2.38\times10^{-121}$. The equations allow a winding of the required order and supply no preference for it. Identifying $m$ with the Euler characteristic gives $X/M^2\ge2\pi/(33g_2)$ on the specified surface family, even before imposing the other period.

![Two uses of a topological flux](figures/fourform-lattice.png)

Points on the left sample integer sectors spaced logarithmically for visibility. The right panel tests an additional Euler-number prescription at unit gravitational slope-to-charge ratio. A continuation to a real Lorentzian universe requires separate boundary and reality conditions.

### What does a quantized vacuum remember?

A constant shift in the affine model multiplies winding amplitude $n$ by $\exp(2\pi i n\delta)$, where $\delta=g_1w/\mu^4$, up to orientation. In one sector this is a common phase. With coherent amplitudes on several windings, a common phase survives precisely when every difference $(n_i-n_j)\delta$ is an integer. For windings 1 and 4, thirds suffice. Adding winding 9 requires integer shifts. Diagonal observables retain their values even when a coherent projection distinguishes the two states. Whether such a projection can be prepared in a gravitational system is additional physics.

Canonical quantization on a compact **spatial** three-cycle poses a different question. With a periodic holonomy, its conjugate momentum $\sigma/e$ takes integer values up to a fixed offset. With affine $\sigma$, adjacent vacuum density levels then have spacing $h=\mu^4/g_1$. Even allowing a new sector to be selected after each shift, halfway between adjacent levels the residual is $h/2$. Nearest-integer selection achieves that bound for every shift. A regulated sum over windings and an independent sum over rotor momenta agree in twenty numerical cases. The two sums do not specify a transition rate. [Bousso and Polchinski](https://doi.org/10.1088/1126-6708/2000/06/006) · [Kaloper on monodromies](https://doi.org/10.1007/JHEP11(2019)106)

![Coherence and the density spacing](figures/fourform-phase.png)

Using the weak scale from muon decay, $\mu=246.22$ GeV, reaching a uniform tolerance of one observed vacuum density requires $g_1\ge7.30\times10^{55}$. At unit ratio, $\mu$ must lie below 2.6634 meV. A small charge, multiple incommensurate charges or membrane discharges could change the result. The first two enlarge the choices. A dynamical proposal must also say which are populated. An independent determination of the charge, tension and allowed transitions would turn the spacing into a predictive theory. [MuLan Collaboration](https://doi.org/10.1103/PhysRevLett.106.041803) · [Kaloper on flux discharges](https://doi.org/10.1088/1475-7516/2023/11/032)

### How the sky distinguishes two equal scalar curvatures

The round sphere and the product of two equal spheres admit the de Sitter and Nariai continuations. Both can have $R=4\lambda$. Freely falling comoving observers measure three tidal accelerations per separation of $(\lambda/3,\lambda/3,\lambda/3)$ in the former and $(\lambda,0,0)$ in the product. For the expanding planar product congruence, a ray at direction cosine $u$ to the expanding axis sees a local expansion rate $H_\parallel u^2$. For $P=\sqrt{1-u^2}$ and $s=\operatorname{atanh}[Pz/(z+u^2)]$, the angular-diameter distance before the first conjugate point is $H_\parallel D_A/c=\sqrt{\sin s\,\sinh s}/P$, with a continuous polar limit. Direct integration of the null and Jacobi equations checked 24 rays. Six published maser galaxy distances by themselves yielded a deviance difference of only 2.63 with both the axis and rate free. [Casals et al.](https://doi.org/10.1103/PhysRevD.79.124043) · [Pesce et al.](https://doi.org/10.3847/2041-8213/ab75f0)

We selected 306 distinct Pantheon+ supernovae from 15 surveys at $0.023\le z_{\rm HD}\le0.070$. For each possible expansion axis, we compared the standardized brightnesses of two predetermined direction bands. The absolute magnitude and expansion scale cancel. Covering the entire sky of unoriented axes gives an observed difference of $0.003\pm0.073$ mag in the least discrepant angular cell. Every orientation in that cell requires at least 2.535 mag. Every other cell also fails the prespecified threshold. The weakest separation is 34.90 covariance standard errors after adding independent 250 km/s velocities and a shared 0.05 mag offset per survey. The extreme Gaussian tail is a model extrapolation. The discrepancy in magnitudes is directly interpretable. [Brout et al.](https://doi.org/10.3847/1538-4357/ac8e04)

![Supernova directions and angular distance contrast](figures/fourform-sky.png)

The full statistical and systematic covariance and each sky coordinate were recovered from the published release. An isotropic low-redshift de Sitter reference gives $\chi^2=295.55$ on 305 degrees of freedom. The result excludes the specified product geometry and observer congruence as a description of our nearby universe. A fixed sector explains how a common source shift can become invisible. The open problem is deriving the sector and its acceleration from independent physics. [Frozen release](https://github.com/PantheonPlusSH0ES/DataRelease/tree/c447f0fea703fcd0fff57de5000947b5ca81286b)

## How many different universes does a flux count describe?

Two microscopic states can be different on paper and produce exactly the same acceleration in a freely falling laboratory. Counting both matters for probabilities. It adds no resolution to a prediction of the acceleration. This distinction changes a quantitative estimate in a proposed quantum-gravity mechanism for relaxing the cosmological constant.

Kaloper proposed paired fluxes and membrane transitions that can produce many long-lived vacua. In the explicit equal-period model, two fluxes are $qN$ and $qN'$ with integer labels. Write $x=\mu\phi$, $a=\alpha\mu^2$, and take $\zeta,\beta>0$. The quadratic potential in the published model is $-a(x+qN)+\zeta(x+qN)^2/2+\beta(x+qN')^2/2$. Minimizing over the heavy axion gives, for $D=q(N'-N)$,

$$ E_{\min}=-\frac{a^2}{2(\beta+\zeta)}
     +\frac{\beta D}{\beta+\zeta}\left(a+\frac{\zeta D}{2}\right). $$

The author explicitly identifies the common shift symmetry in equation 8. Translating $x$ absorbs a common shift of both integers. The same equality of attainable potential values holds for any function of the two invariant arguments if the field domain translates with them. In the quadratic example the oscillator frequency also stays the same. A calculation at three translated minima reproduced the lowest three quantum energies. [Kaloper, equations 5, 22 and 24](https://doi.org/10.1088/1475-7516/2023/11/032)

![Flux labels with a common energy](figures/flux-labels.png)

Each diagonal in the left panel gives one value of $N'-N$. The bars on the right count its representatives. Direct enumeration and an independent calculation in the difference variables agree exactly, including multiplicities. The question for the gravitational experiment is whether any energy lies inside its acceptance interval.

### How finely can the published flux boxes resolve energy?

Suppose $J$ pairs satisfy $|N'_j-N_j|\le B$. The number $K$ of distinct energies is at most $(2B+1)^J$, even if all inter-pair coefficients are different or incommensurate. Add a constant density $w$ independently. For each energy $E$ the condition $0\le w+E\le\epsilon$ selects an interval of width $\epsilon$. The union of $K$ intervals has length at most $K\epsilon$. Over an input interval of width $W$, the fraction covered obeys

$$ f_{\rm covered}\le\min\left(1,\frac{(2B+1)^J\epsilon}{W}\right). $$

This is a measure bound for any placement of the levels. For a uniform independent offset it is also a probability bound. The actual universe's bare offset has no measured uniform distribution. The paper's equations 28–30 include extra multiplicity when estimating the number of states in a narrow shell. That factor can enhance the weight of an occupied shell. Multiplicity alone cannot establish that every shell contains an energy.

Set $\epsilon=10^{-120}M^4$ as in the paper, with $M$ the reduced Planck mass. Test a width $W=q^2$, the independently specified flux scale in each example. For $J=30$, $B=100$ and $W=10^{-8}M^4$, the maximum covered fraction is $1.25\times10^{-43}$. For $J=12$, $B=10{,}000$ and $W=10^{-32}M^4$, it is $4.10\times10^{-37}$. Allowing twice the stated difference radius in each still leaves deficits exceeding 33 and 32 orders respectively. Accepting either sign of the residual only doubles the covered length.

![Available and required distinct energies](figures/flux-capacity.png)

At these radii at least 49 or 21 pairs, respectively, are necessary even to pass the counting requirement on the chosen intervals. Having that many pairs would still leave their actual spacing and dynamical accessibility to compute. For the published numbers of pairs, the geometric mean number of distinct levels per direction must reach 5,412 or 21,544,347, respectively. Different rational charges can split equal-period labels. With 26 choices per flux our explicit unequal-charge example gives 676 distinct energies, compared with 51 at equal charge. It needs independently specified smaller charges at the same common axion period. A particular bare offset could already land on an allowed state.

### A width that particle physics can supply

The width of a vacuum change matters as much as the number of states. ATLAS measured the Higgs mass as $125.11\pm0.11$ GeV. MuLan's lifetime measurement gives a weak scale $v=246.22$ GeV. In the tree-level Higgs potential the depth between the symmetric configuration and the minimum is $m_H^2v^2/8=1.18615\times10^8$ GeV$^4$. Direct minimization reproduces this depth. The absolute zero of the potential remains free. Radiative and thermal corrections enter any physical history of the electroweak transition. [ATLAS](https://doi.org/10.1103/PhysRevLett.131.251802) · [MuLan](https://doi.org/10.1103/PhysRevD.87.052003)

Use that depth as the width of a hypothetical independent offset. At the project's observational tolerance $7.16\times10^{-121}M^4$, the 12-pair example can cover at most $0.0869\%$ of this interval. Even restricting the scan to the width obtained by propagating $m_H\pm0.11$ GeV through the tree-level formula gives a coverage ceiling of 24.7%. This second percentage concerns interval length. A Gaussian experimental probability would require weighting the actual covered regions. For the 30-pair example the counting bound puts no useful restriction at either particle-physics width.

![Particle calibration of an additive shift interval](figures/flux-particles.png)

A physical interaction that lifts a degeneracy can evade the original count. If every perturbed energy lies within $\eta$ of an unperturbed value, each covered interval can widen to at most $\epsilon+2\eta$. Hence $K(\epsilon+2\eta)\ge W$ is necessary for uniform coverage. At the two flux-width benchmarks this requires at least $4.01\times10^{-78}M^4$ or $1.22\times10^{-84}M^4$ of energy-density displacement, respectively. Predicting an independently fixed splitting and its distribution would change this assessment. Merely assigning additional names to a vacuum could not do so.

### When does a membrane transition change the answer?

Membranes change integer fluxes by one unit. Two states with the same energy can have different numbers of allowed outgoing transitions at the boundary of a flux box. We constructed a 25-state example with nine distinct positive energies and calculated the forward and reverse rates for 40 adjacent pairs. For each thin-wall de Sitter saddle, direct integration of the two spherical caps including their gravitational boundary terms reproduced the closed bounce action to $3.5\times10^{-13}$. The two directions also obeyed the de Sitter entropy difference. Independently exponentiating the transition matrix and summing over Poisson-distributed jump opportunities gave the same finite-time probabilities. [Coleman and De Luccia](https://doi.org/10.1103/PhysRevD.21.3305) · [Kaloper, equations 13–21](https://doi.org/10.1088/1475-7516/2023/11/032)

At 30 fastest-transition time units, the probability of having visited one selected energy was 0.965, while the probability of occupying it at that time was 0.299. This example uses prescribed tensions and equal prefactors. Its time unit has no measured conversion to cosmic time. Rates can matter enormously for a level that exists. No history on the same graph can visit a missing energy.

![Transition probabilities and coherent splitting](figures/flux-pathways.png)

The right panel shows a different Hamiltonian. A hopping term connects twelve copies and produces twelve distinct energies in a band of width 0.0388 in the example's units. Kaloper explicitly mentions possible quantum mixing. Determining its strength from independently measured or derived couplings, preserving the physical gauge identification, and showing that the selected level is occupied would provide a route beyond the classical estimate. The present result revises our paper's assessment of the published flux counts. It leaves the observed absolute acceleration unexplained.

## Where are we between the quantum and cosmic scales?

A person can hold a ruler one metre long. Moving down from that mark to the Planck length takes 34.79 factors of ten. Moving up to the present particle horizon takes 26.64. The logarithmic midpoint lies at 84.0 micrometres. The choice of observer changes where the ruler starts. It leaves invariant the dimensionless curvature measured in Planck units.

A flat expanding universe with the Planck 2018 benchmark parameters gives a cosmological constant of approximately $1.09\times10^{-52}\,\mathrm{m}^{-2}$. Multiplying by the squared Planck length gives $2.85\times10^{-122}$. An independent expression for the vacuum energy length follows from $\rho_\Lambda=\Lambda c^4/(8\pi G)$, with $\rho_\Lambda$ in joules per cubic metre.

$$
  L_\rho=\left(\frac{\hbar c}{\rho_\Lambda}\right)^{1/4}
        =\left(\frac{8\pi}{3}\right)^{1/4}\sqrt{\ell_{\rm P} L_{\rm dS}},
  \qquad L_{\rm dS}=\sqrt{3/\Lambda}.
$$

![A logarithmic ruler from the Planck length to the particle horizon beside four laboratory-scale lengths.](figures/axion-scales.png)

**Figure.** The particle horizon, the Hubble radius and the de Sitter radius have different definitions. The energy length is 88.1 micrometres in this calculation. Lee and colleagues tested gravity with separations down to 52 micrometres and limited an extra Yukawa force of gravitational strength to a range below 38.6 micrometres at 95% confidence. The coincidence of lengths itself supplies no force amplitude. A physical proposal must specify a coupling that makes a test mass move. [Laboratory experiment](https://doi.org/10.1103/PhysRevLett.124.101101) · [Cosmological inputs](https://doi.org/10.1051/0004-6361/201833910)

### How many branches can a freely falling observer distinguish?

One candidate bridge between the two scales is a collection of microscopic condensates. Several phase labels can describe the same motion around a periodic axion field. We extracted the integer divisor charges $Q$ and dual Coxeter numbers $c_i$ from the five compactifications of McAllister and colleagues. A term with nonzero prefactor has phase $2\pi(k_i-Q_i\phi)/c_i$. A whole-period shift $t$ therefore requires $k\mapsto k+Qt$. The connected components of the phase space are indexed by the integer quotient

$$
  \mathbb Z^m\big/\big(Q\mathbb Z^n+\operatorname{diag}(c_i)\mathbb Z^m\big).
$$

Each of the first three examples has $6^{35}$ active branch labels. Each of the last two has $6^{21}$. An exact calculation of the integer invariants gives a single connected component in each case. Separate modular elimination constructs an explicit right inverse of the charge map modulo six. The five counts refer to individual depositions. The first three share the same charge geometry.

![Five active branch counts and search energies in the first compactification.](figures/axion-cover.png)

**Figure.** The covering space still has all of its sheets. Multiple minima can lie in one connected component. At fixed deposited saxions, ten searches in the 150 axions of Example 1 reached the deposited energy to $3\times10^{-10}$ in relative units. The Hessian was positive in those axion directions. Other basins and joint changes of the remaining fields are open. [Original compactifications](https://doi.org/10.1103/PhysRevD.111.086015) · [Charges, group certificates and numerical checks](../verification/AXION-QUOTIENT.md)

### Can particle measurements set a cosmic energy difference?

Di Luzio and colleagues proposed a light axion coupled to $N$ identical copies of QCD. Each copy samples a different angle on the same periodic energy curve. Summing their contributions removes all Fourier harmonics except multiples of $N$, including the constant. A common shift $C$ in each sector changes the absolute density by $NC$. In Einstein gravity the vacuum contribution to the relative acceleration of freely falling neighbours changes accordingly.

We fixed the single-sector susceptibility and quark mass ratio from particle physics, then swept the integer $N$. For 121 copies, the peak-to-trough width of the leading chiral potential is 0.905 times the cosmological density. At the ordinary strong-CP angle this odd case is in its minimum. For 120 copies the width is 2.008 times the density and the ordinary angle sits at a maximum. The copy count was scanned. Neither integer is a particle measurement. At fixed $N=120$ the quark-ratio sensitivity run spans widths from 0.225 to 118 times the target.

![Chiral widths for even and odd sector counts and their sensitivity to the particle input.](figures/axion-harmonics.png)

**Figure.** Both particle measurements constrain the potential near its minimum. To see what escapes them, add the smooth single-sector term $\lambda(1-\cos\theta)^3\cos(120\theta)$. Its value, susceptibility and fourth derivative all vanish at the origin. The replicated width changes by one observed density for $|\lambda|=4.19\times10^{-14}\,\mathrm{eV}^4$, with the sign chosen to add to the existing harmonic. This is an identifiability test. Calculating the 120th harmonic of QCD would constrain that freedom. [Replicated QCD](https://doi.org/10.1007/JHEP05(2021)184) · [Lattice quark mass ratio](https://doi.org/10.1103/PhysRevD.99.034503)

### What would keep the field at the top today?

A neutron electric dipole measurement supplies an independent constraint on a slowly varying visible angle near zero. We take a conservative patch $|\theta|\le10^{-9}$. In the 121-copy benchmark, after subtracting the minimum, the energy at the edge of this patch is only $3.31\times10^{-15}$ of the observed density to leading quadratic order. A general theorem bounds the height in a stationary patch by half its maximum second derivative times the angle squared.

The 120-copy case allows an exactly stationary field at its maximum. Perturb that state and the evolution depends on the period scale $f$. With $f$ equal to the reduced Planck mass and the measured expansion used as the background, preserving the patch today requires an initial angle below approximately $10^{-77.5}$ in the chiral benchmark. If the width is first rescaled to the observed density, the corresponding exponent is 56.7. We checked the growing solution analytically in a dust-plus-vacuum universe and independently integrated the equations with radiation. A thermal mechanism that prepares or restores the field can change this conclusion.

![Allowed initial angles for two hilltop normalizations and energy of the ordinary odd branch.](figures/axion-history.png)

**Figure.** The exact initial angle zero and velocity zero solve the classical hilltop equation. The two lines quantify its sensitivity to perturbations. A separately fixed vacuum offset, an independent sector count, the high harmonic and a tested preparation history are needed to turn the crossing into a prediction of the acceleration. [Neutron EDM measurement](https://doi.org/10.1103/PhysRevLett.124.081803) · [Thermal trapping calculation](https://doi.org/10.1088/1475-7516/2021/10/001)

## When does a small QCD correction become cosmologically large?

A previous calculation in this paper found an unexpected scale. Sum the vacuum energies of 121 identical copies of quantum chromodynamics (QCD), with their angular phases evenly spaced, and the leading two-flavour potential gives an energy difference close to the inferred dark-energy density. The sum cancels the first 120 Fourier modes. Its accuracy depends on the 121st mode of a function usually tested near its minimum.

We inserted the full next-order potential of Grilli di Cortona et al. and fixed its isospin-breaking coupling from the published lattice determination of Bonanno et al. The correction reduces the ordinary single-copy width by 3.52%. With 121 copies it takes the width from 0.926 to 16.80 times the observed density in the same pion normalization. The correction already overtakes the leading answer at 20 copies. The earlier susceptibility normalization gave 0.905 at 121 copies. Both leading estimates fail the test we specified in advance.

![First correction and energy width at fixed microscopic inputs. The horizontal line is unity in each panel.](figures/chiral-mode.png)

*At each copy count the particle inputs are fixed. Unity on the left is the perturbative ordering threshold. Unity on the right is the measured cosmic density.*

The cause can be seen in the complex-angle plane. The leading term has a square-root singularity. An isospin-breaking term at the next order has a pole. Their exponential suppression is the same, but the ratio grows as the harmonic number to the power $3/2$. Direct vacuum-energy sums at two working precisions and a separate angular Fourier projection recover the enhancement. This is a failure of perturbative ordering in the selected observable. The exact high harmonic of QCD is still unknown. [Published chiral potential](https://doi.org/10.1007/JHEP01(2016)034) · [Lattice coupling](https://doi.org/10.1103/8sy5-f78d)

### What happens when the strange quark can move?

A way to test the source of the instability is to restore a degree of freedom that was eliminated in the two-flavour description. For three positive quark masses at tree level, the vacuum minimizes a sum of three cosines subject to their phases adding to $\theta$. On the physical branch a common quantity $m_i\sin\phi_i$ determines the aligned phases. We solved this problem in two coordinates, once by projecting through the up-quark angle and once by minimizing over the strange phase.

Holding the measured strange-to-light mass ratio fixed produces a 121-copy energy width approximately $1.71\times10^6$ times the observed density in this model. As a separate diagnostic we changed the strange mass so that its first correction reproduced the measured two-flavour coupling. This also changes the high harmonic, giving $3.50\times10^4$ times the observed density. This second mass choice isolates an assumption and carries no status as a particle measurement.

![Solid coefficients retain the strange phase at tree level. Dotted curves at left truncate its first correction, and the dotted levels at right mark complex-angle folds.](figures/chiral-strange.png)

*At left, dotted curves truncate the heavy-phase correction and solid curves retain the full tree-level alignment. At right, horizontal lines mark the two-flavour branch height and the two three-flavour folds.*

The calculation explains how agreement on a real-angle expansion can coexist with large disagreement in its tail. The fixed-mass complex fold lies at imaginary angle 0.648, closer to the real axis than the two-flavour branch point at 0.792. Higher-order three-flavour terms and nonperturbative QCD still have to determine the physical answer. An additive constant survives either reconstruction, so the gravitational response remains an independent question. [Three-flavour vacuum energy](https://doi.org/10.1007/JHEP05(2020)001)

### Can spacetime remove the constant and still accelerate?

In local vacuum-energy sequestering, adding the same constant to the matter vacuum also shifts its spacetime-averaged trace. The two terms cancel in the metric equation. A residual set by four-form fluxes survives. For our Octic background, setting this residual to zero makes the acceleration nonpositive at the endpoint of an expanding history. In a spatially flat complete periodic history, integrating the Ricci scalar gives a stronger obstruction. With vanishing boundary term and zero residual, the volume-weighted mean of $H^2$ vanishes.

Positive spatial curvature permits a counterexample. The scale factor $a(t)=a_0[1+e\cos(\omega t)]$ has zero averaged Ricci scalar when $(a_0\omega e)^2=2$ in units with $c=1$. For $2/3< e< 1$ it admits a canonical scalar field. The field equations then fix a dimensionless property of its potential. The curvature at its minimum divided by the magnitude at its maximum is at most $1/9$. The bound is sharp and follows from a polynomial square verified in Lean. A cosine gives unity. Changing a cosine's height, period or additive constant preserves that ratio.

![The curvature ratio over every canonical cycle amplitude and the normalized potentials underlying three example geometries.](figures/chiral-cycle.png)

*The dot marks the exact maximum at $(1+\sqrt{13})/6$. Each potential at right is normalized to its own minimum and maximum.*

The equations leave $a_0$ free. Two solutions with $a_0$ differing by a factor of three have the same dimensionless shape and potentials differing in height by a factor of nine. A repeating solution can therefore accelerate during part of each cycle while still requiring an independent physical scale. [Covariant four-form mechanism](https://doi.org/10.1103/PhysRevLett.116.051302)

### How far back can an exactly repeating universe see?

We fitted the first expanding light path of this closed geometry to the 1,048 original Pantheon supernovae, including their released covariance and a free magnitude intercept. The best cycle and flat matter-plus-$\Lambda$ fits differ by only 0.21 in $\chi^2$. Fitting at $z< 0.6$ and predicting the remaining 162 supernovae likewise gives nearly equal conditional residuals.

The same fit has a maximum cosmological redshift of 3.74. Photons emitted in any previous identical cycle obey the same bound $1+z\le a_{\rm now}/a_{\min}$. ALMA's detection of oxygen in JADES-GS-z14-0 gives $z=14.1793\pm0.0007$. Allowing the parameters to change accommodates this galaxy at a cost of 7.71 in supernova $\chi^2$. It also predicts a transverse-to-radial acoustic distance ratio of 2.12 at $z=2.334$.

![A measured galaxy tests the range of the supernova fit. Shading gives the tabulated range of possible ratios in the SDSS/eBOSS autocorrelation likelihood, and the dotted line gives its peak ratio.](figures/chiral-sky.png)

*The shaded band covers all rays tabulated by eBOSS. The vertical dotted line passes through the grid maximum. The finite band gives no likelihood for rays outside it.*

For all the galaxy-compatible solutions our numerical search found within 25 of the best supernova $\chi^2$, this acoustic ratio is at most 2.586. The released SDSS/eBOSS grid starts at 3.039. Its full likelihood away from the grid is unavailable. The incompatibility concerns this scale-factor history, its expanding-branch distances and the usual redshift law. It leaves room for other cyclic geometries. A count of cycles would require a further observable that changes between them. [Pantheon](https://doi.org/10.3847/1538-4357/aab9bb) · [ALMA spectroscopy](https://doi.org/10.3847/1538-4357/adbf1b) · [SDSS/eBOSS](https://doi.org/10.3847/1538-4357/abb085)

## How hot could a smooth cosmic bounce have been?

An orbiting water maser measures the distance to its host galaxy through angles, line-of-sight velocities and accelerations. In a spatially closed homogeneous universe every transverse distance obeys $D_M=R_0|\sin\chi|\le R_0$, where $R_0$ is the curvature radius today. For a receding source its angular-diameter distance alone supplies a conservative lower bound on $R_0$. This turns a present-day geometric measurement into a test of an earlier contraction.

At a smooth minimum of the scale factor, $H=0$ and $\dot H>0$. If ordinary baryons and photons pass through the minimum with their usual dilution laws, Einstein's equation requires
$$\left(\frac{c}{H_{100}R_0}\right)^2>\frac32\omega_b\,y+2\omega_\gamma\,y^2,\qquad y=\frac{a_0}{a_b}.$$
Here $\omega_i$ is the physical density in units of the critical density for $H_{100}=100$ km s$^{-1}$ Mpc$^{-1}$. Further matter with nonnegative null enthalpy strengthens the bound.

![Maser distance and bounce temperature.](figures/hot-bounce-optics.png)

*Left, the photon-only ceiling follows from the measured microwave temperature. Right, the required increase in comoving photon entropy if the bounce itself reached a specified temperature.*

NGC 4258 gives $k_BT_b< 13.22$ eV for adiabatic photons. An alternative analysis of the same galaxy gives a range extending to 14.95 eV under our conservative input variations. The distinct maser host NGC 5765b, at 112.2 Mpc, brings the central ceiling to 0.892 eV. A hot phase after reheating obeys a different thermal history. The geometric test applies to radiation carried through a smooth Einstein-gravity bounce. [Maser orbit](https://doi.org/10.3847/2041-8213/ab552d) · [Other hosts](https://doi.org/10.3847/2041-8213/ab75f0) · [Microwave temperature](https://doi.org/10.1088/0004-637X/707/2/916)

### Can a static beginning choose the vacuum energy?

A past Einstein-static state sits on the boundary between histories that turn around and those that cross the same radius while expanding. In units with $c=1$, conserved dust and radiation charges $B$ and $C$ give $\dot R^2=A R^2-1+B/R+C/R^2$, with $A=\rho_\Lambda/(3M^2)$ and $M$ the reduced Planck mass. A double root selects exactly one positive static radius and one vacuum coefficient for fixed nonnegative charges:
$$R_E^2=\tfrac32BR_E+2C,\qquad A_E=\frac{B}{2R_E^3}+\frac{C}{R_E^4}.$$

![The critical radius and the vacuum density required to see a distant galaxy.](figures/hot-bounce-critical.png)

*Left, the same radiation charge is retained as the vacuum term changes. Right, the dotted vertical line gives the conservative redshift of JADES-GS-z14-0.*

A constant added to the matter vacuum shifts the gravitating $A$. The charges still specify the original double root. Recovering it requires a compensating change in the bare term. Perturbations away from the static radius also grow in one time direction. Direct evolution reproduces the analytic photon bounce and the transition across the double root.

There is a separate observational consequence. In the model with only radiation, pressureless baryons and a positive constant, a static seed or bounce early enough to emit light now observed at $z=14.1793$ requires at least 129.7 times the reference dark-energy density for the central particle and nuclear inputs. Photons alone require 4.22 times the reference. A separate early accelerating component changes this inference. [Emergent-universe construction](https://doi.org/10.1088/0264-9381/21/1/015) · [Baryon measurement](https://doi.org/10.1038/s41586-020-2878-4) · [Galaxy spectrum](https://doi.org/10.3847/1538-4357/adbf1b)

### Does the entropy of a cosmic horizon set an absolute scale?

For photons in thermal equilibrium, a static solution has $\rho_\gamma=\rho_\Lambda$ and $2\rho_\Lambda R^2=3M^2$. Keeping the total photon entropy $S_\gamma$ as a conserved input produces a family with $\rho_\Lambda\propto S_\gamma^{-4/3}$. The scale is unique once the total entropy is supplied. Particle constants alone leave that entropy free.

We tested an additional hypothesis that specifies a number without using the measured acceleration. Equate the thermal entropy assigned to one hemisphere to the area entropy $S_A=A_{\rm eq}/(4G)$ of its equator. In natural units the continuum photon gas gives $S_{\rm half}/S_A=1/(4RT)$. Equality forces $RT=1/4$. The thermal wavelength then exceeds the curvature radius, outside the regime of the continuum equation of state.

![Continuum entropy as a scale-setting condition.](figures/hot-bounce-scale.png)

*The marker at left uses the observed density to infer the required total entropy. The two right-hand predictions use particle inputs and the proposed equality before comparison with that density. Planck density here means $M^4$.*

Taking the continuum result literally gives $\rho_\Lambda=875.4\,M^4$ for photons. The reference cosmic density is $7.15\times10^{-121}M^4$. At the reference scale, the photon entropy of a hemisphere would occupy only $1.69\times10^{-31}$ of its equatorial area entropy. An equality with that fraction as a new parameter reinstates the missing scale. The covariant entropy bound motivates examining the ratio and permits values below unity. The equality tested here is an extra hypothesis. [Covariant entropy bound](https://doi.org/10.1088/1126-6708/1999/07/004) · [Horizon thermodynamics](https://doi.org/10.1088/1126-6708/2005/02/050)

### What does the exact photon spectrum allow?

A closed three-sphere admits discrete photon modes. In radius units the energies are the integers $n\ge2$, with $2(n^2-1)$ transverse states at each energy. Their Bose partition function fixes thermal energy and entropy once $\beta=1/(RT)$ is specified. We retained the published conformal Casimir energy $E_0R=11/120$. This term scales as $R^{-4}$ in energy density and carries no thermal entropy.

In a self-consistent static universe, the putative saturation ratio reduces to $3S/(16ER)$, where $S$ is the full thermal entropy and $E$ the full field energy. Its exact supremum in the free Maxwell model is $3\beta_*/16$, with $\log Z_{\rm th}(\beta_*)=\beta_*\,11/120$. The value is **0.367678**. Lean checks a rational spectral bound giving a ceiling of $3/8$ under the Gibbs entropy inequality. Independent sums over modes and thermal windings agree with integer state counting. Extending the calculation to any mixture of free conformal scalars, Weyl fermions and photons gives a sharp uniform maximum of **0.775025**, attained by a single real scalar.

![Entropy to area for finite-volume photons and a holographic thermal CFT.](figures/hot-bounce-quantum.png)

*The photon curves differ by the vacuum prescription. Diamonds mark the scalar and fermion maxima. At right, shading identifies the thermodynamically dominant large-black-hole branch.*

With the zero-point term subtracted, the photon equality moves to $RM=0.00512$, where the semiclassical gravity calculation cannot predict a cosmic density. A strong-coupling comparison gives a maximum of 0.36072 for the large-central-charge conformal plasma described by a global five-dimensional anti-de Sitter black hole with its standard Casimir energy. This is a calculational dual for another field theory. Our observable universe need not have an anti-de Sitter geometry. [Photon spectrum](https://doi.org/10.1103/PhysRevD.84.104025) · [Self-consistent Einstein universe](https://doi.org/10.1103/PhysRevD.65.044028) · [Holographic vacuum energy](https://doi.org/10.1007/s002200050764)

### What if we measure the entropy inside the region itself?

Half of a global Gibbs entropy and the entropy of a quantum state restricted to a hemisphere are different observables. For a conformal vacuum whose regional modular Hamiltonian contains the stress tensor alone, positivity of relative entropy bounds the change in regional entropy between the state and the vacuum on the same sphere. For a uniform energy-density change $\Delta\rho$, integration over the hemisphere gives $\Delta K=8\pi^2 R^4\Delta\rho/3$. Combining this with the static Einstein equation gives $\Delta S_{\rm hem}/S_A\le1/2$ if the reference energy and the additional matter's null enthalpy are nonnegative.

A free conformally coupled scalar exposes an assumption. With the spatial oscillator definition of the region, the modular Hamiltonian has a surface term. We computed the entropy from its reduced covariance matrices on three lattices. At $\beta=8$ the finest grid gives $\Delta S=0.0006662$. Using the stress term alone gives an upper bound of 0.0004486, which the calculation violates. Including the surface raises the bound to 0.0006725. In this thermal scalar model the surface contribution gives a conservative regional ceiling of $3/4$ for caps up to a hemisphere.

![Regional scalar entropy with and without the modular surface term.](figures/hot-bounce-regional.png)

*Unity in the left panel is the relative entropy inequality. At right the dashed bound applies up to angular radius $\pi/2$. Subtraction uses the vacuum at the same lattice cutoff.*

An entropy condition must specify the region, the observable and the gravitational vacuum prescription. For the models above, these choices lead to quantitative obstructions. A general proof about quantum gravity or an absolute prediction for dark energy would require a physical law selecting the state and the gravitational response to vacuum shifts. [Spherical modular Hamiltonian](https://doi.org/10.1007/JHEP05%282011%29036) · [Thermal scalar calculation](https://doi.org/10.1007/JHEP10%282014%29028) · [Scalar surface term](https://doi.org/10.1007/JHEP12%282016%29138)

## Can a massive quantum field select the cosmic acceleration?

Imagine two empty universes made from identical particle physics. Freely falling observers release a pair of test masses in each. In de Sitter space, an initial separation $L$ has relative acceleration $H^2L$. If the second universe acquires a constant vacuum density $V$, do the observers still measure the same $H^2$? Three versions of the experiment expose different requirements on the vacuum.

Juárez-Aubry reported a numerical zero of the renormalized stress for a minimally coupled massive field, with $m^2/\Lambda \simeq 4.89707\times10^{12}$. The author fixed the metric to a classical vacuum solution, chose a specific finite coefficient, and reported a root-coordinate error comparable to the search scale. Write $t=m^2/H^2$ and $D=\psi(3/2+\nu)+\psi(3/2-\nu)-\log t$, where $\nu^2=9/4-t$. The undivided equation at that coefficient requires

$$S(t)=t(t-2)D+\tfrac43t-\tfrac{29}{15}=0.$$

At the printed coordinate the divided residual lies between $3.70441263667926\times10^{-40}$ and $3.70441263667935\times10^{-40}$. Its sign is positive. The diagnostic $tS$ approaches $74/63$. Using exact rational intervals, the digamma recurrence and explicit remainder bounds, we obtain $0< S< 61/15$ for every positive mass ratio. This excludes the quoted zero throughout the stated model.

![The scaled residual remains finite at the printed mass ratio.](figures/massive-residual.png)

**Figure 1.** High-precision evaluations and the large-mass limit. Division by a growing power of $t$ makes discrepancies near the horizontal asymptote appear arbitrarily small.

For the full energy equation of Gottschalk, Rothe and Siemssen, fix the constant and Newton terms by low-curvature matching. With zero residual constant source, $N$ independent free, minimally coupled scalar fields in the invariant state then require $H/M>21.5864/\sqrt{N}$, where $M$ is the reduced Planck mass. The bound holds for unequal masses. One free scalar operating in weak gravity cannot supply the measured acceleration in this model. [Zero-stress calculation](https://doi.org/10.1016/j.physletb.2019.134912) · [Self-consistent energy equation](https://doi.org/10.1007/s00023-023-01315-z) · [Analytic remainder](https://dlmf.nist.gov/5.11#ii)

### Can a quantum field hold the curvature nearly fixed?

A negative coupling to curvature changes the problem. Set $\xi=-1$. An invariant massive state exists on the side $\delta=m^2/H^2-12>0$. As $\delta$ approaches zero, the long-wavelength mode makes the stress grow as $S\sim6t/\delta$. Define $H_c=m/\sqrt{12}$ and $w=V/(3M^2H_c^2)$. At small $m/M$ and fixed $w< 1$ the stationary energy equation places a root at

$$\delta \simeq \frac{m^2}{32\pi^2 M^2(1-w)}.$$

At $w=0.5$ two solutions coexist. One has $H$ very close to $H_c$. The other approaches $H_c/\sqrt{2}$. At $w\geq1$ the signs of the energy equation exclude a solution sufficiently close to this positive pole. The search sampled 24 combinations of mass and source and resolved every detected sign change with a second evaluation of the special functions. The numerical census covers a finite range and can miss a pair between sample points.

![Two measured stationary roots for the same positive source.](figures/massive-infrared.png)

**Figure 2.** Computed branches at $m/M=10^{-10}$. Symbols mark root brackets. The vertical line marks the critical added density. The source axis is linear near zero and logarithmic at large magnitude.

Choosing $H_c$ to match the late-time reference requires a scalar mass of $4.1193\times10^{-33}$ eV. For that choice and $w=0$, the slow homogeneous field amplitude needs $3.31\times10^{122}$ e-folds to decay by a factor of $e$ on the fixed metric. An eternal invariant state can already have the stationary variance. A primordial field could also begin displaced. Both possibilities raise the question of stability when the gravitational field can respond.

### Can a prepared field absorb vacuum energy stably?

Let $F(\phi)>0$ multiply the Ricci scalar in a two-derivative scalar–tensor action with a positive kinetic metric. Write $U(\phi)+V$ for the potential and $h=H^2>0$. At a constant-field solution, $3Fh=U+V$ and $U_i=6hF_i$. Along a differentiable family of such solutions let $q^i=d\phi^i/dV$. Differentiating both equations gives the response of the freely falling observers,

$$
\frac{dH^2}{dV}=\frac{1}{3F}+\frac{H^2}{2} q^i B_{ij}q^j,\qquad
B_{ij}=U_{ij}-6H^2F_{ij}-\frac{6H^2}{F}F_i F_j .
$$

The matrix $B$ is a positive multiple of the Hessian of the Einstein-frame potential at equilibrium. A stable minimum therefore responds at least as strongly as Einstein gravity at the same instantaneous tensor Planck mass. Any smaller response requires a negative direction. The derivation allows mixing between fields and requires no inverse Hessian. Stability in this statement describes homogeneous potential fluctuations of regular fields at rest. A rolling field or a changing quantum state has additional dynamics.

![Measured source responses for six stationary field models.](figures/massive-response.png)

**Figure 3.** Independent solutions in the Jordan and Einstein frames for positive and negative changes of the source agree with the susceptibility identity. The dashed line is the Einstein response. Reduced response occurred on unstable branches.

The classical condensate closest to the infrared example has $F=M^2+\phi^2$ and $U=m^2\phi^2/2$. It compensates a range of vacuum densities exactly at $H_c$. At $V=0$, however, perturbations grow as $\exp(0.79129\,N_e)$, doubling in less than one e-fold. Evolving the nonlinear field equations with initial displacements of opposite signs reproduces that exponent. The stability of the full quantum state requires its retarded stress response. An independent particle mass and a stable causal response would both be necessary to turn this branch into a prediction of the acceleration scale. [Scalar–tensor de Sitter stability](https://doi.org/10.1103/PhysRevD.70.044037) · [Time-dependent self-tuning](https://doi.org/10.1103/PhysRevLett.108.051101) · [Proof, inputs and reproduction](../verification/MASSIVE-VACUUM.md)

## Does the quantum vacuum survive a change in curvature?

Two freely falling test masses can register the same mean acceleration in two model universes. A small disturbance offers a second experiment. If their separation acquires a growing tidal acceleration, the common background cannot serve as a stable equilibrium. We test the near-critical, de Sitter invariant free scalar of the preceding chapter, with curvature coupling $\xi=-1$, mass $m$, and residual constant density $V=0$. Its mass has been chosen to reproduce the late acceleration scale.

Let $t=m^2/H^2$, $\kappa=H^2/M^2$, $c=3\xi-1/2$, and $L=p(p+3)$ for a perturbation proportional to $\exp(pH\tau)$ in proper time $\tau$. The inverse scalar-curvature response from the covariant trace equation is
$$
\mathcal D(L)=1+\kappa\{a-\beta_3 L-(t+cL)K(L)\},\qquad
a=\frac{1469}{1440\pi^2}.
$$
Here $K$ is the causal change of the field variance per unit curvature, and $\beta_3$ is the finite coefficient of $\Box R$ in the matched stress trace. At $L_*=-t/c$, the entire variance term vanishes. The static response is negative on the near-critical root. At $\beta_3=0$ the inverse is positive at $L_*$. Continuity then forces a growing mode. Its curvature is measurable through geodesic deviation.

![Two computed inverse responses on the growing-frequency axis.](figures/retarded-crossing.png)

**Figure 1.** Circles on the horizontal axis mark computed poles. For $m=4.1193\times10^{-33}$ eV the disturbance doubles in 0.87597 expansion e-folds. The numerical enclosure reflects the chosen inputs. The mass has no independent detection here. [Stress trace](https://doi.org/10.1007/s00023-021-01067-8) · [Stationary background](https://doi.org/10.1007/s00023-023-01315-z)

### How quickly can the vacuum respond?

The slow long-wavelength field accumulates variance over many expansion times. A different timescale controls the response when that variance is already present. In the invariant state, two free-field propagators have a positive spectral decomposition. The light field contributes one isolated mode below a continuum beginning at $s=9/4$, in units of $H^2$. Its squared mass $s_a=2\Delta(3-2\Delta)$ is positive, where $\Delta(3-\Delta)=t-12$ and $0< \Delta< 3/4$.

After fixing the local subtraction by the static solution and the constant-curvature coordinate mode, the full response is
$$
K(L)=K(0)-\frac{L}{3}\int \frac{t-cs}{s(s+4)(s+L)}\,d\mu(s).
$$
The finite gap permits the zero-frequency limit. We checked the spectral normalization against twelve independent Euclidean harmonic integrals and evolved twenty-four individual Lorentzian modes. Seven further tests compared the Lorentzian commutator with its spectral prediction at noninteger and integer growth exponents.

![Finite preparation of an initially empty band and response of the invariant state.](figures/retarded-memory.png)

**Figure 2.** At the nominal mass, sixty de Sitter e-folds populate about $3.6\times10^{-121}$ of the stationary infrared variance in the empty-band estimate. An already prepared mode responds much faster to the growing disturbance. An inflationary state with a different expansion history requires its own evolution. [de Sitter spectral representation](https://doi.org/10.1007/JHEP12(2023)159) · [Primordial fluctuations](https://doi.org/10.1103/PhysRevD.94.084053)

### Can a curvature term remove the instability?

The local curvature-squared term vanishes in the background equation and enters the perturbation equation. Define $\zeta=\kappa\beta_3$. Increasing $\zeta$ can erase a sign change along the real axis. A complex exponent with positive real part still grows, while its imaginary part produces oscillations. At $\zeta=1$ we find $p=1.06029\pm0.55236i$ for the nominal mass.

We count the zeros using the analytic determinant after multiplying out its light spectral pole. On the boundary of a rectangle in the right half of the complex $L$ plane, interval arithmetic bounds its difference from the quadratic $-24+(8-\zeta s_a)L-\zeta L^2$. Where that difference is smaller than the quadratic's absolute value, both functions have the same number of zeros inside. Together with the real-axis result this verifies a growing de Sitter mode for all $\zeta\leq7/s_a$ at the nominal mass. The contour itself contains two zeros, counted with multiplicity, throughout $1/4\leq\zeta\leq7/s_a$.

![Measured real and complex growth exponents for several local curvature coefficients.](figures/retarded-poles.png)

**Figure 3.** Each point is a zero of the causal determinant. All points to the right of the vertical axis grow. The analytic contour controls coefficients between the samples. A small-mass approximation missed one prespecified tolerance at $m=M$ and $w=0.9$; there the full calculation gives $p=0.39374$, compared with $0.41357$ in the approximation. [Semiclassical linear response](https://doi.org/10.1103/PhysRevD.67.024026)

### Can the flat and accelerating vacua both be stable?

At $V=0$, flat spacetime is a second exact solution of the same low-curvature-matched action. Keep the scalar mass, the measured Newton coefficient and $\beta_3$ identical. In flat spacetime let $z=\Omega^2/m^2$, where the perturbation grows as $\exp(\Omega\tau)$. The trace coupling vanishes in both geometries at the same eigenvalue of $-\Box$, $m^2 z_*=H^2L_*$, with $z_*=2/7$. Their time exponents differ because expansion changes the wave operator.

At zero eigenvalue the flat inverse response is $+1$ and the accelerating one is negative. At the shared endpoint their difference is exactly
$$
\mathcal D_{\rm dS}(L_*)-\mathcal D_{\rm flat}(z_*)
=\kappa\,\frac{1469}{1440\pi^2}>0 .
$$
If the flat endpoint is negative, its inverse crosses zero. If the flat endpoint is zero or positive, the accelerating inverse crosses zero. Thus for every real $\beta_3$ at least one of these two vacua admits a growing homogeneous curvature perturbation. Requiring both to be stable excludes this stationary explanation. A theory that deliberately destabilizes the flat vacuum faces a different test.

![Flat-space doubling time against the local curvature coefficient.](figures/retarded-flat.png)

**Figure 4.** The flat mode can be arbitrarily slow. At $\zeta=10^{245}$ its doubling time is about $2.19\times10^{122}/H$, with $H$ the accelerating background's rate. The mathematical instability alone gives no finite observing time that rejects this entire parameter range. A rolling, independently prepared state could evade the stationary argument; its absolute acceleration and its duration would both need predictions. [Flat-vacuum response](https://doi.org/10.1103/PhysRevD.67.024026)

## Can the accelerating vacuum itself be healthy?

Imagine releasing a cloud of test masses and recording its changing shape. Isotropic expansion changes the volume. A gravitational wave shears the cloud. On the stationary de Sitter branch of the free quantum scalar examined above, these two responses share just enough information to test the background itself. The previous exclusion allowed a stable accelerating state if a second, flat state were unstable. We now test the accelerating state on its own.

Let $L=p(p+3)$ for a disturbance proportional to $a^p$. Denote the inverse scalar curvature response by $\mathcal D(L)$ and the inverse tensor response, after removing its Einstein factor $L$, by $\mathcal T(L)$. Both equal one in Einstein gravity with a fixed cosmological constant. For the invariant state, covariant renormalization and regular retarded continuation give
$$
\mathcal T(-2)=\mathcal D(4)\equiv A.
$$
At the exceptional eigenvalue the two metric descriptions represent the same perturbation. In conformal time $\eta$, take a traceless polarization $e_{ij}$ and $Y=e_{ij}x^ix^j$. The infinitesimal coordinate change $X^0=Y/4$, $X^i=\eta e^i{}_j x^j/2$ and conformal source $\sigma=Y/(4\eta)$ sum to the homogeneous shear $h_{ij}=a^2\eta e_{ij}$. The scalar source has $-\Box\sigma=4H^2\sigma$. Acting on the shear, the normalized Einstein tensor has $L=-2$. The equality fixes an endpoint of the full response including matter polarization.

![Independent scalar and tensor evaluations at the exceptional harmonic.](figures/tensor-ward.png)

**Figure 1.** Each point uses a different covariant regulator family. The two axes come from different integrals, evaluated before matching the endpoint. The largest absolute discrepancy is $4.87\times10^{-15}$ or less. A separate symbolic calculation verifies every component of the metric transformation and its Hessian. [Invariant spectral decomposition](https://doi.org/10.1007/JHEP12(2023)159)

### What does a gravitational wave measure in this state?

The matter field has curvature coupling $\xi=-1$ and squared mass $m^2/H^2=12+d$. We hold its state, Newton coefficient and volume term fixed. Write the remaining local terms in the action as $\alpha R^2+\gamma C_{abcd}C^{abcd}$. A homogeneous anisotropic metric gives the local shear coefficient $M^2-\xi\langle\phi^2\rangle+4\alpha R$. The Weyl term contributes an independent multiple of $L(L+2)$ to the inverse action. The quantum shear stress also changes when the metric changes.

An angular integral converts the two spatial gradients at each shear vertex to four additional powers of momentum in the radial measure. The resulting kernel is a scalar two-propagator integral in eight spacetime dimensions. This is an integration identity for a four-dimensional theory. Under the shift $p\mapsto p-2$ its continuum starts at $s=9/4$ in units of $H^2$. The isolated light pole of the four-dimensional scalar response has zero weight in this tensor channel.

With subtractions at $0,0,-2$, a positive spectral measure $d\rho_7$ gives
$$
\mathcal T(L)=A+(L+2)[b+16\pi^2(H^2/M^2)LJ(L)],\qquad
J(L)=\int_{9/4}^{\infty}\frac{d\rho_7(s)}{s^2(s-2)(s+L)} .
$$
The arbitrary real $b$ includes the finite Weyl coefficient. The integral converges throughout $-2\leq L\leq 0$.

![Finite-time shear responses from two independent evolution equations.](figures/tensor-modes.png)

**Figure 2.** Sixteen anisotropic mode evolutions agree with an independent retarded integral to a maximum scaled difference of $1.60\times10^{-10}$. Eight Euclidean sphere checks test the continuum normalization, and four flat limits reproduce the published spin-two density. [Semiclassical stress response](https://doi.org/10.1103/PhysRevD.67.024026)

### Where must a curvature disturbance appear?

On the matched zero-source branch, the static inverse $\mathcal D(0)$ is negative for $0< d\leq1/16$. The endpoint $A$ then decides which disturbance supplies the exclusion. For $A>0$, continuity gives a growing scalar mode with $0< p< 1$. At $A=0$ the conformal source $a\log a$ gives $\delta R/H^2=30a$ and a fractional change $3a$ in the de Sitter tidal acceleration per unit perturbation amplitude. The usual coordinate mode at $p=1$ would have zero curvature.

For $A< 0$, a negative $\mathcal T(0)$ gives a negative massless graviton residue. Equality gives a double massless pole. A positive $\mathcal T(0)$ forces a unique additional zero $x$ in $(-2,0)$. Indeed $\mathcal T(L)/(L+2)$ increases strictly there. At the zero, the slope of the full inverse action $L\mathcal T(L)$ is negative. The exchanged disturbance has negative residue and $0< m_2^2/H^2=-x< 2$, below the de Sitter unitary spin-two bound.

![Three responses for the same negative endpoint and different Weyl terms.](figures/tensor-pole.png)

**Figure 3.** The open circle marks a negative-residue pole. Its homogeneous amplitude decays. The failure here is the sign of gravitational exchange. At the illustrated matching the nominal squared mass differs from $H^2$ by less than $2\times10^{-122}H^2$ in directed arithmetic. This precision describes a parameter choice. The theorem covers every real value of both local coefficients under the stated matter and response assumptions. The absolute acceleration scale still uses a chosen scalar mass. [Spin-two unitary bound](https://doi.org/10.1016/0550-3213(87)90691-2)

### Can a finite gravity experiment measure vacuum screening?

Consider now a separate framework. A conserved source exchanges a massless graviton of weight $g$, positive massive spin-two weights $d\rho_2$ with squared masses $s>2K$, and scalar weights $d\rho_0$ with $s>0$. Here $K=H^2>0$. Assume linear response on de Sitter, finite integrals and no independent massless scalar. The constant-source response $V$ equals $g$ in pure Einstein gravity. For $f_x=x/(x+s)$ define the spin-two normalization $G_x=g+\int f_x\,d\rho_2$ and the trace departure $B_x=\int f_x s\,d\rho_2/[3(s-2K)]+2\int f_x\,d\rho_0$.

Eliminating all massive spin-two weights gives the exact inequality $V\geq G_x-3(1+2K/x)B_x$ for these resolvents. The published identification of these combinations with short-distance exchange is asymptotic. A position-space time delay has its own source, optical path and mass calibration. A heavy pole can cancel $V$ while its Yukawa tail becomes exponentially small at one finite radius.

![Optimized positive spectral mixtures and the analytic boundary.](figures/tensor-window.png)

**Figure 4.** Linear programming on 99 independent nonnegative weights saturates the predicted boundary at twelve test points. Cassini measured $\gamma-1=(2.1\pm2.3)\times10^{-5}$. This rejects the unscreened long-range scalar control with $\gamma=1/2$. A one-orbit calibration of that control would cross the Gaussian 95 per cent lower limit at mass times radius $12.86$. A finite-range spacecraft bound would require its actual ranging and ephemeris fit. [Exchange obstruction](https://doi.org/10.1103/PhysRevLett.119.251306) · [Weak-field calculation](https://doi.org/10.1103/PhysRevD.75.124014) · [Cassini measurement](https://doi.org/10.1038/nature01997)

### Which curvature should the experiment measure?

A different observable follows directly from the exact curved-spacetime exchange. Let $T$ be the trace of a known conserved source. Testing the metric with $P_{ab}u=(\nabla_a\nabla_b-g_{ab}\Box-3K g_{ab})u$ measures $\delta R$ by integration by parts. Its transverse traceless projection vanishes. At spacelike eigenvalue $x=-\Box$ the sourced curvature transfer $Z(x)=-\delta R(x)/T(x)$ obeys
$$
Z(x)=g-2K\int\frac{d\rho_2(s)}{s-2K}
       +6\int\frac{4K-x}{x+s}\,d\rho_0(s).
$$
The same constant $V=Z(0)$ governs uniform vacuum energy. Subtracting gives $V-Z(x)=6x\int(s+4K)d\rho_0/[s(x+s)]\geq0$. A regular static source in a de Sitter patch is a nonnegative mixture of these eigenvalues when the response is averaged against that same source. One positive measurement of this signed Ricci response would exclude complete vacuum screening within the specified exchange class.

![Independent curvature measurements in a finite static patch.](figures/tensor-ricci.png)

**Figure 5.** For four $R+\alpha R^2$ controls, a conservative radial solver recovers the source-weighted harmonic result. A gradiometer measures time–space tidal curvature. Reconstructing the full Ricci scalar also needs spatial curvature or equivalent clock-and-light data. The source trace must include the stresses supporting the apparatus. A one-sided 95 per cent lower limit above $0.90$ in units of measured Newton coupling would rule out ten per cent or greater suppression. At a central value of one this requires a total standard uncertainty below $0.061$. It is an experiment specification. The program has yet to measure this quantity or predict the absolute cosmic acceleration. [Covariant source amplitudes, Eqs. 17 and 20](https://doi.org/10.1103/PhysRevLett.119.251306)

## How far can a light signal ever travel?

Two observers send identical light pulses today. Every earlier clock reading, redshift and local tidal measurement agrees between their universes. Both inhabit infinite, flat spatial slices. One pulse can travel only a finite comoving distance over the entire future. The other can eventually reach a galaxy at any finite comoving distance.

Write $N=\log a$ with $a=1$ today and $\epsilon=-d\log H/dN$. Both models have $\epsilon=1/2$ up to today. The first keeps this value. In the second, $\epsilon$ rises smoothly to $3/2$ by $N=1$. The switch and every derivative vanish at its starting point. Both histories follow from Einstein gravity coupled to an ordinary canonical scalar. With reduced Planck mass $M$,
$$
H=H_0\exp\!\left[-\int_0^N\epsilon\,dN\right],\qquad
\frac{d\phi}{dN}=M\sqrt{2\epsilon},\qquad V=M^2H^2(3-\epsilon).
$$
The monotone field defines a single-valued potential in each model. The two potentials coincide on every field value attained through today. Different continuations govern their futures. This construction uses smooth potentials and supplies $H_0$ as an input.

![Comoving light travel and the equation of state for the two canonical scalar models.](figures/aperture-horizon.png)

**Figure 1.** The remaining comoving light travel is $\int_0^\infty c e^{-N}dN/H$. It equals $2c/H_0$ in the first universe and diverges in the second. Independent cosmic-time integration of the scalar and Friedmann equations reproduces the expansion-history calculation. Present acceleration therefore leaves the existence of a future event horizon undetermined across this model class. These histories illustrate the inference problem. Neither was calibrated to the observed expansion. [Geometry and destiny](https://doi.org/10.1023/A:1026757718530) · [Cosmological horizons](https://doi.org/10.1071/AS03040) · [Scalar reconstruction](https://doi.org/10.1134/1.567941)

Can we receive light from a galaxy already receding faster than $c$? In the first of these two universes, write $\tau=H_0(t-t_0)$ and $a=(1+\tau/2)^2$. Send a flash toward us from a comoving galaxy initially $1.5c/H_0$ away. Its initial recession speed is $1.5c$. Every nearby observer measures the photon moving inward at $c$. Meanwhile its proper distance from us obeys $\dot D=HD-c$, giving
$$
\frac{H_0 D}{c}=\frac32+\frac{\tau}{2}-\frac{\tau^2}{8}.
$$

![Incoming photon crossing the Hubble sphere in an accelerating universe with no spatial edge.](figures/horizon-flash.png)

**The incoming flash.** Its distance initially grows, peaks at $2c/H_0$ when $\tau=2$, and reaches zero when $\tau=6$. The Hubble radius at emission is $c/H_0$. The event horizon is farther away, at $2c/H_0$, found by integrating $c\,dt/a(t)$ over the entire future. Both radii are observer-dependent. The spatial slice extends indefinitely. [Davis and Lineweaver](https://doi.org/10.1071/AS03040)

### Can a finite experiment test vacuum screening?

A detector need not wait for every mode to settle. In the stationary de Sitter patch let $A=1-Kr^2$, $K=H^2$ in natural units, and $D=-\partial_i[(\delta_{ij}-Kx_ix_j)\partial_j]$. A scalar exchange mode of squared mass $s>0$ responds to a trace source $q(t)f$ by $(A^{-1}\partial_t^2+D+s)\varphi=qf$. For regular horizon conditions the positive spatial operator is $B_s=\sqrt A(D+s)\sqrt A$. Matching source and detector profiles gives a positive spectral measure with vector $\sqrt A f$. The ordering of the lapse factors matters.

For a unit step, average the measured curvature with weight $2(T-t)/T^2$ from emission to time $T$. A mode of frequency $\omega$ contributes the following fraction of its static response,
$$
1-\left[\frac{\sin(\omega T/2)}{\omega T/2}\right]^2 \ \in [0,1].
$$
A nondecreasing ramp is a positive mixture of delayed steps with weights proportional to $q'(u)(1-u/T)^2$. Divide by the measured source exposure. The instantaneous contact then has its static normalization, while every positive scalar contribution has at most its static weight. This gives $\bar Z_T\leq\bar Z_{\rm stat}\leq Z(0)$ in the linear exchange class with finite moments and the same incoming state for source-on and source-off preparations.

![Mode response to two finite detector windows.](figures/aperture-exposure.png)

**Figure 2.** At $\omega T=3\pi/2$ uniform exposure overshoots to 1.212. Triangular exposure gives 0.910. An uncontrolled incoming displacement can raise the latter to 1.270. Paired subtraction removes this displacement. Eighteen curved-patch time evolutions agree with independent spectral calculations to $7.60\times10^{-13}$ in normalized response. [Conserved-source exchange](https://doi.org/10.1103/PhysRevLett.119.251306)

### Which galaxy apertures preserve the curvature bound?

A galaxy’s stars and a circular telescope aperture weight different material. For a time-independent source, angular averaging in the sky plane and averaging along a complete static-patch chord commute with the scalar resolvent. On functions of $u=x^2+y^2$, the full operator reduces to $-4u(1-Ku)\partial_u^2-(4-10Ku)\partial_u$. The measure is $2\pi b\,\ell(b)\,db$, where $b=\sqrt u$ and $\ell(b)=2\sqrt{K^{-1}-b^2}$. Source ordering applies to the conditional mean per unit chord length.

Let $P=s(D+s)^{-1}$ with a positive reversible kernel and $P1=1$. For a detector $W$ and source $f$,
$$
\langle W,(I-P)f\rangle=
\frac12\iint [W(x)-W(y)][f(x)-f(y)]\,d\pi(x,y).
$$
Co-ordered projected profiles make the integral nonnegative, even when the three-dimensional source is asymmetric. An outward-rising source supplies a counterexample. The finite-time result above used the same spatial source and detector. This extension to different profiles uses stationarity.

![Sign of the cylinder integral for ordered and reversed radial profiles.](figures/aperture-projection.png)

**Figure 3.** Twelve rational, three-dimensional elliptic solves reproduce the projected solutions, checked at 36 apertures. In a weak static metric, $\delta R=-2D(2\Psi-\Phi)+24K\Psi+2K\mathbf x\cdot\nabla(\Phi+\Psi)$. In the isolated thin-lens limit, light deflection measures $d_L=\partial_b\int(\Phi+\Psi)dz$, while slow tracers constrain $d_D=\partial_b\int\Phi\,dz$. Positive integrated Ricci curvature requires $2d_L>3d_D$. At finite curvature the volume and boundary terms require separate bounds.

### What do 140 stellar measurements distinguish?

The lens ESO 325–G004 combines a measured ring near 2 kpc with resolved MUSE spectroscopy. Define $F=M_{\rm dyn}^{2d}/M_{\rm lens}^{\rm GR}$. The projected-curvature criterion is $F< 4/3$. The published constant-slip analysis found $\gamma=0.97\pm0.09$. Here the potential ratio can vary with radius. The transformation $\Phi\mapsto\Phi+h$, $\Psi\mapsto\Psi-h$ preserves the full thin-lens deflection while changing stellar dynamics.

We extracted 140 vector markers and their statistical error bars from the authors’ Figure 4. The nearest plotted point is $379.07\pm3.40$ km/s at $0.30735$ arcsec. The supplement gives $371\pm3$ km/s in its central bin. The correspondence between these numbers remains unresolved. An independent extraction from the two-dimensional figure agrees with the radial plot to a mean absolute difference of 1.14 km/s on 25 pixels withheld when fitting the sky orientation.

![Primary MUSE dispersion measurements with the spherical control and ring marked.](figures/aperture-velocities.png)

**Figure 4.** A circularized isotropic Jeans control with the published tracer light, seeing and square pixel response gives $\chi^2=345.22$ for 140 points. This poor absolute fit limits the inference. Moving its ring mass ratio to $4/3$ costs only 0.38 in the diagonal statistic. An explicit pair at $F=1.20$ and $1.50$ changes the predicted dispersion by at most 0.570 km/s for a 1 Mpc Gaussian component. That component requires $2.34\times10^{16}$ solar masses. Such a mass is in severe tension with the observed poor-group environment. The pair diagnoses the information lost in central kinematics alone. It does not establish a viable galaxy or a covariant gravity theory. [Primary velocity field](https://doi.org/10.1126/science.aao2469) · [Group dynamics](https://doi.org/10.1093/mnras/stt1141)

### How much matter can hide outside the measured region?

A spherical shell can be invisible to interior accelerometers and still contribute to the projected mass. Within a cylinder of radius $R$, the fraction of a shell at $r>R$ is $p_R(r)=1-\sqrt{1-(R/r)^2}$. The product $rp_R(r)$ decreases with $r$. Exterior material beyond $r_0\geq R$ therefore contributes at most $r_0p_R(r_0)\int_{r_0}^\infty dM/r$. A shell placed just outside $r_0$ approaches equality. This bound assumes nonnegative spherical effective Newtonian density and a specified gravitational potential reference.

Place the probe on the ring itself. The shell theorem gives the sharper experimental statement
$$
M_{\rm dyn}^{2d}(< R)\ \leq\ \frac{R|\Phi(R)-\Phi(\infty)|}{G}
=\frac{R v_{\rm esc}^2(R)}{2G}.
$$
Compact interior mass saturates the bound. No extrapolated halo concentration is required. Smith and Lucey report a radius of 2.85 arcsec (1.96 kpc). Collett et al. quote 2.95 arcsec. We match the aperture to the mass measurement. Using a lens mass of $(1.50\pm0.06)\times10^{11}M_\odot$ at 1.96 kpc gives a central sufficient escape ceiling of 936.9 km/s. A conservative joint 95% design requires a one-sided 97.5% escape upper limit below 899.4 km/s. A central measurement of 800 km/s would need a standard error below 50.7 km/s, including systematics. This illustration holds the aperture radius fixed and treats the quoted mass uncertainty as Gaussian. For a circular Einstein ring, the squared ceiling simplifies to $(2/3)c^2\theta_E D_s/D_{ls}$, independent of the absolute distance scale. The reported distance ratio 1.027 gives 922.1 km/s in this circular approximation. The measured galaxy is elliptical.

![Exterior potential budget when the projected contribution from the interior is independently mapped.](figures/aperture-escape.png)

**Figure 5.** With a mapped interior, a more distant escape probe constrains the remaining column. The curve uses an illustrative inner contribution of $(1.50\pm0.12)\times10^{11}M_\odot$ independent of the ring calibration, and a hard upper limit on escape speed. The observed group dispersion, $288\pm26$ km/s, measures a different moment. Converting it to an escape ceiling requires an outer phase-space model and environmental calibration. [Lens mass and group kinematics](https://doi.org/10.1093/mnras/stt1141)

### Does diluting matter respond like a vacuum?

On a homogeneous expanding background a conserved test-dust density scales as $\rho=a^{-3}$. Its scalar wave operator satisfies $-\Box\rho=-3\dot H\rho$. On exact de Sitter space, $\dot H=0$, so both dust and a constant source occupy the same zero eigenvalue. A transfer function of the operator alone assigns the same factor to both **prepared** modes. A real clock observes a solution with a preparation history.

For a healthy local $R+\alpha R^2$ trace example, set $H=1$ and $s>0$. The equation $\ddot y+3\dot y+s y=s e^{-3t}$ has particular solution $e^{-3t}$. The source-on solution with $y(0)=\dot y(0)=0$ also includes a free transient. At $s=1$ and $Ht=2$, the ratio to the instantaneous dust density is 30.59. Preparing the particular solution gives one. Forty direct time integrations agree with the independent matrix exponential. Sudden creation of isolated dust would violate conservation. The initial-value calculation illustrates the role of the incoming state.

![Prepared dust and retarded responses at three scalar masses.](figures/aperture-dust.png)

**Figure 6.** A smooth conserved, compact laboratory stress can instead be constructed by perturbing the static-patch lapse with $q(t)p(r)$. Its trace is proportional to $2q[(1-Kr^2)p''+(2/r-5Kr)p']$. Its radial and tangential stresses obey the linear conservation equation for arbitrary smooth $q$. Actual stellar matter does not implement this preparation. A signed galaxy curvature measurement would constrain linear vacuum response if source ordering, geometry and boundary terms were established. The dimensionful input $H_0$ remains free in the two scalar cosmologies. A physical explanation must determine it independently and survive another observation.

## Can relic neutrinos supply the energy of acceleration?

Place the same relic neutrinos in two homogeneous configurations of a canonical scalar field. In the first, the field has its present value. In the second, it has the value that minimizes its potential in empty space. Filling the second configuration with neutrinos gives a trial state with known energy once their empty-vacuum masses $M_i$ are specified. This comparison allows arbitrary mass functions and any number of scalar fields.

Let $K$ be the scalar kinetic energy density, $P$ the total pressure of the scalar and neutrinos, $V_0$ the empty-vacuum potential and $\epsilon$ the actual energy above the best homogeneous state at the same occupation. With present neutrino enthalpy $h_\nu$, the trial state gives
$$
\epsilon\ \geq\ 2K+h_\nu-P-V_0-\rho_\nu(T,\{M_i\}).
$$
For three standard thermal relics of equal number density $n$, their dispersion relation implies $-P-V_0\leq\epsilon+n\,m_{\beta,0}\sqrt{\sum_i1/w_i}$, where $m_{\beta,0}^2=\sum_i w_i M_i^2$ and $w_i=|U_{ei}|^2$ in the empty vacuum.

![The pressure available in two models as the assumed empty-vacuum mass bound changes.](figures/neutrino-budget.png)

**Figure 1.** A global minimum with $V_0=0$ needs $m_{\beta,0}\geq4.10$ eV to supply the reference pressure. KATRIN bounds the electron-flavour mass in its laboratory to 0.45 eV at 90% confidence. If that limit applies at the empty minimum, at least 89.0% of the reference energy must already be stored above the homogeneous ground state. The required environmental identification is unmeasured. The pressure reference comes from the Planck CMB-only flat $\Lambda$CDM fit. [KATRIN](https://doi.org/10.1126/science.adq9592) · [Planck](https://doi.org/10.1051/0004-6361/201833910)

### Can a stable neutrino background develop negative pressure?

Follow a continuous branch of scalar minima as the universe dilutes its neutrinos. Use $x=\ln(n/n_\star)=3\ln(T/T_\star)$. A common compression of the distribution contributes $K_\nu$ to $dP/dx$ at fixed masses. Readjusting the fields subtracts $Q=B^\mathsf{T}M^{-1}B$, where $M$ is the positive Hessian of the total energy and $B$ is the compression source. The phase-space stability inequality bounds $Q$ by $K_\nu$. Subluminal particle speeds bound $K_\nu$ by the massless value.

For a standard decoupled Fermi–Dirac distribution on a branch stable throughout $[T_1,T_2]$, the integrated result is
$$
0\leq P(T_2)-P(T_1)\leq \frac{7\pi^2}{720}\sum_i g_i\,(T_2^4-T_1^4).
$$
At the relic temperature inferred from the microwave monopole, the largest pressure change between an empty vacuum and today is $4.55\times10^{-16}$ eV$^4$. It is positive or zero. Three massless, decoupled species saturate the upper limit. A branch with negative pressure today therefore requires a negative empty-vacuum pressure, a loss of stability or a failure of continuity or adiabatic tracking along its history.

![The thermal compression ceiling and the equilibrium energy of a two-phase example.](figures/neutrino-pressure.png)

**Figure 2.** A first-order switch can lower the pressure of homogeneous phases. When the system admits extensive equilibrium mixtures, their common tangent gives $P\geq -V_0$ even at coexistence. Cosmological phase separation has its own dynamical timescale. Afshordi, Zaldarriaga and Kohri derived the vacuum-pressure sign and analyzed neutrino nuggets in 2005. Here the thermal ceiling also bounds the magnitude of the change. [Kinetic and thermodynamic analysis](https://doi.org/10.1103/PhysRevD.72.065024) · [Microwave temperature](https://doi.org/10.1088/0004-637X/707/2/916)

### Which mass changes preserve collisionless stability?

Let $u_i=-dm_i/dx$. With speed $v=p/E$, define $d\mu_i=g_i p^2(-\partial_p f_i)dp/(2\pi^2v)$, $s_i=\int(m_i/E_i)^2 d\mu_i$ and $b_i=\int(m_i/E_i)(pv/3)d\mu_i$. Any number of canonical scalar fields at a regular adiabatic minimum gives the following necessary condition for stability against scalar-driven modes at every wavenumber in a frozen local background,
$$
\sum_i s_i u_i^2\leq\sum_i b_i u_i.
$$
It is also sufficient for local realization. For nonzero $u$ set $Q=\sum b_i u_i$, choose a single field with mass gradients $u_i/F$ and set its energy Hessian to $Q/F^2$. The linear and quadratic coefficients of its potential enforce stationarity and that Hessian. The zero drift has an uncoupled realization. This construction specifies local derivatives. A complete cosmological history imposes further conditions.

![Allowed mass change per unit expansion for two neutrino mass orderings.](figures/neutrino-drift.png)

**Figure 3.** With normal ordering and an assumed 1 meV lightest mass, the heaviest mass can have $-2.413\times10^{-4}\leq d\ln m_3/d\ln a\leq3.276\times10^{-4}$ at the present epoch. Requiring only the absence of modes faster than $10H$ weakens the ceiling. For scalar mass eigenfrequencies at least $1000H$, a constructive lower bound and a necessary upper bound bracket the greatest permitted positive drift between 0.002177 and 0.002184. These are conditional predictions. Reactor experiments measure oscillation splittings at one epoch. [JUNO](https://doi.org/10.1038/s41586-026-10538-z) · [Daya Bay](https://doi.org/10.1103/PhysRevLett.130.161802)

### Can growing structure hide from a positive sound speed?

Consider two neutrino species whose mass gradients have opposite signs. A common compression can leave the field at its minimum even though a perturbation in the relative species densities drives it away. In one realization the background adiabatic sound speed squared is $+0.002830$. A collisionless mode nevertheless grows at $0.02329$ times the scalar frequency when the physical wavenumber is one quarter of that frequency. Direct evolution of 2,304 signed momentum streams gives $0.02331$.

The finite-frequency calculation retains the field's propagation and the particles' angular response. For an imaginary frequency $i\gamma$ the static susceptibility of each stream is multiplied by $1-(\gamma/kv)\arctan(kv/\gamma)$. It decreases monotonically with $\gamma$. For a decreasing isotropic distribution, the imaginary part of the contracted dispersion relation forbids a growing root with nonzero real frequency. The number of growing scalar-led modes is the number of negative eigenvalues of the static dispersion matrix at the specified $k$.

![Kinetic and fluid instability thresholds and direct perturbation evolution in expanding universes.](figures/neutrino-growth.png)

**Figure 4.** For a logarithmic potential with a large microscopic mass ratio the kinetic instability begins at $m/T=1.868$, while the fluid derivative first turns negative at 3.025. At $m_{\rm eff}=1000H_0$ and $k=500H_0$, direct evolution in an expanding dust, neutrino and scalar background yields 9.024 e-folds of linear growth in the measured interval. The integrated frozen-rate prediction agrees to 0.006%. The dust density fixes the illustrative initial expansion. Metric perturbations and nonlinear collapse require further evolution. [Original stability analysis](https://doi.org/10.1103/PhysRevD.72.065024)

### What scale does the logarithmic model predict?

The published model uses $V=L\ln(1+m_0/m)+C$ below a maximum neutrino mass $M$. Setting the empty vacuum energy to zero fixes $C=-L\ln(1+m_0/M)$. At the present stationary mass $m$, the relic scalar density $J=\partial\rho_\nu/\partial m$ determines $L=Jm(1+m/m_0)$. The mass inside the logarithm and the endpoint still need independent physics.

Let $r=m_0/m$ and $R=M/m$. Normalizing the force at the measured mass yields a ceiling valid for every $m_0>0$,
$$
\frac{V(m)-V(M)}{Jm}=\int_1^R\frac{1+r}{y(y+r)}dy\leq\ln R,\qquad m\ln(M/m)\leq M/e .
$$
With one coupled 50.42 meV eigenstate and two spectator neutrinos, supplying the reference negative pressure would require $\log_{10}(M/m)\geq251.68$. Taking $m_0$ equal to the reduced Planck mass and sending $M$ to infinity gives only 11.4% of the reference.

![Maximum negative pressure supplied by a zero-normalized logarithmic potential.](figures/neutrino-endpoint.png)

**Figure 5.** The two finite choices of $m_0$ illustrate independently known scales. Neither choice follows from the acceleron action. Three independent stationary logarithmic mass coordinates require an empty-vacuum beta mass of at least 11.15 eV even after relaxing the measured splittings to maximize the budget. A shared field need not satisfy individual stationarity. An arbitrary constant added to the action changes $\ddot a/a$ by $C/(3\bar M_{\rm Pl}^2)$ while preserving stationary masses, response and laboratory splittings at fixed occupation. Octic gains no absolute scale from this comparison. [Mass-varying neutrinos](https://doi.org/10.1088/1475-7516/2004/10/005) · [Finite-mass normalization, Eq. 10](https://doi.org/10.1103/PhysRevD.72.065024)

### What do independent supernova distances require?

An expanding universe that has always decelerated over the observed interval has nondecreasing $H(z)/(1+z)$. In flat space $d_L/[(1+z)\ln(1+z)]$ is the running average of $c(1+z)/H(z)$ in $\ln(1+z)$. This average cannot increase with redshift. A distant sample whose normalized distance exceeds that of every allowed nearby calibration puts the assumed expansion history at risk.

The registered comparison uses the original MLCS distance measurements in Tables 5 and 10 of Riess et al. The cut retains ten distant and 26 nearby supernovae. Averaging the coasting magnitude residuals gives a distant-minus-nearby difference of $+0.198\pm0.072$ mag, including an independent 300 km/s peculiar-velocity allowance. Removing each object in turn gives differences from 0.165 to 0.227 mag. The absolute magnitude and common distance scale cancel.

![Individually measured supernova distances relative to the nearby calibration.](figures/neutrino-distances.png)

**Figure 6.** Points carry the reported statistical errors. A differential calibration uncertainty of 0.05 mag raises the standard error on the mean difference to 0.088 mag. The empty, open coasting reference gives $+0.138\pm0.072$ mag. The calculation uses the published rounded redshifts and diagonal errors. An acceleration sign check cannot select the underlying field. A decisive mass test requires a separately identified empty-vacuum neutrino mass or a density-dependent environmental map. The homogeneous ground-state and logarithmic thresholds give that measurement a quantitative target. [Original distances and systematics](https://doi.org/10.1086/300499) · [Barotropic pressure evolution](https://doi.org/10.1103/PhysRevD.80.023008)

### Could hidden low-momentum neutrinos evade the bound?

A thermal relic spectrum is a physical assumption. Suppose each neutrino species instead has any occupation $0\le f_i(p)\le1$, the Pauli limit per quantum state. Fix only the total comoving relativistic energy $\mathcal R$ expressed in today's momentum units. This quantity is conserved by collisionless redshifting even after the particles become massive, although it then differs from the actual energy density. How much rest energy can an adversarial spectrum put into the empty-vacuum trial state?

Write $C_i=g_i/(2\pi^2)$. For fixed endpoint masses, the largest $\sum n_i M_i$ fills the lowest momenta of each species up to $p_{F,i}=M_i/\lambda$. At each momentum, subtracting $\lambda p$ from the rest-mass reward makes filling or emptying a state an independent decision. Optimizing the common multiplier and then allocating the beta-mass budget gives
$$
\sum_i n_i M_i\leq\frac{(4\mathcal R)^{3/4}}{3}
 \left(\sum_i C_i M_i^4\right)^{1/4}
 \leq \frac{(4\mathcal R)^{3/4}}{3}\,m_{\beta,0}
 \max_i\frac{C_i^{1/4}}{\sqrt{w_i}} .
$$

![Empty-vacuum beta mass required at fixed total comoving radiation for arbitrary allowed relic spectra.](figures/neutrino-pauli.png)

**Figure 7.** At an energy equivalent to three standard relativistic species, the required empty-vacuum beta mass falls from 4.10 eV for thermal occupations to 0.982 eV when all allowed spectra compete. At 0.45 eV the most favorable occupations still require at least 8.494 species-equivalents. For comparison, the Planck CMB-only $\Lambda$CDM extension with free $N_{\rm eff}$ gives a 95% upper value of 3.25. Interpreting that fit in an interacting universe requires relativistic free-streaming through the relevant epoch and a compatible perturbation history. A direct bounded linear program agrees with the fixed-mass extremum to three parts per million. [Planck, Table 4](https://doi.org/10.1051/0004-6361/201833910) · [Fermionic phase-space constraints](https://doi.org/10.1103/PhysRevLett.42.407)

## Does a neutrino phase fix the energy of the vacuum?

A laboratory measures neutrinos in one vacuum. Suppose a scalar field changes one physical phase of their mass matrix. How much vacuum energy separates two values of the field? The question admits a finite answer even when the absolute energy is free. We study a three-active-state realization inspired by the neutrino pseudo-Goldstone proposal of Barbieri, Hall, Oliver and Strumia. Their model has additional sterile degrees of freedom. [Original proposal](https://doi.org/10.1016/j.physletb.2005.08.075)

In the charged-lepton mass basis, set $A=U\,\mathrm{diag}(m_i^2)U^\dagger$. Fix its diagonal entries and the magnitudes of its off-diagonal entries. Write $Z=A_{e\mu}A_{\mu\tau}A_{\tau e}$, $x=\cos(\arg Z)$ and $B=2|Z|$. The trace $T$ and the pair sum $S$ of the squared masses stay fixed. Only the determinant $D=D_c+Bx$ changes. In units $\hbar=c=1$, the one-loop fermion energy relative to its minimum is
$$
G(x)=\frac{g}{32\pi^2}\int_0^\infty q\,dq\,
 \log\frac{q^3+Tq^2+Sq+D_c+B}{q^3+Tq^2+Sq+D_c+Bx}.
$$

![Vacuum energy at the laboratory phase and at the top of the phase barrier.](figures/phase-potential.png)

**Figure 1.** Here $q$ is Euclidean momentum squared, and $g=2$ for Majorana or $4$ for Dirac neutrinos. At the central normal-ordering inputs the full barrier reaches 47.86 times the CMB reference density; only 0.066 is available at the measured phase for $g=2$. The distinct curves show why identifying the measured phase matters. Direct diagonalization reproduces the integral at three subtraction scales. [Effective potential](https://doi.org/10.1103/PhysRevD.7.1888) · [CMB reference](https://doi.org/10.1051/0004-6361/201833910)

### How much survives the oscillation uncertainties?

The terrestrial inputs are the joint T2K and NOvA reactor-constrained result and the first peer-reviewed JUNO solar measurement. For each laboratory matrix we require nonnegative squared masses throughout the entire circle. This sets a minimum common mass shift. Adding more common mass decreases the gap because it increases every factor of the momentum determinant at the laboratory phase. Consequently its largest possible value occurs at the positivity threshold.

![Published joint regions of the physical CP phase and atmospheric mixing.](figures/phase-contours.png)

**Figure 2.** Dark, intermediate and pale fills reproduce the joint one-, two- and three-standard-deviation credible regions respectively. The horizontal coordinate is the measured oscillation phase $\delta_{\rm CP}$. The vacuum phase $\arg Z$ follows after constructing the full matrix. We extracted the original vector curves and independently classified 10,453 interior pixels in the published figure. [T2K and NOvA, Fig. 3](https://doi.org/10.1038/s41586-025-09599-3) · [JUNO](https://doi.org/10.1038/s41586-026-10538-z)

For normal ordering, at fixed remaining inputs, the largest sampled Majorana gap in the outer region is $0.428\,\rho_{\rm ref}$. An outward-rounded bound covers **every** CP phase and $0.37\leq\sin^2\theta_{23}\leq0.63$, and gives $G< 0.99\,\rho_{\rm ref}$ even for Dirac neutrinos. A simultaneous three-standard-deviation variation of four other inputs attains $1.011\,\rho_{\rm ref}$ for Dirac neutrinos. That adversarial box has no assigned joint probability. The upper bound applies to the stated central-input slice. It cannot exclude the mass ordering.

### Which mass experiment can reject the match?

Take inverted ordering, ordinary light Majorana exchange and $G(x_{\rm lab})=\rho_{\rm ref}$. At the central inputs this equation fixes a lightest mass of 0.19017 eV and a kinematic electron-neutrino mass of 0.19631 eV. Across the sampled outer oscillation contour, with other inputs fixed, the latter ranges from 0.19002 to 0.19764 eV. For Dirac neutrinos the corresponding range is 0.26730 to 0.27814 eV. A direct upper limit below the applicable band would reject that matched slice. KATRIN reports 0.45 eV at 90% confidence. [KATRIN](https://doi.org/10.1126/science.adq9592)

![Independent laboratory constraints and the matched mass scale.](figures/phase-masses.png)

**Figure 3.** With arbitrary Majorana phases the benchmark spans $m_{\beta\beta}=0.06906$–$0.19631$ eV. KamLAND-Zen finds a xenon-136 half-life above $3.8\times10^{26}$ yr at 90% confidence. Its quoted nuclear matrix elements map this to upper limits from 0.028 to 0.122 eV. At the weakest conversion, a lower limit above $1.19\times10^{27}$ yr would exclude the central case for every Majorana phase. Moving the solar mixing alone up by two reported standard deviations raises the target to $1.45\times10^{27}$ yr. Additional lepton-number-violating amplitudes could change this test. [KamLAND-Zen](https://doi.org/10.1103/jkf6-48j8)

The central mass sum stays between 0.58314158 and 0.58314179 eV across the circle. Planck temperature and polarization plus low-multipole polarization give a 0.26 eV upper limit at 95% under constant-mass cosmological-constant cosmology. The difference puts this benchmark under pressure. A direct statistical exclusion would require the varying-mass perturbations and a matched CMB likelihood. The same CMB experiment also supplied the energy reference used in the inversion. [Planck](https://doi.org/10.1051/0004-6361/201833910)

### What drift must two oscillation clocks share?

Neutrino oscillations measure differences of squared masses. Let $a=\Delta m^2_{21}$ and $b=\Delta m^2_{32}$ with their signs retained. Flow anywhere along the postulated circle obeys
$$
a^2+ab+b^2=T^2-3S,\qquad m_\beta^2=A_{ee}.
$$
Both right-hand sides are constant. Differentiation gives $db/da=-(2a+b)/(a+2b)$ when the denominator and the solar drift are nonzero. This prediction survives an arbitrary scalar potential or scalar normalization. At the laboratory point the slopes are $-0.52280$ and $-0.47697$ for normal and inverted ordering respectively.

![Two oscillation frequencies constrained by an invariant at every phase.](figures/phase-clocks.png)

**Figure 4.** Each curve is a finite orbit of the squared masses. Red points denote the terrestrial benchmarks. With $J$ the lepton mixing invariant, $\mathrm{Im}\,Z=Jab(a+b)$; for example $d m_1^2/d\theta=-2Jb$ at the laboratory phase. An independent eigenvalue difference calculation checks the sign for both orderings. [Jarlskog](https://doi.org/10.1103/PhysRevLett.55.1039)

For illustration, a measured 1% change in the solar splitting would imply an atmospheric change near $-3.9\times10^{-7}$ eV$^2$ for normal ordering. With negligible solar error, a three-standard-deviation comparison requires uncertainty near $1.3\times10^{-7}$ eV$^2$ on the atmospheric **difference**. For a finite displacement use the exact quadratic invariant and its full experimental covariance. Two present-day experiments sample essentially the same epoch. A null drift alone admits a frozen scalar.

### Can three epochs reveal the quantum contribution?

Consider a rival potential $C+b_1 x$ with its two coefficients selected to reproduce both endpoint measurements. Given three measured scalar potentials at $u$, $(1-t)u+tv$, and $v$ in the determinant coordinate, form the residual
$$
R=(1-t)V(u)+tV(v)-V((1-t)u+tv).
$$
Every affine contribution cancels. The fermion determinant has strictly positive curvature in $x$ on the interior. For a nonzero span it therefore predicts $R>0$. A local term proportional to $(x-u)(x-v)$ leaves the endpoints fixed and can reverse the sign. Three measurements distinguish an affine rival only to the extent the higher operators are independently controlled.

![Precision of an optimized three-state comparison.](figures/phase-chord.png)

**Figure 5.** At each benchmark we maximize the significance over the intermediate measurement, assuming equal independent potential errors and known phases. For the scale-matched inverted Majorana case the best full-circle residual is $7.09\times10^{-8}\rho_{\rm ref}$. A three-standard-deviation separation needs uncertainty below $1.93\times10^{-8}\rho_{\rm ref}$ per state. Restricting the measurement to a small interval around the laboratory phase tightens it to $4.58\times10^{-12}\rho_{\rm ref}$. These are idealized precision requirements.

A common additive energy calibration cancels exactly. Differential errors in the determinant coordinate change the interpolating weights. For a canonical scalar, $V=(\rho_\phi-p_\phi)/2$. Recovering it at three redshifts requires separately constraining the matter, radiation and exchanging neutrino components, and locating the phase at each epoch. Three expansion-rate measurements alone do not supply these data.

### What changes when a neutrino becomes massless?

At the least common mass allowed by positivity, the lightest squared mass touches zero at $\theta=\pi$. Write $h=\theta-\pi$. The other two eigenvalues then multiply to $S>0$. Expanding the determinant gives $\lambda_{\rm light}=(|Z|/S)h^2+O(h^4)$. The light mode produces a term
$$
V_{\rm sing}=-\frac{g}{64\pi^2}\left(\frac{|Z|}{S}\right)^2 h^4\log h^2 .
$$
A smooth local potential cannot erase this logarithm. With a canonical field $\phi=f\theta$ its fourth-order coefficient carries $f^{-4}$. Additional gapless particles can contribute other singular terms. Positivity allows, but does not require, the lightest mass to reach zero.

![Harmonic signatures of a true massless point and of a positive gap.](figures/phase-threshold.png)

**Figure 6.** In the cosine convention $V=V_0+\sum_{n\geq1}V_n\cos(n\theta)$, the threshold gives $(-1)^n n^5 V_n\to 3g(|Z|/S)^2/(4\pi^2)$. Once $D_c>B$, the loop coefficients instead decay as $e^{-n\kappa}/n^3$, with $\cosh\kappa=D_c/B$. The plots compare direct numerical calculations with both analytic limits. The threshold curve refers to the pure loop or its leading singularity with smooth additions. In the gapped case additional smooth, nonanalytic functions can change the Fourier tail.

The massless point sits at an unobserved field value in this example. An alternative path of the form $U(\theta)A_{\rm lab}U(\theta)^\dagger$ shares the measured endpoint and keeps every mass constant. The existence of a light-mode singularity in the proposed circle supplies a physical distinction between possible completions.

### Can a periodic fermion mass realize the circle?

A mass-squared ansatz would be of limited value if the underlying fermion mass had to jump or become singular. Here a periodic Dirac mass exists explicitly. Choose phases so the first two off-diagonal links are real. The upper two rows of a triangular factor $M$ may be held fixed. The last row depends linearly on $z=e^{i\theta}$. Its final diagonal entry has the form $p+qz$, with $p$ and $q$ real. Their sum and difference are set by the square roots of the two endpoint determinants divided by the positive leading principal minor. Direct multiplication gives $MM^\dagger=A$ for every phase.

![Paths of normalized complex determinants for two smooth periodic Dirac mass factors.](figures/phase-lift.png)

**Figure 7.** Exchanging $p$ and $q$ gives a second factor with exactly the same mass-squared orbit. When the lightest mass stays positive, the two complex determinants wind zero and one time around the origin in the chosen basis. At threshold both pass through it. Interpretation of winding as a microscopic observable would require specifying the right-handed fields and their kinetic connections. The oscillation data alone see the same left-handed matrix in both cases.

For a separated spectrum one can also construct a symmetric Majorana mass using a smooth periodic eigenframe. Assign the light mode a complex mass proportional to the analytic determinant, divided by the other two masses. This gives its correct modulus even through zero. The two weak-basis constructions reproduce the benchmark matrices to better than $10^{-16}$ eV$^2$ in absolute entrywise error. They leave the ultraviolet theory, Majorana phases and gravitational zero of energy undetermined.

### How long can the accelerating state last?

The relative vacuum energy has its maximum at $\theta=\pi$. Its minimum has zero energy by the chosen subtraction. A freely rolling canonical field can nonetheless accelerate the universe for a finite interval. We evolved the coupled Friedmann, scalar and collisionless neutrino background equations for the inverted benchmark, starting the field at rest at its measured phase today. We held the masses, potential, relic occupation and initial expansion fixed across histories.

![Different times to the end of acceleration from identical present masses and potential.](figures/phase-evolution.png)

**Figure 8.** For $f=0.1\bar M_{\rm Pl}$ the first transition to deceleration occurs after $0.281H_0^{-1}$. Increasing $f$ to $0.3\bar M_{\rm Pl}$ moves it to $1.108H_0^{-1}$. For $f=\bar M_{\rm Pl}$ and $3\bar M_{\rm Pl}$ acceleration persists throughout the two-Hubble-time calculation. Two integrators using independent time coordinates agree, and the total energy obeys the continuity equation. The initial scalar velocity and $f$ are assumptions. These forward histories illustrate their consequences.

A constant added to the potential leaves the laboratory matrix, every splitting and the quantum energy **difference** intact. It changes the relative acceleration of freely falling test masses in general relativity by $8\pi G C/3$ per unit separation for a vacuum energy density $C$ in natural units. The local invariant $\mathrm{tr}(A^3)$ can also change the barrier because its phase-dependent part is $3D$. The Octic density law $\rho_X(a)=C-Da^3$ likewise needs independent normalization. At present, the finite determinant gives a mass-path test and a conditional laboratory target. Explaining the absolute magnitude of the acceleration still requires a physical principle that fixes how the constant gravitates.

## What do laboratory masses determine about vacuum energy?

A finite one-loop energy can vary between two theories that agree on every present mass and weak mixing amplitude. Consider the inverted neutrino benchmark of the preceding section, at which the energy difference between the laboratory phase and the minimum equals $\rho_* = 2.5145\times10^{-11}\ {\rm eV}^4$ by construction. Write $G(x)$ for the light-neutrino contribution, with $x=\cos\theta$. Introduce three Majorana singlets whose squared masses are $M^2[1+r\cos(u+2\pi j/3)]$, for $j=0,1,2$ and $0< r< 1$. At fixed $M$ and $r$, the sums of squared and fourth-power masses are independent of $u$. Only their product changes, by $M^6r^3\cos(3u)/4$ about its midpoint.

For $y=\cos(3u)$ the one-loop heavy energy $V_H$ decreases strictly. Its slope obeys
$$
\frac{gM^4r^3}{256\pi^2(1+r)}
 \leq -\frac{dV_H}{dy}
 \leq \frac{gM^4r^3}{256\pi^2(1-r)} .
$$
Consequently a unique small displacement can supply $(\alpha-1)[G(x)-G(x_{\rm lab})]$ over the benchmark orbit. Normalizing the minimum to zero in each theory then gives $\alpha\rho_*$ at the laboratory phase for $\alpha=0,1,2$. If we instead hold the same bare gravitational constant in both theories, their identical spectra give the same one-loop energy **at the laboratory point**. Their energy difference to a second field value still changes. This distinction matters whenever a calculation subtracts a vacuum minimum. [Coleman and Weinberg](https://doi.org/10.1103/PhysRevD.7.1888)

![Relative potential curves and the hidden mass motion required to flatten the measured-scale benchmark.](figures/weak-completion.png)

**Figure 1.** The vertical dotted line marks the laboratory phase. With $r=1/2$ and $M=1$ GeV, the largest fractional change of a singlet mass needed to cancel the gap is $2.0484\times10^{-44}$. This is a constructed alternative, with scalar-dependent parameters. The other curves share the present particle spectrum. A direct six-state diagonalization and an independent momentum integral check the result.

### Which flavour measurements constrain the energy?

For Dirac neutrinos take the two symmetry-breaking tensors $A=Y_\nu Y_\nu^\dagger$ and $L=Y_eY_e^\dagger$, in the basis where $L$ is diagonal. A trace of a polynomial in these matrices follows a closed path through three flavours. Each unit of net winding around the triangle requires at least three occurrences of $A$. Thus the first phase harmonic can appear at six neutrino Yukawa insertions. The term $\mathrm{tr}(A^3)$ attains this bound. The statement concerns powers of dimensionless couplings. A scalar potential of dimension four may contain $\Lambda^4 c_3\mathrm{tr}(A^3)$ with independent coefficient $c_3$. Choosing $c_3=1$ reproduces the benchmark gap at $\Lambda=2.970\times10^7$ GeV. The measured Fermi constant fixes the weak scale used in that conversion. [Jarlskog](https://doi.org/10.1103/PhysRevLett.55.1039) · [MuLan](https://doi.org/10.1103/PhysRevLett.106.041803)

For a symmetric Majorana mass matrix $M_\nu$, the invariant $I=\sum_{\alpha\beta}d_\alpha d_\beta |M_{\alpha\beta}|^2$ appears with just two mass insertions. Here $d_\alpha=(m_{\ell_\alpha}/m_\tau)^2$ normalizes the charged-lepton weights. The diagonal entries of $M_\nu M_\nu^\dagger$ give the three row sums. Together with $|M_{ee}|$, $|M_{\mu\mu}|$ and $|M_{\tau\tau}|$, they determine $I$ by a linear identity. An exact measurement of $|M_{ee}|=0.100$ eV alone would allow extrema of $0.000154$ and $0.025850$ eV$^2$ at the same oscillation inputs. An interval calculation encloses each extremum to $10^{-6}$ eV$^2$ over all four phase branches. The 0.100 eV value is hypothetical. [Weinberg](https://doi.org/10.1103/PhysRevLett.43.1566) · [Branco, Lavoura and Rebelo](https://doi.org/10.1016/0370-2693(86)90307-2)

![Diagonal flavour masses for two allowed Majorana phases and their charged-lepton-weighted invariants.](figures/weak-majorana.png)

**Figure 2.** Both examples have the same electron-channel mass. Their tau-channel masses are 0.00408 and 0.16073 eV. Fitting the invariant would still leave the coefficient multiplying it and the field-independent gravitational term undetermined.

### Can a single moving mass entry remove the ambiguity?

Take the electroweak type-I mass matrix with a vanishing active-active block, a constant Dirac matrix with common singular value $d_D$, and the symmetric singlet block
$$
R(\theta)=\begin{pmatrix} a&b&0\\ b&0&c\\0&c&d\,e^{i\theta}\end{pmatrix}.
$$
Here $a< 0< d$ at the laboratory point $\theta=0$. The four nonzero entry magnitudes are fixed. Every proper minor is zero or a single product. The only interference occurs in $\det R=-ac^2-b^2d\,e^{i\theta}$. The aligned Dirac Yukawa makes the leading two-loop combination $\mathrm{tr}(R^\dagger R Y_D^\dagger Y_D)$ independent of the phase, in a convention with singlets on the right of $Y_D$. Higher-loop and independent local contributions require separate matching. The original pseudo-Goldstone model imposed extra symmetries, light singlets and a vanishing baseline vacuum energy. Our texture tests the inference from weak data under stated assumptions. [Barbieri et al.](https://doi.org/10.1016/j.physletb.2005.08.075) · [Casas and Ibarra](https://doi.org/10.1016/S0550-3213%2801%2900475-8)

Each signed singlet eigenvalue gives a pair of physical masses $m_i,H_i$ with $m_i H_i=d_D^2$. Set $P_0(q)=\prod_i(q+m_i^2)(q+H_i^2)$ at calibration. The complete six-state determinant away from that point is exactly $P_0(q)+K q^3(1-\cos\theta)/2$, where $K=4|ad|b^2c^2$. Both divergent mass moments remain constant. Because $P_0(0)=d_D^{12}>0$, even a zero of the isolated singlet block leaves the full spectrum massive.

![An isospectral orientation changes the vacuum gap with every Lagrangian mass held fixed at calibration.](figures/weak-texture.png)

**Figure 3.** The orientation $t\in[0,1]$ specifies the position of $d$ between two signed eigenvalues. One maximum lies near $t=0.5035$. Both endpoints have zero gap. Rotating the singlets back to their common laboratory eigenbasis gives the same six-state mass matrix and charged currents at every $t$. The particles could be distinguished by their interactions with the phase field.

### Which new measurement would determine the orientation?

Let the eigenvalues of the real laboratory singlet matrix be $\ell_1< 0< \ell_2< \ell_3$, with $d=(1-t)\ell_2+t\ell_3$. Its normalized coupling to the scalar is a rank-one matrix $v_i v_j$ in this basis. Measurement of the diagonal weights $w_i=|v_i|^2$ gives $d=\sum_i w_i\ell_i$, independently of the overall scalar decay constant. The ratio between an off-diagonal scalar amplitude and the dominant diagonal amplitude measures $\sqrt{w_i/w_j}$ directly.

Set $d_D=m_e$ as a specific ansatz, and retain the light masses from the scale-matched inverted example. The singlet-dominated physical masses are 1.328–1.373 TeV. The largest possible relative vacuum energy is $2.4483\times10^{49}\rho_*$. The two orientations giving $\rho_*$ are $t=1.036\times10^{-50}$ and $1-t=1.007\times10^{-50}$. A vanishing entry restores a removable phase, which explains why a small coefficient can be stable against symmetry-preserving corrections. Its measured value would be independent information.

![Predicted off-diagonal scalar-coupling ratios on the two matched branches at each Dirac mass.](figures/weak-projector.png)

**Figure 4.** For the electron-mass ansatz, distinguishing the largest predicted ratio from exactly zero at three standard deviations requires an absolute one-standard-deviation precision of $3.34$–$3.39\times10^{-26}$ in that ratio, with the other inputs known. Neither a sterile state nor this scalar coupling has been measured. For the 1 eV example active-sterile mixing is appreciable and additional oscillation searches would enter a global fit. This branch serves as a controlled mass-scale comparison.

### Does xenon already disfavor the electron-mass benchmark?

Each type-I pair contributes opposite lepton-number-violating amplitudes. If $\mathcal A(m)$ denotes the mass-dependent nuclear response, its net weighted amplitude is proportional to $m_iH_i[\mathcal A(m_i)-\mathcal A(H_i)]/(m_i+H_i)$. This cancellation makes the result sensitive to the momenta inside the nucleus. We implemented the published xenon-136 response with its long-range, short-distance, ultrasoft and heavy-exchange terms. Sixty calculated intermediate states enter the ultrasoft sum. A convergent momentum integral checks its closed form. KamLAND-Zen measured $T_{1/2}>3.8\times10^{26}$ yr at 90% confidence. [Dekens et al.](https://doi.org/10.1007/JHEP09%282024%29201) · [KamLAND-Zen](https://doi.org/10.1103/jkf6-48j8)

At the central nuclear inputs the electron-mass ansatz gives $1.42\times10^{25}$–$1.15\times10^{26}$ yr across both unmeasured Majorana phases. **The entire central band lies below the experimental limit.** Multiplying the full nuclear amplitude by 0.550 would let the slowest branch reach the limit. This number measures the scale of a possible revision. Different nuclear methods can shift matrix elements substantially, and the experiment quotes a range of light-exchange mass conversions. Halving or doubling the ultrasoft subtraction scale alone changes the longest half-life to $1.12$–$1.18\times10^{26}$ yr.

![Xenon half-life envelopes for the three calibrated spectra and the observed lower limit.](figures/weak-xenon.png)

**Figure 5.** The 1 keV Dirac benchmark predicts at least $1.52\times10^{29}$ yr; the 1 eV case predicts at least $9.52\times10^{50}$ yr in the same calculation. Pair cancellations suppress both rates. Different orientations at a given Dirac mass have identical nuclear amplitudes for every nuclear response. A second isotope can test the spectrum and the nuclear model; the scalar coupling direction requires an experiment sensitive to that field.

### Is any part of the quantum potential protected?

At a genuine zero of a complete light eigenvalue, write its squared mass as $\lambda(h)=a h^2+O(h^4)$ for a small displacement $h$. The fermion loop contributes $C h^4\log h^2$ with $C=-g a^2/(64\pi^2)$. All modes that remain massive with smooth mass parameters contribute regular terms. At two phase resolutions, the difference of symmetric fourth derivatives estimated at $h$ and $2h$ tends to $-24C\log4$. Every analytic polynomial through fourth order cancels exactly. A gapless boson with the same coefficient and degeneracy cancels a fermion; additional gapped states preserve the limiting signal.

![Two phase resolutions isolate a logarithmic singularity and expose the precision cost of the test.](figures/weak-threshold.png)

**Figure 6.** For the critical inverted active-only orbit the limit is $1.6963\times10^{-11}$ eV$^4$. At $h=10^{-3}$ rad the ideal three-standard-deviation test needs seven independent energy measurements with individual errors below $6.92\times10^{-25}$ eV$^4$. Shared uncertainties require propagation through the seven weights. Both the gapped benchmark and the full-rank single-entry electroweak model remove this test's singular response. No available observation scans this field across its massless point.

An additive energy density $C_0$ survives all the particle tests. In units $c=1$, fixed matter density and pressure give a difference $(8\pi G/3)C_0$ in the relative radial acceleration per unit separation of nearby freely falling, comoving observers. Their individual accelerometers read zero. A constant-vacuum cosmology and an Octic background can share the same instantaneous tidal acceleration; measurements at more than one epoch or of structure growth can distinguish particular histories. The weak theory supplies neither an absolute $C_0$ nor the parameters selecting the Octic history. [Gravitational effective action](https://doi.org/10.1103/PhysRevD.100.046021)

### Can the topology of a quantum vacuum select its energy?

A spatial circle has finite circumference and no edge. Compactifying one of four dimensions on an auxiliary circle of circumference $L$ gives a concrete way to ask whether quantum gravity could constrain a four-dimensional vacuum density. In the three-dimensional Einstein frame the radion potential is proportional to $L^{-2}[\rho_4+\rho_C(L)]$. For periodic fermions, the finite Casimir energy of mass $m$ and degeneracy $g$ contributes $g B(mL)/L^4$, with
$$
B(y)=\frac{y^2}{2\pi^2}\sum_{n=1}^{\infty}\frac{K_2(ny)}{n^2},\qquad B(0)=\frac{\pi^2}{90}.
$$
Photons and gravitons contribute four massless bosonic helicities of the opposite sign. With all other fields fixed, the condition for a nonnegative potential at every radius is exactly $\rho_4\geq\rho_{\rm crit}=-\inf_L\rho_C(L)$. At a finite minimizing radius the equality gives a stationary Minkowski compactification. The mathematical criterion admits every density above it. Identifying the endpoint with our universe would introduce a new physical postulate. [Arkani-Hamed et al.](https://doi.org/10.1088/1126-6708/2007/06/078) · [Ibáñez, Martín-Lozano and Valenzuela](https://doi.org/10.1007/JHEP11%282017%29066)

![Critical four-dimensional density and the loss of the radius test when extra periodic light particles are allowed.](figures/weak-circle.png)

**Figure 7.** Even with one exactly massless Majorana neutrino, the threshold is 9.90 times the reference density in normal ordering and 387.84 times in inverted ordering. If all three are Dirac, imposing this condition at the reference density requires a lightest mass below 7.64 or 2.54 meV, respectively. These are one-loop consistency bounds, conditional on the spectrum and boundary conditions. The auxiliary circle supplies no evidence of a spatial edge in our universe.

### What physical law could turn the bound into a prediction?

The radius calculation has one minimum of $\rho_C$ when the net massless periodic fermion count is below four and the full light spectrum dominates at short radius. To see this, set $D(y)=4B(y)-y B'(y)$. Each positive-mass term makes $D$ strictly decrease because $K_0$ and $K_1$ are positive on the positive real axis. Thus $L^5\rho_C'(L)=16B(0)-\sum_i g_i D(m_iL)$ changes sign only once. The independent thermal integral locates the same minimum. A fixed-spin full six-state benchmark gives $\rho_{\rm crit}/\rho_* = 474\,213$ and $L_*=1.816$ micrometres. An auxiliary vacuum at this radius has negative energy when $\rho_4=\rho_*$. A conjecture forbidding stable nonsupersymmetric anti-de Sitter vacua becomes relevant only if the compactification is also stable in all other fields and against decay.

Changing the particle content can remove this negative region. Three extra massless periodic helicities leave a threshold of 7,027 times the reference density. Four reduce the floor to zero. If the added state is a single periodic Dirac fermion with nonzero mass, the corresponding upper mass is 0.870 meV. The limiting circumference is 12.77 micrometres. Antiperiodic fermions change the sign of their Casimir term and give a different potential. None of these calculations specifies what fraction of the new particles the early universe would populate.

![Fixed-phase compact-vacuum floor as a function of an additional periodic fermion mass.](figures/weak-light.png)

**Figure 8.** With three active and three sterile Majorana neutrinos at the calibrated point, a periodic Dirac fermion lighter than 0.870 meV suffices in the fixed-phase calculation. The result concerns the spectrum that would enter the vacuum fluctuation sum.

A four-dimensional force law still has to select a value from the allowed half-line, keep that selection after a vacuum shift, and predict a second observable. The nuclear half-life already challenges one particle realization. The compactification provides a distinct test of extra light fields and of the stability assumption. Releasing the scalar phase provides a direct stability test. [Standard Model compactifications](https://doi.org/10.1088/1126-6708/2007/06/078)

### Does the negative compact vacuum survive a moving neutrino phase?

A negative energy at a fixed phase could sit on a saddle. In the same six-state model we released the phase and the radius together. The potential now includes the four-dimensional one-loop energy and the finite correction from the circle. For each compact momentum $q=p^2+(2\pi n/L)^2$ the determinant equals $P_0(q)+Kzq^3$, with $z=(1-\cos\theta)/2$. Its contribution to the fermion energy decreases strictly as $z$ increases. The same phase $\theta=\pi$ therefore minimizes the combined determinant at every $L$. At this phase the mixed second derivative vanishes. A direct sum over compact momenta at the eV benchmark checks the angular curvature independently of the winding expansion.

For a dynamically light real phase, its own tree-level vacuum fluctuation adds one periodic bosonic degree of freedom to the photon and graviton count. With the four-dimensional energy at the phase minimum set to zero, the electron-coupling case has a negative stationary point at $L=1.029$ micrometres. The potential $U=(L_0/L)^2[\rho_4+\rho_C]$, with $L_0=1$ eV$^{-1}$, has positive second derivatives $5.15\times10^{-5}$ and $4.63\times10^{-13}$ eV$^4$ in the coordinates $\log(L/L_0)$ and $\theta$. These numbers change with field normalization. Their signs and the vanishing mixed term establish stability against small displacements of these two fields. The four-helicity missing-particle test on the preceding page held the phase external.

![Radial energy and the two positive curvatures of the stationary point in specified field coordinates.](figures/weak-joint.png)

**Figure 9.** The fixed-phase calculation counts four massless bosonic helicities. At the same loop order a dynamical neutral phase raises that count to five. The energy is measured relative to the stated noncompact vacuum. This is a lower-dimensional solution of the specified effective equations. Establishing its physical stability also requires the electromagnetic Wilson line and any allowed tunnelling channels. An observed cosmic acceleration would still require a law selecting the absolute four-dimensional vacuum density. [Original compact-vacuum proposal](https://doi.org/10.1088/1126-6708/2007/06/078)

## Can the compact vacuum decay?

A neutrino phase and the size of a compact circle shared a negative local minimum in the preceding calculation. The electromagnetic field supplies another physical coordinate. A charged particle acquires a phase $\theta$ on going around the circle. Even when the electromagnetic field strength vanishes everywhere, its quantum energy can depend on $\theta$. We ask whether a regular gravitational trajectory can leave the micrometre vacuum once this angle is allowed to relax. The circle is a hypothetical compactification of the four-dimensional theory. All three starting models use the same previously calibrated light spectrum.

Write $L$ for circumference, $h=1/L$ and $\varphi$ for the neutral phase. We retain the five light bosonic polarizations of the preceding dynamical-phase model. At $\varphi=\pi$, a periodic charged fermionic degree of freedom contributes $h^4 B(y,\theta)$ with $y=m/h$ and

$$
 B(y,\theta)=\frac{y^2}{2\pi^2}\sum_{n\geq1}\frac{K_2(ny)}{n^2}\cos(n\theta).
$$

The electron minimizes its energy at $\theta=\pi$ modulo $2\pi$. Its momentum integral is proportional to $-\log(1-2q\cos\theta+q^2)$, where $q=\exp[-\sqrt{p^2+y^2}]$. This is strictly increasing in $\cos\theta$. At the parent circumference of $1.02878$ micrometres the electron has $m_eL\simeq2.66\times10^6$. Keeping the leading exponential in logarithmic units gives $\log_{10}|m_\theta^2\ell^2|\simeq-1\,156\,951$ after normalization with the reduced Maxwell and Einstein actions. Even the negative curvature at $\theta=0$ lies above the standard AdS$_3$ scalar bound $m^2\ell^2\geq-1$. This distinction matters whenever a negative Hessian is used to infer a physical instability. [Compact Standard Model](https://doi.org/10.1088/1126-6708/2007/06/078) · [Breitenlohner and Freedman](https://doi.org/10.1016/0003-4916%2882%2990116-6)

![Electron energy in the first harmonic and periods of the electromagnetic angle.](figures/holonomy-angle.png)

**Figure 1.** An electron turn is $2\pi$ in the normalization $|Q_e|=1$. With fixed colour, the pure electromagnetic period takes six, three, six or three turns for $\Gamma=1,\mathbb Z_2,\mathbb Z_3,\mathbb Z_6$ in the global Standard Model group. A correlated colour-centre transformation permits the shorter periods shown. The integer-charged low-energy spectrum repeats every turn. A gauge-neutral periodic singlet still prevents a smooth spin disk from capping the circle. A connection on an open disk can carry boundary holonomy through flux. It cannot change the sign of a neutral spinor. [Tong](https://doi.org/10.1007/JHEP07%282017%29104) · [Witten](https://doi.org/10.1016/0550-3213%2882%2990007-4)

### What changes when electrons resolve the circle?

Fix the minimizing angle and define $C(h)=\rho_{\rm Casimir}(h)/h^4$. The three-dimensional Einstein-frame potential per reference circumference is $U=L_0^2 h^2[\rho_4+h^4C(h)]$, with $L_0=1\ {\rm eV}^{-1}$. We first keep the previous choice $\rho_4=0$ at the neutral-phase minimum. The electron and muon are charged Dirac particles. The charged pion enters with the opposite statistical sign. Our numerical window ends at $h=5$ MeV, well below the hadronic scale. At the electron threshold the measured pion and muon masses strongly suppress their winding terms. We also include the neutral pion. [Lepton constants](https://doi.org/10.1063/5.0279860) · [Pion masses](https://doi.org/10.1016/j.physletb.2019.07.027)

Six periodic light neutrino helicities and five massless bosons give $C/B(0,0)\simeq1$ before electrons contribute. Four effectively antiperiodic electron helicities subtract $4(7/8)$. The result is negative unless additional states have already entered. In the $d_D=1$ eV model, three extra Majorana states below $6$ eV already contribute. In the $d_D=1$ keV model, their masses lie between $5.08$ and $5.28$ MeV. The electron wins over an intermediate range. At $h=0.14465$ MeV there is a radial barrier. At $h=1.93437$ MeV, $U$ has a second minimum, at the same symmetry values of both angles. It lies about $1.7\times10^{42}$ times deeper in $|U|$ than the original stationary point. The electron-Yukawa model develops lower energy in this window as well, with its sterile masses far above the upper endpoint. [Earlier Standard Model Wilson-line escape directions](https://doi.org/10.1007/JHEP11%282017%29043) · [Gonzalo, Herráez and Ibáñez](https://doi.org/10.1007/JHEP06%282018%29051)

![Signed compact-energy coefficient for three matched models through the electron threshold.](figures/holonomy-threshold.png)

**Figure 2.** The conventional positive unit is $B(0,0)=\pi^2/90$. The curves are one-loop predictions. For the six-state eV case an analytic bound gives $C>0.1736$ throughout $20~{\rm keV}\le h\le5~{\rm MeV}$. For the keV case an outward-rounded witness at $h=1.794$ MeV gives $-\rho_{\rm Casimir}>8.0\times10^{23}\ {\rm eV}^4$ throughout the stated sterile-mass box. Requiring nonnegative energy at every radius would therefore demand at least $3.1\times10^{34}$ times our cosmological reference. A conjecture excluding only *stable* negative vacua has a different hypothesis. [Cosmological reference](https://doi.org/10.1051/0004-6361/201833910)

### How precisely is the threshold known?

Consider an auxiliary experiment with three equal sterile masses $M$ and three fixed light active masses. The measured electron mass now supplies a physical yardstick. The critical $M$ is the point where the minimum of $C(h)$ on the specified MeV band crosses zero. Each periodic sterile contribution decreases monotonically with mass. For each interval in $h$, monotonic bounds on the positive thermal kernels give an enclosure of the full coefficient. A positive enclosure covering the whole band at $M_-$ and a single negative enclosure at $M_+$ bracket the threshold. The certificate contains the intervals and their lower margins. This construction allows all three active masses to vary independently between zero and 1 eV.

With a light phase field, $0.983620< M_{\rm crit}/{\rm MeV}< 0.983660$ at one loop. Removing its polarization changes the bracket to $(1.700130,1.700200)$ MeV. These are conditional numerical enclosures. To determine how much accuracy the physics warrants, we included electromagnetic exchange and the screened photon zero mode. At $\theta=\pi$ the electron-photon subsystem has the Euclidean boundary conditions of thermal QED at $T=1/L$. Its compact free energy is the negative of the corresponding renormalized pressure. We used the massive exchange integral, including its logarithmic term. Two momentum integrations reproduce the massless coefficients $5e^2/288$ and $-e^3/(36\sqrt3\,\pi)$ in the free energy. [Bennett et al.](https://doi.org/10.1088/1475-7516/2020/03/003)

![Effect of electromagnetic interactions on the sterile-mass threshold and sign of the minimum.](figures/holonomy-radiative.png)

**Figure 3.** Adding exchange shifts the dynamical-phase threshold upward by $1.61$ keV. Including the screened contribution gives $M_{\rm crit}=0.98501$ MeV, a net shift of $1.37$ keV from the free value. The interaction correction is 34 times the width of the one-loop numerical bracket. At $h=1.794$ MeV the corrected density witness for the central keV model is $8.44\times10^{23}\ {\rm eV}^4$. Higher electromagnetic orders and interactions beyond the electron-photon subsystem enter the physical error budget. None of these masses has been inferred as an observed sterile-particle mass.

### Does a regular gravitational trajectory connect the basins?

The radion has canonical dimensionless coordinate $x=\sqrt 2\log(h/h_b)$, where $h_b$ is the inverse circumference at the intervening barrier. Reflection symmetries make the constant angular values a consistent trajectory in the stated leading-derivative action. On the rotationally symmetric Euclidean metric $dr^2+b^2(r)d\Omega_2^2$, choose barrier units so that $v=U/(L_0^2h_b^6)$. The regular-centre and Einstein equations are

$$
 x''+2\frac{b'}{b}x'=v_x,\qquad
 b'^2=1+b^2(x'^2/2-v),\qquad b(0)=0,\quad b'(0)=1,\quad x'(0)=0.
$$

The other endpoint selects the fast falloff in the original AdS vacuum. Its exponent is $\Delta_+=1+\sqrt{1+v_{xx}/|v_f|}\simeq4.948$. In the $d_D=1$ keV case, resolving the required central offset directly in $x$ would round it to zero in ordinary double precision. Integrating its logarithm from the regular centre gives $x_{\rm deep}-x(0)=1.285\times10^{-23}$. Integrations in proper radius and areal radius, matched to a separately integrated nonlinear exterior, agree. The stationary geometry keeps $L$ positive throughout. It evades the neutral-spin obstruction to a disk cap by following a path that preserves the circle. [Gravitational tunnelling](https://doi.org/10.1103/PhysRevD.21.3305)

![The matched radial trajectory and the bracket from regular central solutions.](figures/holonomy-saddle.png)

**Figure 4.** The centre approaches the deep MeV minimum. The exterior approaches $h=0.19181$ eV. At equal boundary area the regulated action reduces to $4\pi(M_4/h_b)^3[r_f-r+b(b_f'-b')]$; the last term tends to zero for the fast falloff. Direct boundary subtraction and a separately accumulated radial integral give $B=1.296\times10^{78}$ in the one-loop model. Recomputing the trajectory through electromagnetic order $e^3$ gives $1.302\times10^{78}$. These actions describe numerical Euclidean stationary solutions. Identifying a physical decay rate requires the gravitational fluctuation integral.

### What happens to fluctuations in the wall?

With areal radius as coordinate, let $p=dx/db$ and $N$ be the radial lapse. The radial Lagrangian, including the gravitational boundary term and omitting a common positive factor, is $\mathcal L=(b^2p^2/2-1)/N-NQ$, where $Q=1-b^2v$. Stationarity in the lapse gives $1-b^2p^2/2=QN^2$. Eliminating the lapse gives the velocity Hessian $b^2D^3/Q$, with $D=db/dr>0$. Along the solution $Q$ passes through zero twice. Six smooth variations with support strictly between those two points give a negative-definite second variation on their six-dimensional span. Their carrier wavelengths lie well inside the long-wavelength compactification regime along the sampled support.

Retaining the lapse supplies an exact check. The determinant of the full velocity–lapse Hessian is $-2b^2/N^4$ wherever $b,N>0$, including at $Q=0$. Legendre transformation before lapse elimination gives the regular Hamiltonian $2\sqrt{Q+\Pi^2/(2b^2)}$, where $\Pi=b^2p/N$. Transport of a regular central variation through each crossing preserves the canonical Wronskian. The singular coefficient of the reduced action therefore identifies a failure of that coordinate elimination. Six negative directions on the real reduced contour do not determine the number of physical negative modes of the gravitational amplitude. Related four-dimensional analyses also find that variable and contour choices matter. [Lee and Weinberg](https://doi.org/10.1103/PhysRevD.90.124002) · [Negative-mode analysis](https://doi.org/10.1103/PhysRevD.104.096009)

![Two zeros of the real reduced kinetic denominator and the six-mode negative subspace.](figures/holonomy-signature.png)

**Figure 5.** The minimum of $Q$ is about $-1.10\times10^8$ in the wall. The plotted eigenvalues belong to a specified compactly supported trial basis and its $d\log b$ normalization. They verify the sign of the quadratic form. A choice of gravitational contour and a determinant over physical fluctuations would be needed to interpret the trajectory as decay of a quantum state.

### Does matching the solution select the cosmic acceleration?

At fixed areal radius we varied the central displacement, integrated the associated linear Hamiltonian equation and measured the mismatch with the normalizable exterior. In the stated coordinates its derivative is about $0.932$ per decade of central displacement. Two fully re-shot pairs give the same slope within $9\times10^{-5}$ fractionally. This establishes numerical transversality of the radial matching equation at the computed solution. If the signs bracketing a continuous matching equation persist over a range of values of $\rho_4$, each value admits a centre satisfying the same boundary condition. The intermediate-value implication is formalized in Lean. Extending a rigorous existence theorem to the nonlinear boundary problem would also require verified bounds on its shooting map.

We varied the independent four-dimensional coefficient itself, re-found both extrema, and rematched the centre and exterior. Saddles exist numerically at $\rho_4/\rho_*=-1,0,1,10^4$. Across a change from zero to $+\rho_*$, the false circumference changes by $3.59\times10^{-8}$ fractionally. The change in the action is of order $10^{-7}$ on the two numerical meshes. The much larger shift $10^4\rho_*$ changes the action by $7.19\times10^{-4}$. These are sensitivities of a trial theory with an externally specified coefficient. The hypothesis still lacks a law selecting the observed density. [Planck reference cosmology](https://doi.org/10.1051/0004-6361/201833910)

![Regular canonical variation and the dependence of the action on the volume term.](figures/holonomy-boundary.png)

**Figure 6.** The marked crossings in the left panel are regular points of Hamiltonian evolution. The two meshes at right show the numerical spread of the smallest action response. The original neutrino normalization used a cosmological calibration. The MeV scale comes from measured charged-particle masses and hypothetical sterile partners. A laboratory exclusion of the predicted heavy spectrum would eliminate this physical realization even if its Euclidean solution were reproduced exactly.

### Can a pion test the same neutrino spectrum?

The compactification is hypothetical, but the particles responsible for its second minimum would also participate in charged-pion decay in our laboratory. At the laboratory phase let the three active masses be $m_i$, their sterile partners $H_i$, and $d_D=1$ keV. The aligned mass texture has $m_i H_i=d_D^2$ and sterile admixture $s_i^2=m_i/(H_i+m_i)$. For each charged-lepton flavour $\alpha$, unitarity then gives the exact moment

$$
 \sum_{j=1}^6 |U_{\alpha j}|^2 m_j^2=d_D^2.
$$

In pion decay this moment lifts part of the usual electron helicity suppression. We evaluated each of the six channels with exact two-body phase space and, separately, an explicit Dirac-matrix spin trace. The ratio of inclusive electronic to muonic decay rates increases by **3.82 parts per million** at tree level relative to the ordinary neutrino spectrum. The sterile positron lines fall $0.093$–$0.099$ MeV below the light-neutrino line. PIENU measured a full width of $1.54$ MeV near that energy. All the lines lie in the high-energy group above its $52$ MeV cut. Their near-degeneracy makes the inclusive rate a more direct comparison than counting resolved peaks. [PIENU detector](https://doi.org/10.1016/j.nima.2015.04.004)

![Unresolved pion lines and the precision of the inclusive measurement.](figures/holonomy-pion.png)

**Figure 7.** The left axis gives each heavy state's production rate in parts per million of the ordinary electronic rate. The calculation includes depletion of the light channels when predicting the inclusive ratio. PIENU reported $(1.2344\pm0.0023_{\rm stat}\pm0.0019_{\rm syst})\times10^{-4}$. The radiative Standard Model prediction is $(1.2352\pm0.0001)\times10^{-4}$. Multiplying the latter by the calculated production ratio changes the discrepancy from $0.268$ to $0.270$ standard deviations in magnitude. This observation cannot decide between the spectra. To separate them by three standard deviations using this ratio alone would require a total relative uncertainty near $1.27$ ppm, including theory and detector effects. Mass-dependent radiative corrections, acceptance for massive channels and correlated systematics would all matter at that precision. Direct searches for the visible decay of a produced heavy state use a different observable. [PIENU measurement](https://doi.org/10.1103/PhysRevLett.115.071801) · [Cirigliano and Rosell](https://doi.org/10.1103/PhysRevLett.99.231801)

## Does a second light cone fix the vacuum energy?

The previous chapter found a regular Euclidean trajectory inside a hypothetical compactification. Its continuation gives a freely falling observer an expanding, then contracting, open universe with two spatial dimensions. In exact anti-de Sitter space the second zero of the open scale factor is a smooth light cone. Could smooth passage through that cone select the four-dimensional vacuum density? We test this extra boundary condition on the five-boson, 1 keV benchmark, keeping the laboratory spectrum fixed. Its compact symmetry-plane masses coincide with those laboratory eigenvalues.

Write $h=1/L$, $D=\partial/\partial\log h$, $F=h^4 C(h)$ for the one-loop four-dimensional Casimir density and $\rho$ for the additive four-dimensional vacuum density. The Einstein-frame potential is proportional to $h^2(F+\rho)$. At a stationary negative minimum and with canonical field $x=\sqrt{2}\log(h/h_0)$, its depth fixes $\kappa^2=-V$. In curvature units $u=\kappa t$ the regular linear field is

$$
y(u)=\frac{\sin(\omega u)}{\omega\sin u},\qquad
\omega^2=3+\frac{D^2F}{DF},\qquad
\rho=-F-\tfrac12 DF.
$$

![Regularized mode at the second cone and subsequent Ricci focusing.](figures/solar-cone.png)

**Figure 1.** At zero external density $\omega=4.495$ and the endpoint residue is 0.22245. Including electron–photon exchange and the screened mode gives 4.498. In the one-loop Lorentzian continuation the three-dimensional Ricci magnitude doubles as the contracting radius falls to $1.08\times10^{-12}$ of its curvature radius. Evolution stops at a declared field displacement. A final singularity and a physical tunnelling amplitude both require further work. [Compact Standard Model](https://doi.org/10.1088/1126-6708/2007/06/078) · [Massive thermal QED](https://doi.org/10.1088/1475-7516/2020/03/003)

### How many densities pass the linear test?

The smoothness condition requires an integer frequency. In the benchmark, outward-rounded Bessel bounds give $4.47< \omega< 4.52$ throughout the lower-well continuation for $|\rho|\leq10^{20}$ eV$^4$. Independently, a stationary parent with $h\leq1$ eV requires $|\rho|\leq15.353$ eV$^4$ for the declared 28 polarizations counted with absolute multiplicity. This follows from $|F|\leq K$, $|DF|\leq8K$, with $K=28\pi^2h^4/90$. The two conditions are incompatible on this branch. A constant field exactly at the minimum has no perturbation. The previously matched Euclidean centre has a nonzero displacement.

Elsewhere on the same branch the linear condition has infinitely many solutions. At $h_c=1.794070$ MeV, $DF=0$, $B=D^2F>0$ and $\rho_c=-F(h_c)=0.858131$ MeV$^4$. The compact AdS depth vanishes there. For every integer $n\geq128$, interval bounds and the intermediate value theorem give a point with $DF/D^2F=1/(n^2-3)$. The source varies strictly monotonically on the certified interval. The densities are distinct.

![Accumulation of allowed linear frequencies and their source spacing.](figures/solar-tower.png)

**Figure 2.** For $\eta=(n^2-3)^{-1}$ the gap is $\rho_c-\rho_n=B\eta/2+(B+D^3F)\eta^2/2+O(\eta^3)$, with the derivatives evaluated at $h_c$. Explicit numerical roots reach $n=1024$. The data and formal proof cover separate parts of the argument. Arb encloses the physical function and Lean checks the general implication.

### What survives at finite amplitude?

Let $\epsilon$ be the signed central displacement of the canonical field. An integer frequency removes the pole at first order. At the next order, a forcing term can project onto the same eigenfunction. Write $g=V'''/|V|$ at the stationary point. For odd $n$, use $z=\sin(u)y$ and the Dirichlet-kernel integral to obtain the quadratic contribution at the second cone,

$$
Z_2(\pi)=-\frac{\pi g}{4n^3}.
$$

For $n=5$ the fixed-density residue is $-1.31932$. For $n=4$ parity cancels the quadratic term. At cubic order the metric contributes alongside both potential derivatives, giving $Z_3(\pi)=-0.194722$. The corresponding changes in the input density are $-0.84145\,\epsilon$ and $+0.47721\,\epsilon^2$ MeV$^4$, respectively, at leading order. A condition imposed at one end can therefore fail at the other end of the same geometry.

![Perturbative source shift compared with direct two-centre matching.](figures/solar-nonlinear.png)

**Figure 3.** Integrating from each regular centre and matching the field, derivative and radius at turnaround reproduces both shifts within 0.21% at $|\epsilon|=0.001$. The matched Lorentzian test allows the density to vary. The coefficients establish an obstruction to a fixed-density perturbative family, leaving isolated large-amplitude trajectories outside this argument. [Related oscillating gravitational solutions](https://doi.org/10.1103/PhysRevD.71.044014)

### What happens if the neutrino mass is allowed to move?

A change of the common Dirac mass rescales the three heavy eigenvalues while preserving the three assigned light eigenvalues in this family. At 0.52209404 keV the fifth mode is regular at zero density. Independent thermal momentum integration gives the same value within $10^{-9}$ keV. With four bosonic modes the analogous mass is 0.79972905 keV. Both numbers were obtained by imposing the resonance.

For five bosonic modes the source-free Euclidean solution fixes the central displacement to approximately $-4.30\times10^{-25}$ on two independent meshes. Inserting it into the leading nonlinear condition gives $\rho\simeq1.04\times10^{-3}$ eV$^4$, about $4.16\times10^7$ times the cosmological reference. This conditional estimate assumes an **exact** zero-density resonance before the displacement is included. Double-precision shooting cannot resolve a residual at the cosmic scale. The slope along the linear-resonance curve is $6.57\times10^{-3}$ MeV$^4$/keV. Constraining that density at the reference scale through a mass measurement alone would require approximately $3.83\times10^{-33}$ keV absolute precision in this effective theory.

![Frequency when the sterile mass scale changes and conditional density from the matched centre.](figures/solar-tuned.png)

**Figure 4.** The comparison uses the measured cosmological density only after both boundary calculations. A shared measurement, or a symmetry predicting the exact mass, would be necessary to interpret the tuned case as a physical prediction. Higher-loop effects and additional species would also enter that test. [Cosmological reference](https://doi.org/10.1051/0004-6361/201833910)

### Can the fifth mode follow from a scaling law?

An algebraic identity identifies exactly which parts of a compact pressure affect this question. On the stationary branch with $DF>0$,

$$
(\omega^2-25)DF=(D-4)(D-6)F+24\rho.
$$

Every term proportional to $h^4$ or $h^6$ drops out of the differential operator. For $F=-A h^4+B h^6$ with $A,B>0$, the zero-density minimum has $\omega=5$ for every pair of coefficients. A third term $C_8h^8$ yields the exact linear condition $\rho=-C_8h^8/3$. The two-power model also gives $g=168\sqrt{2}$, so its nonzero quadratic residue survives the linear protection.

![Euler operator weights and the response to an eighth-power term.](figures/solar-scaling.png)

**Figure 5.** Direct stationary solves confirm the additive source for four signed eighth-power perturbations. The measured electron mass gives a known contribution of this form in low-temperature photon thermodynamics. At the benchmark parent radius that single term would supply $3.36\times10^{-35}$ eV$^4$. Inverting it at the measured density gives $h\simeq185$ eV, an inferred scale. The full one-loop MeV spectrum gives $(D-4)(D-6)F=-7.706$ MeV$^4$ at its zero-density minimum. A viable mechanism needs independent coefficients of the stabilizing interaction, a reason to choose the fifth mode, and a physical prescription for the nonlinear endpoint. [Barton, photon-gas pressure](https://doi.org/10.1016/0003-4916%2891%2990237-3)

### Can a gravitational contour choose the residual density?

At a fixed four-volume, a shift in vacuum density multiplies each amplitude in that volume sector by the same phase. The factor cancels in a normalized amplitude. Two sectors with different volumes acquire a relative phase. We tested these identities on a separate gravity model with an exact quantum answer, a closed homogeneous geometry with positive cosmological constant. Integrating the properly normalized lapse kernel over two deformed positive rays recovers the Airy Green function and its first two source derivatives. The largest relative difference over the tested amplitudes and derivatives is below $5\times10^{-43}$.

![Dependence of the causal propagator and the location of the four lapse saddles.](figures/solar-lapse.png)

**Figure 6.** Four distinct input values of $\Lambda$ all yield causal Green functions. The Wheeler–DeWitt curvature reconstructs the parameter if the propagator is known. The propagator's derivative jump and the contact term in its second source derivative give independent checks. The height of an individual complex saddle constrains possible contours. This soluble model supplies neither the integration cycle for the compact trajectory nor its four-dimensional vacuum scale. [Lorentzian quantum cosmology](https://doi.org/10.1103/PhysRevD.95.103508) · [Cosmological constant and four-volume](https://doi.org/10.1016/0370-2693%2889%2991251-3)

### Could Borexino have seen these neutrinos?

The benchmark predicts three heavy Majorana masses between 5.087 and 5.258 MeV. We fold their electron-flavour production with the published boron-8 spectrum and independently measured solar flux, propagate them from the Sun, and integrate visible charged- and neutral-current decays. The 446.2-day Borexino exposure gives $4.24\times10^{-5}$ expected decays in the fiducial volume before energy selection. The nominal Gaussian-response fit-window estimate is $2.09\times10^{-5}$. Allowing every decay throughout the full vessel to count and raising the flux by three quoted standard deviations gives an upper bound of $2.80\times10^{-4}$ for the modeled solar source.

![Borexino predicted yields and comparison against the experiment's published signal shapes.](figures/solar-solar.png)

**Figure 7.** An independent Dirac spin trace checks the decay kernel. The published single-state controls give 2.69–5.97 times the calculated counts in the window as the control mass varies. Full reconstruction and efficiency information are needed for a likelihood-level reinterpretation. The vessel-wide bound covers any selection of in-vessel decays within the stated weak-interaction model. This observation cannot decide the benchmark. [Borexino](https://doi.org/10.1103/PhysRevD.88.072010) · [Winter et al.](https://doi.org/10.1103/PhysRevC.73.025503) · [SNO](https://doi.org/10.1103/PhysRevC.88.025501)

## Can measured particles select a smooth compact universe?

Can a property of the vacuum select the observed acceleration without using that acceleration to set a parameter? A useful candidate from the previous chapter was a fifth oscillation of the radius of a hypothetical compact spatial circle. Five half-waves fit exactly between two light cones at linear order. We now find an obstruction at the next order that applies to every odd resonance for a broad class of free particles.

Let $h$ denote inverse circumference, $F(h)$ the finite four-dimensional Casimir density and $\rho$ the additive vacuum source. The three-dimensional Einstein-frame potential is proportional to $h^2(F+\rho)$. With $D=\partial_{\log h}$ and canonical field $x=\sqrt{2}\log(h/h_0)$, a negative stationary minimum gives $\rho=-F-DF/2$ and $\omega^2=3+D^2F/DF$. The dimensionless linear perturbation is $\sin(\omega u)/(\omega\sin u)$, where $u$ is comoving proper time measured in curvature units. A nonzero perturbation that stays finite at $u=\pi$ requires integer $\omega=n$.

![The regularized linear displacement and the fifth-order frequency choice.](figures/micro-mode.png)

**Figure 1.** Both the third and fifth linear modes reach zero after multiplying the field by $\sin u$. At second order the fifth mode acquires a finite endpoint residue; dividing by $\sin u$ then makes the correction singular. A smooth perturbative family at fixed $\rho$ needs that residue to vanish.

### Why every odd resonance fails in the free spectrum

Consider any finite collection of periodic free massive fermions with nonnegative multiplicities, together with massless fields. Write $d=DF/h^4>0$. For mass $m$, summation index $r\ge1$ and $t=rm/h$, form the positive Bessel moments $L,S,J$ by summing $t^3K_1(t),t^4K_0(t),t^5K_1(t)$ respectively, each weighted by the multiplicity divided by $2\pi^2r^4$. At resonance, $(n^2-7)d=2L+S$. Differentiating the Einstein-frame potential a third time gives

$$
\sqrt{2}\,g=12(n^2-3)+J/d,\qquad
Z_2(\pi)=-\frac{\pi g}{4n^3}\quad(n\ {\rm odd}),
$$

where $g=V'''(0)/|V(0)|$ and the initial canonical displacement has unit linear coefficient. Thus every odd resonance has a negative second-order residue. For $n=5$, $Z_2(\pi)\leq-33\sqrt{2}\pi/125=-1.17292$. The integral fixing its sign is evaluated in Lean. The Bessel recurrence and its connection to free-particle thermodynamics enter separately. Backreaction first affects this field projection at cubic order.

![Odd projections from independently fixed and inversely fitted masses.](figures/micro-residue.png)

**Figure 2.** The bound applies to any fermion masses in this class. Direct integration of the forced equation and the image sum agree within $1.8\times10^{-13}$ across 58 branch checks. This excludes smooth small-amplitude odd families near the stated minimum at fixed source. Isolated finite-amplitude trajectories and spectra containing massive bosons require separate arguments.

### Which particle scales are independent inputs?

A rank-two neutrino mass matrix has one zero mass at leading order. Within that hypothesis two measured squared-mass differences fix the three masses, once the ordering is specified. We use JUNO's solar splitting and the joint T2K–NOvA atmospheric result. A two-polarization Majorana eigenstate is denoted M, a four-polarization Dirac eigenstate D, in conventional mass order $1,2,3$. A massless active Weyl state has two polarizations. The photon and graviton supply four massless bosonic polarizations. These particle-content assumptions change the prediction at leading order. [JUNO](https://doi.org/10.1038/s41586-026-10538-z) · [T2K and NOvA](https://doi.org/10.1038/s41586-025-09599-3)

![Densities of the fifth linear mode for rank-two spectra.](figures/micro-rank.png)

**Figure 3.** For three Majorana eigenstates in normal ordering the fifth linear mode predicts $7.746\times10^{-11}$ eV$^4$, or 3.080 times the Planck flat-$\Lambda$CDM reference. In inverted ordering the ratio is 159.54. The closest among the eight distinct positive-source rank-two cases is normal MMD, at 1.437 times the reference. Its certified interval over the mass-splitting rectangle is $[3.223,4.016]\times10^{-11}$ eV$^4$ (rounded to nearest for display). The fifth-mode nonlinear obstruction applies equally to the closest case. [Planck](https://doi.org/10.1051/0004-6361/201833910)

### Can an unknown absolute neutrino mass rescue the frequency?

For an all-Majorana spectrum, we varied the lightest mass continuously over $0$ to $0.45$ eV. Outward-rounded interval arithmetic covers the external density range $[2.0,3.5]\times10^{-11}$ eV$^4$ and the declared solar and atmospheric splitting ranges simultaneously. The unique negative stationary branch has $4.0428< \omega< 4.9740$ for normal ordering and $4.0977< \omega< 4.3858$ for inverted ordering. Even the linear two-cone condition fails throughout both domains. These are enclosures conditional on specified input intervals. They carry no likelihood or confidence level.

![Continuous certificates and the absolute mass inversion.](figures/micro-mass.png)

**Figure 4.** Ten branches of other spin assignments can reach the fifth linear frequency after calibrating the lightest mass to the reference density. Their central effective beta-decay masses are 10.62–13.58 meV for normal ordering and 48.94–49.10 meV for inverted ordering. Their second-order residues run from $-1.4811$ to $-1.2731$. A tritium endpoint could test these mass assignments; agreement would still leave the gravitational boundary condition unsatisfied. KATRIN's published direct bound is 0.45 eV at 90% confidence. [KATRIN](https://doi.org/10.1126/science.adq9592)

### What do independent late-universe data say?

Under flat general relativity with pressureless matter and constant vacuum density, the inferred density is $3\bar M_{\rm Pl}^2H_0^2(1-\Omega_m)$ in natural units. Pairing the SH0ES local distance ladder with the Pantheon+ supernova shape gives a reference of $2.876\times10^{-11}$ eV$^4$. The Cartesian product of the separately quoted one-standard-error ranges gives $[2.719,3.039]\times10^{-11}$ eV$^4$. The data sets share supernovae. A rectangular sensitivity range cannot be assigned a joint significance. [SH0ES](https://doi.org/10.3847/2041-8213/ac5c5b) · [Pantheon+](https://doi.org/10.3847/1538-4357/ac8e04)

![Late-universe comparison and projected tritium targets.](figures/micro-late.png)

**Figure 5.** Of eight fixed-mass predictions, normal MMD alone overlaps the rectangle made by expanding each quoted error threefold. All eight miss the single-error rectangle. As a separate laboratory diagnostic, an upper limit below 10.2 meV on the effective beta mass would test every fitted branch at the displayed splitting and density corners. Extending that statement to an entire continuous uncertainty region requires an additional interval calculation.

### Can measured weak interactions supply the missing scale?

Return to the five-boson, 1 keV benchmark from the previous chapter. A quartic and a sixth-power contribution to $F$ can protect the fifth linear mode algebraically. The Fermi interaction supplies the correct inverse-mass dimension for the sixth-power coefficient. At the actual periodic or antiperiodic phases and zero chemical potential the massless vector tadpole vanishes by reflection. The chiral weak contact then has zero massless $G_Fh^6$ coefficient. The finite-mass Majorana contraction survives. Independent momentum and image representations agree in 24 controls. [Compact fermion current](https://doi.org/10.1103/PhysRevD.87.025005) · [Finite-temperature weak interactions](https://doi.org/10.1016/0550-3213(88)90113-7)

![Finite weak and photon corrections compared with the free energy.](figures/micro-weak.png)

**Figure 6.** At $h=185$ eV the finite weak contact is $6.07\times10^{-17}$ eV$^4$ and the weak neutral derivative term is $-4.71\times10^{-27}$ eV$^4$. The photon correction is $-7.56\times10^{-11}$ eV$^4$. Inferring a radius from the photon term alone misses the leading free-pressure stationarity residual by fourteen orders of magnitude relative to the reference density. The free pressure and bounded weak contact exclude a positive-source stationary point across $1$–$10^4$ eV in this benchmark. The calculation includes the first weak insertion. A complete higher-order equation of state requires more terms.

### What can smoothness determine by itself?

There is an exact counterexample to selecting an absolute scale by smoothness alone. In an open Einstein–scalar universe with two spatial dimensions take $V(x)=\kappa^2[-1+(n^2-1)\sinh^2(x/\sqrt{2})]$. The variables $X=a\cosh(x/\sqrt{2})$ and $Y=a\sinh(x/\sqrt{2})$ obey harmonic equations with frequencies $\kappa$ and $n\kappa$. Their constrained solutions have two regular Lorentzian centres for arbitrary $\kappa>0$. A comoving free-fall clock measures $\pi/\kappa$ between centres. The continuum of clock readings survives the full nonlinear dynamics. Nontrivial real Euclidean continuations in this model reach a singular cap.

![Exact solutions and the change of sign in the even-mode projection.](figures/micro-controls.png)

**Figure 7.** Even modes supply a narrower next question. For $n=4$, a positive weighted free spectrum changes the sign of the cubic projection after a heavy species contributes only 0.0761% of the relevant moment. These illustrative weights are real and can be very large. This establishes that positivity alone cannot settle the even case. At the central oscillation inputs, all eight rank-two fourth-mode branches give a negative vacuum source. At this frequency $\rho/h^4=(L-S)/12$, whereas the calculated $S/L$ ranges from 1.917 to 3.173. A physical escape would need independently specified particle multiplicities and masses, a regular parent, and a second regular centre at the same fixed source. The measured four-dimensional acceleration still lacks a derivation here.

## Can a stable vacuum hide a change in its energy?

Imagine releasing two test masses at rest with respect to one another in an empty de Sitter universe. Their separation $\xi$ obeys $\ddot\xi=H^2\xi$ in local matter clocks and rods. Now add a uniform vacuum density $T$, holding the functions and couplings in the action fixed. Let every scalar field find its new equilibrium. Would a second pair of falling masses record the same acceleration?

For a large class of stationary vacua the answer follows from stability. In units of the initial matter-frame gravitational coefficient $F>0$, define the dimensionless response $\chi=3F\,dH^2/dT$. General relativity with a fixed cosmological term gives $\chi=1$. We derive $\chi\geq1$ on every differentiable family of positive de Sitter equilibria in the scalar–curvature action specified below, provided the homogeneous scalar stiffness is positive semidefinite. The fields may mix and the curvature couplings may have either sign. This concerns the settled response to a hypothetical shift. A telescope measures our one expansion history.

![The normalized tidal susceptibility of twelve model universes.](figures/window-tides.png)

**Figure 1.** We solved the equilibrium equations directly in matter units for twelve potentials with one to six scalar fields. The change between stationary solutions agrees within $4.8\times10^{-7}$ with the analytic derivative. All parameters in these controls are dimensionless. The experiment addresses the adjustment question posed by Weinberg. We claim no priority for the general idea of a static adjustment obstruction. [Weinberg](https://doi.org/10.1103/RevModPhys.61.1)

### What does a pair of falling masses measure?

First take Einstein gravity with a universal matter metric $A(\phi)^2g_{\mu\nu}$ and potential $U=V_0(\phi)+A^4T$. Choose units with $A=1$ at the reference solution. Write $\rho=U$, $\alpha_i=\partial_i\log A$, $s^i=d\phi^i/dT$ and $\mathcal H_{ij}=\nabla_i\nabla_j U$ there. Stationarity gives $\mathcal Hs=-4\alpha$. Along the equilibrium branch $dU/dT=1$. A matter clock reads $H_J^2=U/(3M^2A^2)$, while the energy density in its rods is $\rho_J=U/A^4$. Consequently

$$3M^2\frac{dH_J^2}{dT}=1+\frac{\rho}{2}s^\mathsf{T}\mathcal Hs,\qquad
\frac{d\rho_J}{dT}=1+\rho\,s^\mathsf{T}\mathcal Hs.$$

This argument uses no inverse Hessian. A flat direction with a nonzero projection of $\alpha$ precludes a differentiable stationary branch. A compatible flat direction leaves both responses unchanged along its null vector. The sign survives scalar coordinate changes because the Hessian of a scalar potential at a stationary point is a tensor. $M$ denotes the tensor gravitational coupling in these units. A long-range scalar force can also enter a Cavendish measurement.

![Controls for the sign and a metric-gravity cross-check.](figures/window-metric.png)

**Figure 2.** Negative background energy or unstable stiffness removes the bound. The right panel uses an independent equation, the constant-curvature trace of metric $f(\mathcal R)$ gravity. With $F=M_0^2 f'$, $\mathcal R=12H^2$ and scalar mass $m_J^2=(f'-\mathcal R f'')/(3f'')$, direct differentiation gives $\chi=f'/(f'-\mathcal R f'')=1+\mathcal R/(3m_J^2)$.

### How much does the answer depend on the law of gravity?

In fixed matter units take the Lagrangian density $F(\phi)\mathcal R/2+f(\phi)\mathcal G-G_{ij}\partial_\mu\phi^i\partial^\mu\phi^j/2-W(\phi)-T$. Here $\mathcal G$ is the Gauss–Bonnet curvature invariant, $G$ is positive definite and $h=H^2>0$. At constant fields, $3Fh=W+T$ and $W_i=6h F_i+24h^2 f_i$. Define $b_i=F_i+8h f_i$ and $K_{ij}=\nabla_i\nabla_jW-6h\nabla_i\nabla_jF-24h^2\nabla_i\nabla_j f$. Eliminating the homogeneous Hubble perturbation gives the scalar kinetic matrix $G+3bb^\mathsf T/(2F)$ and stiffness $\mathcal M=K-6h\,bb^\mathsf T/F$. A negative eigenvalue of stiffness produces a growing homogeneous perturbation.

Differentiate both equilibrium equations with respect to the added energy. They give $\mathcal M s=2b/F$ and $3Fh'=1+3h\,b^\mathsf T s$. Combining them yields

$$\boxed{\displaystyle 3F\frac{dh}{dT}=1+\frac{3Fh}{2}\,s^\mathsf T\mathcal M s\ \geq\ 1.}$$

![Responses and scalar masses in the mixed-curvature theory.](figures/window-mixed.png)

**Figure 3.** Independent nonlinear Jordan-frame equations supplied the constrained dynamical Jacobian and the neighboring equilibria. When the two curvature gradients cancel exactly, the extra response vanishes and the unit general-relativistic response remains. Homogeneous stability is necessary for a viable vacuum. Full cosmological perturbation stability imposes additional conditions. Earlier work gives the single-scalar de Sitter stability analysis in an equivalent coupling convention. [Pozdeeva et al.](https://doi.org/10.1103/PhysRevD.100.083527)

### Can an exactly screened universe be unstable?

A model can pass the two-universe comparison exactly when examined only at equilibrium. Set $F$ constant, take one canonical field and choose $W=24h_*^2 f+C$. Then $H^2=h_*$ and $W(\phi)+T=3Fh_*$ can hold for a continuum of $T$. The clock records the same acceleration after each shift. The value $h_*$ already entered the action.

Perturb the field and impose the Friedmann constraint on the perturbed metric. Wherever $f'\ne0$, the scalar stiffness on this branch is $-384h_*^3(f')^2/F< 0$. Its kinetic coefficient is $1+96h_*^2(f')^2/F>0$. One root of the homogeneous characteristic equation has positive real part. A freely falling observer could inhabit the exact solution if placed on it perfectly, but arbitrarily small perturbations grow.

![A continuous set of exactly screened equilibria and their perturbations.](figures/window-saddle.png)

**Figure 4.** In a dimensionless model with $F=h_*=1$ and $f'=0.05$, five different vacuum offsets give exactly the same equilibrium curvature. The fastest linear mode grows at $0.2390H$. Starting with a field offset of $10^{-6}$ and zero initial field velocity, direct nonlinear evolution amplifies the offset by a factor of 68.8 in eighteen Hubble times. The stable control decays. The unstable case is an explicit check that a test restricted to static equations could give a false discovery. Spacetime-dependent fields offer an escape from the premise of the proof. [Charmousis et al.](https://doi.org/10.1103/PhysRevLett.108.051101)

### Do physical particles leave an even resonance?

The separate four-to-three-dimensional circle experiment in the preceding chapter fixes the four-dimensional source and asks whether a regular perturbation can connect two light cones. Here $h_c$ denotes inverse circumference, $C$ is the dimensionless signed Casimir pressure and $B,L,S,J,K$ are its five positive image moments for a massive state. Let $d=4C+L$ and $A_0=2L+S$. In a negative well the resonance condition is $(n^2-7)d=A_0$. A positive fourth-mode source requires $L>S$. Interval bounds exclude this inequality at every physical fourth resonance in the specified neutrino and massless-boson model.

For every even $n\geq6$, write $x=1/n^2$, $u=J/A_0$, $v=K/A_0$ and $H_n=\sum_{j=0}^{n-1}(n+2j+1)^{-1}$. The third-order endpoint is $-\pi P/(2n)$, with
$$P=\tfrac18 H_n[12+u-(36+7u)x]^2+(1-x)/3-[100+14u+v-(388+98u+7v)x]/12.$$
A complete subdivision over the two mass orderings, eight spin choices, lightest-to-heaviest mass ratio and measured splitting rectangle gives $P>0$ wherever the other necessary conditions survive, for $\rho$ between $2.0$ and $3.5\times10^{-11}$ eV$^4$. Analytic tails cover arbitrarily large and small circumference. The least retained lower bound exceeds $0.0002728$. This applies to perturbative families at fixed source.

![Ten inverse-fitted sequences and the continuous cover.](figures/window-modes.png)

**Figure 5.** Independent rapidity integrals test five moments at all 2,309 lattice points. Twenty nonlinear endpoint integrations test actual sixth and eighth resonances. Tuning an absolute mass to reach an integer frequency still leaves a nonzero endpoint. [JUNO](https://doi.org/10.1038/s41586-026-10538-z) · [T2K and NOvA](https://doi.org/10.1038/s41586-025-09599-3)

### What changes at finite amplitude?

The preceding obstruction concerns perturbations of a stationary solution. We shot the full Lorentzian Einstein–scalar equations from a regular centre and varied the initial field. When the scalar velocity vanishes at maximum radius, time reflection gives a second smooth Lorentzian centre. Two integration methods found eleven nonzero shooting solutions across six mass-ordering and spin sectors at the reference density, with one massless neutrino in each spectrum. In normal ordering with two Majorana states and a Dirac third state, the smaller displacement runs from $0.06290$ to $0.02318$ as the supplied density changes from 0.8 to 1.2 times the reference. The same particle masses admit each of five tested densities.

A regular exterior is a stronger demand. On the real Euclidean continuation define $E=x'^2/2-V$. The constraint is $a'^2=1+a^2E$ and $E'=-2(a'/a)x'^2$. Each fixed spectrum supplies a global bound $V\geq-B$. Once $a'< 0$ and $E>B$, the radius falls at speed at least one. Furthermore $[a^4(E-B)]'=-4a^3a'(V+B)\geq0$. The curvature $x'^2+6V$ then diverges if the continuation reaches zero radius. An earlier failure of regular continuation also rules out this parent.

![Two finite histories and where their Euclidean continuations become trapped.](figures/window-centres.png)

**Figure 6.** Both integration schemes enter the trapped region for all eleven solutions, including four that still looked regular at proper distance 50 in curvature units. The latest crossing occurs at 626.18. These numerical trajectories and the conditional analytic singularity criterion have different levels of verification. Other amplitudes and more general parent geometries remain open.

### What can an independently measured radius settle?

Cui and Ning propose a five-to-four-dimensional vacuum with a compact radius $R$, eight massless bosonic polarizations and three periodic Dirac neutrinos. We reproduce their intermediate benchmark minimum at $R=16.7598$ eV$^{-1}$ and $V_E=3.2967\times10^{-11}$ eV$^4$ in the reference convention printed in their figure. Their bulk energy is an input. We allow both independent local operators, the bulk density $\Lambda_5$ and a localized tension $T$. Write the finite Casimir density as $f_5(R)$, the constant Einstein-frame reference radius as $r$, and $D=R\partial_R$. The potential is $V_E=2\pi r^2(\Lambda_5+f_5)/R+(r/R)^2T$. At a stationary radius use induced matter rods, $r=R_*$. Eliminating the two local terms gives

$$\rho_4+\tfrac34 M_P^2m_\phi^2=\pi R(D^2+D)f_5(R)\equiv I(R).$$

The positive massive contribution to $R^4 I$ has winding kernel $(60+60t+27t^2+7t^3+t^4)e^{-t}$ with $t=2\pi n mR$. Its derivative is strictly negative for $t>0$. A stable positive solution requires $\rho_4< I(R)$, giving a unique limiting radius. Over the oscillation rectangle and arbitrary lightest mass, $\rho_4\geq2\times10^{-11}$ eV$^4$ requires $R< 4.534$ µm in normal ordering or $R< 2.284$ µm in inverted ordering. An independent radius above the appropriate limit would reject this fixed particle spectrum and action.

![Counterterm-independent upper limits on the compact radius.](figures/window-radius.png)

**Figure 7.** A second calculation using 52-decimal polylogarithms gives central critical radii of 4.49756 and 2.26934 µm at the reference density. An independent mass and radius measurement would predict $\rho_4$ through the displayed identity. Neither observable has been detected. [Cui and Ning](https://doi.org/10.1007/JHEP02%282026%29156) · [Anchordoqui et al.](https://doi.org/10.1016/j.physletb.2024.138775)

### Which measurement would change the conclusion?

At the published five-dimensional parameter point, neighboring freely falling observers in induced matter units have normalized tidal response $1.03143$. The energy density measured in those rods changes by $1.06286$ per unit change in localized tension. Re-minimization with independent polylogarithmic derivatives reproduces both. The curvature of the paper's quoted-frame potential and its stated reduced Planck mass give $m_\phi=1.536\times10^{-32}$ eV. Using the unreduced mass in that computation gives $3.063\times10^{-33}$ eV, close to its printed $3.07\times10^{-33}$ eV. We retain both conventions explicitly.

The bare universal matter coupling predicts the long-range post-Newtonian parameter $\gamma=1/2$. Cassini measured $\gamma-1=(2.1\pm2.3)\times10^{-5}$. At this benchmark the bare potential with minimally coupled dust loses every density-dependent static minimum above $2.733\times10^{-10}$ eV$^4$. A proposed screening interaction therefore needs its own specified action and a field profile that matches the Solar System measurement. A laboratory constraint also depends on the coupling strength of the mode being sought. [Cassini](https://doi.org/10.1038/nature01997) · [Short-range torsion balance](https://doi.org/10.1103/PhysRevLett.124.101101)

![Direct tidal response to vacuum shifts and the Cassini observation.](figures/window-observer.png)

**Figure 8.** The acceleration reference and particle inputs remain independent data. Near the central critical radius, and conditional on a negligible scalar-mass contribution and known neutrino spectrum, 10% density precision requires about 2.8 nm radius precision in normal ordering or 0.038 nm in inverted ordering. Additional particle and scalar-mass errors must be propagated. The open theoretical test is a regular time-dependent field with stable perturbations whose acceleration scale follows from independent microscopic inputs. A hidden scale in a Lagrangian coefficient would still have to be explained. [Planck Collaboration](https://doi.org/10.1051/0004-6361/201833910)

## How much vacuum energy can a rolling clock hide?

A scalar field that keeps moving lies outside the stationary-vacuum proof. Consider the shift-symmetric action $M^2\mathcal R/2+K(X)-G(X)\Box\phi-T$, with $X=\dot\phi^2/2>0$, constant $M$ and minimal matter coupling. The shift current obeys $a^3J=\mathrm{constant}$, with $J=\dot\phi K_X+6HXG_X$. To keep a single $H_*>0$ on the zero-current branch while varying $T$, the functions must obey $K_X=-3H_*\sqrt{2X}\,G_X$ over an interval of kinetic densities. The fixed scale $H_*$ appears in their ratio. Conservation and the Friedmann equation then give $K(X)=T-\rho_*$ in vacuum, where $\rho_*=3M^2H_*^2$. [Bernardo](https://doi.org/10.1088/1475-7516/2021/03/079)

Define $z=-XK_X/\rho_*$. On each constant-$X$ vacuum the scalar kinetic and spatial-gradient coefficients are $Q_s=3M^2 z^2/(1-z)^2$ and $F_s=M^2z/(1-z)$. Stability requires $0< z< 1$. Since $dT/d\log X=-\rho_*z$, any connected healthy interval obeys $|\Delta T|< \rho_*|\log(X_2/X_1)|$. At the observed density, absorbing even 1 eV$^4$ requires more than 17 billion decades in $X$. A constant rescaling of the field leaves this ratio invariant.

![Kinetic density range and vacuum sound speed.](figures/range-capacity.png)

**Figure 1.** $K=-\lambda\rho_*\log(X/X_0)$ with $0< \lambda< 1$ realizes a constant $z=\lambda$. Choosing $\lambda=1/2$ gives $c_s^2=1/3$ in vacuum. The action is nonanalytic at $X=0$. More generally, if $K_X$ and $G_X$ are real analytic on a connected domain through the origin, the screening identity extends across both signs of $u=\sqrt X$. Its left side is even in $u$ and its right side odd, forcing both to vanish. An effective theory confined to $X>0$ escapes that analytic obstruction.

### What happens when vacuum energy becomes radiation?

Let a homogeneous transition lower $T$ by $L\rho_*$ and release the same energy into minimally coupled radiation. The total density is continuous, the radiation subsequently redshifts as $e^{-4N}$, and $N=\log(a/a_{\rm release})$. On the exactly screened branch, $H=H_*$ throughout. The scalar compensates the evolving material density as well as the vacuum. This is a comparison of conserved homogeneous initial data after the release. Bubble walls, finite transition duration and direct scalar couplings require further physical input.

The physical scalar gradient includes the enthalpy of the matter that shares the metric. For the radiation case its sign is the sign of
$$z'+z(1-z)-2Le^{-4N},\qquad z'=dz/dN.$$
In vacuum the last term vanishes. For the constant-slope example $z=1/2$, a release greater than $\rho_*/8$ causes a negative scalar gradient at the start. The scalar clock can therefore give the desired background acceleration and still fail its perturbation test. We checked the perturbation formula with both the braiding coefficients and the scalar–metric constraint. [Bellini and Sawicki](https://doi.org/10.1088/1475-7516/2014/07/050)

![Conserved transitions at the same background expansion rate.](figures/range-release.png)

**Figure 2.** Releases of 0.05, 0.125 and 0.5 times the reference density keep the same exact expansion rate. Only the smallest has a strictly positive scalar gradient throughout in this fixed action. The numerical archive also follows nonzero scalar charges, with a second solution obtained by imposing the conserved charge and the undifferentiated Friedmann constraint at every output time.

### Is there a sharp limit for every kinetic function?

Require strictly positive scalar gradient after the release and $0< z< 1$ on the corresponding vacuum interval. Let $L_c$ be the largest possible release in units of $\rho_*$, understood as a supremum. The marginal trajectory obeys $z_c'+z_c(1-z_c)=2L_c e^{-4N}$, with $z_c(0)=0$ and $z_c(\infty)=1$. Substituting $z_c=-u'/u$ gives $u''+u'+2L_c e^{-4N}u=0$. With $y=e^{-2N}$, the decaying solution is proportional to $y^{1/4}J_{1/4}(\sqrt{L_c/2}\,y)$. The initial derivative fixes

$$\boxed{L_c=2j_{-3/4,1}^2=2.24087947045\ldots,}$$

where $j_{\nu,1}$ is the first positive zero of $J_\nu$. For $L\geq L_c$, strict stability would make $e^Nu^2(z-z_c)$ strictly increasing from a positive value. Its integrating factor tends to zero while $z-z_c$ stays bounded. This contradiction excludes the endpoint as well. For $0< L< L_c$, take $z=(1-\alpha)/2+\alpha z_c$ with $\alpha=L/L_c$. Its gradient numerator exceeds zero by at least $(1-\alpha)/4$. Integrating $d\log X/dN=4Le^{-4N}/z$ reconstructs a smooth kinetic action on that interval.

![Strictly stable rolling profiles approaching the limiting radiation release.](figures/range-extremal.png)

**Figure 3.** A rational alternating series encloses the root. Direct differential-equation shooting independently reproduces it. The upper bound covers the exact zero-current branch, minimal radiation coupling and linear hyperbolicity. Stricter requirements such as subluminality, perturbative control and an independently known ultraviolet completion can shrink the interval. The constructed profiles are separate example actions.

### Does the screened branch describe the measured universe?

In a spatially flat universe with exactly constant $H$ from today to survey redshift $z_{\rm obs}$, $D_M=c z_{\rm obs}/H$ and $D_H=c/H$. Hence $D_M/D_H=z_{\rm obs}$, regardless of the sound horizon. This tests the duration of the exact branch without calibrating its value of $H_*$.

The pre-DESI SDSS-IV eBOSS Ly$\alpha$ forest analysis reports $D_M/r_d=37.5\pm1.1$ and $D_H/r_d=8.99\pm0.19$ at $z_{\rm obs}=2.33$. Their central ratio is 4.17. The constant-rate prediction leaves a transverse-distance discrepancy of $16.55\,r_d$. Even perfect anticorrelation of the quoted statistical errors gives a propagated error of at most $1.55\,r_d$. The released likelihoods supply a more direct check of that large extrapolation. [du Mas des Bourboux et al.](https://doi.org/10.3847/1538-4357/abb085) · [SDSS data release](https://www.sdss4.org/science/final-bao-and-rsd-measurements/)

![SDSS likelihood surfaces and a constant-rate expansion history.](figures/range-distances.png)

**Figure 4.** The constant-rate line at the grid redshift of 2.334 misses both published distance grids, including their low-likelihood edges. An off-grid significance cannot be read from these tables. The linear contrast in units of published local errors is not a calibrated tail probability. This observation disfavors a flat universe already exactly on this branch throughout $0\le z_{\rm obs}\le2.33$. A model reaching the branch only in the future needs an independent calculation of its earlier expansion, matter perturbations and transition stability. The mathematical threshold predicts a ratio of energies. The mechanism still needs independent physics to determine $\rho_*$ in eV$^4$.

## Can a rolling vacuum impersonate matter?

A galaxy distance measures an integral of the expansion rate. It cannot say which material supplied that expansion. We constructed two universes with exactly the same expansion history and asked whether stable fluctuations could exist in both. One contains conserved matter and a cosmological constant. The other contains conserved matter and a rolling field whose coupling to gravity cancels a range of vacuum energies at a specified late Hubble rate $H_*$.

![Kinetic sign for true and apparent dust.](figures/charged-matter.png)

**Figure 1.** For the matter-only reconstruction, $P/z^2=1-m_g/(4z_f)$. At fixed final slope $0.25$, a scalar share of 0.10 crosses zero while a share of 0.30 stays positive.

Write $h=H/H_*$ and let the geometrically inferred dust density be $m_g=h^2-1$ in units of the late vacuum density. Let $s$ denote the fraction of this term supplied by the scalar and $z_f$ its dimensionless final kinetic slope. Current conservation and the Einstein equation determine an integration constant $C=2(z_f-s)$. The sign of the energy in a small scalar fluctuation then follows from $2CP=z^2(2C-m_g)$, where $z$ is the instantaneous slope.

The slope is $z=-XK_X/(3M^2H_*^2)$, where $K$ is the kinetic part of the field action and $X$ measures its squared velocity. Along the exact distance curve it must obey

$$ z(h)=\frac{s}{2}(h+1)+\frac{2(z_f-s)}{h+1}. $$

This leaves a choice about the matter budget that even perfect distances cannot resolve. If material dust supplies the entire background term, stable fluctuations require $m_g< 4z_f< 4$. For $z_f=1/2$ and a present matter-to-vacuum ratio $3/7$, the scalar fails at redshift 0.671. Allowing the scalar to supply some of the apparent matter opens a different solution. A stable extension to high density requires $s>z_f$. A final sound speed at most that of light further requires $s>1/4$. Both universes still have exactly the same distances. [Covariant starting point](https://doi.org/10.1088/1475-7516/2021/03/079)

### What does the rolling field actually absorb?

Take $s=0.30$ and $z_f=0.25$. Both the kinetic and gradient terms stay positive at every finite point of the exact dust trajectory. Freely falling neighbors measure the same relative acceleration per unit separation, $H_*^2(1-m_g/2)$, in both universes. The rolling field approaches a finite limiting velocity at high density. Its action develops a square-root singularity there.

![Velocity approaching the boundary of the scalar action and three fixed-charge histories.](figures/charged-vacuum.png)

**Figure 2.** The velocity approaches 0.60 in the chosen action units. At right, fractional changes in the expansion rate resolve the three equal-charge histories. Shading marks the vacuum-to-radiation transfer.

A finite release from $T=1.20$ to the reference vacuum $T=1$ feeds radiation and recovers the same final expansion rate. Start at $T=1$ instead and lower the vacuum energy along the side of the action fixed by the distance reconstruction. A stable final vacuum ends after a shift of only $0.140874$ times the reference density. Even the singular endpoint is reached by a shift of $0.20$ on this side. An unrestricted microscopic vacuum shift is much larger than the adjustment demonstrated here.

The action on the sampled velocity interval is particularly simple. Put $w=v/4$, $b=s/2$, and measure pressure in units of the reference vacuum density. The required kinetic pressure and trajectory satisfy

$$ k(w)=2C+4\sqrt{-C}\sqrt{b-w},\qquad b-w=\frac{-C}{(h+1)^2}. $$

The same square root that permits stable matter tracking puts a finite bound on its range. Continuing the action past its limiting velocity would require new physics. Two independent implementations evaluated the field action, its conserved current, and the quadratic fluctuations. A scalar with a similar distance fit but $s=0.10$ at the same final slope develops a negative kinetic term. Those controls are the reason to keep the more restricted positive example in a comparison with Octic. [Related designer models](https://doi.org/10.1103/PhysRevD.100.063526)

### Can galaxy velocities separate the two skies?

At redshift 2.334 both exact histories predict a transverse-to-radial distance ratio of 4.5173 for our illustrative matter ratio. That line enters both historical SDSS Lyman-alpha likelihood grids. The matter-only scalar realization already has an instability by that redshift. The 30 percent example produces the same geometry with healthy fluctuations. [SDSS-IV likelihoods](https://doi.org/10.3847/1538-4357/abb085)

![Clustering source and measured WiggleZ growth.](figures/charged-growth.png)

**Figure 3.** The theory curves on the right use independent fitted initial conditions. Bars give marginal errors. The fit retains the covariance between the three overlapping survey bins.

Matter responds to more than the expansion rate. Inside the scalar sound horizon, the early-time source driving material growth tends to 0.745 of its standard value in this example. We fitted the three WiggleZ velocity measurements allowing both matter initial conditions to vary. Their single remaining shape contrast gives $\chi^2=0.825$ for the standard universe and $0.832$ for the scalar. At that sampling, a nominal three-standard-deviation distinction would need absolute errors near $3\times10^{-5}$ in $f\sigma_8$ under the specified idealized design. A direct measurement of the independently conserved matter fraction would attack the quarter-fraction threshold more directly. For example, an independent material fraction centered on 1.00 would need an absolute standard error below 0.083 to exclude 0.75 at three standard deviations. Interpreting that inventory requires the scalar's finite-scale clustering and the survey response. [WiggleZ measurements](https://doi.org/10.1111/j.1365-2966.2012.21473.x)

### Could an ordinary quantum medium set the acceleration?

A fluid carrying a measured particle charge supplies a particularly direct test. In thermal equilibrium the charge density responds to its chemical potential with $\mu n(\mu)\geq0$ if the medium is neutral at zero potential. For the rolling field to possess a stable accelerating vacuum, using that pressure as its kinetic action would require $\mu n(\mu)< 0$. The two requirements conflict even when a phase transition makes the pressure develop a corner.

![Zero-temperature isospin densities on two QCD lattices.](figures/charged-isospin.png)

**Figure 4.** The pion-condensation threshold lies at half a pion mass in the authors’ isospin convention. The plotted uncertainties come from two finite lattice spacings.

The published pion-condensate calculation and both lattice simulations give the ordinary sign. Near $\mu_I/m_\pi=1.01$, the simulations report normalized densities $1.822\pm0.031$ and $1.950\pm0.020$. This rules out the proposed direct identification with a neutral equilibrium pressure in this class. A different, non-equilibrium microscopic sector would need its own derivation. [Analytic calculation](https://doi.org/10.1103/PhysRevLett.86.592) · [Lattice results](https://doi.org/10.1007/JHEP07(2023)055)

For two freely falling neighbors far in the future, the model predicts $\ddot\ell/\ell=H_*^2$. In the action $K(X)-G(X)\Box\phi$, the rate obeys $H_*=-K_X/(3\sqrt{2X}G_X)$. Multiplying $G$ by a constant changes that rate while keeping the same type of screening. The acceleration scale still enters through the ratio of two action coefficients. What the mathematics supplies is a falsifiable cost of the distance degeneracy and a finite vacuum range. The microscopic value of $H_*$ remains an open question.

## Where do the two distance histories part company?

The previous chapter allowed a rolling field to supply 30 percent of the apparent dust. Standard gravity and this field then give exactly the same dust-plus-vacuum expansion. A distance measurement cannot distinguish them. A falling galaxy also feels the local gravitational potential, and a photon crossing that potential carries a record of its evolution. We followed both through the same radiation, baryon and neutrino calculation. The reference slope is $z_f=0.25$, with geometric dust fraction 0.30, baryon fraction 0.05 and $H_0=70$ km s$^{-1}$ Mpc$^{-1}$. These are fixed comparison inputs.

![Finite-scale gravity ratio and measured galaxy-power discrimination.](figures/finite-galaxies.png)

**Figure 1.** Left, the lensing-to-velocity ratio at redshift 0.555. The band shows the CMASS 68.27 percent interval for its published estimator. The curves are individual Fourier modes. Right, the measured difference in the WiggleZ shape fits after applying each region's window and covariance. [Lensing measurement](https://doi.org/10.1103/PhysRevD.109.083540) · [WiggleZ survey likelihood](https://doi.org/10.1103/PhysRevD.86.103518)

The three compressed velocity measurements in the previous chapter gave nearly identical residuals. For the new test we convolved each predicted matter power spectrum with the 100 native wavenumber weights in each WiggleZ window. The selected range contains 224 bandpowers across seven sky regions and four redshift slices. With one free amplitude per slice, the standard model gives $\chi^2=195.49$. The scalar gives 213.33 when initially unperturbed and 217.38 with an external-field initial condition. Free amplitudes in all 28 regions and slices give 178.96, 196.11 and 200.06. The comparison uses a linear power template and a fixed primordial spectrum.

A wave can keep oscillating inside the scalar sound horizon. In a separate dust calculation at redshift 0.555, individual modes at $k/(H_0/c)=300$ and 1000 differ from the quasistatic force prediction by $-3.9$ and $+23.7$ percent. Evolving the original Einstein constraints independently reproduced the state within $1.3\times10^{-8}$ in the specified normalized norm. The WiggleZ shape difference survives the measured windows for the reference action. [Perturbation equations](https://doi.org/10.1088/1475-7516/2014/07/050)

### What happened to the microwave photons on their way here?

At redshift 1090 the two reference calculations put the sound horizon near 142 Mpc and the comoving distance near 13,616 Mpc. A common angular ruler still leaves room for a different sky. A photon gains or loses energy when the gravitational wells it crosses change before it emerges. The integrated Sachs–Wolfe temperature source is a line-of-sight integral of the time derivative of the two metric potentials.

![Planck temperature bands with all sources and with the late potential source removed.](figures/finite-temperature.png)

**Figure 2.** Planck temperature data with marginal error bars. Each model uses one fitted positive normalization. Right, the same model and observations with the integrated potential source below redshift 30 removed from the simulation. That intervention identifies the origin of the residual. [Planck likelihood](https://doi.org/10.1051/0004-6361/201936386)

The full comparison uses 91 published TT windows, $30\leq\ell\leq792$, with their correlated covariance. At the refined resolution, standard gravity gives $\chi^2=197.15$. The two scalar initial conditions give 26,336 and 25,588. Removing the late potential contribution yields 196.96, 204.23 and 184.32 respectively. Lensing remains enabled in this intervention. At the finest mesh the full scalar values are 26,508 and 25,773. A separate standard-gravity run at the published Planck cosmology gives 75.77. This last run checks the likelihood normalization using parameters already fitted to Planck.

Changing the primordial scalar state matters. The solver's photon-referenced single-clock initialization gives negative lensed TT power at 314 of the 763 examined multipoles at the baseline resolution. This violates positivity. We discarded its lensed likelihood. The reference action's positive-spectrum initializations both produce excess late temperature structure, with resolution dependence in its precise size. Primordial mode selection and a joint cosmological parameter fit remain necessary for any exclusion of the family. [Boltzmann solver](https://doi.org/10.1088/1475-7516/2017/08/019) · [Initial conditions](https://doi.org/10.1088/1475-7516/2020/02/008)

### What is the price of making the field behave like cold matter?

Let $\epsilon=-C>0$, $g=\rho_{\rm dust,geom}/\rho_*$ and $Z=z/h$. Current conservation fixes the reference kinetic coefficient to $D=3Z^2(g+2\epsilon)/\epsilon$. The source of relative scalar and matter motion contains $1/D$. On a finite time interval with positive $g$ and a bounded wavenumber range, this factor tends uniformly to zero. With matched growing initial data, the dust perturbation equations converge to the same matter velocity and metric as the standard model. Taking a large-wavenumber approximation first misses this limit.

![Matter velocity convergence and shrinking adjustable vacuum.](figures/finite-cold.png)

**Figure 3.** Left, normalized matter-velocity difference at redshift 0.555 for three finite wavenumbers $q=k/(H_0/c)$. Right, the Planck score against the largest downward vacuum shift up to the action singularity. The conversion to eV$^4$ uses the previously measured acceleration solely to express units.

The ability to absorb vacuum energy shrinks at the same time. In units $\rho_*=3M^2H_*^2$, the distance from the reference action to the singular point is $W=2\epsilon$. In the presence of separately conserved radiation $r=\rho_r/\rho_*$, the dimensionless squared expansion rate obeys
$$
h^2=1+g+\frac{rg}{g+W},\qquad
(1+g+r)-h^2=\frac{rW}{g+W}.
$$
The same quantity that limits the vacuum adjustment controls the background departure in radiation. The identity compares fixed $H_*$, geometric matter and radiation. A freely fitted density or normalization changes its observational interpretation.

For $\epsilon=0.002$, the external-field initialization gives a Planck score of 207.77. Its downward excursion even to the singularity is only $0.004\rho_*$, about $1.01\times10^{-13}$ eV$^4$. At $\epsilon=2\times10^{-8}$ the initially unperturbed model gives 195.50 for WiggleZ and 197.87 for Planck. The external-field seed gives 197.49 and 177.71. Both track the data closely enough to overturn a family-wide rejection. Their remaining difference is sensitive to the primordial state. The maximum vacuum excursion at this point is about $1.01\times10^{-18}$ eV$^4$.

### Can a second rolling clock supply the missing scale?

Suppose several independent shift-symmetric scalar velocities $v_i$ each screen a vacuum shift at the same rate $H_*$. In the homogeneous action, write each velocity contribution as $K_i(v_i)+3HB_i(v_i)$. Vanishing shift currents throughout an open velocity interval imply $K_i+3H_*B_i$ is constant there. Consequently the bare velocity Hessian vanishes at $H_*$. Allowing the common expansion to respond produces the quadratic form
$$
Q(\delta v)=\frac{3}{2M^2}\left(\sum_i B_i'(v_i)\,\delta v_i\right)^2.
$$

![Kinetic eigenvalues for independently adjustable clocks and a transverse spectator control.](figures/finite-rank.png)

**Figure 4.** One combination of velocities mixes with the single expansion variable. Illustrative transverse kinetic terms restore positive eigenvalues along the other directions. They supply new dynamics there and remove independent flat screening directions.

The form has rank at most one, for any finite number of clocks. With at least two independently adjustable velocities there is always a nonzero direction with zero quadratic kinetic energy. Lean checks the orthogonal direction, the elimination of the expansion velocity and the spectator counterexample. An independent 50-digit differentiation of two-, three- and five-field actions reproduced the rank. The conclusion concerns the homogeneous velocity block on this open branch. An auxiliary constraint, a genuinely coupled transverse sector or different gravitational dynamics requires its own analysis.

In the original reference model the stable downward shift is $0.140874\rho_*$, about $3.54\times10^{-12}$ eV$^4$. Moving a singular velocity by changing field units leaves this energy unchanged. Rescaling the braiding interaction changes $H_*$ itself. The calculation therefore supplies an observable cost of adjusting vacuum energy and a restriction on adding independent clocks. The origin of the observed acceleration scale is still open. A decisive follow-up is to derive the primordial regular modes and test their evolving potentials against temperature–galaxy cross-correlations. [Covariant model class](https://doi.org/10.1088/1475-7516/2021/03/079)

## Which clock did the primordial universe start?

A late-time field can imitate cold matter in the expansion history. Its microwave prediction depends on what a fluctuation of that field meant in the radiation era. A useful clock here counts a conserved charge carried by the rolling field. A second clock counts cold particles. Moving the initial time slice changes both counts in the same proportion. Their fractional difference $S=\delta J/J-\delta_c$ survives this change of coordinates and gives the perturbation an operational meaning.

![Two initial charge states evolved with independent equations.](figures/primordial-states.png)

**Figure 1.** The lines integrate the charge flux, gravitational constraints, tightly coupled photons and baryons, and the free-streaming neutrino hierarchy. The open circles come from the independent hi_class evolution at $k=0.007$ Mpc$^{-1}$. The initial curvature has unit amplitude. The radiation approximation is tested over the interval shown.

For a finite wavelength, bounded charge contrast excludes one early scalar mode. Its clock velocity would grow as $a^{-2}$ towards the past and force a logarithmic divergence of the relative charge. A finite constant $S_0$ survives. The adiabatic clock displacement starts at order $a^4$. Adding charge entropy introduces a term of order $a^2$ and a synchronous metric perturbation of order $a$. Regularity alone therefore leaves at least one initial amplitude undetermined. This calculation concerns the specified linear branch. [Adiabatic modes](https://doi.org/10.1103/PhysRevD.67.123504) · [Radiation perturbations](https://doi.org/10.1086/176550)

### When do the quasars disagree?

A microwave photon crossing an evolving potential acquires a temperature shift. Quasars sorted by redshift identify where part of that change occurred. We used 15 released selections with 60 temperature–galaxy bands and 70 galaxy autocorrelation bands. Each autocorrelation calibrates the bias relating galaxy counts to material density. The signed cross-correlation then tests the prediction. Both reference models use the same primordial curvature spectrum and optical depth. [Tomographic measurements and covariance](https://doi.org/10.1103/PhysRevD.97.063506)

![Signed predictions and observations in two quasar slices.](figures/primordial-quasars.png)

**Figure 2.** Each point is the observed cross band divided by its own measured standard error. The curves use each model's galaxy bias from the corresponding autocorrelation. The calculation uses the measured covariance within each slice. Normalizing the ordinate makes the signed residuals visible across the four angular scales.

Between redshifts 1 and 2 the reference rolling model gives a cross residual of 11.05 across four bands. Standard gravity gives 1.55. The largest covariance-weighted template separation in the 15-slice search occurs here. Holding the models fixed and propagating the shared bias calibration, the forecast separation is 2.84 standard deviations. A new measurement with 0.941 times the published cross-band errors and the same correlation structure would reach a nominal three. This target was selected on the present release. A genuinely independent sky test also needs its new covariance, selection and calibration.

### How much of the signal survives a change of state?

The initial charge is an independent variable. We compared an adiabatic state, a constant charge perturbation correlated or anticorrelated with curvature, and a rolling action with a much smaller vacuum adjustment. After a linear-scale cut, 53 temperature bands and 66 galaxy bands remain. At the auto-calibrated biases the cross residual is 45.02 in standard gravity, 59.71 in the adiabatic rolling reference and 45.02 in the cold limit. The release supplies separate covariance blocks. These sums describe fits to those blocks and cannot establish a combined detection significance.

![Finite-width tests and primordial entropy scan.](figures/primordial-precision.png)

**Figure 3.** Left, fixed cosmologies and fixed primordial amplitude. The largest tested intermediate mismatch occurs at $\epsilon=0.002$. Right, smoothly varying a fully correlated charge amplitude from $-0.5$ to $+0.5$ changes the reference residual from 60.76 to 58.78. The sampled response is nonmonotonic in width. An upper or lower confidence bound on width requires a full likelihood.

We checked the photon projection by three routes. A direct spherical-Bessel integral reproduced the independent logarithmic transform within 1.6 percent across its 18 standard-gravity spot checks and within 1.0 percent for the rolling reference. With matched initial conditions and Fourier sampling, the native angular solver agreed within 0.008 observed standard errors on all twelve quasar cross bands. A coarser WISE calculation missed one band by 1.22 errors. The scalar and standard spectra approach one another at small vacuum width. A finite separation for a chosen reference cannot determine the width of the entire family. [Boltzmann implementation](https://doi.org/10.1088/1475-7516/2020/02/008)

### What would two falling observers measure?

In a homogeneous universe, freely falling neighbours with small physical separation $\ell$ measure $\ddot\ell/\ell=\ddot a/a$. Write $h=H/H_*$, use a conserved charge $j=j_0a^{-3}$ and a positive width $W$, and let $T$ denote the constant vacuum offset in units of $3M^2H_*^2$. For two universes with identical couplings and initial matter charges, the exact differential responses are

$$\frac{\partial h^2}{\partial T}=\frac{j}{j+W},\qquad
\frac{\partial}{\partial T}\!\left(\frac{\ddot a}{aH_*^2}\right)=\frac{j(j-W/2)}{(j+W)^2}.$$

![Vacuum response and light travel in two different expansion histories.](figures/primordial-tides.png)

**Figure 4.** Left, an extra constant vacuum term changes the measured tidal acceleration with opposite signs on the two sides of $j=W/2$. Right, a galaxy whose initial recession rate is $1.5c$ can send a signal to the observer in a matter-dominated universe. In a universe with constant positive $H_0$ its signal stays outside the event horizon. Both examples admit spatially infinite slices. [Cosmological horizons](https://doi.org/10.1071/AS03040)

The constant $H_*$ sets the late acceleration for this action. The ratio of two scalar couplings fixes it once those couplings are specified. Neither the regular initial mode nor the independently measured baryon abundance selects that ratio in this model. The mathematical result identifies exactly which information is missing from a prediction of the observed dark-energy scale. [Shift-current dynamics](https://doi.org/10.1088/1475-7516/2010/10/026)

## How much can the initial sky conceal?

Imagine receiving two maps of one Fourier mode. Each map contains a mixture of the primordial curvature and a conserved scalar-charge fluctuation. Let the two columns of $T(k)$ give their responses. The observed covariance is $C=TPT^{\mathsf T}$, where $P$ gives the statistical relation between those two initial fluctuations. Whenever the square response matrix is invertible, the choice $P=T^{-1}C\,T^{-\mathsf T}$ reproduces every positive-semidefinite target. This is an exact ambiguity, even with perfect measurements.

![How a third response behaves at one wavelength and across a sky window.](figures/cone-rank.png)

A third map supplies a direction perpendicular to both response columns. For total matter density, the Weyl potential and its radial derivative at $z=1.5$, the broad rolling example leaves 11.1% of the standard-gravity response outside its two-dimensional plane at $k=0.035$ per Mpc. Each channel is expressed in units of its own standard-gravity response. This is an ideal same-mode comparison. A telescope averages different modes. At multipole 15, a unit-variance mixture of the two seeds gives eigenvalues 0.660, 0.955 and 1.385 for the correlation matrix of the late gravitational temperature signal and two quasar slices. The direction missing at a single wavenumber has acquired measurable variance in the projected model.

### What survives the galaxy windows?

The fifteen tracer slices give 66 galaxy autocorrelation bands and 53 signed temperature cross-bands inside the adopted scale cut. To ask whether a rival can imitate the standard-gravity template, we use the published within-slice covariance and fix one bias per slice from the measured autocorrelations. Each trial changes the full primordial covariance. Its diagonal entries must be nonnegative and its correlation coefficient must have magnitude at most one.

![Residual separation after changing primordial covariance across the galaxy windows.](figures/cone-windows.png)

With 80 free knots, the broad example approaches the reference to a covariance-weighted distance of 2.402. Allowing a distinct covariance at every one of 1,761 integration nodes brackets the distance between 2.002 and 2.038 with the same amplitude envelope. For the intermediate width the bracket is 3.779–3.804. For the cold width a constructive state comes within 0.0022. These distances compare predicted templates at fixed calibration. Inter-slice covariance is unavailable. Removing the amplitude envelope also removes our verified positive lower bound. A quasar discrepancy at a single prescribed initial state cannot discriminate the whole family.

### Which sky survives an independent lensing check?

We calibrate the primordial covariance on 273 Planck temperature, temperature–polarization and polarization bands through multipole 792. We then evaluate nine reconstructed-lensing bands using the released windows and response corrections. The standard-gravity reference with Planck-like background parameters gives a primary $\chi^2$ of 248.12. Its cosmological parameters were themselves estimated using Planck. The rolling examples use the previously frozen background.

![Primary microwave fits and lensing predictions evaluated after the fit.](figures/cone-polarization.png)

The broad example still gives 6,006.73 with 160 free spectral knots. The intermediate and cold examples with twelve gently varying knots give 266.14 and 258.89 in an independent forward calculation. Their lensing residuals using the primary-marginalized release are 8.99 and 11.76. Shared microwave modes prevent interpreting the two scores as independent confirmations. Strong fluctuations in the initial spectrum can improve the primary fit while spoiling lensing. For the fixed smooth intermediate state, the nine-band lensing errors would need to reach about 81% of their published values for an expected separation of three standard deviations from the Planck-like reference. Refitting the backgrounds and the primordial state could change that requirement.

### Can the known quantum trace select the curvature?

A separate calculation starts with a measured gravitational strength and a known quantum effect. Conformal fields on curved spacetime can have a nonzero stress-energy trace. In an exactly de Sitter vacuum the Euler term gives $\gamma H^4-\bar M_{\rm Pl}^{\,2}H^2+\rho_{\rm v}/3=0$, with $\gamma=a/(8\pi^2)$ and $a$ the Euler anomaly coefficient. With the renormalized vacuum density set to zero, the two possible nonnegative Hubble rates are zero and $\bar M_{\rm Pl}/\sqrt{\gamma}$.

![Curvature predicted from specified field contents and the required anomaly coefficient.](figures/cone-scale.png)

The free high-energy Standard Model count gives $a=1991/720$. Its nonzero branch is $1.09\times10^{61}$ times the late acceleration benchmark in Hubble units. That branch lies beyond the controlled late-time calculation. At the observed curvature the computed anomaly supplies only $8.36\times10^{-123}$ of the required trace balance. A constant shift of vacuum energy changes the curvature at fixed couplings. A pair of nearby freely falling observers would measure this through their relative acceleration, $H^2$ times their separation in de Sitter space. The low-curvature branch can reproduce the observed acceleration when supplied the corresponding renormalized vacuum density. Its origin remains open.

## Can the rolling field follow matter into a galaxy?

A region that will become a galaxy first expands with the surrounding universe. Its expansion slows, stops and reverses. A model can reproduce the microwave sky and still give a different account of that event. We put the rolling scalar through both tests. Its action lets a moving field compensate vacuum energy at late times. The central question here is whether its conserved charge can follow the material into the contracting region.

We first gave three rolling models the same acoustic angle, baryon loading at last scattering and redshift of matter–radiation equality as the comparison universe. All four used the same helium abundance and one neutrino of mass 0.06 eV. The largest fractional mismatch among those three rulers was $1.5\times10^{-9}$. The diffusion angle differed by 0.052%. Twelve smoothly varying knots described the initial curvature and charge covariance. We calibrated them on the primary microwave bands. We then evolved two independent initial conditions through the full Boltzmann equations and compared the resulting lensing with the released reconstruction.

![Three matched acoustic rulers leave sharply different primary and lensing fits. Middle denotes the intermediate width.](figures/clock-rulers.png)

For 273 primary bands the reference, intermediate and cold examples give $\chi^2=248.12,\ 249.37,\ 240.50$. Nine lensing bands with the primary response marginalized give 9.36, 9.87 and 8.84. The broad example gives 7400.11 and 676.61. The reference cosmology already incorporates Planck information. The three rolling fits have substantial primordial freedom and the two sky measurements share modes. These residuals rank the specified fits and leave the model odds undetermined. [Primary microwave likelihood](https://doi.org/10.1051/0004-6361/201936386) · [Lensing reconstruction](https://doi.org/10.1051/0004-6361/201833886)

### Where does the linear clock fail?

Use the field as a clock. Two nearby slices of constant field value have a local proper-time separation proportional to their lapse $N=1+n$. If the background field speed is $v$, the local speed is $v/N$. The action contains $\sqrt{v_{\max}-v/N}$, with $v_{\max}=2s$. Its nearest singularity in lapse is a fractional distance $r=1-v/v_{\max}$ from the homogeneous clock. A measurement can be small in ordinary units and large compared with this radius.

![The solid curves use the original sky calibration and the dashed curves use the matched rulers. The right panel integrates the original cold model up to progressively shorter wavelengths.](figures/clock-radius.png)

We propagated the calibrated primordial covariance over $0.001\leq k\leq0.084$ per Mpc. At recombination the smooth cold example has $\sigma_n/r=0.00225$. Today it gives **2.05**. The independent Hamiltonian-constraint reconstruction agrees today to $3.7\times10^{-8}$ in radius units. The cumulative RMS reaches one at $k=0.04295$ per Mpc, or at a spherical smoothing radius of $34.4\,h^{-1}$ Mpc when the full registered interval is retained. The acoustic-matched cold example gives 1.93 today and crosses the same threshold near $z=0.81$. Its matched intermediate counterpart gives 0.063 today and remains below 0.22 throughout the sampled history.

The cold linear Gaussian extrapolation puts about 31% of samples past the local branch point today in the original fit. Interpreting that percentage as a collapsed fraction would require the nonlinear probability distribution. The narrower action has invalidated that extrapolation precisely where the estimate is largest.

### What must leave a region at turnaround?

Let $u^\mu=-\nabla^\mu\phi/v$ be the unit normal to the field slices and $\theta_\phi=\nabla_\mu u^\mu$ their volume expansion. For the reconstructed shift-symmetric action, the positive charge density on this branch obeys

$$J=B_v(\theta_\phi-3H_*),\qquad B_v=v^2G_X>0.$$

This identity holds pointwise even with spatial gradients. The spatial current is $G_XD^\mu X$ in the convention where the future-oriented current is $Ju^\mu+G_XD^\mu X$. A closed region retaining positive total charge must contain somewhere with $\theta_\phi>3H_*$. If the field follows matter everywhere into turnaround, its expansion falls below this threshold throughout the region. Conservation then requires outward transport of at least the entire initial net charge. Internal redistribution alone cannot meet that condition. The alternative is relative motion between matter and the scalar, or departure from the assumed smooth timelike branch.

![Exact local clock response near the square-root endpoint and a pressureless material region approaching turnaround.](figures/clock-current.png)

The exact lapse gives a way to see why a divergent linear approximation need not destroy the field. Write $\chi=t_{\rm loc}/t$ for the ratio of local to homogeneous rolling parameters. On the positive sheet, $1+n=(1-r)/(1-r\chi^2)$. The quantity $n+r$ stays nonnegative wherever $0< r\chi^2< 1$. This identity specifies the sheet. Evolution must still show how a region stays on it. As a control, a closed dust patch with $H_{\rm m}^2/H_*^2=1+a^{-3}-3a^{-2}$ reaches $H_{\rm m}=H_*$ at $a=1/3$ and turns around at $a=0.34730$. Its proper time between those events is $0.08509/H_*$. This example prescribes the material geometry. A self-gravitating solution for the scalar flux during collapse remains open. [Covariant scalar dynamics](https://doi.org/10.1088/1475-7516/2010/10/026)

### Which scale does the field predict?

The action also defines a quantum question. At what energy does scattering of a canonically normalized disturbance become strong? We isolated the leading high-frequency elastic scalar channel. Temporal and spatial kinetic terms give the sound speed $c_s$. A cubic derivative interaction contributes through three exchange channels. Adding them before projecting onto angular momentum zero gives a present threshold $\Lambda_E=2.69\times10^{-16}$ eV for the cold example. This particular threshold is $1.80\times10^{17}$ times the present expansion rate in energy units. The sound energies of the relevant cold modes today lie below $H$. Their evolution requires the cosmological equations used in the clock test.

![The local scalar scattering threshold and sound energies associated with the lensing windows. The right panel takes the largest upper 99% support boundary over the nine bands at each epoch.](figures/clock-energy.png)

For the minimal action at fixed epoch the threshold scales as $\epsilon^{5/12}$ in the cold limit. Its associated momentum scales as $\epsilon^{-1/12}$. Additional interactions can change a physical scattering amplitude while preserving every linear sky prediction. A quartic term in the shear of the scalar clock gives one explicit example. The complete high-energy theory therefore needs independent nonlinear information. [Linear normalization](https://doi.org/10.1088/1475-7516/2014/07/050) · [Nonlinear effective interactions](https://doi.org/10.1088/1475-7516/2018/04/061)

The scale $H_*$ itself remains an input to the action. Holding the physical vacuum density and gravitational and particle scales fixed, we constructed stable late-time examples with $H_*/H_{\rm ref}=0.9999,\ 1,\ 1.0001$. Their freely falling relative accelerations differ in proportion to $H_*^2$. An independent microscopic rule selecting a single value would change that conclusion. The current identity gives the paper a separate testable target in the meantime: predict the motion of the field and its charge through a forming structure.

## Can a self-tuning clock propagate in a curved universe?

Two universes can share an expansion history and even the equations for small fluctuations along that history. To distinguish them, place the same overdensity in both and follow it as its expansion slows. For the rolling scalar studied in the preceding chapter, the first ambiguity occurs while the matter is still expanding. This chapter tests that rival to the Octic hypothesis.

Write $h=H/H_*$ for local isotropic expansion in units of the action's preferred rate and $p>0$ for its conserved scalar charge density. In scalar-clock coordinates the original square root uses one sign of an auxiliary variable $t=(h-1)/(2p)$. Its Legendre transform suggests a smooth passage through $h=1$. Giving the signed variable that range extends the action. A smooth addition $\lambda A^2\exp[-1/(4A)]$ for $A=1-h>0$, continued by zero for $A\leq0$, leaves all derivatives on the incoming side unchanged.

![Left, three alterations coincide throughout the incoming branch. Right, their common contact and distinct material turnaround radii and proper times.](figures/collapse-sheets.png)

At width $\epsilon=0.002$, dustlike coefficient one and curvature three, all three closed patches reach $h=1$ at $a=0.33338$. They stop expanding at $a=0.34319$, $0.34736$ and $0.35188$. Their elapsed proper times in units of $H_*^{-1}$ are 0.05665, 0.08518 and 0.11640. The middle value agrees with direct 60-digit quadrature. A freely falling pair can detect this difference through its relative acceleration, $\ddot\ell/\ell=H_*^2(\dot h+h^2)$, where the dot uses dimensionless proper time. Matching incoming data alone leaves that future tidal measurement undecided.

### A gradient test that survives a change of shape

The stronger test takes place on the original side. Consider the minimally coupled shift-symmetric scalar with action proportional to $(1-h)K(v)$, where $v$ is the field's local clock rate. Its Legendre transform has the general form $pF(z)$ with $z=(1-h)/p$ and $v=F-zF'$. Assume a regular endpoint, $v_0>0$, $0< F''(0)< \infty$, constant Planck mass, pressureless matter and the two-derivative characteristic equations. Here $z$ labels the field state and has no connection to astronomical redshift.

There are positive-density closed solutions whose expansion just touches $h=1$. At contact $z=\dot z=0$. The gravity–scalar mixing factor $Y=2z/(v+2hz)$ then has $Y=\dot Y=0$. The spatial gradient coefficient in Planck units becomes $\mathcal F_s=hY+\dot Y-1+(\mathcal K/a^2-3m/2)Y^2=-1$. Its time kinetic coefficient is $\mathcal G_s=3[1+2p/F''(0)]>0$. Consequently $c_s^2=-F''(0)/[3(2p+F''(0))]< 0$. Continuity gives an open set of incoming states with the same sign. A short disturbance there grows instead of oscillating in the two-derivative equations.

![Four Legendre functions approach the same spatial gradient coefficient. Their positive time kinetic coefficients give different negative squared speeds.](figures/collapse-family.png)

Differentiating the local charge and expansion equations gives the same sound speed without introducing $Y$. Four explicit shapes and 119 additional states check the two derivations numerically. Earlier work derives self-tuning de Sitter attractors and the curvature action in this framework. Our conclusion concerns the neighborhood of a closed, grazing solution with positive scalar charge. [Self-tuning kinetic braiding](https://doi.org/10.1088/1475-7516/2021/03/079) · [Curvature perturbations](https://doi.org/10.1103/PhysRevD.99.043522)

### An expanding counterexample on the original branch

For the square-root rival we can avoid contact altogether. Choose $T=\rho_{\rm vac}/(3M_{\rm Pl}^2H_*^2)=1$ and pressureless material. Fix $s=0.3$, conserved dustlike coefficient $\mu$ and positive width $\epsilon$. Let $a_t^3=\mu/(4\epsilon)$, $x=a/a_t$ and $\mathcal K=6\epsilon a_t^2\gamma$. Along the expanding solution, $h^2-1$ has the sign of
$$x^3-3\gamma x+2=(x-1)^2(x+2)+3(1-\gamma)x.$$
Every term on the right is nonnegative for $0< \gamma< 1$ and $x>0$, and the last term is strictly positive. The solution stays on the originally stipulated side for its entire history.

At $x=1$ set $t=1/40$ and choose $\gamma=1-2t-4\epsilon t^2$. Lean checks that the squared scalar speed is negative for every $0< \epsilon\leq0.1$. At the intermediate width it is **−0.09258**. A correction confined to the other side has no effect on this example.

![The three widths have almost coincident unstable intervals when scaled by the grazing epoch. The right panel compares the critical global curvature with a published model-dependent reference uncertainty.](figures/collapse-cone.png)

The first negative interval appears at $\gamma=0.44177$ for the intermediate width and $0.44097$ for the cold width. We located the double root by differentiating the propagation speed and checked it by searching all resolved local troughs. The cold limit gives the exact threshold $(1-s)/\sqrt[3]{4}$. At the registered cold charge and width the present threshold is $\Omega_K=-0.001135$. A geometry measurement centered on zero would require $\sigma(\Omega_K)< 0.000379$ for nominal three-standard-deviation separation, conditional on those parameters. Planck plus pre-DESI BAO reported $0.0007\pm0.0019$ in curved $\Lambda$CDM. A likelihood analysis within the rival is still required. [Planck 2018 VI, equation 47b](https://doi.org/10.1051/0004-6361/201833910)

### What grows at a finite wavelength?

A gradient sign diagnoses the short-wave equations. An observer has access to finite wavelengths over a finite time. We evolved three discrete harmonics on each closed, everywhere-expanding example, including the scalar current, gravitational coupling, dust motion and cosmological friction. We evolved intrinsic spatial curvature with the momentum equation and reconstructed it separately from the Hamiltonian constraint. Two time integrators used different independent variables.

![Linear transfer from a common matter-era seed. Solid lines show the curved model and dashed lines its flat control at the same wavenumber. Vertical scales differ between panels.](figures/collapse-modes.png)

For the intermediate width the negative interval lasts from $a=3.29$ to $12.48$, with $a=1$ today. At $k=0.01203\ {\rm Mpc}^{-1}$ the ending charge contrast is 1,156 times its flat-control value, and the dust contrast is 1.35 times as large. Shorter waves give enormous formal linear transfer. Nonlinear dynamics would intervene for any seed that reaches unit contrast. This particular global curvature, $\Omega_K=-0.128$, lies far outside the quoted Planck comparison.

At the cold width the interval begins at $a=152.84$. Near $k=0.084\ {\rm Mpc}^{-1}$, the charge ratio at its end is **4.22** and the dust ratio is **1.0033**. A scalar gradient instability can have a small dust signature on a specified wavelength. These are forecasts in constructed backgrounds. A local positive quartic term in the dispersion, $\omega^2=-bP^2+P^4/M^2$, leaves a band $0< P< M\sqrt b$. Its fastest local growth rate is $bM/2$. At the example point, keeping that rate below $H$ requires $M/H\lesssim21.6$. Other ultraviolet completions can change this calculation.

### Matter and charge through a spherical turnaround

We evolved the signed square-root continuation in spherical symmetry with its own gravity, material flow and scalar charge. The compensated overdensity has comoving width $0.05H_*^{-1}$ in the chosen units. Its exterior scale factor labels time. Two discretizations evolve the Einstein equations independently, and the zero-width dust comparison admits a separate shell solution.

![Solid and dashed lines at left track central scalar and dust expansion. At right, positive values mean charge entered the specified moving matter shells in the intermediate-width run.](figures/collapse-sphere.png)

Starting at exterior scale factor 0.035, the intermediate run reaches zero central dust expansion at 0.6730 and zero scalar expansion at 0.6799. At 0.74 its three material spheres have gained 18.48%, 20.75% and 8.52% of their initial charge. The cold run gains less than 0.00020% in any of the three. At 1,024 cells the intermediate integrated charge budgets close within $2.4\times10^{-6}$ of the initial charges. The chosen release into the signed branch permits this inward flow. The original positive-root action stops earlier. A narrower intermediate profile lost numerical convergence before the run could establish its physical outcome. The archive retains that failure.

From $a=0.01$ to the first instability, a scalar signal in the cold model travels 29.18 comoving Mpc. A uniform-curvature core of that radius needs a central curvature contrast of $2.84\times10^{-8}$, about 0.006 of the band-limited RMS for the same window. The intermediate model needs 945 Mpc and over 300 times its reference RMS. These comparisons identify a scale for a compensated-patch calculation. They give no frequency of unstable regions.

These calculations rule out unconditional stability for this regular class. They leave open whether our environment samples the unstable states and which completion governs material collapse. The dimensional grazing condition trades $H_*$ against curvature and conserved density. It supplies no independent value for the observed acceleration. Our paper therefore retains the Octic hypothesis and records the failed stability criterion for its rival. [Covariant scalar current](https://doi.org/10.1007/JHEP11(2011)156) · [Nonlinear scalar collapse](https://doi.org/10.1103/PhysRevD.92.064005)

## Can a rolling clock live inside a bound structure?

A scalar field can reproduce an accelerating background and still fail where ordinary matter clumps. Consider a small disturbance in the square-root self-tuning rival to Octic. Its high-frequency propagation depends on the direction in which it travels. We ask which direction fails first, and then ask what a material observer could measure.

Work in the scalar's local rest frame, with a constant Planck mass, pressureless external matter and speeds in units of light speed. The original branch has positive charge $p$, positive clock variable $t$, $v=2s-4\epsilon t^2>0$ and mean expansion $h=1+2pt$, in units of the action's preferred rate $H_*$. For a unit direction $n$, let $x=n^i n^j\Sigma_{ij}$ be its projection of the trace-free expansion shear, $S_2=\Sigma_{ij}\Sigma^{ij}$, and $I_\perp$ the current perpendicular to $n$. Let $m$ be the matter rest density in units of $3M_{\rm Pl}^2H_*^2$, $u$ its dimensionless proper velocity, and $m_c=2[T-1+(2+s)\epsilon]$ for bare vacuum density $T$ in the same units. The two roots of the characteristic equation are real and distinct when its discriminant $D_n$ is positive. Direct reduction gives
$$
\frac{3v(p+\epsilon)^2}{\epsilon}D_n
=\frac{2}{3}S_2-x^2+[x-4(p+\epsilon)t]^2
+m(1+2|u|^2)+12\epsilon t(1-\epsilon t)-m_c-\frac{3v}{\epsilon}|I_\perp|^2 .
$$

The shear remainder is nonnegative in three dimensions. For $0< \epsilon t< 1$, $m\geq m_c$ therefore protects propagation along the current at any gradient magnitude. Failure in another direction requires $3v|I_\perp|^2/\epsilon>m-m_c$. An independent computation differentiated the covariant Lagrangian, built its full principal tensor and tested 240 local states of both signs. Lean checks the algebra and inequalities after the covariant reduction. [Covariant kinetic gravity braiding](https://doi.org/10.1088/1475-7516/2010/10/026)

![Propagation by direction at the first angular loss in two simulations. Zero degrees points along the local current. The radial wave still has two real characteristics.](figures/core-cone.png)

### When the first wave stops propagating

We start with a common early scalar phase and a sphere of constant positive curvature, tapered smoothly to a flat exterior. Material rest mass is fixed on each initial shell. An adjustable ring of scalar charge compensates the gravitational mass perturbation. We evolve the metric, material motion and scalar current together. The flat exterior defines the quoted scale factor, with $a=1$ today. Two algorithms evolve the same constrained initial data, one integrating the enclosed momentum condition and one evolving the free radial fields and face fluxes.

![At each width a finite core loses an angular characteristic sooner than the uniform universe. All points use a 1,024-cell momentum-constrained run.](figures/core-sizes.png)

At the reference scalar travel radius, the cold case ($\epsilon=2\times10^{-8}$, radius 29.18 Mpc) first loses angular propagation at $a=93.443$. The independent evolution gives 93.440. The density at that shell is 4.02 times $m_c$ and the smallest radial discriminant anywhere in the tested domain is 0.0131. At the intermediate width ($\epsilon=0.002$) the corresponding values are 1.6255, 1.6254, 9.59 and 0.00628. The central characteristic is still positive in both runs. Concentrating the curvature moves the first loss substantially earlier. The profile, width and initial curvature are model inputs.

Uniform and flat controls separate the physical event from clock synchronization. The uniform intermediate solution reaches its analytic onset at local scale factor 3.2930, corresponding to 3.5953 on the exterior clock. Independent phase quadrature recovers the latter value. The two schemes agree best at one or more acoustic radii. The narrowest intermediate runs have appreciable momentum residuals in the transition shell, which limits precision there. These results diagnose the two-derivative propagation equations through their first boundary.

### How unusual is the prescribed spatial pattern?

A central curvature amplitude says little about the shape around a randomly chosen point. We translate the initial areal curvature into the isotropic conformal metric, smooth it with a Gaussian and take two differences among the center and the spherical averages at one and two radii. A third window measures the relative scalar charge. We propagate the joint two-field primordial covariance through all three windows over $0.001$ to $0.084$ inverse Mpc. This uses the earlier primary-microwave-sky fit. Random locations, Gaussian perturbations and the specified bandwidth are assumptions.

![Left, the first spatial curvature difference in units of its sky RMS for the compensated reference family. Right, the necessary current at the mean present density in units of the RMS of one Cartesian current component.](figures/core-sky.png)

At one radius, the cold reference differences are 0.000924 and 0.000660 standard deviations. Requiring each difference to agree within 20 percent of its prescribed nonzero value selects two narrow intervals. Requiring the coarse charge to be within 0.1 standard deviation of zero narrows the sample again. Direct Gaussian integration gives a probability of $10^{-8.249}$ for this tube. The cold profile that reaches the original-sheet boundary today gives $10^{-3.867}$. The weaker, more tightly prescribed pattern occupies the smaller interval. Neither probability counts all possible unstable regions. At the intermediate reference width the first contrast alone is 51.55 standard deviations under this specified spectrum.

The local propagation condition also admits a coarse density–current check. At 29.18 Mpc smoothing, its present necessary current at the mean density is 66.7 component standard deviations for the cold model and 6.98 for the intermediate model. A conservative union bound permits low-density cells as well. It gives $1.5\times10^{-7}$ and $1.34\times10^{-3}$ respectively under the band-limited linear Gaussian model. Nonlinear products do not commute with smoothing. In the cold unsmoothed band the RMS lapse already exceeds twice the distance to the original-sheet boundary. A nonlinear occurrence rate requires resolved matter and scalar flow.

### What a material turnaround demands

In the cold dust limit the expanding core obeys $\dot b^2=b^2+\mu/b-K$, where $b$ is its local scale factor, $\mu$ its conserved dustlike coefficient and $K$ its curvature in $H_*^2$ units. The scalar boundary $h=1$ occurs at $b=\mu/K$, while freely falling matter is still expanding. Equalizing the bang-to-contact time with the exterior age today yields $K=0.55034955$. Integrating the ordinary dust velocity equation independently reproduces it. This is 157.6678 times the registered cold reference curvature. The three finite-width, free-evolution searches at half, one and two acoustic radii bracket 157.666 to 157.695. A monotonically decreasing curvature and a growing, single-stream dust profile enter this comparison.

Spherical momentum conservation gives a second test. On a regular scalar slice let $Y=H_*R/c$ at areal radius $R$, $\Gamma$ its outward proper radial derivative and $U$ the largest magnitude of the external dust's dimensionless proper velocity relative to the scalar inside that sphere. Let $\Phi=GM_{\rm rest}/(c^2R)$. If the material areal velocity at the boundary is zero, the original branch requires
$$
 U \ \geq\ \frac{Y(1-\sqrt{2s\epsilon})}{\Gamma+\Phi}.
$$
The integrated constraint retains radial shear and the signed matter momentum. Positivity gives an envelope on the enclosed momentum from the rest mass. This is an interior supremum; the extremum need not lie on the observed shell.

![Left, the independent exact dust threshold and the centers of finite-width numerical brackets. Right, the relative-velocity requirement as a function of material turnaround radius.](figures/core-matter.png)

Thirty nearby galaxies gave a Local Group zero-velocity radius of $0.96\pm0.03$ Mpc. With the previously calibrated $H_*=58.56$ km/s/Mpc, $\Gamma\simeq1$ and weak compactness, the cold clock requires **56.2 km/s** of relative proper velocity somewhere inside; the radius error contributes 1.8 km/s. The intermediate width gives 54.3 km/s. The observation locates a feature of the galaxy flow. Testing the clock additionally requires an independent interior constraint on its relative flow, with combined one-standard-deviation precision about 18.7 km/s for a cold null test, plus control of symmetry, multiple streams and the calibration of $H_*$. [Karachentsev et al., MNRAS](https://doi.org/10.1111/j.1365-2966.2008.14300.x)

### Can gravity reveal the scalar rest frame?

The missing velocity is between matter and a field that emits no light. In this class of actions the scalar carries energy flux in its own rest frame, while its spatial pressure there is isotropic. That distinction provides a possible gravitational measurement. An observer moving with matter would need the residual stress tensor, obtained from the Einstein tensor after subtracting independently known material sources. In a local orthonormal basis call its energy density $\rho$, outward energy flux $j$, and radial and tangential pressures $P_r,P_t$. These components include metric derivatives that galaxy velocities alone cannot determine. [The imperfect scalar fluid](https://doi.org/10.1007/JHEP11(2011)156)

A radial boost with physical speed $\beta$ has radial pressure $(P_r-2\beta j+\beta^2\rho)/(1-\beta^2)$. Equating it to $P_t$ yields
$$
(\rho+P_t)\beta^2-2j\beta+(P_r-P_t)=0 .
$$
A constant vacuum contribution cancels from every coefficient. For $A=\rho+P_t\ne0$, define $J=j/A$ and $\Pi=(P_r-P_t)/A$. Two algebraic frames can give the same stress, and the scalar dynamics may distinguish them. If $2b|J|+|\Pi|< b^2$, **every** admissible frame has $|\beta|< b$. In an exactly vacuumlike region all three coefficients vanish and the stress supplies no velocity information. Poorly determined $A$ makes the normalized test correspondingly weak.

![The combinations of normalized energy flux and pressure anisotropy that would exclude both candidate velocities above a specified bound. Right, required stress precision with simultaneous uncertainty coverage over different numbers of resolved radial bins.](figures/core-frame.png)

The determinant of the radial stress block supplies another test: $j^2-(\rho+P_t)(P_r-P_t)$ equals the squared scalar-frame energy flux. It vanishes for a single perfect residual fluid in every material frame. A positive measurement would require a different stress description. Octic's background expansion alone leaves that local stress unspecified. Independent Lorentz transformations reproduce the discriminant and both candidates. To test the cold clock, the upper bound on both velocities must hold throughout the turnaround sphere. The simultaneous forecast accounts for the measured radius uncertainty, assumes well-measured normalization and uses Gaussian marginal errors. For ten resolved bins and 99.73 percent simultaneous coverage, the one-standard-deviation targets are 0.0000108 in normalized flux and 0.00000000356 in normalized pressure difference. Spatial reconstruction also needs bounds between resolution elements, and nonspherical stresses require additional components. This is a concrete target for a gravity measurement; its feasibility in real nearby-galaxy data remains open.

### A photon through the regular sphere

For a central observer, the received photon frequency and the physical area swept out at emission are observables. We integrate the radial null geodesic to freely falling material emitters, including the Doppler factor from their motion relative to the scalar. We repeat the calculation in an exact general-relativistic dust and cosmological-constant sphere with the same initial curvature, common bang and total dustlike background coefficient. At equal measured redshift the angular-diameter distance is the areal radius at emission. Distance duality then gives the difference in distance modulus.

![Distance-modulus differences at identical redshifts. The general-relativistic comparison first matches the initial shape, then fits its radius, curvature amplitude and a common distance calibration. The two panels have different vertical scales.](figures/core-distance.png)

At the reference-radius source in the intermediate model, the fixed comparison at redshift 0.21091 gives a distance-modulus difference of $-0.000972$ magnitudes. The maximum fractional distance difference across nine sampled emitters is 0.000700. The cold reference has a maximum of about seven parts in ten million, while the corresponding zero-width gravity control on the same fine grid has a maximum residual of 0.012 parts per million. The flat controls agree with the homogeneous distance on the fine grid at roughly one part in $10^{11}$. Fitting the curvature amplitude, radius and magnitude zero point across seven redshifts gives a nominal three-standard-deviation precision requirement of 0.000601 mag per bin for the intermediate profile, for independent, equal errors. The corresponding cold requirement is below one micro-magnitude and comparable to numerical sensitivity. These are simulated emitters.

At the measured Local Group radius we also tried 28 cold growing profiles at each of three resolutions. Eleven remained regular to the present on the finest mesh. Their lowest material radial speed at 0.96 Mpc was +62.85 km/s. Every regular member of this sampled family missed the observed flow zero. A broader range of initial profiles, nonspherical infall and multistream matter can change that result.

A scalar acoustic wave, a photon and a material galaxy follow different trajectories. Their speeds coincide only under particular assumptions. A sign change in the scalar discriminant constrains the scalar's effective field equations. The photon calculation is what links a regular model to an astronomical distance. [Separate-universe conditions](https://doi.org/10.1088/1475-7516/2015/10/059) · [Separate-universe response across a sound horizon](https://doi.org/10.1103/PhysRevD.94.123502)

### How far can a signal sent today travel?

The future comoving reach of light is $\int_{t_0}^{\infty}c\,dt/a(t)$. A finite value defines an observer's event horizon. The Hubble radius $c/H$ answers another question: at what present proper distance does homogeneous recession equal light speed? In a dust universe with $a=t^{2/3}$, choose $t_0=1$ and $c=1$. A comoving galaxy at coordinate 2 initially recedes at $4/3$. Its inward photon arrives at $t=(5/3)^3$, because the comoving distance traveled equals $3(t^{1/3}-1)$. In a universe with $a=t^2$, the corresponding outbound photon travels $1-1/t$, which stays strictly below 1. Lean verifies the ray and bounds. Neither calculation requires a spatial edge. [Davis and Lineweaver](https://doi.org/10.1071/AS03040)

![The two flat models give identical past distances. Their light cones separate only after the dark component starts to dilute in one model. The constant-vacuum curve has a finite limiting reach.](figures/core-reach.png)

One can make the ambiguity exact even with present acceleration fixed. Choose two flat backgrounds with identical expansion and constant dark density throughout the past. In one, the density stays constant forever. In the other, after $\ln a=0.35$ a smooth equation of state changes from $-1$ to zero by $\ln a=1$. The first future reach is $0.95435\,c/H_*$ for the specified dust fraction. The second grows without bound. Both histories give exactly the same background distance and redshift-drift function at every past redshift. Their distinction assumes freedom in the future equation of state. A specified dynamical law can remove that freedom.

The absolute acceleration scale remains open. For a fixed observed physical dust coefficient $D=4\epsilon H_*^2 a_t^3$ and a dimensionless acoustic integral $I$, the radius $R=I/(H_*a_t)$ selects a value of $H_*$ only if an independent physical ruler identifies that particular model radius. Sending $H_*$ to $8H_*$ sends $a_t$ to $a_t/4$ and $R$ to $R/2$, while the dimensionless curvature pattern is preserved. The measured Local Group radius tests the specified clock. The action still takes its preferred rate as input.

## Can an accelerating universe hide its future?

Send a pulse towards a galaxy and wait for a reply. A telescope can show the galaxy as it once was. Whether today's pulse can reach it depends on the expansion during the rest of the journey. We construct two spatially flat universes with the same past and the same acceleration today. Both accelerate throughout their future. Only one has a finite limit to the distance the pulse can cover.

Let $x=\log(a/a_0)$ and $U=\dot a/\dot a_0$, with $a_0=1$. A radial photon advances by $(c/H_0)\,dx/U$ in comoving distance. Choose $k>0$. The expansion speeds $U_1=1+kx$ and $U_2=(1+kx/2)^2$ give the same $H_0$ and $q_0=-k$. Both have $U'>0$. In units of $c/H_0$, their photon paths are

$$
 \chi_1=\frac{\log(1+kx)}{k},\qquad
 \chi_2=\frac{x}{1+kx/2}.
$$

The first path eventually reaches every finite comoving distance. The second approaches $2/k$. Both models have infinite future proper time. For $0< k\le1$ their effective perfect fluids in flat general relativity satisfy $-1\le w< -1/3$. A finite remaining lifetime or negative kinetic energy is unnecessary for this difference.

To give the two observers an identical past, choose any shared history leading to the first expansion law at the present epoch. For $1< x< 2$ smoothly change $d\log U/dx$ in the second universe from the first law to the second. They then share the entire history through $a=e$. At the illustrative value $k=0.55$, the second photon has a maximum reach of $3.90816\,c/H_0$. A pulse addressed to a galaxy at $5\,c/H_0$ arrives in the first universe at $\log a=26.623$ and never arrives in the second. The finite value agrees in two integrations to $4\times10^{-13}\,c/H_0$. Recession faster than light and present cosmic acceleration each leave the fate of a signal undetermined. [Cosmological horizons and superluminal recession](https://doi.org/10.1071/AS03040)

![Left, comoving paths in two universes that continue accelerating. The dotted line marks the destination. Right, late and present expansion in the horizon-energy model at the same dust density and dimensionless coupling.](figures/flow-future.png)

### Can the horizon set its own energy scale?

Li proposed a homogeneous component with density $\rho_h=3d^2\bar M_{\rm Pl}^2/L^2$, where $L=a\int_t^\infty dt'/a(t')$ is the future event-horizon radius. Use units $c=1$ and start with flat dust, $d=1$ and zero independent vacuum density. Write $y=\sqrt{\Omega_h}$ and $B=\rho_{m0}/(3\bar M_{\rm Pl}^2)$. Conservation and the horizon equation give $dy/d\log a=y(1-y^2)(1+2y)/2$. Their first integral fixes the late Hubble rate up to a positive integration constant,

$$
 K=\frac{y^6(1+y)^3}{a^3(1-y)(1+2y)^8},\qquad
 H_\infty^2=\frac{6561}{16}BK .
$$

At fixed $B$, every $0< y_0< 1$ yields an early matter-dominated era and satisfies the actual photon horizon boundary condition. The integral for $\log a$ has logarithmic divergences at both $y=0$ and $y=1$. At the latter endpoint the rate tends to a positive constant, so $L/a$ vanishes. Five solutions at one dust density give $H_\infty=7.595$ to $101.556$ km/s/Mpc as the present fraction runs from 0.12 to 0.88. Ray integration from today gives the assigned horizon length to $10^{-13}$ in relative units. The early matter condition and the future null condition both leave $K$ free. Li supplied the present energy fraction when predicting an equation of state. [Li’s horizon dark energy](https://doi.org/10.1016/j.physletb.2004.10.014)

An additive vacuum energy tests a different property. Suppose a strictly positive density floor enforces $H\ge h>0$ throughout a regular, expanding, infinite future. Radial null propagation gives $L(t)\le\int_0^\infty e^{-hs}ds=1/h$. With $d\ge1$, the Friedmann equation and $\dot L=HL-1$ require

$$
 \dot L\ \ge\ \sqrt{d^2+h^2L^2}-1 .
$$

Starting at any $L_0>0$, the right-hand side stays at least $\sqrt{d^2+h^2L_0^2}-1>0$. The horizon must grow past its upper bound in finite time. Thus the critical and supercritical versions cannot absorb a positive constant offset while retaining such a future with separately nonnegative other densities. Evolving the local radius equation alone can hide this contradiction. For $0< d< 1$, a dust-free de Sitter solution with $\lambda=\rho_{\rm v}/(3\bar M_{\rm Pl}^2)>0$ has $H^2=\lambda/(1-d^2)$. It amplifies the supplied scale. The contradiction uses only the gravitational constraint, the horizon density and the null boundary. Energy exchange between nonnegative components leaves it in force. An evasion must change at least one premise, for example by cancelling the residual vacuum floor or changing the proposed infrared length. [Horizon energy with a cosmological constant](https://doi.org/10.1088/1475-7516/2015/08/012)


The discrepancy can be exponentially small. Remove dust, keep $d=1$, and choose a candidate radius $L_0$ at $a_0=1$. The local equation $\dot L=\sqrt{1+h^2 L^2}-1$ evolves a perfectly smooth geometry. Denote its true null horizon by $R_{\rm e}$. With $u=1/(hL_0)$, exact integration gives

$$
 \frac{L_0-R_{\rm e}(0)}{L_0}=
 \exp\!\left[-\frac{u\sqrt{1+u^2}+\operatorname{arsinh}(u)+u^2}{2}\right].
$$

Indeed $d(L/a)/dt=-1/a$. Integrating this identity leaves a boundary term $\lim L/a$. The logarithm of its ratio to $L_0$ is $-\int_0^u(\sqrt{1+z^2}+z)\,dz$. The deficit is strictly positive and smaller than $\exp[-1/(h^2L_0^2)]$. It escapes every finite-power expansion about zero added vacuum. At $hL_0=0.1$ the two lengths agree to ordinary floating-point precision, yet the exact relative difference is $6.47\times10^{-45}$. At $hL_0=0.6$ it is 2.60%. A direct numerical photon integral at 110-digit working precision recovers both. The local differential equation by itself can make a false solution look self-consistent.

![Left, the fractional missing boundary term against the independently added vacuum. The horizontal line marks double-precision spacing near one. Right, the candidate radius grows through the vacuum radius while its true photon horizon approaches that radius.](figures/flow-memory.png)

### A galaxy withheld from its own prediction

Nearby velocities test a different proposal, the cold rolling scalar studied in the preceding chapter. We take the 30 measured velocities from Karachentsev and collaborators and predict each along its actual line of sight. Each calculation leaves the galaxy in question out of the fit of the mass profile, intrinsic dispersion and residual solar-frame velocity. Individual distance and velocity errors enter the conditional likelihood. The $0.96$ Mpc flow zero estimated from these galaxies contributes no additional datum. [Local Group distance and velocity catalogue](https://doi.org/10.1111/j.1365-2966.2008.14300.x)

The scalar starts in a compensated sphere. Its radius, curvature, scalar charge, radial matter velocity and edge width vary. Of 226 primary initial conditions, 79 reach today on the regular sheet. The others first lose angular propagation or encounter the zero of the scalar branch variable. The competitor is an exact common-bang dust sphere with a cosmological constant, matched to the same exterior expansion. It can turn around continuously. Neither model learns its global acceleration scale in this test.

With the barycentre at 55% of the Milky Way–Andromeda distance, GR gains **5.25** total predictive log-score units, with paired standard error **3.21**. The predeclared two-error threshold is 6.43. Holding out six directional blocks gives $9.61\pm3.52$. Across the alternative barycentres, distance distributions and velocity frames, the individual-galaxy score favors GR by 4.22–9.21, with different uncertainties. The full-sample residual dispersions are 22.8 and 35.0 km/s for GR and the scalar. These are estimated predictive uncertainties from a small, clustered sample. The threshold for a robust change of interpretation is unmet.

![Left, observed velocities in the published frame divided by the geometric projection, with individual measurement errors. Curves show the fitted spherical material flow before the residual dipole. Right, changes in the leave-one-galaxy-out score with two paired standard errors.](figures/flow-catalogue.png)

### How much does the environment change the result?

We add 256 scalar initial conditions and 396 compact GR mass profiles. The joint distance-scale control gives a predictive difference of $5.05\pm3.05$ at its reference scale, $3.02\pm2.83$ at 97%, and $3.95\pm4.96$ at 103%. The prefactor here scales the tracer distances and their errors together. Withholding each galaxy still includes fitting the competing profiles and velocity zero point afresh. For the primary fit, adaptive distance integration agrees with the Gaussian quadrature to $0.00029$ log unit per galaxy. Re-evolving every primary clock selected in any fold on three other numerical grids and formulations changes its velocity by at most 0.059 km/s over 0.6–3.5 Mpc.

A second catalogue contains 66 environmental tracers. Ten names also occur in the first sample, counting aliases. We select 14 distinct tracers of M101 and NGC 4258 using the host distance, its satellite count and the separation from the local sample. Applying the frozen local profiles without any group-specific fit gives velocity root-mean-square residuals of 78.6 versus 81.0 km/s for GR and the scalar under the authors' minor-attractor conversion. Their major-attractor conversion gives 110.5 versus 114.0 km/s. These two conversions use the same photons. Scaling the core radius by the cube root of the published orbital mass ratio causes the M101 clock to lose angular propagation. The NGC 4258 clock survives. Neither conversion provides an independent choice of dark-energy mechanism. [External group catalogue](https://doi.org/10.1051/0004-6361/201731645)

![Fourteen external tracers and the two transferred local profiles. Panels use the two published mappings from line-of-sight motion to group-centric radial motion.](figures/flow-external.png)

The Local Group has a flattened environment. A tide aligned with the supergalactic pole is one nuisance in our fit. It cannot represent the full matter distribution. An observational discrimination would require treating that environment and the near-centre departure from spherical, single-stream flow in both theories. [Local Group mass reconstruction](https://doi.org/10.1038/s41550-025-02770-w)

### Which free-fall measurement cancels the unknown mass?

For a pressureless spherical shell let $m=GM(< R)$ and let $L(t)$ here denote the homogeneous acceleration per unit separation. In this section $L$ has units of inverse time squared. A freely falling accelerometer reads zero. The proper-time second derivative of the measured areal radius is $A=LR-m/R^2$. At a single epoch, $L\mapsto L+\delta$ and $m\mapsto m+\delta R^3$ leave the complete acceleration profile unchanged. One cannot extract $L$ from these accelerations without independent information about mass or time evolution.

Let $J=\dot A$, $H_i=\dot R_i/R_i$ and form $\beta_i=J_i/R_i+2H_i A_i/R_i$. For a shell carrying conserved mass, $\beta_i=3H_iL+\dot L$. Two different shell expansion rates then recover the homogeneous term even if it varies,

$$
 L=\frac{\beta_1-\beta_2}{3(H_1-H_2)} .
$$

A flux contributes $-\dot m_i/R_i^3$ and restores the ambiguity when unmeasured. Independent integrations reproduce the flux bias and the estimator. For radii of 0.96 and 2 Mpc and a rate difference of 70 km/s/Mpc, a three-epoch velocity experiment over ten years would need equal, independent single-epoch precision of $2.22\times10^{-13}$ cm/s for a three-standard-deviation test of the entire reference acceleration. This ideal forecast assumes known geometry and flux. A measured line-of-sight frequency drift also includes source and observer motion and propagation through the intervening potentials.

The more favorable observable uses two accelerations and an independent annular mass density. Multiplying $A_i$ by $R_i^2$ before differencing removes all matter interior to the inner shell. For the same geometry, density uncertainty alone must be below $4.29\times10^{-27}$ kg/m$^3$, or per-epoch velocity noise alone below 0.00143 cm/s over ten years. Both errors spend the same variance budget when they coexist. These measurements would estimate the acceleration; its microscopic value would still require a prediction.

### What can a local curvature action predict?

Take four-dimensional metric gravity with action density $f(R)$ and define $S(R)=2f(R)-Rf'(R)$. A homogeneous vacuum density supplies $S=4\rho_{\rm v}/\bar M_{\rm Pl}^2$. The standard scalar curvature mass on a constant-curvature background is $m_s^2=[f'(R)-Rf''(R)]/[3f''(R)]$. For a regular positive-curvature solution with positive tensor coupling, $f''>0$ and $m_s^2>0$, the scalar mass fixes the response to a small constant vacuum shift relative to the tensor gravitational strength. [De Sitter stability in metric gravity](https://doi.org/10.1103/PhysRevD.72.124005)

$$
 \frac{f'}{S'}=1+\frac{R}{3m_s^2}>1.
$$

There is a second obstruction. If $f(0)=0$, $f'(0)>0$ and the action is smooth, $S$ starts positive immediately to the right of flat space. At its first positive zero, $S'\le0$. A positive tensor kinetic term then forces $f''>0$, giving a nonpositive scalar mass squared. A simple first root is unstable. Later roots can be stable. The quartic $f/M^2=x+x^2+7x^3/4-3x^4/8$, $x=R/M^2$, has positive roots at 1 and 2. The former has negative mass squared. The latter has positive mass squared and responds 3.5 times as strongly as its tensor coupling would suggest.

![Left, the quartic vacuum-source function and its three roots. Right, normalized vacuum response on a stable positive-curvature branch.](figures/flow-curvature.png)

Fixing $M$ to the independently measured electron mass makes the stable root's Hubble rate $1.67\times10^{38}$ times the reference late rate. This polynomial is a constructed counterexample to an overly broad instability claim. Its coefficients have no particular origin in electron physics. For any finite action $f/M^2=x+\alpha_2 x^2+\cdots$ with higher coefficients bounded in magnitude by $C$, a positive vacuum-free root at $0< x< 1$ requires $C\ge(1-x)^2/x^2$. The quadratic drops out of the trace. At the electron scale the reference curvature gives $x=7.17\times10^{-77}$ and $C\ge1.94\times10^{152}$. Mechanisms with extra fields, an independent infrared scale or nonanalytic behavior fall outside that bound. None of these calculations derives the physical value of dark energy. [CODATA adjustment of fundamental constants](https://doi.org/10.1103/RevModPhys.97.025002)

## Can a local action give the cosmic horizon its scale?

Consider two freely falling observers whose laboratories have the same particle masses, gravitational constant, dust abundance and radiation abundance. Each sends light toward a distant galaxy. A local field in their gravity theory keeps track of the remaining conformal time available to light. Can the equations determine how far the flash will travel and how rapidly the observers' geodesics will separate? These are different predictions.

We examine the covariant horizon action of Lin, which reproduces the homogeneous equations of Li and Miao. An internal energy exchange allows a signed contribution to the Friedmann equation. The preceding positive-density obstruction therefore leaves this theory open. We take the spatial geometry to be flat, keep matter minimally coupled and use units with the speed of light equal to one. The symbol $c>0$ below is a dimensionless coupling. Define the physical radius $R=a\varphi$, the fixed external vacuum $b=\rho_{\rm v}/(3M_{\rm Pl}^2)$, and dust and radiation contributions $m=B_m/a^3$ and $r=B_r/a^4$. Here $M_{\rm Pl}$ is the reduced Planck mass. The two horizon terms obey

$$
 H^2=m+r+b+X+Y,\qquad X=\frac{c}{3R^2},\qquad
 \dot R=HR-1,\qquad \dot Y+4HY=-\frac{2X}{R}.
$$

The exchange in $\dot X=-2HX+2X/R$ cancels that in $\dot Y$. Consequently $2H^2+\dot H=2b+m/2+X$. A dust-free de Sitter fixed point has $R=1/H_\infty$ and $Y=-X/2$, giving $(1-c/6)H_\infty^2=b$. Freely falling observers in this state measure relative acceleration $H_\infty^2 D$ across a sufficiently short separation $D$. For a positive added vacuum and $0< c< 6$, the response to a shift is greater than in general relativity at the same gravitational strength. For $c=6$, a finite positive fixed point requires $b=0$. The sign of $Y$ changes the existence conditions, and the magnitude of the curvature remains to be explained. [Covariant action](https://doi.org/10.1088/1475-7516/2021/07/003) · [Published background analysis](https://doi.org/10.1103/PhysRevD.88.023503)

### Can measured matter renormalize the clock?

A vacuum shift can preserve a chosen curvature only if the horizon coefficient itself changes by $H_\infty^2\Delta c=-6\Delta b$. Treat the metric and the material clock as independent external sources. For minimally coupled matter the determinant of its quadratic field operator depends on the metric. Its derivative with respect to the clock at fixed metric vanishes. Imposing the de Sitter field equations before varying those sources would obscure this distinction.

For one real Higgs radial mode let $q=m^2$. The finite threshold derivative can be evaluated in momentum space without a regulator,

$$
 \frac{d^3 V_1}{dq^3}=\int\frac{d^4p_E}{(2\pi)^4}\frac{1}{(p_E^2+q)^3}
 =\frac{1}{32\pi^2q}.
$$

Changing $q$ from $m_h^2$ to $2m_h^2$ gives a remainder of $1.0573\times10^5$ GeV$^4$ after subtracting the Taylor polynomial through second order at $m_h^2$. This is a hypothetical mass change. The same calculation recovers a nonzero mixed clock derivative when an explicit mass–clock coupling is inserted as a control. An independent constant in the action survives all these subtractions and changes the gravitating vacuum. Minimal matter on a classical metric supplies no compensating clock coefficient even though the vacuum responds. A proposal invoking mixed gravitational loops or material-dependent particle masses would need its own matching condition and observable. [Radiative effective potential](https://doi.org/10.1103/PhysRevD.7.1888)

### Two skies with the same early abundances

On the critical branch $c=6$, take $b=0$ and set the primordial excess radiation to zero. Let $L$ denote the clock's value $\varphi$ at the radiation bang, $s=\log(L/\varphi)$, $V=L^2\sqrt{B_r}$ and $F=B_mL^3/2$. The trace equation reduces to $R_{ss}+3R_s=Fe^{-3s}$ with $R(0)=0$ and $R_s(0)=V$. This gives $R_s=(V+Fs)e^{-3s}$. Future proper time is infinite because $dt=R\,ds$ and $R$ tends to a positive constant. The null integral $\int_t^\infty dt'/a(t')$ equals $\varphi(t)$ exactly. Each member of the family has a genuine event horizon.

$$
 \frac{1}{H_\infty}=\frac{L^2\sqrt{B_r}}{3}+\frac{B_mL^3}{18}.
$$

At fixed positive abundances the right side increases continuously from zero to infinity. Every positive late expansion rate is attainable. Li and Miao had already obtained the exact scale-factor solution. Expressing its constant in terms of the radiation-bang data identifies precisely which input carries the prediction. On the same background $J=a^4(X+2Y)$ has $\dot J=2a^4X(H-1/R)>0$ after the bang, while $Y\le0$. Lin's scalar has $0< c_s^2=4(X+2Y)/(\beta X)\le4/\beta$ throughout finite time. Choosing the same $4\le\beta< 6$ for every member gives a positive scalar kinetic term, subluminal scalar characteristics, a positive tensor mass and a positive asymptotic scalar mass. The scalar sound speed tends to zero. These checks leave the nonlinear cutoff at that endpoint undetermined. [Original analytic solution, Eqs. 17–21](https://arxiv.org/html/1210.0966) · [Covariant perturbations](https://doi.org/10.1088/1475-7516/2021/07/003)

The early expansion has a measurable coefficient $K=\lim_{a\to0}(a^4H^2-B_r-B_ma)/a^2=2/L^2$. Consider two fiducial futures with $H_\infty=55$ and $60.5$ km/s/Mpc, holding $B_m/H_{100}^2=0.143$ and $B_r/H_{100}^2=4.18\times10^{-5}$ fixed, where $H_{100}=100$ km/s/Mpc. Their $K$ values differ by 6.66%. A direct measurement of $H(z=1090)$ would need 3.07 parts per million at one standard deviation for a three-standard-deviation separation with all other quantities known. Spatial curvature also contributes an $a^{-2}$ term. A realistic inference would need separate geometric and abundance information.

![Left, five numerical solutions at identical dust and radiation abundances fall on the analytic family. Right, the fractional precision needed for a direct expansion measurement to distinguish the two specified futures.](figures/local-horizon-scale.png)

### What the supernovae can distinguish

The same pair of histories cannot agree *exactly* over a varying matter era. For a flat cosmological-constant model with the same physical matter abundance, the trace equation would require $X=2(\Lambda_H-b)$ at every epoch, where $\Lambda_H$ is its constant contribution to $H^2$. A positive constant $X$ fixes $R$, whose transport equation then fixes $H$. Matter makes $H$ vary. Real distances have finite precision and integrate the expansion, so this exact distinction needs a predictive test.

We calibrated each model on the 26 published Pantheon bins at $z\le0.30$. At each value of $\Omega_{m0}$ we integrated over one common additive magnitude with a flat prior. Both models used a uniform prior $0.02\le\Omega_{m0}\le0.95$ and $B_r/B_m=1/3400$. The remaining 14 bins retained their published correlations with the calibration bins. For a given theoretical magnitude vector, the conditional mean shifts by $C_{hl}C_{ll}^{-1}$ times the training residual. The covariance is its Schur complement, augmented by the intercept uncertainty. We then mixed these predictions over the training posterior for $\Omega_{m0}$. [Pantheon measurements](https://doi.org/10.3847/1538-4357/aab9bb) · [Survey archive](https://doi.org/10.17909/T95Q4X)

The horizon model gives calibration median $\Omega_{m0}=0.212$ with central 68% interval $[0.172,0.255]$. The corresponding constant-vacuum values are $0.341$ and $[0.291,0.392]$. The validation log predictive densities are 29.099 and 29.429, respectively. The difference of $-0.330$ amounts to a predictive-density ratio of 0.72. Doubling or halving the assumed relative radiation density changes the difference by less than 0.001. An independent conformal-time integration at five matter fractions agrees with the analytic distances to $8.1\times10^{-12}$ in relative terms. The binned legacy survey had already been used elsewhere in this project. This registered internal split measures extrapolation within that release.

![Left, the higher-redshift bins and their conditional marginal predictive errors, relative to the constant-vacuum prediction. The likelihood uses the full covariance. Right, central calibration intervals for the matter fraction.](figures/local-horizon-distance.png)

### Why the suppressed branch oscillates

A negative bare vacuum permits $c>6$. Its de Sitter susceptibility relative to general relativity is $\sigma=(1-c/6)^{-1}$. Suppression, $|\sigma|< 1$, requires $c>12$. To see the dynamical consequence, set $R_*=H_\infty^{-1}$, $x=R/R_*-1$ and $k=2-c/3$. In the dust-free limit the exact equation is $x_{ss}+3x_s=kx(2+3x+x^2)$. It has an oscillatory approach to the fixed point whenever $c>75/8$. Throughout the nonoscillatory negative-vacuum interval $|\sigma|\ge16/9$.

The oscillations of arbitrarily small perturbations survive the nonlinear terms. Write $\omega^2=2c/3-25/4$, $v=(x_s+3x/2)/\omega$ and $r_*^2=x^2+v^2$. In this plane the nonlinear part is a vertical force $N=kx^2(3+x)/\omega$. For $r_*\le1$, $|N|\le4|k|r_*^2/\omega$. Choose a smaller disk where $|N|\le\min(3/4,\omega/2)r_*$. Then the radial logarithmic derivative lies between $-9/4$ and $-3/4$, and the angular derivative is at most $-\omega/2$. A nonzero orbit stays inside, exists for all future $s$ and crosses $x=0$ repeatedly with alternating velocity $y=x_s$. Its proper time diverges and its local clock approaches the true null horizon.

At each crossing the *exact* scalar characteristic is $\beta c_s^2=8y+4y^2$. Infinitesimal homogeneous disturbances therefore produce intervals with a negative squared sound speed in the three-polarization, two-derivative action. Across 28 integrations spanning both damping regimes and two initial amplitudes, 80 crossings verify the sign and the signed-fluid stress. This is a loss of strict scalar gradient stability for an open set around the vacuum equilibrium. A physical growth time depends on the allowed wavelengths and on higher derivative and gravitational terms. Removing the scalar by additional Hamiltonian constraints is another published possibility and retains the same background scale equation. [Structure formation and the constrained alternative](https://doi.org/10.1088/1361-6382/ac902e)

![Left, the negative-vacuum response as a function of coupling. Shading marks the oscillatory regime. Right, the gradient changes sign along a small nonlinear perturbation with c equal to 18.](figures/local-horizon-focus.png)

### A material symmetry that removes tensor shear

An independently specified energy difference makes the screening requirement concrete. Set the Standard Model tree-level Higgs potential to zero at its symmetric point. With $m_h=125.11$ GeV and $v=(\sqrt{2}G_F)^{-1/2}$, the broken minimum is lower by $m_h^2v^2/8=1.1861\times10^8\,{\rm GeV}^4$. This difference leaves the additive gravitational counterterm undetermined. If it were the entire external vacuum, fitting $H_\infty=55$ km/s/Mpc would require $c=2.91\times10^{55}$. The fit makes explicit the dimensionless number the model would have to derive. [ATLAS mass measurement](https://pubmed.ncbi.nlm.nih.gov/38181336/) · [Muon lifetime and Fermi constant](https://doi.org/10.1103/PhysRevLett.106.041803)

Lin's tensor has $m_T^2=(4c-\beta)/(6R_*^2)$ on this branch. At $\beta=5$ it gives $5.16\times10^{-6}$ eV. GWTC-3 sets a 90% upper bound of $2.42\times10^{-23}$ eV for a constant positive propagation mass. If this state describes the observed propagation paths and that dispersion law applies, $0\le4-\beta/c\le8.78\times10^{-35}$. The catalogue cannot constrain a mass that turns on only in our future. [GWTC-3 propagation test](https://doi.org/10.1103/PhysRevD.112.084080)

There is a way to enforce vanishing tensor shear exactly. In the action replace Lin's spatial trace by $3(\det Z^{IJ})^{1/3}$ in both the potential and the multiplier constraint, and omit its independent traceless operator. The resulting hypothesis has internal volume-preserving symmetry. It retains the same isotropic action, while a traceless metric deformation leaves its tensor potential unchanged at every order. In an oriented material chart let $u=-(\partial\varphi)^2>0$ and let $j$ be the positive four-label Jacobian divided by $\sqrt{-g}$, normalized so $F=(j^2/u)^{1/3}$. The constraint $F=u$ implies $j=u^2$. The spatial-label equation makes the momentum conjugate to $j$ a function of $\varphi$ alone. Subtracting that momentum times $j$ is a boundary term on the chosen branch. The scalar action becomes $P=A(\varphi)u^2-C(\varphi)u$, with $C=cM_{\rm Pl}^2/\varphi^2$. Its kinetic coefficient is $3P_u+2C$, and its enthalpy is $2uP_u$. The kinetic coefficient remains positive near de Sitter while the enthalpy changes sign along the oscillations. Numerical differentiation of the unreduced constrained action recovers this scalar result independently. [Volume-preserving material fields](https://doi.org/10.1103/PhysRevD.85.085029) · [Scalar characteristics](https://doi.org/10.1016/S0370-2693(99)00602-4)

![Left, the tensor mass of the trace action near its cancellation on the electroweak benchmark. Right, scalar propagation in the determinant action as the horizon velocity reverses.](figures/local-horizon-material.png)

### What a fourteen-centimetre wavelength would measure

On the exact de Sitter solution define $\sigma=R_*\log(\varphi/\varphi_*)$ and $U=-(\partial\sigma)^2$. The material scalar reduces to $P=cM_{\rm Pl}^2[(U-1)^2-1]/(2R_*^2)$. The Goldstone kinetic coefficient is $\mathcal M^4=4cM_{\rm Pl}^2/R_*^2$. With the Higgs shift and the fitted benchmark it gives $\mathcal M=175.51$ GeV. A spatial derivative term $-3\bar M^2(K_{ij}K^{ij}-K^2/3)/4$, built from the clock foliation, vanishes on the isotropic background. Its leading scalar term is $-\bar M^2(\nabla^2\pi)^2/2$ in local physical coordinates. Here $\bar M$ is an independent coefficient.

In the leading ghost-condensate gravitational action the critical wavenumber is $k_J=\mathcal M^2/(\sqrt{2}M_{\rm Pl})$, and the fastest flat-space growth rate is $\Gamma=\bar M\mathcal M^2/(4M_{\rm Pl}^2)$. The full Jeans wavelength $2\pi/k_J$ is 13.86 cm; $1/k_J$ is 2.21 cm. For $\bar M=\mathcal M$ the nominal growth time is 33.42 days. Its predicted linear amplification would leave the perturbative regime for ordinary seeds. The result assumes the leading action remains applicable at these momenta. [Ghost-condensate gravitational response, Eqs. 7.7–7.11 and 8.23](https://doi.org/10.1088/1126-6708/2004/05/074)

The finite-time test follows a freely evolving metric potential through the entire redshifting band. With $x=k/(a k_J)$, $g=\Gamma/H_\infty$ and $v=a\Phi$, its equation is $v_{xx}=4g^2(1-x^2)v$, with $v(1)=1$ and $v_x(1)=0$. These data select the ordinary decaying metric mode at entry. The positive Green kernel gives $1+g^2\le v(0)\le e^{g^2}$. Direct integration and a separate power series agree to $8\times10^{-13}$ relatively. A ten percent excess in the rescaled potential corresponds to $g=0.313314$ or $\bar M=0.2830$ eV for this example. This is a source-free transfer and the initial curvature was supplied.

Could a moving mass reveal that scale today? We propagated the difference between two equal Gaussian sources with a common prior history. Their centres depart smoothly on opposite sides of a 10 cm separation with a 1.5 cm excursion and an hourly period. The combined source and detector width is 3 cm. The Newtonian reference is the static acceleration for their central separation. At the ten percent cosmological transfer coefficient, the one-day differential correction is $-5.09\times10^{-28}$ of that reference. Even arbitrary source paths obey $|\Delta a|/a_N\le3.61\times10^{-26}$ in this preparation. A three-standard-deviation detection of the specified signal would require fractional standard error below $1.70\times10^{-28}$. Independent Fourier and real-space calculations agree after dividing out the small response time factor. This forecast concerns the change induced by moving the laboratory source. A pre-existing environmental field would require its own causal history.

![Left, the late metric transfer for the specified de Sitter mode. Right, the general finite-time bound and the response for the preregistered one-day mass trajectories.](figures/local-horizon-force.png)

The supernovae leave both distance histories viable in this comparison. The action predicts a relation between an early expansion coefficient, a late geodesic acceleration and, once a higher-derivative coefficient is specified, a wavelength and response time. Predicting one absolute acceleration across independently shifted matter vacua still requires microscopic information that none of these relations supplies.

## Can a rapidly oscillating horizon hide a constant vacuum energy?

A constant term in the matter action changes the gravitational constraint even when the theory propagates only the two tensor polarizations. This distinction matters for the horizon hypothesis. Suppressing the response to a large negative vacuum energy requires a large dimensionless coupling. The corresponding homogeneous radius then oscillates rapidly. A supernova measures an integrated light path. Can rapid motion of the radius leave a large imprint on that path while space continues to expand?

We test two distinct regimes of the horizon action. At the critical coupling, we compute the information about gravity available from galaxy clustering and microwave lensing. On the negative-vacuum branch, we bound the largest distance excursion that a completed oscillation can produce. The latter bound applies at finite amplitude and includes conserved pressureless matter. Both tests concern a rival to the Octic hypothesis.

### A spatial constraint and the homogeneous mode

Ganz and Lin set the intrinsic curvature of a spatial slice to zero with an auxiliary constraint. In a Cartesian orthonormal frame its Fourier tensor is $P_{ij}=k^2\delta_{ij}-k_i k_j$. Its DeWitt contraction vanishes, $P_{ij}P_{ij}-(\mathrm{tr}\,P)^2/2=0$. At nonzero isotropic background momentum $p$, a scalar minor of the four-constraint bracket matrix has determinant $q^4$, with $q=4pk^2/M_P^2$ in our normalization. This minor loses rank at zero wavenumber. The study concerns this minor and the explicit homogeneous equations. A count of the nonlinear constraints would require all the remaining brackets. [Ganz and Lin, *Classical and Quantum Gravity* (2022)](https://doi.org/10.1088/1361-6382/ac902e)

For independent smooth smearings $u,n,m$, let $C[u]$ be the integrated spatial-curvature constraint, $T[n]$ the ADM kinetic term, and $V[m]$ a uniform vacuum density $\rho$ integrated against the volume element and $m$. On closed slices the nested bracket is

$$
\{\{C[u],T[n]\},V[m]\}
=\frac{\rho}{M_P^2}\int nm\sqrt{h}\,\left(\frac{u\,{}^{(3)}R}{2}-2\Delta u\right)d^3x .
$$

A conformal metric perturbation on a periodic curved slice reproduces the bracket to $3\times10^{-12}$ on the two finest grids. On a flat slice the integrated Laplacian vanishes for uniform $nm$, while nonuniform smearings give a nonzero result. The lapse equation still contains the vacuum density. At a de Sitter fixed point it reads $(1-c/6)H_*^2=b$, where $b=\rho_{\rm ext}/(3M_P^2)$. At $c=6$ a finite positive fixed point requires $b=0$, and the equation then leaves $H_*$ free. Removing the scalar therefore leaves the scale-selection problem open.

### When lensing and matter motion compensate

For subhorizon modes in the spatially constrained model the matter and lensing responses obey $\mu=1+d\ln H/d\ln a+3\Omega_m(a)/2+2\Omega_r(a)$ and $\Sigma=(1+\mu)/2$. Here $\mu$ multiplies the density source for peculiar acceleration, while $\Sigma$ multiplies the source for light deflection. In the thin-shell limit the measured ratio is $E_G=\Omega_{m0}\Sigma/f$, with $f=d\ln D/d\ln a$ and $D$ the linear growth amplitude.

At the median supernova calibration, the model gives $\mu=0.740$ at $z=0.555$. Suppressing matter growth reduces the denominator of $E_G$ as well as its numerator. The survey-window medians come out to **0.346** for the constrained model and **0.345** for its freely propagating parent. Constant vacuum gives **0.412** with its own calibration. The original ACT and BOSS analysis reports $0.31^{+0.06}_{-0.05}$ at this redshift and $0.49^{+0.14}_{-0.11}$ in its lower-redshift sample. [Wenzl et al., *Physical Review D* (2025)](https://doi.org/10.1103/PhysRevD.111.043535)

![ACT measurement densities from the authors' vector figure, with 16th to 84th percentiles of the predicted survey ratios above them. Blue denotes constant vacuum and red the constrained horizon. Each panel is a separate measurement.](figures/constrained-lensing.png)

*Figure 1. The shaded distribution comes from the ACT and BOSS analysis. Bars give the 16th and 84th percentiles propagated from the supernova calibration. Each population uses its own covariance.*

We reconstructed four public DR12v5 galaxy redshift distributions, applied the published large-scale angular cuts and evaluated the prediction over each retained band. A model-weighted density comparison favors the horizon over constant vacuum by a factor of 3.36 in CMASS and 0.77 in LOWZ. The shaded curves and horizontal model intervals in the figure show where this preference arises. The populations share a sky and a lensing map. Underlying joint likelihoods, signed band windows and a consistent redshift-space-distortion and magnification reanalysis would be needed to combine the two ratios as evidence. Agreement of the effective-redshift calculation with the survey's fiducial values, 0.452 and 0.401, tests the normalization. [SDSS catalog construction](https://doi.org/10.1093/mnras/stv2382)

### What an independent matter measurement can buy

The same 26 low-redshift Pantheon calibration bins give median matter fractions 0.212 for the critical horizon and 0.341 for constant vacuum. Each calibration admits a range of densities. Under equal model odds and the shared prior in matter fraction, an exact independent measurement of the true fraction identifies the correct model **91.51%** of the time on average. Even at zero measurement noise only about seven cases in ten yield odds of ten to one for the correct model. These numbers follow from overlap of the two parameter distributions.

![Expected accuracy and ten-to-one decisions versus absolute standard error in an independent unbiased Gaussian measurement of the matter fraction. The dotted lines intersect at 90 percent accuracy. The forecast conditions on the two models and the supernova calibration.](figures/constrained-matter.png)

*Figure 2. The optimal decision rule uses equal model priors. The stricter decision curve requires ten-to-one odds in the correct direction.*

To reach 90% average accuracy requires an absolute standard error of **0.01815** or smaller. The threshold for median odds of ten to one in both directions is **0.03554**. Eliminating the common magnitude intercept by differencing all bins against one reference reproduces its analytic marginalization. Independent draws check the noise convolution. An inference of the matter fraction that assumes one candidate's growth law would require its own forward model before this forecast could be used.

### An amplitude bound from sustained expansion

Let $r=R/R_*$, $R_*=1/H_*$, $v=dr/ds$ and $dt=R\,ds$, using units in which light speed is one. Define $A=c/3-2=-2b/H_*^2>0$, and let $d=\rho_m/(3M_P^2H_*^2)$ denote the dimensionless dust density. The radial equation and the local expansion condition are

$$
r''+3r'+Ar(r^2-1)=d r^3/2,\qquad H=(1+v/r)/R .
$$

The damped proper angular frequency squared is $4|b|-9H_*^2/4$. A negative tree-level electroweak vacuum shift and the **supplied** rate $55$ km/s/Mpc give 1.249 GHz and $c=2.91\times10^{55}$. The homogeneous mode has free amplitude. The effective theory retains a free vacuum counterterm.

For a descending stroke, let $r_p$ be its maximum above unity and $r_n$ its minimum below unity. Suppose expansion persists and $0\le d\le M$ throughout. Set $E=v^2/2+A(r^2-1)^2/4$. On the descent $E'\le0$, while $[E-3r^2/2-Mr^4/8]'\ge0$. At the crossing of $r=1$, positive expansion bounds the downward speed by unity. With $w=r_p^2-1$ and $h=1-r_n^2$ this gives

$$
A w^2/4\le 1/2+3w/2+M(2w+w^2)/8,\qquad A h^2/4\le 1/2 .
$$

Lean checks the derivative identities, interval monotonicity and endpoint bounds. Two ODE solvers locate the same turning points across 16 trajectories, including controls with contraction. Radiation drops out of the trace equation and can still influence the initial data.

### What the supernova distances require

A radial photon in the flat model has comoving distance $\chi(z)=(1+z)R(z)-R(0)$ when $a_0=1$. This endpoint identity makes the limit on radius variation directly observable, even when the instantaneous expansion rate varies rapidly. For each supernova bin we subtract $5\log_{10}[(1+z_{\rm hel})z_{\rm cmb}]$ from the apparent magnitude. The difference between the mean residuals in two intervals eliminates the absolute magnitude and the overall distance scale. The visible error bars propagate the common reference magnitude in the plot. The contrast uses every covariance entry. The intervals and weights were fixed before computing it. The project has used this Pantheon sample previously. [Pantheon analysis](https://doi.org/10.3847/1538-4357/aab9bb)

Nine low-redshift and four high-redshift bins give **0.48055 ± 0.04478 mag** with the full covariance. The lower three-standard-deviation contrast is 0.34620 mag. With one shared observer radius, some endpoint must depart from equilibrium by **2.149%** or more. Independent observer endpoints weaken the bound to 1.692%. A separate optimization and 200,000 covariance draws check the result.

![Left, distance residuals after subtracting the mean of the high-redshift group. Highlighted bins enter the contrast. Right, amplitude bounds for four dust ceilings. The vertical line shows the minimum excursion allowed by the common-observer contrast at three standard deviations.](figures/constrained-ringing.png)

*Figure 3. The left panel includes the uncertainty of the shared high-redshift magnitude reference. The colored groups enter the contrast. The dotted line at right is the minimum excursion allowed by the distance data.*

If the source and observer radii lie within the extrema of expanding completed descents, a dust ceiling $M=100$ requires $c\le 1.066\times10^4$. The electroweak benchmark then permits only $2.27\times10^{-28}$ fractional excursion. Even $M=1000$ gives $c\le7.42\times10^4$. The ceiling must hold along each associated stroke. Sustained oscillations in this regime cannot produce the measured distance shape. A first transient, contraction or other geometry can evade the bound. The Octic and positive-vacuum hypotheses remain open.

## Can the first excursion of a cosmic horizon evade the distance test?

The previous chapter bounded an oscillation that had already turned around. A universe observed on its first excursion need never have made that turn. Here we remove the requirement by following a single photon back from the observer. For the tested negative-vacuum horizon action, even this initial transient has an optical signature. A source-level Pantheon comparison excludes it throughout a range of negative vacuum amplitudes and for all positive couplings, subject to flat homogeneous expansion, nonnegative dust, a common supernova luminosity scale, and a weak absolute foreground-distance bound.

### An exact optical distinction

Let $a$ be the scale factor, normalized to unity today, and $\chi$ the flat comoving distance along the past light ray. The auxiliary horizon length is $R_0+\chi$, where $R_0>0$ is free. Write $b=\rho_\mathrm{ext}/(3M_P^2)< 0$, $\gamma=c/3$ and $B_m=\rho_{m0}/(3M_P^2)$. Setting $q=a(1+\chi/R_0)$ in the homogeneous equations gives an optical acceleration equation,

$$
\frac{d^2 a}{d\chi^2}=\frac{B_m}{2}-2|b|a^3+\frac{\gamma a}{(\chi+R_0)^2}.
$$

A flat reference universe with radiation $B$, pressureless matter $M$ and positive vacuum $L$ instead has $(da/d\chi)^2=B+Ma+La^4$. Exact agreement over an open redshift interval would require $(\chi+R_0)^{-2}=p/a+h a^2$, where $p=(M-B_m)/(2\gamma)$ and $h=2(L+|b|)/\gamma>0$. Differentiate and square. Both sides are then polynomials in $a$. Comparing coefficients gives a short sequence of constraints. The term of degree six forces $B=0$, the term of degree ten gives $L=h$, and degrees seven and four give $M=4p$ and $27h p^2=0$. Only the matter-free de Sitter curve remains. This result permits different dust normalizations and a constant rescaling of the reference distance. It concerns exact optical degeneracy and makes no assumption about how densely a survey samples the curve.

### A finite precision experiment

For a monotone scale factor on an interval of physical comoving width $W$, average its curvature against $k(t)=t^2(1-t)^2$, $0\le t\le1$. Integration by parts bounds the absolute mean by $(10/\sqrt3)\Delta a/W^2$. The two numerical facts entering this bound are $\int k=1/30$ and $\max|k'|=1/(3\sqrt3)$. We take $W=10^8$ metres. On each side of an interior source the bound supplies a point where the vacuum and horizon terms almost balance. Monotonicity then bounds the source distance against one common convex curve. The observer supplies the one-sided boundary condition, including during the first excursion. An absolute distance determines whether these intervals fit on the observed light cone.

At the benchmark $|b|=6.6684\times10^{-12}$ eV$^2$, $c=2.9068\times10^{55}$. We supply the asymptotic rate of 55 km s$^{-1}$ Mpc$^{-1}$ to set the coupling. The analysis reconstructs the measured distance shape with one common magnitude intercept. Under a Gaussian model for the 40 published binned magnitudes and their covariance, the low-minus-high shape contrast is $0.28976\pm0.02978$ mag. Its minimum over the simultaneous 99% region is $0.05212$ mag. The highest test bin can approach the outer boundary in that region. A joint comparison using the earlier high bin and a second distance difference covers that remaining possibility.

A separate reduction uses individual supernovae directly. There are 301 objects in the low group, 41 in the high group, and 13 in each of two redshift groups beyond them. If every high source has room for the curvature window, the model bounds the first contrast. If even one lacks room, monotonicity bounds the second contrast, because every source in the two outer groups lies beyond that high source. The two alternatives exhaust the possible placements of the early boundary.

![Two contrasts from individual Pantheon observations with their joint confidence ellipse and the two half-planes available to the first-excursion model.](figures/optical-horizon.png)

*Figure 1. The ellipse uses the full statistical and systematic covariance projected onto the two contrasts. The model occupies the shaded union to the left of the vertical line or below the horizontal line. The boundaries use a one-parsec lower bound on the distance to a foreground object. Their offsets from zero are below the line width.*

The measured contrasts are $0.32188\pm0.03464$ and $0.43133\pm0.08405$ mag. At a foreground floor of one parsec the two model caps are $7.04\times10^{-6}$ and $7.04\times10^{-9}$ mag, respectively. The nearest model half-plane is at squared Mahalanobis distance 26.33, compared with 9.21 at the boundary of the two-dimensional 99% Gaussian region. A foreground lower bound exceeding $9.53\times10^{11}$ m, about 6.4 astronomical units, suffices for this comparison. GW170817 is an external example, with a luminosity distance of tens of megaparsecs at a much smaller recession redshift, conditional on the propagation and host-velocity assumptions of the standard-siren analysis. We use one parsec as a conservative physical floor; we do not combine the siren posterior and Pantheon in a joint fit. [Abbott et al., *Nature* (2017)](https://doi.org/10.1038/nature24471)

### Can the horizon coupling rescue the model?

The preceding test chose the horizon coupling by supplying an asymptotic expansion rate. We can remove this choice. The same pair of supernovae measures both the slope of the distance curve and the distance available for that slope. A very large coupling steepens the predicted curve until the high-redshift source would have to lie beyond its own measured distance.

Write $L_*=\sqrt{\gamma/(2|b|)}$ in natural units. Let $z_l< z_h$ be an interior pair, $D$ a foreground lower bound and $W$ the curvature-window width. At a low source the allowed radial error is $W+eL_*$, with dimensionless $e$ determined by the vacuum amplitude and $W$. The high source supplies a lower bound on its radius. Subtracting cancels the unknown observer radius. The common convex curve has slope at least $L_*/\sqrt{1+\lambda}$, where $\lambda$ is the dimensionless curvature tolerance. Thus

$$
L_*\left(\frac{z_h-z_l}{\sqrt{1+\lambda}}-e\right)
\leq \chi_h-\chi_l+2W .
$$

When the coefficient on the left is positive, the measured distance bounds the unknown coupling from above. Substitution in the distance-shape inequality eliminates it. If a high source is too close to the outer boundary, the outer-minus-guard constraint already applies for every positive coupling.

For the same electroweak vacuum and $W=10^8$ m, the upper bound on the first contrast is now $5.40\times10^{-8}$ mag for every positive coupling. The simultaneous lower bound from the data is $0.21675$ mag. The other branch of the test has a cap of $7.04\times10^{-9}$ mag and an observed simultaneous lower bound of $0.17625$ mag. Neither choice of initial phase nor of coupling reconciles these bounds under the stated assumptions.

Varying the external vacuum magnitude gives a further test. We fixed $W=D/1000$ and $D=1$ pc before evaluating this extension. The error decreases monotonically as $|b|$ increases. The two contrasts exclude the entire positive-coupling family whenever $|b|$ exceeds $1.3484\times10^{-36}$ eV$^2$, with $b=\rho_{\rm ext}/(3M_P^2)$ and $M_P$ the reduced Planck mass. An independent 70-decimal inversion agrees with the direct threshold calculation. This is a sufficient exclusion threshold. Smaller amplitudes require a different test. Time-stamped analysis protocol (private record monorepo#5333 comment 7252877003)

### What changes in the paper

Pantheon alone admits a mathematical relaxation with an implausibly small absolute scale. All 37 registered four-bin window inequalities accept one common set of parameters with a distance unit of $1.68\times10^{-8}$ m. Two explicit finite-parameter trajectory searches give $\chi^2=72.75$ and $79.52$, compared with $39.30$ for the fitted flat matter-plus-vacuum control. The conditional exclusion comes from the inequality covering all monotone trajectories, independently of whether the searches found a global optimum.

The free-coupling optical bound closes the initially uncompleted excursion above the sufficient negative-vacuum threshold in a flat homogeneous model with conserved dust and ordinary photon propagation. The individual analysis quantifies sensitivity to the published redshift compression, using the same underlying sky sample. The guard comparison was devised after prior Pantheon work. Independent observers can freeze these selections and use a different calibrated supernova release. The initial benchmark used a supplied asymptotic rate. The final exclusion removes it. Predicting the observed acceleration remains open. The Octic hypothesis requires its own scale-setting mechanism and explanatory test. [Scolnic et al., *Astrophysical Journal* (2018)](https://doi.org/10.3847/1538-4357/aab9bb)

## Can a cosmic horizon hide an additive vacuum shift?

Imagine two laboratories in free fall. Each measures the expansion of a small cloud of test bodies and the relative acceleration of its members. Give the two universes identical dust, spatial curvature and gravity, but add a constant vacuum energy to one. Can different initial horizon lengths make their entire expansion histories coincide? The Li–Miao horizon action admits equal readings in the two laboratories at a single instant. Its differential equation forbids exact agreement on any open interval. The distinction survives arbitrary spatial curvature.

### Two laboratories, one instant

Use units in which light travels one unit of distance per unit time. Normalize the present scale factor to unity and let $\chi$ increase along a radial light ray into the past. The auxiliary comoving horizon length is $\chi+R$ with $R>0$. Write $m=\rho_{m0}/(3M_P^2)$ for the conserved dust coefficient, $k$ for spatial curvature, $b=\rho_{\rm ext}/(3M_P^2)$ for the additive vacuum, and $\gamma=c/3>0$ for the horizon coupling. The curved Friedmann and pressure equations give

$$
a''(\chi)=\frac m2+2ba^3-ka+\frac{\gamma a}{(\chi+R)^2}.
$$

An independent differentiation of the Friedmann constraint gives the same sign for $k$. Ordinary radiation and the auxiliary radiation term cancel from the differential equation. Both can enter through the initial conditions. The observed transverse comoving distance also depends on curvature, $D_M=S_k(\chi)$, with $S_k''=-kS_k$, $S_k(0)=0$ and $S_k'(0)=1$. [Background equations](https://doi.org/10.1103/PhysRevD.88.023503)

For a concrete example set $m=1$, $k=1/12$, $\gamma=1$, $a(0)=1$, and $a'(0)=-1/2$ in dimensionless units. Give the first laboratory $(b,R)=(-1/2,1)$ and the second $(-1/8,2)$. Both infer $H=1/2$ and $\ddot a/a=1/6$. Two nearby freely falling particles therefore have the same instantaneous relative acceleration per unit physical separation. Yet the third radial derivatives are $-23/24$ and $1/24$. By $\chi=0.4$ the scale factors are 0.82731 and 0.83375. These numbers describe an exactly specified thought experiment. A real comparison would need a calibrated redshift and distance baseline.

### An exact obstruction

Consider two positive twice-differentiable solutions with identical radial histories over an open interval. Allow a separate positive coupling $\gamma_i$ in each universe. Put $u_i=\chi+R_i$ and assume $b_1\ne b_2$. Subtracting the optical equations fixes the whole function $f=a^2$,

$$
f=\frac{\gamma_2 u_1^2-\gamma_1 u_2^2}
        {2(b_1-b_2)u_1^2u_2^2}.
$$

If $R_1\ne R_2$, the numerator has a simple zero strictly between the two poles. At this zero its slope is $2\sqrt{\gamma_1\gamma_2}(R_1-R_2)$. The differential equation supplies a second condition,

$$
 2ff''-(f')^2+4kf^2-8b_1f^3-4\gamma_1 f^2/u_1^2
   =2m f^{3/2}.
$$

Square this necessary identity and clear the denominators. The resulting polynomial vanishes on an open interval, hence identically. At the simple zero its left side is proportional to $(f')^4>0$ and its right side vanishes. Only the polynomial is evaluated there. The argument requires no continuation of a physical scale factor past the observer or through a singularity.

Thus $R_1=R_2=R$. Subtraction now forces $a(\chi)(\chi+R)=A$ for a positive constant $A$. Substitution back into the optical equation gives a cubic identity in $\chi+R$. Its coefficients require

$$
 m=k=0,\qquad a(\chi)=\frac{A}{\chi+R},\qquad
 \gamma_i=2-2b_iA^2.
$$

Direct substitution realizes this exceptional de Sitter profile whenever both couplings are positive. If gravity is held fixed, equality of the couplings forces equality of the vacua. If gravity is retuned, the common expansion rate $H=1/A$ is supplied by the choice of $A$. This is the precise point at which an independent scale-setting law would have to enter. The result concerns the homogeneous horizon action. It imposes no constraint on the Octic hypothesis or on other theories of gravity.

### The first local reading that has to disagree

Two laboratories can compare time derivatives before reconstructing an entire light cone. Define the deceleration $q=-\ddot a/(aH^2)$, the jerk $j=a^{(3)}/(aH^3)$, and the snap $s=a^{(4)}/(aH^4)$, all in the proper time of comoving freely falling observers. Give the two universes the same $a,H,q,j$, keep the same positive coupling, and allow different horizon radii. The following result specifies what the next clock reading can reveal.

Let $x$ and $y$ be the local inverse comoving horizon lengths of the two universes. Equality of acceleration forces $2(b_1-b_2)a^2=-\gamma(x^2-y^2)$. For distinct vacua the inverse lengths must therefore differ. Matching the jerk forces $aH=(x^2+xy+y^2)/(x+y)$. Differentiating once more gives an observable difference which is independent of dust and of the common spatial curvature,

$$
s_1-s_2=-4\,\frac{b_1-b_2}{H^2}(q-q_*),\qquad
q_*=-1+3\left(\frac{xy}{x^2+xy+y^2}\right)^2 .
$$

Since $x,y>0$ and $x\ne y$, the fraction lies strictly between zero and $1/3$. Exact agreement through snap is possible only if $-1< q< -2/3$. A positive-dust control realizes $q=-37/49$ with two different negative vacua. Both universes have identical radial derivatives through fourth order at that event. The interval theorem guarantees they diverge somewhere else.

Outside that band the formula yields a precision target. For an illustrative $q=-0.55$ and $|b_1-b_2|/H^2=0.01$, exact matching through jerk forces the dimensionless snaps to differ by more than $7/1500$, about 0.00467. A single Gaussian measurement with all lower derivatives and both predictions fixed would need a standard deviation below 0.00156 for a three-standard-deviation separation. Neither design input is estimated here. A real test requires the joint errors of expansion, deceleration, jerk and snap, together with an independent normalization for the proposed vacuum shift. The result identifies which measurement to attempt and when it can fail.

![The left panel follows two expanding universes after matching their instantaneous expansion and tidal acceleration. The right panel gives the transverse-to-radial distance ratio in closed geometry, with the two survey thresholds.](figures/curved-optics.png)

*The left panel shows the actual difference of the two integrated scale factors and its leading Taylor term. The radial coordinate there is dimensionless. The right panel shows a geometric ratio at the maximum survey redshift. Each marked point is a sufficient sensitivity boundary for the large negative-vacuum benchmark.*

### How much of the difference can a survey resolve?

Exact inequivalence supplies no minimum measurable signal. To test a finite-sized shift we revisit the negative electroweak benchmark, $|b|=6.6684\times10^{-12}$ eV$^2$. Put $\delta=\sqrt{|k|}\,\chi_{\max}$. A change of curvature affects both the differential equation above and the transverse distance in the supernova magnitude. We allow both signs up to $\delta=\pi/2$, the equator of the closed geometry. We keep monotone expansion, nonnegative dust, standard photon propagation, one common luminosity intercept per catalogue, the published Gaussian covariance and a one-parsec lower bound on the radial distance to the foreground.

The two contrasts from the preceding chapter answer different questions. The first, $T$, compares $D_M/z$ in the low and high groups. The second, $G$, asks whether the outer group lies far enough beyond its nearer comparison group to allow the high sources' radial windows to fit. Both use differences of $5\log_{10}$ distances, in magnitudes. At each source $D_M$ is proportional to $d_L/(1+z_{\rm hel})$. The optical bound uses the expansion redshift of that source. For Pantheon the joint 99% region excludes the benchmark for every positive coupling in open geometry through $\delta=\pi/2$, and in closed geometry for $\delta< 0.82996$ (rounded). At $\delta\le0.1$, a sufficient two-sign exclusion is $|b|>3.381\times10^{-37}$ eV$^2$. A smaller shift or a larger curvature can pass these necessary inequalities. Its full trajectory would still need to fit the data. [Pantheon](https://doi.org/10.3847/1538-4357/aab9bb)

A second test uses the original DES five-year release. Matching against sky positions for all 1,048 Pantheon sources identified four DES positions within 0.31 arcseconds of a Pantheon position. We removed all four under a predeclared 30-arcsecond criterion. The four redshift groups contain 494, 240, 55 and 25 retained DES objects. The original equal-weight test gives $T=0.233\pm3.596$ and $G=0.233\pm12.041$ mag. It is inconclusive. The release gives some candidates hundreds of magnitudes of effective uncertainty to encode their low statistical weight. [DES analysis](https://doi.org/10.3847/2041-8213/ad6f9f) · [Released likelihood and catalogue](https://github.com/des-science/DES-SN5YR/tree/v1.2)

After seeing that result, we registered positive inverse-variance weights, kept every selected object and propagated the full systematic covariance. This follow-up gives $T=0.19739\pm0.02555$ and $G=0.26836\pm0.05142$ mag. At $\delta=0.1$, the lower supports of the joint 99% ellipse clear the maximum model contrasts by 0.11716 and 0.11232 mag for the 100-million-metre window. This reduction excludes the electroweak benchmark in closed geometry for $\delta< 0.66226$ (rounded) and across the registered open interval. The two surveys have distinct retained sky positions under this rule. They still share aspects of supernova standardization and calibration. Independent replication by another team remains open.

The curvature condition has an observable interpretation. If an independent common-scale determination of $D_M/\chi$ at $z=1.70$ had central value one, a one-sided 99% lower limit above 0.88909 would put the Pantheon comparison inside its closed-geometry range. At $z=1.10$ the corresponding DES limit is 0.92849. The required one-standard-deviation precision is respectively 4.77% and 3.07%, under a Gaussian measurement model. These are prospective sensitivities. Joint use with supernovae requires accounting for correlations and allocating a joint confidence level. The absolute acceleration scale, and its response to an arbitrarily small vacuum shift at finite precision, remain open.

## Can one falling clock weigh the vacuum?

The preceding section compared two universes that share dust, curvature and horizon coupling. A real observer has one universe and knows none of the three in advance. Suppose a freely falling laboratory measures the expansion rate $H$, the deceleration $q=-\ddot a/(aH^2)$, the jerk $j=a^{(3)}/(aH^3)$ and the snap $s=a^{(4)}/(aH^4)$ at one event. In the optical equation $a''=m/2+2ba^3-ka+\gamma a/u^2$ the dust $m$, curvature $k$, coupling $\gamma>0$, horizon length $u>0$ and vacuum term $b$ are then five unknowns against four measured numbers.

Dust and curvature cancel from one combination of the third and fourth radial derivatives. Writing those derivatives with the observer's clock gives an exact identity,

$$\frac{b}{H^2}=B-\frac{\gamma\,\bigl(aH(1+q)+3/u\bigr)}{6a^4H^4u^3},\qquad B=\frac{s+6j-6q+qj}{12}.$$

For an expanding observer with $q>-1$ the horizon term is positive. Hence $b/H^2< B$ for every positive coupling, every horizon length and every dust and curvature, and every value below $B$ is attained by some positive $\gamma$ and $u$ with real $m$ and $k$. In flat matter-plus-constant cosmology $B=\Omega_\Lambda$ exactly. Lean verifies the identity, the inequality and both existence statements. An independent symbolic derivation agrees, and a 60-digit integration of 240 random universes found no violation among the 169 with $q>-1$, with a largest identity residual of $3.4\times10^{-14}$.

The clock therefore sets a ceiling on the vacuum term and no floor. A measurement through snap cannot exclude any negative vacuum energy in this family, however precise it is, and the snap test of the preceding section applies only once dust, curvature and coupling are fixed by independent measurements. For $q\le-1$ the identity holds but the horizon term has no fixed sign.

Measurement errors enter through $\Delta B=\bigl((j-6)\Delta q+(q+6)\Delta j+\Delta s+\Delta q\,\Delta j\bigr)/12$. We registered a fourth-order cosmographic fit to the original Pantheon catalogue before running it, with the rule that it is informative only if $\sigma_B\le0.1$. It is not: $B=84.9\pm42.2$ for all 1,048 supernovae and $57.5\pm49.1$ below redshift 0.8, with best-fit deceleration below $-1$. The series is poorly conditioned over this redshift range, and the fit assumes flat distances, which the registration did not state. Supernova distances at this order place no useful ceiling on the vacuum term. An independent prediction of the acceleration scale remains open.

[Derivation, registered protocol and deviations](../verification/CLOCK-BOUND.md) · [Lean proof](../verification/lean/ClockBound.lean) · [Fit results](../verification/results/clock-cosmography.json)

## Does knowing the matter let one clock fix the vacuum?

The ceiling of the preceding section used no outside information. Suppose instead that the dust $m$ and the curvature $k$ are known from independent measurements, while the horizon coupling $\gamma>0$, the horizon length $u>0$ and the vacuum term $b$ are not. The same freely falling laboratory measures $H$, $q$, $j$ and $s$ at one event.

The second and third radial derivatives then give the two horizon moments $\gamma/u^2$ and $\gamma/u^3$ as affine functions of $b$. Substituting them into the fourth derivative leaves a quadratic equation for $b$ whose leading coefficient is proportional to $1+q$. For $q\ne-1$ the vacuum term therefore takes at most two values: three universes with the same dust, curvature and clock measurement cannot have three different vacuum energies, whatever their couplings and horizon lengths. Each admissible root, with both moments positive, fixes $u$ and $\gamma$ uniquely. Lean verifies these statements.

The two-fold choice is real. We registered a sample of 2,000 random universes before computing it. In 667 of them the second root is also admissible: a different universe with the same dust, curvature, expansion, deceleration, jerk and snap, and a different vacuum energy. Only 83 of these have $-1< q< -2/3$, the band found earlier for a shared coupling; 584 lie outside it. Every such second universe was rebuilt and substituted back into all three equations, and a 60-digit integration of 40 universes agrees with the quadratic to $10^{-13}$.

Known matter thus turns the one-sided ceiling into a determination of the vacuum term up to a two-fold choice, which a fifth clock derivative or an independent value of the coupling would settle. At the registered fiducial ($m=0.3$, $k=0$, $b=0.69$, $\gamma=0.03$, horizon length equal to the Hubble radius) a ten-percent determination needs $\sigma_q\approx0.02$, $\sigma_m\approx0.03$ and $\sigma_s\approx0.18$ separately. The Pantheon fit of the preceding section reached $\sigma_s=457$, short by a factor of about 2,600, so the route is not usable with present supernova cosmography. An independent prediction of the acceleration scale remains open.

[Derivation, registered protocol and deviations](../verification/CLOCK-VACUUM.md) · [Lean proof](../verification/lean/ClockVacuum.lean) · [Sample and forecast](../verification/results/clock-vacuum.json)

## Does a fifth clock derivative choose between the two vacua?

Two universes that share dust, curvature and the clock measurement through snap can carry different vacuum energies. The next derivative of the scale factor is the natural tiebreaker. Let the two have vacuum terms $b\ne b'$, couplings $\gamma,\gamma'$ and inverse horizon lengths $x=1/u$, $y=1/u'$, and write $v$, $w$, $j_3$ for the first three radial derivatives.

Agreement through the fourth derivative fixes the differences of the horizon moments: $\gamma' y^2-\gamma x^2=-2a^2(b'-b)$, $\gamma' y^3-\gamma x^3=2av(b'-b)$ and $\gamma' y^4-\gamma x^4=-\tfrac23(v^2+aw)(b'-b)$. The fifth derivatives agree as well if and only if $\gamma' y^5-\gamma x^5=(3vw+aj_3)(b'-b)/6$. Because these differences obey a two-term recurrence in $x+y$ and $xy$, agreement at fifth order with $q\ne-1$ ties both horizons to the clock alone:

$$x+y=\frac{aH\,(4+3q-j)}{4(1+q)},\qquad xy=(x+y)\,aH-\frac{a^2H^2(2-q)}{3}.$$

The fifth derivative therefore separates the two vacua except on this surface. In the registered sample of 2,000 random universes, all 667 pairs differ at fifth order, the closest by one part in $10^5$.

The exception is real. At $a=H=1$, two flat universes with the same positive dust $m=64/81$, one with $(b,\gamma,u)=(20/81,\,1,\,3)$ and the other with $(37/162,\,16/27,\,2)$, share $q=0$, $j=2/3$, the snap and the fifth derivative exactly, while their vacuum terms differ by $H^2/54$. They part at the sixth derivative. Lean verifies the moment relations, the surface, the pair and that the fifth expression is the derivative of the fourth; exact rational arithmetic in an independent derivation agrees. Agreement at every order is already excluded outside flat, dust-free de Sitter by the whole-history theorem above.

A fifth clock derivative thus usually, but not always, selects the vacuum. No data enter this section, and an independent prediction of the acceleration scale remains open.

[Derivation and registered protocol](../verification/CLOCK-FIFTH.md) · [Lean proof](../verification/lean/ClockFifth.lean) · [Pair and sample](../verification/results/clock-fifth.json)

## Can the horizon model predict the acceleration scale at all?

The preceding sections asked what observations can decide inside the Li–Miao horizon model. This one asks whether the model could ever name the size of the acceleration by itself. It cannot.

The model's first integral, $r=a'^2-(ma+ba^4-ka^2+\gamma a^2/u^2)$, is not conserved: $r'=2\gamma a^2/u^3$. It is the radiation-like constant of the action, a new unknown with its own equation, so the constraint removes no freedom. The equations also carry an exact scaling: if $a(\chi)$ is a solution with $(m,k,b,R)$, then $a(\chi/s)$ is a solution with $(m/s^2,k/s^2,b/s^2,sR)$ and the same coupling. The expansion rate becomes $H/s$ while the deceleration and all density fractions stay as they were. A rate can therefore enter only through a dimensionful input. With an external vacuum, $a=1/(Hu)$ is an exact solution precisely when $(2-\gamma)H^2=2b$: the late rate is that vacuum, rescaled.

Without an external vacuum the amount of acceleration is initial data. In a flat universe with $H_0=1$, fix the radiation constant at the initial singularity to $\Omega_r=9.0\times10^{-5}$ and ask which horizon lengths today are allowed. On a registered grid of five couplings and nine matter fractions, every pair admits exactly one. At $\gamma=0.7$ the present deceleration runs from $-1.42$ at $\Omega_m=0.1$ through $-0.70$ at $\Omega_m=0.3$ to $+0.42$ at $\Omega_m=0.9$; across the couplings its range over the grid lies between 1.27 and 3.02, against a registered threshold of 0.1. Each solution reaches infinite size only as $u\to0$, as the action requires.

The model thus has the freedom of a cosmological constant plus one coupling, which is what Li and Miao's own description of its initial data implies. Lean verifies the first integral, the scaling and the de Sitter condition; an independent symbolic derivation and two integrators agree. No data enter this section. The loop leaves the horizon model as a candidate for predicting the acceleration scale, which remains open.

[Derivation and registered protocol](../verification/HORIZON-CLOSURE.md) · [Lean proof](../verification/lean/HorizonClosure.lean) · [Boundary-value results](../verification/results/horizon-closure.json)

## Can a formula in electron constants name the vacuum density?

With the horizon model closed, the loop turned to screening new candidates. A candidate must name the acceleration scale from measured non-gravitational physics with no number left to fit, say why an added vacuum energy does not simply add to it, and offer a test that can fail. One published formula meets the first requirement and was absent from the census: Beck's $\rho=\frac{1}{8\pi}G(m_e/\alpha)^6c^4/\hbar^4$, proposed in 2008 with axioms and, as its author states, without a microscopic theory.

With current constants it gives 4.096 GeV/m³. For a constant vacuum in a flat universe, Planck 2018 gives $3.27\pm0.09$ and Pantheon+ supernovae with the SH0ES distance ladder give $3.78\pm0.15$. The formula is 9.4σ above the first and 2.1σ above the second. Under the registered rule it is excluded on one calibration.

A match would not have been evidence. In a registered language of 6,358 formulas of the same kind (one power of $G$, six powers of mass from the electron, muon, pion and proton, a power of $\alpha$, a simple prefactor), 30 are closer to the Planck value than Beck's and 10 are closer to the ladder value. For example $\frac{1}{4\pi}\alpha Gm_\pi^6$ lies within 0.9% of the ladder value, and it means nothing. At a precision of a few percent, with the two calibrations 15% apart, such formulas match by chance.

The other candidates on the first screening list fail the first requirement: each needs a free mass, an unmeasured input, or the epoch of observation. No candidate passes the screen. A new one will need a mechanism or a second independent prediction; closeness of a number is not enough.

[Screen and result](../verification/ELECTRON-FORMULA.md) · [Registered protocol](../verification/ELECTRON-FORMULA-PROTOCOL.md) · [Results](../verification/results/electron-formula.json)

## What leftover does sequestering force?

The screen's second requirement asks why an added vacuum energy does not simply add to the acceleration. Sequestering answers it exactly: two global variables remove every constant vacuum energy from the gravitational equations. What remains is $\rho_{\rm left}=\langle\tau\rangle/4$, the average over the whole history of the trace of the remaining matter. The census recorded this leftover as finite but arbitrary. For ordinary matter it is neither.

Dust has trace $-\rho_m$ and radiation has none, so $\rho_{\rm left}=-\langle\rho_m\rangle/4$. In a flat dust universe the average of $a^3$ is $M/(2\lambda)$ for leftover $-\lambda$, the constraint becomes $\lambda=\lambda/2$, and no solution exists. A closed universe has exactly one: for dust alone the leftover is $-0.484$ of the matter density at the turning point, with curvature supplying the rest, and adding radiation moves this only slightly. The solution fixes a relation among the density fractions at every epoch, $\Omega_{\rm left}\Omega_m^2=C\,\Omega_k^3$ with $C=3.52$ for dust, and such a universe never accelerates.

A causal variant, in which the average runs over the past only and dust absorbs the released energy, admits no power-law expansion at all: the conditions reduce to $8c^2-6c+3=0$.

So the one mechanism that cancels vacuum energy exactly forces a definite leftover with the wrong sign. Kaloper and Padilla already noted that the leftover cannot by itself explain the acceleration, and Avelino computed the closed universes with a single fluid, dust among them; the empty flat case, the mixture with radiation and the relation among the fractions are added here. Under sequestering the observed acceleration needs a further component, and nothing sets its scale. Lean verifies the flat case, the relation and the causal quadratic; two numerical routes agree on the solution. No data enter this section.

[Derivation](../verification/SEQUESTER-LEFTOVER.md) · [Lean proof](../verification/lean/SequesterLeftover.lean) · [Results](../verification/results/sequester-leftover.json)

## Does the complete sequestering universe accelerate?

Sequestering alone leaves a universe that never accelerates. Kaloper and Padilla complete it with a field on a linear slope, meant to drive the present acceleration and then the collapse that the mechanism requires. Ferreira and Avelino argued that no such solution matches observation. This section checks that answer with exact statements and a direct fit.

The field's momentum at the crunch is $-3\sigma$ times the four-volume of the universe, and in the last stretch of the collapse the constraint grows linearly with the logarithm of the cutoff density. In that stretch a universe therefore meets the constraint at one cutoff density at most. A second identity removes the potential from the constraint and leaves only positive terms and one curvature term. Without matter and curvature the average field is exactly $-1/\sqrt6$ reduced Planck masses and no solution exists.

Three kinds of universe follow. Those that curvature turns around before the field matters meet the constraint and do not accelerate. Those the field drives far could meet it only at a cutoff 197 times below the density at which their acceleration ends. Between them lies a sliver in which the universe hovers near the static radius, accelerates for a fraction of an e-fold and recollapses: at slope 0.01 a universe that grows more than threefold needs its starting field set to a relative precision of $7.6\times10^{-11}$. Seen from the epochs at which the hovering universes meet the constraint while they accelerate, the matter density is between 58 and 7,804 times the critical density.

Against 1,048 supernovae of the original Pantheon catalogue, every member of the family that was computed is worse than flat matter plus a constant vacuum by at least 485 in $\chi^2$, at each of four cutoffs from $(1\,{\rm MeV})^4$ to the Planck density; the best member is a universe seen so early that it is matter alone, and the members that accelerate when seen are worse by more than 143,000. The registered verdict is exclusion. A control outside the verdict shows that universes of the sliver which grow twenty-fold or thirty-fold can pass for ours when seen late (the best view is worse by 8.8), but they are not solutions: the root of their constraint lies below every density of their collapse. The proposal does not supply the observed acceleration; the local version of the theory is not tested here. Lean verifies the identities; two integrators agree; Euclid and DESI data are not used.

[Derivation](../verification/SEQUESTER-SLOPE.md) · [Lean proof](../verification/lean/SequesterSlope.lean) · [Results](../verification/results/sequester-slope.json) · [Supernova results](../verification/results/sequester-slope-supernova.json)

## Does friction on granular spacetime give the observed dark energy?

Perez and Sudarsky propose that massive spinning particles lose energy to a granular spacetime at a rate set by the scalar curvature, and that in unimodular gravity the loss appears as a cosmological term. Their letter estimates that the loss at the electroweak transition gives about four times the observed dark energy for a dimensionless coupling $\alpha$ of one. This section keeps the model and removes the approximations of that estimate one at a time.

The letter's number is reproduced: 3.7 times the observed value. It rests on four choices. The integral is cut where the top quark's mass reaches half the temperature, after the first 4% of the cooling. The integral of the letter's own formula is $8/35 - x^3 + \tfrac65 x^5 - \tfrac37 x^7$ with the cut at the fraction $x$ of the transition temperature, 1,028 times smaller with the cut than without; with exact thermal factors the result without the cut is 135 times the letter's. The transition is put at 100 GeV, where lattice simulations find a crossover at 159.5 GeV: a factor 8.9. Only the top quark is kept; the W, the Z and the other massive particles bring a factor 2.3. The curvature is taken from an ideal gas of massive particles, whose trace vanishes at the transition, whereas the trace of the whole plasma, with the potential energy of the Higgs field, is $0.7\,T^4$ there; the tabulated equation of state of the standard model doubles the result. Against these, the letter's average over spin directions is $4\pi$ times the normalized one.

Together, a coupling of one gives 1,549 times the observed dark energy. The observed value needs $\alpha = 6.5\times10^{-4}$, and between $5.2\times10^{-4}$ and $9.7\times10^{-4}$ over 36 combinations of crossover temperature, mass profile, equation of state and top mass. The registered verdict is that the coincidence is lost. The mechanism is not excluded, because its coupling is free; what it no longer offers is the observed value from a coupling of order one. The friction law, thermal equilibrium and a cosmological term that starts at zero are the letter's and are not tested here, and thermal masses are left out as in the letter.

Lean verifies the spin average, the cut integral, the place of the cut, the prefactor and the mean-field trace. A Monte Carlo of the letter's law for single particles agrees with the normalized average and not with $4\pi$ times it, and two routes to the integral agree to $4\times10^{-11}$. The only observational input is the Planck 2018 value of the cosmological constant; Euclid and DESI data are not used.

[Derivation](../verification/DIFFUSION-ESTIMATE.md) · [Lean proof](../verification/lean/DiffusionEstimate.lean) · [Results](../verification/results/diffusion-estimate.json) · [Checks](../verification/results/diffusion-estimate-checks.json)

## Does a variation of the Planck mass give the fraction of dark energy?

Lombriser varies the Einstein–Hilbert action with respect to the metric and also with respect to the Planck mass squared. The second variation requires the space-time integral of $R - 2\Lambda$ to vanish. With the trace of the field equations this fixes the cosmological constant as $M^2\Lambda = \langle T\rangle/2$, half the space-time average of the trace of the matter stress tensor, so that a vacuum energy no longer gravitates. Evaluated on cells of matter that end as bound structures, with a uniform prior on the relative radius of such a cell, the letter concludes $\Omega_\Lambda = 0.704$ with no fitted number. A precursor obtains 0.697 from Kaloper and Padilla's rule, $\langle T\rangle/4$. This section tests whether the value follows from the action.

The published numbers are reproduced: 0.7044 and 0.6975, and the six side numbers of the two papers within the registered tolerances. They come out only if the trace of pressureless matter is taken as $+\rho$. In the letter's conventions it is $-\rho$. On every solution $R - 2\Lambda = 2\Lambda + (\rho - 3p)/M^2$, which for pressureless matter and a positive constant is positive everywhere, so its integral cannot vanish. The constraint holds only for $\Lambda = -\langle\rho\rangle/(2M^2)$, a negative constant. No choice of signature or curvature sign changes this: in the conventions where the trace of pressureless matter is positive, a positive constant in the action is anti-de Sitter space. A check that needs no computer: the letter's limit requires a cell at rest to have $R = 2\Lambda$, and the Einstein static universe has $R = 6\Lambda$.

With the sign the action requires, the critical cell returns $-\Lambda$ where the letter has $+\Lambda$, so a universe with a positive constant is not a solution. The solutions that exist have a negative one. Flat pressureless matter meets the constraint for every negative $\Lambda$: the scale factor follows $a^3 \propto \sin^2 \omega t$, the mean density is twice the density at the turn, no scale is fixed and the universe never accelerates. With curvature $k$ and radiation the constraint integral over a whole history is $4k\int a\,dt - 2C_r\int dt/a$, which pressureless matter alone cannot make vanish unless space is flat. If the vacuum term scales with a different power of the Planck mass, the letter's own formula leaves a free constant, and matter subtracts from it. The registered verdict is that the prediction does not follow from its action.

Granting the published sign, the value is not sharp. Under the uniform prior the fraction of dark energy has a 68% range of 0.06 to 0.99, and 2.4% of the prior lies within three standard deviations of the Planck 2018 measurement; 0.704 is the median. The follow-up papers add a three-form field whose flux enters the constraint as a further free constant; that version is reported and not tested. Lean verifies the trace identity, the sign of the constraint, the flat solution, the critical cell and the letter's inequality for collapsing cells, and SymPy rederives 68 identities, among them the four conventions. Three numerical checks pass: the constraint integral computed from the metric agrees with the trace form to $7\times10^{-9}$, the letter's own cell equation reproduces 0.704 to $3\times10^{-13}$, and a 120-digit evaluation follows the letter's limit to a distance $10^{-60}$ from the critical cell. No observation enters the verdict, and Euclid and DESI data are not used.

[Derivation](../verification/PLANCK-MASS-VARIATION.md) · [Lean proof](../verification/lean/PlanckMassVariation.lean) · [Results](../verification/results/planck-mass-variation.json) · [Checks](../verification/results/planck-mass-variation-checks.json)

## Does a causal boundary give the fraction of dark energy?

Gaztañaga proposes that the cosmological constant is fixed by a boundary condition on the region inside a primordial causal boundary of comoving size $\chi_b$: $\Lambda = 4\pi G\langle\rho + 3p\rangle$, the average taken over that region. A constant vacuum energy then drops out, and the observed dark energy is the average of $\rho_m/2 + \rho_r$. The first paper evaluates the average along the light cone, places the boundary at $\chi_b = 3.149$ in units of $c/H_0$ for $\Omega_\Lambda = 0.69$, and identifies the angle it subtends on the microwave background, about 60 degrees, with the angle above which the background shows no correlations. From $60\pm3$ degrees it concludes $\Omega_\Lambda = 0.7\pm0.1$, independently of other measurements. A second paper derives the condition from a vanishing action. This section tests whether the fraction follows.

The published boundary is reproduced: the light-cone integral gives entry at scale factor 0.9340 and $\chi_b = 3.1505$ for $\Omega_\Lambda = 0.69$, against 0.933 and 3.149. The rule does not fix the fraction. Without radiation it fixes the fraction of dark energy at the moment the boundary enters, a pure number: 0.647 for the light-cone integral, 0.634 over a comoving ball and 0.524 over the four-volume inside the light cone. The size of the boundary has to come from the sky, so the prediction is a translation of one measured angle. The angle measured later on Planck maps by Camacho-Quevedo and Gaztañaga, $65.9\pm9.2$ degrees, translates to $\Omega_\Lambda$ between 0.22 and 0.71. The observed 0.685 is inside that range and is not singled out by it. The registered verdict is that the proposal is consistent with the measured angle and is not a prediction of the fraction.

The translation also depends on the form of the average. At 60 degrees it gives 0.60 for the published light-cone integral, 0.59 over a comoving ball, 0.48 inside the light cone, and 0.53 for the form of an earlier preprint by the same author, which carries a further factor $1 - H^2r^2$. By the published equation, $60\pm3$ degrees is $\Omega_\Lambda$ from 0.50 to 0.70, and the value 0.70 belongs to 57 degrees. Of the forms tested, only the second paper's formula, in which the boundary enters in the future, puts 0.70 at 60 degrees. One sentence of the first paper, that without radiation the boundary enters at scale factor 0.86, fails for its own equation, which gives 0.937, and holds for the preprint's form; the preprint's numbers are those of $\Omega_\Lambda = 0.6847$.

The derivation from a vanishing action does not add support. The step that turns the action into a boundary term is an identity, and the term then set to zero on the wall of the region is the whole integral: by Gauss's law it is the enclosed active mass. With the other standard value of the perfect-fluid Lagrangian the same condition gives a negative constant. Over a comoving ball the rule is $\sinh 2T = 4T$, the equation the previous section found for Lombriser's rule, so on a homogeneous background the two proposals are one condition. What holds exactly is that a constant vacuum energy cancels for any average. Lean verifies 22 statements and SymPy rederives 49 identities; an independent computation at 30 digits agrees with the main run in 140 comparisons, lengths to $10^{-13}$. The registration and four amendments were posted before the first run. The published angles are the only observations used, and Euclid and DESI data are not. The rule does not explain the size of the boundary, so it does not predict the acceleration scale.

[Derivation](../verification/ZERO-ACTION-BOUNDARY.md) · [Lean proof](../verification/lean/ZeroActionBoundary.lean) · [Results](../verification/results/zero-action-boundary.json) · [Checks](../verification/results/zero-action-boundary-checks.json)

## Does a boundary condition at the observer give the fraction of dark energy?

Stenflo proposes, in five papers from 2018 to 2025, that the constant term of the redshift-distance relation does not belong to the dynamics of the universe. The scale factor in proper time follows matter and radiation alone; the scale factor along the past light cone carries an added constant, so distances are those of the standard model. The constant is fixed by a boundary condition that ties it to the particle horizon $x_c$ in Hubble radii, $\Omega_\Lambda = \tfrac{2}{3}(\pi/x_c)^2$, with the published value 67.2 per cent, and in the 2025 paper it is exactly $2/3$. Because the acoustic angle of the microwave background is then computed without the constant, the papers conclude that the tension between the two measurements of the Hubble constant disappears: the predicted ratio is 1.099 in 2023 and 1.093 in 2025, against an observed $1.086 \pm 0.021$. This section tests those numbers.

The registered verdict is "not reproduced". Of six published numbers five are reproduced: the fraction is 0.6719 with radiation, 0.6627 without it and 0.9313 for radiation alone, the ages are 15.52 and 15.42 Gyr, and the 2023 ratio is 1.0990. The 2025 ratio is not: its own formula gives 1.098, further from 1.093 than the registered limit of 0.003. By the registered rule the test stops there, and what follows is description, not verdict.

The boundary condition of 2023 admits any whole number of half-wavelengths, with fractions 0.308, 0.672, 0.845 and 0.920 for one to four; the paper selects two because only that one agrees with observation. The Hubble constant near 73 is obtained with Planck's sound horizon, 144.4 Mpc, which belongs to a matter density $\Omega_m h^2 = 0.143$. The theory fixes $\Omega_m$ at one third, so its matter density follows from $h$. Computing the sound horizon at the theory's own density, the acoustic angle gives $h = 0.818$; the matter density that the acoustic peaks measure gives $h = 0.655$; the papers' own evaluation gives 0.723. The first two differ by a quarter.

Two derivations can be checked exactly. For a function of distance alone the squared gradient is the square of the radial derivative, so the 2025 relation $H_0^2 = 3(\dot a/a)^2$ counts one radial derivative three times, and the value $2/3$ is the share of the two transverse directions (proved in Lean). For the 2023 metric the Ricci tensor to first order contains a term $-r h'/2$ that the paper's equation lacks, the radial and angular components are not analogous, and a source that is isotropic about the observer requires $h'' = h'/r$, which only a constant curvature satisfies; the standing wave that carries the boundary condition does not (SymPy, from the metric). The 2020 paper's age of 9.7 Gyr for its matter-only model is two thirds of the Hubble time at the full Hubble constant; with its own reduced expansion rate the age is 17.2 Gyr.

The formula does return a number within two standard deviations of the measured fraction, and this test does not explain that. It does not test distances, growth or the full spectrum of the microwave background. The proposal does not predict the acceleration scale. Lean proves 7 statements, SymPy rederives 19 identities, and an independent 30-digit computation agrees with the main run in all 38 comparisons. Details: `verification/OBSERVER-BOUNDARY.md`.

## Does a causal variation of the cosmological constant predict the measured curvature?

Barrow and Shaw promote the cosmological constant to a field and vary the action only over the causal past of the observer. The additional equation makes the constant of the order of the inverse square of the age of the universe, and ties its exact value to the spatial curvature inside the past light cone. Given the measured constant, the theory therefore predicts the curvature: $\Omega_{k0} = -0.0055$ for $\zeta_b = 1/2$, where $\zeta_b$ is a number from the structure of the nucleon that the authors estimate to within about 30 per cent. They call the prediction falsifiable and name the Planck satellite with baryon acoustic oscillations as the test. This section makes that test.

The published number is reproduced: with the authors' inputs the equation gives $-0.00554$. The formula for the response of the scale factor to the constant, on which the equation rests, agrees with a finite difference of two integrated backgrounds to one part in a billion. At the Planck 2018 values the prediction is $-0.0064$ for $\zeta_b = 1/2$, and $-0.0045$ and $-0.0083$ at the ends of the authors' range. The measured curvature from Planck with baryon acoustic oscillations is $0.0007 \pm 0.0019$. The prediction lies 3.7 standard deviations from it at the central value and 2.7 at the favourable end of the range, and stays within two only if $\zeta_b$ is below 0.24. The registered verdict is "disfavoured by the measured curvature over the authors' range".

The microwave background alone prefers a closed universe, $-0.0106 \pm 0.0065$, and the prediction lies within one standard deviation of that; the verdict rests on the combination the authors named. A first-principles value of $\zeta_b$ from quantum chromodynamics could change the comparison and was not assessed. The mechanism needs the curvature as an input to fix the constant, so it does not predict the acceleration scale. Lean proves 5 statements, SymPy rederives 12 identities including the exact matter-only value $-\Omega_{k0} = (7/30)\zeta_b\Omega_{b0}$, and an independent 30-digit computation agrees with the main run in all 25 comparisons. Details: `verification/CAUSAL-VARIATION-CURVATURE.md`.

## Does nonlocal gravity with the expansion history built in fit the growth of structure?

Deser and Woodard replace the cosmological constant by a nonlocal correction to the action, $R\,f(Y)$ with $X = \Box^{-1} R$ and $Y = \Box^{-1}(\partial X)^2$, and choose the function $f$ so that the expansion history is exactly that of $\Lambda$CDM. The model can then be told apart only by the growth of structure. Two later papers computed that growth and disagree: Ding and Deng find that the growth equation diverges at redshift 0.39; Jackson and Bufalo find no divergence and a different coefficient. The three papers also publish three different fits of $f$.

Perturbing the field equations gives $\Psi/\Psi_{\rm GR} = (F + 8V)/[F(F + 6V)]$ with $F = 1 + U + f$, where $U$ and $V$ are the auxiliary fields: the coefficient is 6. A constant left free in the radiation era changes today's values by 0.23 per cent over starting points between 12 and 45 e-folds before today, so $f$ is effectively unique. Neither $F$ nor $F + 6V$ vanishes for $0 \le z \le 99$, and gravity acting on matter today is stronger than in general relativity by a factor 1.78. Structure grows faster: $f\sigma_8$ is higher than in $\Lambda$CDM by 19 per cent at $z = 0.15$ and 2 per cent at $z = 1.5$. Against the SDSS DR16 measurements, with Planck's early amplitude for both models, $\Delta\chi^2 = -0.27$, and between $-1.02$ and $+0.37$ in the nine registered cases: not distinguished from a constant.

The disagreements in the literature have plain causes. The reconstructed $f$ is negative at late times, with the magnitude of Deser and Woodard's published fit and the opposite sign. Ding and Deng's divergence is reproduced, at $N = -0.327$, when the source term of the auxiliary-field equation is taken as printed in their paper, $F'/X'$ in place of $F'/Y'$; with the term that follows from the action there is none.

This does not support the model. The function $f$ is built from the measured dark-energy fraction, so the acceleration scale is an input. Unscreened, the effective Newton constant changes at $\dot G/G = 0.71\,H_0$, thousands of standard deviations beyond the lunar-laser-ranging bound, unless a screening mechanism removes it; weak lensing and today's clustering amplitude were not computed. Lean proves 7 statements, SymPy rederives 13 identities, and an independent 30-digit computation agrees with the main run in all 30 comparisons. Details: `verification/NONLOCAL-GROWTH.md`.

## Does nonlocal gravity bend light as much as the measurements allow?

The previous section found that Deser and Woodard's nonlocal model, with its function $f$ chosen to reproduce the $\Lambda$CDM expansion, grows structure regularly and fits the SDSS DR16 growth as well as a constant. Light responds to the sum of the two potentials, and from the potentials derived there the sum is simple: $(\Phi + \Psi)/(\Phi + \Psi)_{\rm GR} = \Sigma = 1/F$, with $F = 1 + U + f$. It follows from the time-time and trace-free field equations alone, whatever the perturbation of the auxiliary field $U$; Lean proves it and SymPy rederives it. Today $F = 0.702$, so light is bent 42 per cent more than in general relativity. With the faster growth, the lensing power of matter is 2.27 times that of $\Lambda$CDM today, 1.39 times at $z = 0.5$ and 1.05 times at $z = 2$, for the same amplitude at $z = 99$.

In linear theory, the lensing of the microwave background is stronger than in $\Lambda$CDM by a factor that falls from 1.41 at multipole 8 to 1.07 at 400. Read with the registered least unfavourable value, the model gives $\sigma_8 \Omega_m^{0.25} = 0.630$ against the Planck 2018 lensing measurement $0.589 \pm 0.020$: 1.93 standard deviations, below the registered threshold of 2, so "consistent". With the mean ratio over the multipoles it would be 2.5.

Cosmic shear sees matter below $z = 1$, where the effect is large. For one analytic source distribution with median redshift between 0.5 and 0.9, the least unfavourable ratio is 1.44, which an analysis in general relativity would read as $S_8 = 1.00$; the joint DES Y3 and KiDS-1000 value is $0.790^{+0.018}_{-0.014}$, 8.7 standard deviations lower. The registered verdict is "excluded by cosmic shear in linear theory, no screening".

The exclusion assumes linear theory and no screening. Survey analyses use nonlinear scales, and a screening mechanism would have to remove the factor $1/F$ from the matter that lenses the surveys' galaxies; the authors' screening argument concerns $f$, while $F$ also contains $U$, which is $+0.56$ today. Neither is computed here, nor the surveys' own source distributions or the extra lensing of the Planck temperature spectra. With the drift of the effective Newton constant found before, both failures of the model ask for the same undemonstrated mechanism. An independent 30-digit computation agrees with the main run in all 15 comparisons, to $2 \times 10^{-8}$. Details: `verification/NONLOCAL-LENSING.md`.

## Does the proposed screening of nonlocal gravity work in the solar system?

The two previous sections found that Deser and Woodard's nonlocal model, with the $\Lambda$CDM expansion built in, fits the growth of structure and is consistent with the lensing of the microwave background. Without screening, however, it is excluded by cosmic shear in linear theory and its Newton constant drifts at $0.71 H_0$. The authors proposed a screening mechanism: $Y = \Box^{-1}(\partial X)^2$ is positive in cosmology and, they argued, negative in strongly bound systems, so setting $f(Y) = 0$ for $Y \le 0$ would leave the solar system unchanged. Their example is a static sphere. But $Y$ at any point is a retarded integral over the past light cone, and a bound system inherits the cosmological value $\bar Y = +16.59$ today.

The static part follows from the identity $(\nabla X)^2 = \tfrac12 \nabla^2 (X^2) - X \nabla^2 X$, summed over the Sun, the Earth, the Milky Way, M31 and the Virgo cluster. It is $-1.4 \times 10^{-9}$ at the Moon's orbit, dominated by the Virgo cluster, and $-0.12$ at the surface of a neutron star if the weak-field formula is extrapolated. $Y$ therefore stays positive and the switch never engages. The solar system then sees $F = 1 + U + f = 0.702$ and $V = 0.357$. The model's own potentials give $\gamma = (F + 4V)/(F + 8V) = 0.599$, which is 17,449 standard deviations from Cassini's $\gamma - 1 = (2.1 \pm 2.3) \times 10^{-5}$. The orbital Newton constant changes at $0.93 H_0$, and $-\dot F/F = 0.715 H_0$; lunar laser ranging excludes these by at least 646 standard deviations. Even with $f = f' = 0$ imposed locally, $U$ and $V$ keep their cosmological values and give $\gamma = 0.677$.

Could the formation of bound structure have removed those values? Each field was written as its retarded integral with the exact homogeneous kernel of the expanding background; this reproduces today's values and rates to $2 \times 10^{-13}$. The cosmological source within 10 Mpc accounts for at most $8.2 \times 10^{-5}$ of any value or rate, so a local change of the source by a factor $A$ changes them by at most $A$ times that. The registered verdict is "the authors' screening does not engage in the solar system; excluded by Cassini and lunar laser ranging; the switch alone would not screen $U$ and $V$". Belgacem and collaborators made the corresponding point for $X$ in the 2007 model; it holds for $Y$, $U$ and $V$ in the 2019 model.

The result assumes weak, quasi-static local fields, the background's Green's function and the growth section's potentials at solar-system scales; a screening mechanism of another kind is not excluded. The acceleration scale of the model is an input, and nothing here bears on the origin of dark energy. An independent 30-digit computation agrees with the main run in all 42 comparisons, to $1.4 \times 10^{-10}$. Details: `verification/NONLOCAL-SCREENING.md`.

## Is the observed vacuum energy typical under the Causal Entropic Principle?

Bousso, Harnik, Kribs and Perez proposed in 2007 that the probability of a value of the vacuum energy is proportional to the entropy that matter produces inside a causal diamond, which they computed from starlight reprocessed by dust: $dP/d\log\rho_\Lambda \propto \rho_\Lambda \Delta S$. With two star formation histories of 2006 they found the observed value inside the central 68 per cent. We redid their calculation, then repeated it with Madau and Dickinson's 2014 history and the Planck 2018 value, $\rho_\Lambda = 1.13 \times 10^{-123}$ in Planck units.

Hopkins and Beacom's history reproduces the published distribution: its median is 1.16 times the published one and its band is about as wide (1.80 against 1.77 decades). Nagamine's history does not: its median is 1.60 times the published one, against a registered limit of 1.5, and its upper band edge 2.84 times, against 2. The registered verdict is therefore "the published distribution is not reproduced"; the cause in Nagamine's case is not identified. With today's history the median is $1.91 \times 10^{-123}$, and the central 68 per cent runs from $2.0 \times 10^{-124}$ to $1.5 \times 10^{-122}$. The observed value lies at the 40th percentile, reported under the registered label "typical (central 68%)", and entropy production peaks 4.06 Gyr after the big bang. Madau and Fragos's 2017 history, a Kroupa initial mass function or the paper's value of $\rho_\Lambda$ move the percentile by at most 0.02.

The test is weak by construction: the central 68 per cent spans almost two decades of $\rho_\Lambda$. It assumes a landscape with a flat prior near zero, the causal-diamond measure and observers in proportion to entropy production, none of which is tested here, and it does not derive the value of $\rho_\Lambda$. Nothing here bears on the origin of dark energy. An independent 30-digit computation agrees with the main run in all 80 comparisons, to $1.4 \times 10^{-8}$ in the weights. Details: `verification/CAUSAL-ENTROPIC.md`.
