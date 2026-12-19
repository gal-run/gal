# Protocol of the causal-variation curvature test (texts as posted)
Registration and one amendment, both posted on pull request 5404 before the first run. The texts below are the posted ones.

---

Registration: private record monorepo#5404 comment 7424581864

## Registration of `COSMOS-CAUSAL-VARIATION-CURVATURE-20261204`, posted before any code

Started by the agent on 2026-12-04 under the founder's standing directions "New-idea screening" and "Attack the cancellation", after his message "We need to break this mystery". It tests one published prediction; it does not predict the acceleration scale.

**The proposal.** Barrow and Shaw (Phys. Rev. Lett. 106, 101302, arXiv:1007.3086; Phys. Rev. D 83, 043518, arXiv:1010.4262; Gen. Rel. Grav. 43, 2555, arXiv:1105.3105) make Λ a field and vary the action over the observer's causal past. The extra equation ties Λ to the spatial curvature inside the past light cone (eq. 3 of arXiv:1105.3105):

k = κ ∫₀^τ₀ (τ₀−τ)³ a⁴ ζ_b ρ_b 𝒜 dτ / ∫₀^τ₀ a² (τ₀−τ)² (4(τ₀−τ)+6τ) 𝒜 dτ, with 𝒜(τ) = (aH/6) ∫₀^τ dτ*/H².

With Ω_Λ0 = 0.73, Ω_b0 = 0.0423, T_CMB = 2.725 K and ζ_b = 1/2 they publish Ω_k0 = −0.0055 (−0.0056(ζ_b/0.5) in the long paper) and call it a falsifiable prediction that Planck with BAO will test. ζ_b is a QCD number they estimate as 1/2 "to within ±30% or so".

**Inputs.** Ω_r h² = 4.184 × 10⁻⁵ (2.7255 K, N_eff = 3.046); for the published case 2.725 K rescales it by (2.725/2.7255)⁴ and I take h = 0.704 (WMAP 7, the papers' data reference), which the papers do not state. Planck 2018: Ω_Λ = 0.6847, h = 0.6736, Ω_b h² = 0.02237. Measured curvature, Planck 2018 (A&A 641, A6, eqs. 47a, 47b): Ω_K = 0.0007 ± 0.0019 (TT,TE,EE+lowE+lensing+BAO) and −0.0106 ± 0.0065 (TT,TE,EE+lowE+lensing). No Euclid or DESI data.

**Calculation.** Background E² = Ω_r a⁻⁴ + Ω_m a⁻³ + Ω_k a⁻² + Ω_Λ with Ω_m = 1 − Ω_Λ − Ω_r − Ω_k, and Ω_k solved self-consistently from the equation above, which in units of H₀ reads −Ω_k0 = 3 ζ_b Ω_b0 ∫(τ₀−τ)³ a 𝒜 dτ / ∫ a² (τ₀−τ)² (4τ₀+2τ) 𝒜 dτ.

* **P (precondition).** At Ω_Λ = 0.73, Ω_b = 0.0423, ζ_b = 1/2: Ω_k0 within 0.0003 of −0.0055 or −0.0056, at h = 0.704. Reported, not judged: the same at h = 0.68 and 0.72 and without radiation.
* **Item 1.** The prediction at the Planck 2018 values, for ζ_b = 0.35, 0.5, 0.65.
* **Item 2.** Its distance from each of the two measured values in standard deviations, and the largest ζ_b that stays within two standard deviations of the Planck+BAO value.
* **Item 3 (check of the published 𝒜).** 𝒜 = δ ln a/δΛ at fixed conformal time, with k and the matter and radiation constants (ρa³, ρa⁴) fixed: compare the formula with a finite difference of two integrated backgrounds at Λ(1 ± 10⁻⁴), at five values of τ; agree to 10⁻⁵ relative or the result document says the formula is not reproduced and the prediction is also evaluated with the finite-difference 𝒜.
* **Item 4 (table, described).** −2Ω_k0/(ζ_b Ω_b0) against Ω_Λ from 0.5 to 0.9.

**Verdict rule.** P fails → "not reproduced". Otherwise, with the Planck 2018 inputs and the Planck+BAO curvature: more than 3 standard deviations away at ζ_b = 1/2 and more than 2 at every ζ_b in 0.35 to 0.65 → "disfavoured by the measured curvature over the authors' range of ζ_b"; within 2 at ζ_b = 1/2 → "consistent with the measured curvature"; otherwise "undecided". The comparison with Planck without BAO is reported beside it whatever the verdict.

**Exact statements (Lean and SymPy).** 4(τ₀−τ)+6τ = 4τ₀+2τ; with positive integrals, ζ_b and Ω_b the predicted Ω_k0 is negative; it is linear in ζ_b; 𝒜 satisfies the linearized Friedmann equation, d/dτ(𝒜/(aH)) = 1/(6H²) (SymPy).

**Method.** SciPy quadrature and root finding (relative tolerance 10⁻¹⁰ on nested integrals); an independent mpmath computation at 30 digits in a different variable, sharing no code, agreeing to 10⁻⁶ on every Ω_k0; Lean 4 with fresh build, kernel replay and missing-theorem control.

**Hand estimates, before any code.** The prediction scales with Ω_b and grows as Ω_Λ falls, so at the Planck values I expect about −0.007 (ζ_b = 1/2), roughly 4 standard deviations from 0.0007 ± 0.0019 and about 0.5 from −0.0106 ± 0.0065. At ζ_b = 0.35 about −0.005, some 3 standard deviations. I expect P to hold, item 3 to agree, and the first verdict. I have no hand value for the published case beyond the papers' own.

**Prior work.** INSPIRE lists 63 and 68 papers citing the first and third paper (125 distinct). I read all titles and the citing passages of three (Leonard et al. arXiv:1604.01410, Di Valentino et al. arXiv:2003.04935, Anselmi et al. arXiv:2207.06547): they cite the prediction as a reason to measure curvature and do not recompute or test it. I read arXiv:1105.3105 in full and the abstract, the Λ equation, the ζ_b estimate, the prediction and the conclusions of the other two. A test may exist where I did not look.

---

Amendment 1: private record monorepo#5404 comment 7427637901

## Amendment 1 to `COSMOS-CAUSAL-VARIATION-CURVATURE-20261204`, posted before the first run of any script

No numerical or SymPy script of the unit has run. The registration stands; this fixes what it left open and records a review made before the run.

1. **Files that will run** (SHA-256):

```
55d9116970350c13fb53443c5dc4bf51a7bc16e7372ece42bd96bde2dc2e5937  python/causal_variation_curvature.py
163f6439ac19617188e351dccc45c9699daee4490b74f58b7bd3567f618cd4f0  python/causal_variation_curvature_checks.py
62a2831615b81dfb34701880272f0279397310fd062893943ecef28a6424172e  python/causal_variation_curvature_identities.py
6fe69203233890399e96af045e78895ec5db4155ae61afe0d9b4f8e2d67c1fa1  lean/CausalVariationCurvature.lean
5cb4ccb412313227648541cdc6e151fa2a460204b1410b9be53da0394da88bfa  scripts/causal_variation_curvature_replay.sh
```

2. **Review before the run.** Three independent reviewers read the unrun scripts (derivation, numerics, agreement with the registration). The derivation reviewer rederived the equation in units of H₀ from eq. 3 of arXiv:1105.3105 and from eq. 26 of arXiv:1010.4262 and found the same form, including the matter-only value 7/90 of the ratio of the two integrals. The registration reviewer confirmed the two Planck 2018 curvature values against the paper's source. Their findings, and what I do with each:
   * Item 3 says that if the formula for 𝒜 is not reproduced, the prediction is also evaluated with the finite-difference 𝒜. The script does not contain that branch. If item 3 fails, that evaluation is a separate step, posted as an amendment before it runs.
   * At a = 0.1 the finite difference of item 3 has a small margin against rounding (each end moves ln a by about 3 × 10⁻⁸). The registered step 10⁻⁴ and limit 10⁻⁵ are kept. If that one point fails while the others agree, the result document says so and the registered consequence still applies.
   * The five points of item 3 are scale factors a = 0.1, 0.3, 0.5, 0.8, 1.0 (each fixes a conformal time), on the Planck 2018 background with the curvature found at ζ_b = 1/2. Item 4 uses the Planck Ω_b and Ω_r and ζ_b = 1/2.
   * The verdict function tests "more than 2 at every ζ_b in 0.35 to 0.65" as "the largest ζ_b within two standard deviations is below 0.35", which is the same condition because the prediction is monotone in ζ_b (Lean `curvature_monotone` at fixed integrals).
   * The main script also reports the matter-only ratio against 7/90. It is a test of the quadrature, not registered and not judged.
3. **Roots and tolerances.** Ω_k0 is the root of Ω_k + 3ζ_bΩ_b N/D(Ω_k) between −0.1 and 0; inner integrals at relative tolerance 10⁻¹², outer at 10⁻¹⁰. The check uses u = a^(1/4), its own 30-point Gauss–Legendre nodes on 12 panels, and a fixed-point iteration.
4. **Lean.** Five theorems: `weight`, `curvature_negative`, `curvature_linear`, `curvature_monotone`, `matter_only`. The module was compiled once on the worker while I wrote it (clean). SymPy covers the response of the scale factor to Λ and the changes of variable.
