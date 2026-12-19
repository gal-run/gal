import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftPlanarFrame

theorem gegenbauer_dimension_comparison (k ell : ℝ)
    (hk : 0 ≤ k) (hell : 0 ≤ ell) :
    2 * k + ell + 1 ≤ 2 * ((k + 1) * (k + ell + 1)) := by
  nlinarith [sq_nonneg k, mul_nonneg hk hell]

theorem planar_sheet_density (r a : ℝ) (hr : r ≠ 0) :
    (2 * a / r) ^ 2 * r = (8 * a / r) * (a / 2) := by
  field_simp [hr] <;> ring

theorem derivative_dimension_bound (d : ℝ) (hd : 1 ≤ d) :
    d ^ 2 ≤ d ^ 3 := by
  nlinarith [mul_nonneg (sq_nonneg d) (sub_nonneg.mpr hd)]

theorem pair_and_clock_exponents :
    (2 + (1 / 2 : ℝ) - 1 / 4 + 1 = 13 / 4) ∧
    (2 * ((13 : ℝ) / 4) = 13 / 2) ∧
    ((13 : ℝ) / 2 - 1 / 12 = 77 / 12) ∧
    ((13 : ℝ) / 2 - 2 = 9 / 2) := by
  norm_num

theorem planar_weighted_tail_power :
    2 * (1 - 1 / (96 : ℝ)) - 1 / 24 = 31 / 16 := by
  norm_num

theorem planar_exterior_shell_powers :
    (4 * ((13 : ℝ) / 2 - (10 / 3) * (31 / 16) - 1 / 12) = -1 / 6) ∧
    (1 + 4 * ((13 : ℝ) / 2 - (7 / 2) * (31 / 16) - 1 / 12) = -11 / 24) := by
  norm_num

theorem planar_one_line_change_power :
    1 + 4 * ((77 : ℝ) / 12) - 14 * (31 / 16) = -11 / 24 := by
  norm_num

theorem planar_contact_tail_power :
    (1 - 2 / (96 : ℝ) = 47 / 48) ∧
    (1 + 4 * ((9 : ℝ) / 2) - 20 * (47 / 48) = -7 / 12) := by
  norm_num

end ImaginedCosmos.Census.GftPlanarFrame
