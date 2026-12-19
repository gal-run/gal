import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualLowSource

theorem shifted_plane_cancels_linear_phase (u₁ u₂ w₁ w₂ x₁ x₂ a : ℝ)
    (ha : a ≠ 0) :
    u₁*x₁+u₂*x₂+(u₁*(w₂-a*x₁)-u₂*(w₁+a*x₂))/a =
      (u₁*w₂-u₂*w₁)/a := by
  field_simp
  <;> ring

theorem chirp_translation_unit_jacobian (a b c d : ℝ) :
    (a+c-a)*(b+d-b) = c*d := by
  ring

theorem planar_weight_dilation (r t : ℝ) :
    (r*t)*(r*t) = r^2*t^2 := by
  ring

theorem preconditioned_gram_entry (a b c : ℝ) :
    (1+a)^2+b^2+c^2-1 = 2*a+a^2+b^2+c^2 := by
  ring

theorem relative_gram_lower (a b c : ℝ) (ha : -(1/4) ≤ a) :
    1/2 ≤ (1+a)^2+b^2+c^2 := by
  nlinarith [sq_nonneg (a+1/4),sq_nonneg b,sq_nonneg c]

theorem dyadic_sinc_cutoff_balance (epsilon alpha beta : ℝ)
    (h : 4*epsilon+3*alpha < 2*beta) :
    4*epsilon+3*(alpha+beta)-5*beta < 0 := by
  linarith

theorem noncompact_low_source_volume (epsilon alpha nu : ℝ)
    (h : 4*epsilon+3*alpha < nu) :
    4*epsilon+3*alpha-nu < 0 := by
  linarith

theorem angular_shift_derivative_ratio (p r rho : ℝ)
    (hr : r ≠ 0) (hz : rho ≠ 0) :
    (p^2+p*rho)/(r*rho) = p^2/(r*rho)+p/r := by
  field_simp
  <;> ring

end ImaginedCosmos.Census.GftCoherentDualLowSource
