import Mathlib

/-!
# Imagined Cosmos census: neutrino-scale relation NUQ, bookkeeping form

Named relation under test: rho_Lambda = c * m1^4 (m1 = lightest neutrino
mass), with the candidate claim c = 1 fixed before any fit. Questions:
with c free, does m1 carry any information (coefficient-freeness)? With
c = 1 frozen, what sharp prediction follows, and is it a derivation or a
bijection relabelling an input? Does NUQ discharge the vacuum-stability
leg (interface to the frozen A1 additivity form)? Scope: scalar
bookkeeping only; oscillation data, mass splittings, QFT origin of c or
m1, and all held-out data are out of scope.
-/

namespace ImaginedCosmos.Census.NuQ

/-- Bookkeeping density of the neutrino-quartic relation, in meV^4. -/
noncomputable def rhoNuQ (c m1 : ℝ) : ℝ := c * m1 ^ 4

/-- Observed scale: rho_Lambda^(1/4) = 2.24 meV. -/
def Eobs : ℝ := 2.24

/-- With c free, every positive density is realised: m1 carries no information. -/
theorem nuq_coef_free (m1 : ℝ) (hm1 : 0 < m1) :
    ∀ rho : ℝ, 0 < rho → ∃ c : ℝ, 0 < c ∧ rhoNuQ c m1 = rho := by
  sorry

/-- With c = 1 frozen, matching the observed density forces m1 = Eobs exactly. -/
theorem nuq_fixed_predicts (m1 : ℝ) (hm1 : 0 ≤ m1)
    (h : rhoNuQ 1 m1 = Eobs ^ 4) : m1 = Eobs := by
  sorry

/-- Even at c = 1, free m1 bijects with the density: inputting m1 is observing rho. -/
theorem nuq_m1_input :
    Set.BijOn (fun m1 : ℝ => rhoNuQ 1 m1) {x | 0 ≤ x} {y | 0 ≤ y} := by
  sorry

/-- NUQ does not discharge stability: under A1 additivity the bare term retunes as before. -/
theorem nuq_a1_reapplies (m1 Δ : ℝ) (κ τ : ℝ)
    (hκ : 0 < κ) (hΔ : 2 * τ < |κ * Δ|) :
    ∀ bare : ℝ, |bare + rhoNuQ 1 m1 + κ * Δ| ≤ τ →
      bare ∈ Set.Icc (-(rhoNuQ 1 m1) - κ * Δ - τ) (-(rhoNuQ 1 m1) - κ * Δ + τ) := by
  sorry

end ImaginedCosmos.Census.NuQ
