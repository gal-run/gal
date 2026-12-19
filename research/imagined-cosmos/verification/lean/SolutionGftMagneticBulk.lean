import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace ImaginedCosmos.Census.GftMagneticBulk

theorem relative_casimir_expansion (a b t : ℝ) :
    b ^ 2 * (a * (a + 1)) + a ^ 2 * (b * (b + 1)) -
      a * b * (t - a * (a + 1) - b * (b + 1)) =
        a * b * ((a + b) * (a + b + 2) - t) := by
  ring

theorem relative_defect (a d : ℝ) :
    a * (a + 2) - (a - d) * (a - d + 1) =
      a * (1 + 2 * d) + d * (1 - d) := by
  ring

theorem relative_commutator_numerator (a b u v : ℝ) :
    b ^ 2 * u + a ^ 2 * v =
      a * b * (u + v) + (b - a) * (b * u - a * v) := by
  ring

theorem adjacent_triangle_products (a b d : ℝ) :
    (a + b - d) ^ 2 - (a - b) ^ 2 = (2 * a - d) * (2 * b - d) ∧
    (a + b + 1) ^ 2 - (a + b - d) ^ 2 = (d + 1) * (2 * (a + b) + 1 - d) := by
  constructor <;> ring

theorem magnetic_height_factor (a d delta h : ℝ) :
    (a - d) ^ 2 - (a - delta - h) ^ 2 =
      (h + delta - d) * (2 * a - d - delta - h) := by
  ring

theorem reduced_norm_recurrence (a b l : ℝ) :
    (l + 1) * (l ^ 2 - (a - b) ^ 2) * ((a + b + 1) ^ 2 - l ^ 2) +
      l * ((l + 1) ^ 2 - (a - b) ^ 2) * ((a + b + 1) ^ 2 - (l + 1) ^ 2) =
    (2 * l + 1) * (4 * l * (l + 1) * a * (a + 1) -
      (l * (l + 1) + (a - b) * (a + b + 1)) ^ 2) := by
  ring

theorem edge_second_moment (d h : ℝ) :
    (2 * d + 1) * h + d + 1 / 2 = (2 * d + 1) * (2 * h + 1) / 2 := by
  ring

theorem latitude_variance (h d : ℝ) :
    (1 - (1 - h) ^ 2) * (2 * d + 1) / 2 =
      h * (2 - h) * (2 * d + 1) / 2 := by
  ring

end ImaginedCosmos.Census.GftMagneticBulk
