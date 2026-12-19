import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftStretchedRacah

theorem racah_single_term_index (a b d e : ℝ) :
    a + b + d + e = d + b + (a + e) := by
  ring

theorem centered_adjacent_products (a b c : ℝ) :
    (b + c - a + 1) * (a + b - c) =
      (b + 1 / 2) ^ 2 - ((c + 1) - (a + 1 / 2)) ^ 2 ∧
    (a + c - b + 1) * (a + b + c + 2) =
      ((a + 1 / 2) + (c + 1)) ^ 2 - (b + 1 / 2) ^ 2 := by
  constructor <;> ring

theorem adjacent_numerator_gap (a e c x y : ℝ) :
    (2 * a * c + x) * (2 * e * c + y) -
      (2 * a * c - x) * (2 * e * c - y) = 4 * c * (e * x + a * y) := by
  ring

theorem stewart_weighted_root (a b d e c : ℝ) :
    e * (b ^ 2 - a ^ 2 - c ^ 2) + a * (d ^ 2 - e ^ 2 - c ^ 2) =
      e * b ^ 2 + a * d ^ 2 - (a + e) * (a * e + c ^ 2) := by
  ring

theorem center_denominator_height (a e c h : ℝ) :
    (2 * a * c - 2 * a * h) * (2 * e * c + 2 * e * h) =
      4 * a * e * (c ^ 2 - h ^ 2) := by
  ring

theorem fixed_slack_adjacent_terms (a e l s n : ℝ) :
    ((a + s) + (s + n) - a + 1) * ((e + l - s) + (s + n) - e + 1) =
      (2 * s + n + 1) * (l + n + 1) ∧
    (a + (a + s) - (s + n)) * ((e + l - s) + e - (s + n)) =
      (2 * a - n) * (2 * (e - s) + l - n) := by
  constructor <;> ring

theorem hard_edge_mass_gap (a e s : ℝ) :
    (a + s) * e - a * (e - s) = s * (a + e) := by
  ring

theorem saturated_shell_powers :
    (4 : ℝ) - 4 - 1 / 2 = -1 / 2 ∧ (3 : ℝ) - 4 = -1 := by
  norm_num

end ImaginedCosmos.Census.GftStretchedRacah
