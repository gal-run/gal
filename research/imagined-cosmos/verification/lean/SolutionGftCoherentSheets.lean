import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentSheets

theorem gram_discriminant (a b c : ℝ) :
    (a + b) ^ 2 - ((a - b) ^ 2 + 4 * c ^ 2) = 4 * (a * b - c ^ 2) := by
  ring

theorem angular_lower_average (t a b : ℝ) (ha : a ≤ t) (hb : b ≤ t) :
    (a + b) / 2 ≤ t := by
  linarith

theorem projective_quaternion_gap (d : ℝ) (h0 : 0 ≤ d) (h1 : d ≤ 1) :
    1 - d ≤ 1 - d ^ 2 ∧ 1 - d ^ 2 ≤ 2 * (1 - d) := by
  constructor
  · nlinarith [mul_nonneg h0 (sub_nonneg.mpr h1)]
  · nlinarith [sq_nonneg (1 - d)]

theorem radial_cancellation_identity (r s x : ℝ) :
    r ^ 2 + s ^ 2 + 2 * r * s * x = (r - s) ^ 2 + 2 * r * s * (1 + x) := by
  ring

theorem diagonal_local_power :
    (3 / 2 : ℝ) - 1 / 2 - 1 = 0 ∧ (3 / 2 : ℝ) - 2 = -1 / 2 := by
  norm_num

theorem separated_sheet_power (s : ℝ) (h : 1 / 4 < s) :
    -s + (1 - 2 * s) / 2 = 1 / 2 - 2 * s ∧ 1 / 2 - 2 * s < 0 := by
  constructor
  · ring
  · linarith

theorem radial_defect_integrability (s : ℝ) (h : 1 / 4 < s) :
    2 * (1 - (3 / 8 : ℝ)) > 1 ∧ 2 * s + 2 * (3 / 8 : ℝ) > 1 := by
  constructor
  · norm_num
  · linarith

theorem mixed_fourier_tail_balance (p gamma : ℝ) :
    (p + 3 + gamma) - (p + 3) = gamma := by
  ring

end ImaginedCosmos.Census.GftCoherentSheets
