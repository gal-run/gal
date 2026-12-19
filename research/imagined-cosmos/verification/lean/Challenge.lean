import Mathlib

/-!
# Imagined Cosmos: canonical background propositions (the CHALLENGE)

This file is the trusted statement set. It is written and hashed (see `../claims/CANONICAL.sha256`)
before any candidate proof exists, and `lake comparator` judges a solution module against it:
every named theorem must have exactly this type over exactly these definitions, use only the three
standard axioms, and pass the kernel (Lean's own, and independent kernels with `--paranoid`).

Units: dimensionless. `Ωm` is the present matter fraction, `ν` the running coefficient of the
conserved-matter H²-line running-vacuum model of `src/lib/physics/theory.ts`, `z` the redshift.
E²(z) = H²(z)/H₀². Nothing here is a new physical claim; the identities are the algebra the TypeScript
engine and `eval/eval.mjs` / `eval/eval-exact.mjs` already assert numerically.
-/

namespace ImaginedCosmos

/-- Matter scaling of the conserved species, (1+z)³. -/
noncomputable def matterScale (z : ℝ) : ℝ := (1 + z) ^ 3

/-- Flat ΛCDM: E²(z) = Ωm (1+z)³ + (1 − Ωm). -/
noncomputable def lcdmE2 (Ωm z : ℝ) : ℝ := Ωm * matterScale z + (1 - Ωm)

/-- Conserved-matter H²-line running vacuum: E²(z) = [Ωm (1+z)³ + Ω_Λ0 − ν] / (1 − ν), with Ω_Λ0 = 1 − Ωm.
This is `E2Analytic` in `eval/eval.mjs` and `hubbleSquared100` (RVM branch) in `exact-background.ts`. -/
noncomputable def rvmE2 (Ωm ν z : ℝ) : ℝ := (Ωm * matterScale z + (1 - Ωm) - ν) / (1 - ν)

/-- All conserved species at once (matter, photons, massless and massive neutrinos), as ONE density profile
`S(z)` (sum of ω_i f_i(z), in units of (100 km/s/Mpc)² times the critical density, h² = H₀²/(100)²):
the running-vacuum line of `exact-background.ts`, H²/(100)² = [S(z) + vac] / (1 − ν) with vac = h²(1−ν) − S(0). -/
noncomputable def rvmH2 (S : ℝ → ℝ) (h2 ν z : ℝ) : ℝ := (S z + (h2 * (1 - ν) - S 0)) / (1 - ν)

/-- Flat ΛCDM with the same conserved-species profile `S`: H²/(100)² = S(z) + (h² − S(0)). -/
noncomputable def lcdmH2 (S : ℝ → ℝ) (h2 z : ℝ) : ℝ := S z + (h2 - S 0)

/-- Dimensionless comoving distance D_M / D_H0 = ∫₀ᶻ dz' / E(z') for an E² profile. Lean's convention √x = 0 for x < 0 is
irrelevant on the physical domain (ν < 1 and 0 < Ωm < 1 give E² > 0 for z ≥ 0); the identities below equate the integrands
pointwise, so they hold for every ν ≠ 1. This is the LATE-TIME distance only: absolute BAO scales also involve the sound
horizon r_d, which is ν-dependent in the early-gravity form and is NOT covered here. -/
noncomputable def comovingDistance (E2 : ℝ → ℝ) (z : ℝ) : ℝ :=
  ∫ x in (0 : ℝ)..z, 1 / Real.sqrt (E2 x)

/-- Effective dark-energy density of the conserved-matter line, in units of today's critical density:
ρ_DE(z) = E²(z) − Ωm (1+z)³ (the definition `eval/eval.mjs` differentiates). -/
noncomputable def rhoDE (Ωm ν z : ℝ) : ℝ := rvmE2 Ωm ν z - Ωm * matterScale z

/-- Effective equation of state read off E²(z): 1 + w = (1+z) / (3 ρ_DE) · dρ_DE/dz. -/
noncomputable def wEff (Ωm ν z : ℝ) : ℝ :=
  -1 + (1 + z) / (3 * rhoDE Ωm ν z) * deriv (rhoDE Ωm ν) z

/-- CPL slope wₐ = dw/dz at z = 0 (CPL: w = w₀ + wₐ z/(1+z), so dw/dz|₀ = wₐ). -/
noncomputable def waSlope (Ωm ν : ℝ) : ℝ := deriv (wEff Ωm ν) 0

/-- ΛCDM limit: ν = 0 is flat ΛCDM exactly (eval check 4, `E(z)` equals the flat-ΛCDM form). -/
theorem lcdm_limit (Ωm z : ℝ) : rvmE2 Ωm 0 z = lcdmE2 Ωm z := by
  sorry

/-- Friedmann constraint: E² = Ωm (1+z)³ + Ω_Λ0 + ν (E² − 1) (eval check 1). -/
theorem friedmann_constraint (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν z = Ωm * matterScale z + (1 - Ωm) + ν * (rvmE2 Ωm ν z - 1) := by
  sorry

/-- FIRST CHECKED THEOREM. For ν ≠ 1 the conserved-matter H²-line expansion is identical to flat ΛCDM with
effective matter fraction Ωm / (1 − ν). -/
theorem rvm_eq_lcdm_effective_matter (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν z = lcdmE2 (Ωm / (1 - ν)) z := by
  sorry

/-- The same identity as an equality of functions, so every functional of E² (distances, sound horizon
integrands) agrees. -/
theorem rvm_eq_lcdm_as_functions (Ωm ν : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν = lcdmE2 (Ωm / (1 - ν)) := by
  sorry

/-- GENERAL SPECIES (covers the radiation and neutrino terms of `exact-background.ts` and PR #2519's Boltzmann
model, not only the late-time matter-only line): for any conserved-species profile `S` and ν ≠ 1 the
running-vacuum expansion equals flat ΛCDM with EVERY conserved density rescaled by 1/(1−ν), i.e. G_eff = G/(1−ν).
Matter-only is the special case h² = 1, S(z) = Ωm (1+z)³. -/
theorem rvm_general_eq_lcdm_twin (S : ℝ → ℝ) (h2 ν z : ℝ) (hν : ν ≠ 1) :
    rvmH2 S h2 ν z = lcdmH2 (fun x => S x / (1 - ν)) h2 z := by
  sorry

/-- Distances of the running-vacuum line are those of ΛCDM at Ωm / (1 − ν). -/
theorem distance_degeneracy (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    comovingDistance (rvmE2 Ωm ν) z = comovingDistance (lcdmE2 (Ωm / (1 - ν))) z := by
  sorry

/-- The LATE-TIME comoving distance alone cannot identify ν (exact degeneracy, distinct from approximate likelihood fits):
for any ν₁, ν₂ < 1 and Ωm₁ such that the required matter fraction Ωm₂ = Ωm₁ (1−ν₂)/(1−ν₁) is physical (0 < Ωm₂ < 1), the two models
give the same D_M/D_H0 at every redshift. Not covered: r_d-dependent (absolute BAO) observables and the early universe. -/
theorem nu_not_identified_by_distances (Ωm₁ ν₁ ν₂ : ℝ) (hν₁ : ν₁ < 1) (hν₂ : ν₂ < 1)
    (hphys : 0 < Ωm₁ * (1 - ν₂) / (1 - ν₁) ∧ Ωm₁ * (1 - ν₂) / (1 - ν₁) < 1) :
    ∃ Ωm₂ : ℝ, 0 < Ωm₂ ∧ Ωm₂ < 1 ∧ ∀ z : ℝ,
      comovingDistance (rvmE2 Ωm₁ ν₁) z = comovingDistance (rvmE2 Ωm₂ ν₂) z := by
  sorry

/-- The ΛCDM limit of the slope: wₐ(ν = 0) = 0 (eval check 4). -/
theorem wa_lcdm_limit (Ωm : ℝ) : waSlope Ωm 0 = 0 := by
  sorry

/-- SIGN PROPOSITION (the original independent sign check, eval check 2): for 0 < ν < Ω_Λ0 the slope wₐ derived
by differentiating the effective equation of state obtained from E²(z) is strictly POSITIVE. The historical
coding error was wₐ = −3να; a negative sign is rejected. -/
theorem wa_sign_positive (Ωm ν : ℝ) (hΩ : 0 < Ωm) (hν : 0 < ν) (hΛ : ν < 1 - Ωm) :
    0 < waSlope Ωm ν := by
  sorry

/-- Exact closed form of the slope (the denominator is ((1−Ωm)(1−ν))²); at leading order in ν it is the project's `wₐ = 3 ν Ωm / Ω_Λ0`.
The hypotheses are sufficient sign conditions (flat model, Ω_Λ0 = 1 − Ωm), not the weakest possible. -/
theorem wa_closed_form (Ωm ν : ℝ) (hΩ : 0 < Ωm) (hν : 0 < ν) (hΛ : ν < 1 - Ωm) :
    waSlope Ωm ν = 3 * ν * Ωm * (1 - Ωm - ν) / ((1 - Ωm - ν) + ν * Ωm) ^ 2 := by
  sorry

end ImaginedCosmos
