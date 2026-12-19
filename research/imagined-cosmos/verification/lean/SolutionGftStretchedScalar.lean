import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftStretchedScalar

theorem curvature_cancellation (r s c : ℝ) (h : c ^ 2 + s ^ 2 = 1) :
    -s * ((1 + c ^ 2 - s ^ 2) * r - 4 * s * c) +
      c * (2 * s * c * r - 2 * (1 - c ^ 2 + s ^ 2)) = 0 := by
  calc
    _ = (s * r + 2 * c) * (c ^ 2 + s ^ 2 - 1) := by ring
    _ = 0 := by rw [h, sub_self, mul_zero]

theorem transverse_quadratic (a b c t : ℝ) :
    (t * c ^ 2 * a) ^ 2 + (t * c * b) ^ 2 =
      t ^ 2 * (c ^ 4 * a ^ 2 + c ^ 2 * b ^ 2) := by
  ring

theorem radial_trigonometric_weight (s : ℝ) :
    2 * s * (3 * s - 4 * s ^ 3) =
      (1 - 2 * s ^ 2) - (1 - 8 * s ^ 2 + 8 * s ^ 4) := by
  ring

theorem folded_root_curvature (r : ℝ) (hr : r ≠ 0) :
    (r * (r ^ 2 + 9) / 4) * ((r ^ 2 + 3) / (2 * r ^ 2)) =
      (r ^ 2 + 9) * (r ^ 2 + 3) / (8 * r) := by
  field_simp [hr]
  <;> ring

theorem laguerre_first_factorial (n : ℝ) :
    -1 + 2 * (n + 1) = 2 * n + 1 := by
  ring

theorem laguerre_second_factorial (n : ℝ) :
    1 - 4 * (n + 1) + 2 * (n + 1) * (n + 2) = 2 * n ^ 2 + 2 * n + 1 := by
  ring

theorem high_frequency_prefactor (p : ℝ) (hp : p ≠ 0) :
    (2 / p) * (2 / 3) = 4 / (3 * p) := by
  field_simp [hp]
  <;> ring

theorem retained_coefficient_lower (a b err : ℝ) (h1 : b - err ≤ a)
    (h2 : err ≤ b / 2) :
    a ≥ b / 2 := by
  linarith

end ImaginedCosmos.Census.GftStretchedScalar
