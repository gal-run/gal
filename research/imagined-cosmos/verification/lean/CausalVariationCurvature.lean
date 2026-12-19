import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic

/-! Exact statements behind the test of Barrow and Shaw's curvature prediction (arXiv:1105.3105, eq. 3).
`N` and `D` stand for the two integrals of that equation in units of the Hubble constant, `ζ` for the
baryon parameter and `Ωb` for the baryon density. The predicted curvature parameter is `-3 ζ Ωb N / D`. -/
noncomputable section

namespace CausalVariationCurvature

/-- The weight in the denominator of eq. 3. -/
theorem weight (τ0 τ : ℝ) : 4 * (τ0 - τ) + 6 * τ = 4 * τ0 + 2 * τ := by ring

/-- With positive integrals, baryon parameter and baryon density the predicted curvature parameter is negative. -/
theorem curvature_negative (ζ Ωb N D : ℝ) (hζ : 0 < ζ) (hb : 0 < Ωb) (hN : 0 < N) (hD : 0 < D) :
    -(3 * ζ * Ωb * N / D) < 0 := by
  have : 0 < 3 * ζ * Ωb * N / D := by positivity
  linarith

/-- At fixed integrals the prediction is proportional to the baryon parameter. -/
theorem curvature_linear (c ζ Ωb N D : ℝ) : -(3 * (c * ζ) * Ωb * N / D) = c * (-(3 * ζ * Ωb * N / D)) := by ring

/-- A larger baryon parameter gives a more negative prediction. -/
theorem curvature_monotone (ζ₁ ζ₂ Ωb N D : ℝ) (h : ζ₁ < ζ₂) (hb : 0 < Ωb) (hN : 0 < N) (hD : 0 < D) :
    -(3 * ζ₂ * Ωb * N / D) < -(3 * ζ₁ * Ωb * N / D) := by
  have hpos : 0 < 3 * Ωb * N / D := by positivity
  have e1 : 3 * ζ₁ * Ωb * N / D = ζ₁ * (3 * Ωb * N / D) := by ring
  have e2 : 3 * ζ₂ * Ωb * N / D = ζ₂ * (3 * Ωb * N / D) := by ring
  rw [e1, e2]
  nlinarith

/-- Matter only: the two integrals are 4/3465 and 8/539, and the prediction is `-(7/30) ζ Ωb`. -/
theorem matter_only (ζ Ωb : ℝ) : -(3 * ζ * Ωb * (4 / 3465 : ℝ) / (8 / 539)) = -(7 / 30) * ζ * Ωb := by
  ring

end CausalVariationCurvature
