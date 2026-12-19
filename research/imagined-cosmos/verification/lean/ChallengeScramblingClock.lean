import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
namespace ImaginedCosmos.Census.ScramblingClock

noncomputable def gravityFactor (d : ℝ) : ℝ := 1 + 3*d/2

noncomputable def clockHubble (s d h t : ℝ) : ℝ := h / (1 + (s/gravityFactor d)*h*t)

noncomputable def clockPotential (s d h vacuum t : ℝ) : ℝ :=
  (3*gravityFactor d-2*s)*(clockHubble s d h t)^2-vacuum

noncomputable def kineticFactor (s d : ℝ) : ℝ := 2*(3-4*s)+9*d

noncomputable def kineticDenominator (s d : ℝ) : ℝ := 2*(3-2*s)^2+9*(3-s)*d

noncomputable def kineticCoefficient (s d : ℝ) : ℝ :=
  -3*s*kineticFactor s d/kineticDenominator s d

noncomputable def waveTerm (s d : ℝ) : ℝ := 20*(3-2*s)+12*(9-2*s)*d+27*d^2

noncomputable def waveSpeed (s d q : ℝ) : ℝ :=
  (9*d*(2+3*d)*q+s*waveTerm s d)/(-3*s*(2+3*d)*kineticFactor s d)

noncomputable def waveThreshold (s d : ℝ) : ℝ := -s*waveTerm s d/(9*d*(2+3*d))

noncomputable def neutrinoResidual (s integral : ℝ) : ℝ :=
  -3*s*integral/((2*s-4)*(2*s-3)*(2*s-2))

theorem arbitrary_vacuum_initial_scale (s d h vacuum : ℝ) :
    clockHubble s d h 0 = h ∧
    3*gravityFactor d*h^2 = vacuum+clockPotential s d h vacuum 0+2*s*h^2 := by
  sorry

theorem reconstructed_positive_vacuum_history (s d h vacuum t : ℝ)
    (hs : 0 ≤ s) (hd : 0 ≤ d) (hh : 0 < h) (ht : 0 ≤ t) :
    0 < clockHubble s d h t ∧
    HasDerivAt (clockHubble s d h) (-(s/gravityFactor d)*(clockHubble s d h t)^2) t ∧
    3*gravityFactor d*(clockHubble s d h t)^2 =
      vacuum+clockPotential s d h vacuum t+2*s*(clockHubble s d h t)^2 := by
  sorry

theorem fixed_lapse_matching_transmits_additive_vacuum_shift (s d v r delta y₁ y₂ : ℝ)
    (hs : s < 3/4) (hd : 0 ≤ d)
    (h₁ : (3*gravityFactor d-2*s)*y₁ = r+v)
    (h₂ : (3*gravityFactor d-2*s)*y₂ = r+delta+v) :
    y₂-y₁ = delta/(3*gravityFactor d-2*s) := by
  sorry

theorem residual_positivity_requires_positive_scrambling (s integral : ℝ)
    (hs : s < 1) (hi : 0 < integral) :
    0 < neutrinoResidual s integral ↔ 0 < s := by
  sorry

theorem positive_scrambling_is_ghost_for_nonnegative_deformation (s d : ℝ)
    (hs : 0 < s) (hsmall : s < 3/4) (hd : 0 ≤ d) :
    kineticCoefficient s d < 0 := by
  sorry

theorem positive_neutrino_residual_excludes_ghost_free_clock (s d integral : ℝ)
    (hsmall : s < 3/4) (hd : 0 ≤ d) (hi : 0 < integral)
    (hscale : 0 < neutrinoResidual (s/gravityFactor d) integral) :
    kineticCoefficient s d < 0 := by
  sorry

theorem negative_scrambling_gives_positive_clock_kinetic (s d : ℝ)
    (hs : s < 0) (hd : 0 ≤ d) : 0 < kineticCoefficient s d := by
  sorry

theorem minimal_negative_clock_has_negative_gradient_at_every_wavenumber (s q : ℝ)
    (hs : s < 0) : waveSpeed s 0 q < 0 := by
  sorry

theorem extended_clock_exact_gradient_threshold (s d q : ℝ)
    (hs : s < 0) (hd : 0 < d) :
    0 ≤ waveSpeed s d q ↔ waveThreshold s d ≤ q := by
  sorry

theorem exact_threshold_exceeds_leading_approximation (s d : ℝ)
    (hs : s < 0) (hd : 0 < d) :
    -10*s/(3*d) < waveThreshold s d := by
  sorry

end ImaginedCosmos.Census.ScramblingClock
