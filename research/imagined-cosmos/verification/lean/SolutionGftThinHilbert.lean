import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftThinHilbert

theorem legendre_mode_order (n l : ℝ) (hl : 0 ≤ l) (hln : l ≤ n) :
    l * (l + 1) ≤ n * (n + 1) := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hln)
    (show 0 ≤ n + l + 1 by linarith)]

theorem bessel_sum_square (a b x : ℝ) :
    (x * (a + b) / 2) ^ 2 ≤ x ^ 2 * (a ^ 2 + b ^ 2) / 2 := by
  nlinarith [mul_nonneg (sq_nonneg x) (sq_nonneg (a - b))]

theorem chord_trace_scaling (s : ℝ) :
    ((-1 : ℝ) / 2 + (6 / 5) * (1 - s) = 7 / 10 - 6 * s / 5) ∧
    ((7 : ℝ) / 10 + 1 / 2 + 7 / 4 = 59 / 20) ∧
    ((3 : ℝ) / 2 - 2 * (2 / 5) = 7 / 10) ∧
    ((1 : ℝ) / 2 + (2 / 5) / 2 = 7 / 10) := by
  constructor
  · ring
  norm_num

theorem chiral_to_rate_scaling (s : ℝ) :
    (2 * ((59 : ℝ) / 20 - 6 * s / 5) = 59 / 10 - 12 * s / 5) ∧
    (2 * ((1 : ℝ) / 2 + s) - 1 = 2 * s) := by
  constructor <;> ring

theorem small_cover_shell_powers (s : ℝ) :
    (4 * ((59 : ℝ) / 10 - 12 * s / 5) + 4 = 138 / 5 - 48 * s / 5) ∧
    (4 * ((59 : ℝ) / 10 - 12 * s / 5) + 2 + 2 * s = 128 / 5 - 38 * s / 5) := by
  constructor <;> ring

theorem one_zero_shell_powers (s : ℝ) :
    (2 * ((59 : ℝ) / 10 - 12 * s / 5) + 2 * s = 59 / 5 - 14 * s / 5) ∧
    (2 * ((59 : ℝ) / 10 - 12 * s / 5) + 2 = 69 / 5 - 24 * s / 5) := by
  constructor <;> ring

theorem strengthened_thresholds :
    (-(3 : ℝ) + (138 / 5) * (5 / 46) = 0) ∧
    (-(1 : ℝ) + (128 / 5) * (5 / 128) = 0) ∧
    (-(1 : ℝ) + (59 / 5) * (5 / 59) = 0) ∧
    (-(3 : ℝ) + (69 / 5) * (5 / 23) = 0) := by
  norm_num

theorem explicit_small_cover_powers :
    (-(3 : ℝ) + 8 / 128 + (138 / 5 - (48 / 5) / 128) / 28 = -2189 / 1120) ∧
    (-(1 : ℝ) + 6 / 128 + (128 / 5 - (38 / 5) / 128) / 28 = -367 / 8960) := by
  norm_num

end ImaginedCosmos.Census.GftThinHilbert
