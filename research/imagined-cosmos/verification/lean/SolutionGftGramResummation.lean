import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftGramResummation

theorem trace_generating_denominator (s t x y z : ℝ) :
    1 - 2 * (1 - x) * s - 2 * (1 - y) * t + s ^ 2 + t ^ 2 +
      2 * (1 - z) * s * t =
    (1 - s - t) ^ 2 + 2 * (x * s + y * t - z * s * t) := by
  ring

theorem expansion_remaining_degree (a b x y z : ℤ) :
    2 * (x + y + z) + 1 + ((a - x - z) + (b - y - z)) =
      a + b + x + y + 1 := by
  ring

theorem expansion_spin_degree (x y z : ℕ) :
    (x + z) + (y + z) + (x + y) = 2 * (x + y + z) := by
  ring

theorem gram_determinant_polynomial (a b c x y z : ℝ) :
    a * (b * c - z ^ 2) - x * (x * c - y * z) + y * (x * z - b * y) =
      a * b * c + 2 * x * y * z - a * z ^ 2 - b * y ^ 2 - c * x ^ 2 := by
  ring

theorem gaussian_factor_ratio_step (n : ℝ) :
    (2 * n + 1) * (2 * n + 2) * (2 * n + 3) =
      (2 * n + 1) * (2 * n + 2) * (2 * (n + 3 / 2)) := by
  ring

theorem beta_gamma_ratio_step (n : ℝ) :
    2 * (n + 3 / 2) * (n + 1) = (2 * n + 3) * (n + 1) := by
  ring

theorem principal_change_of_variables (r c g : ℝ) :
    (r * c * g) * c ^ 2 = r * c ^ 3 * g := by
  ring

theorem normalized_odd_even_sign (a : ℝ) : (-a) * (-a) = a ^ 2 := by
  ring

end ImaginedCosmos.Census.GftGramResummation
