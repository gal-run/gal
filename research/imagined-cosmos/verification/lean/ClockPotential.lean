import Mathlib

/-!
The metric interpretation of each symbol precedes this algebra. The checks
cover the bilateral Doppler product, the odd-mode ambiguity, signed-window
recovery and the sharp covariance limits for two marginal uncertainties.
-/

namespace ImaginedCosmos.ClockPotential

theorem bilateral_doppler_product (lapse gamma v : ℝ)
    (radial : gamma ^ 2 * (1 - v ^ 2) = 1) :
    (lapse * gamma * (1 + v)) * (lapse * gamma * (1 - v)) = lapse ^ 2 := by
  calc
    _ = lapse ^ 2 * (gamma ^ 2 * (1 - v ^ 2)) := by ring
    _ = _ := by rw [radial, mul_one]

theorem odd_gauge_direction (p g dg beta gamma h dh s : ℝ) :
    let p₂ := p - s * dh - beta * h - gamma * (2 * g * h + h ^ 2)
    p₂ + s * (dg + dh) + beta * (g + h) + gamma * (g + h) ^ 2 =
      p + s * dg + beta * g + gamma * g ^ 2 := by
  dsimp
  ring

theorem matched_velocity_weights {V : Type*} [AddCommGroup V] [Module ℝ V]
    (time odd positive negative : V →ₗ[ℝ] ℝ)
    (decomposition : odd = time - positive + negative) (g : V) :
    odd g + positive g - negative g = time g := by
  rw [decomposition]
  simp only [LinearMap.add_apply, LinearMap.sub_apply]
  ring

theorem marginal_covariance_bounds (p w covariance : ℝ)
    (lower : -(p * w) ≤ covariance) (upper : covariance ≤ p * w) :
    (p - w) ^ 2 ≤ p ^ 2 + w ^ 2 - 2 * covariance ∧
      p ^ 2 + w ^ 2 - 2 * covariance ≤ (p + w) ^ 2 := by
  constructor <;> nlinarith

#print axioms bilateral_doppler_product
#print axioms odd_gauge_direction
#print axioms matched_velocity_weights
#print axioms marginal_covariance_bounds

end ImaginedCosmos.ClockPotential
