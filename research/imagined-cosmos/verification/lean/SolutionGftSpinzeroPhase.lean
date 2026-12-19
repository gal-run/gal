import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSpinzeroPhase

theorem transverse_product_is_orthogonal (cx cy cz dx dy dz : ℝ) :
    cx * (cy * dz - cz * dy) + cy * (cz * dx - cx * dz) +
      cz * (cx * dy - cy * dx) = 0 := by
  ring

theorem scaled_phase_lower (a b t : ℝ) :
    a ^ 2 ≤ a ^ 2 + t ^ 2 * b ^ 2 ∧
      t ^ 2 * b ^ 2 ≤ a ^ 2 + t ^ 2 * b ^ 2 := by
  have hp := mul_nonneg (sq_nonneg t) (sq_nonneg b)
  constructor <;> linarith [sq_nonneg a]

theorem small_area_budget (q : ℝ) (hq : 0 ≤ q) (hq1 : q ≤ 1) :
    (9 / 10 : ℝ) - 2 * (2 / 15) - 1 / 2 = 2 / 15 ∧
    2 * q / 3 ≤ 2 - q / 2 - (2 / 15) * (2 - q) ∧
    (1 - 2 / 15 : ℝ) > 9 / 10 - 2 * (2 / 15) := by
  constructor
  · norm_num
  constructor <;> linarith

theorem large_area_tail_powers :
    (8 + (10 : ℝ) * (9 / 10) = 17) ∧
    (17 - (9 / 2 : ℝ) * (4 - 1 / 24) = -13 / 16) ∧
    (17 - (37 / 8 : ℝ) * (4 - 1 / 24) = -251 / 192) ∧
    (17 - (35 / 2 : ℝ) * (4 - 1 / 24) = -2509 / 48) := by
  norm_num

theorem small_area_tail_powers :
    ((2 / 15 : ℝ) * (2 - 95 / 96) = 97 / 720) ∧
    (2 * (95 : ℝ) / 96 - 1 / 24 = 31 / 16) ∧
    (8 + (95 : ℝ) / 96 - 2 * (97 / 720) - (9 / 2) * (31 / 16) = 1 / 720) ∧
    (8 + (95 : ℝ) / 96 - 2 * (97 / 720) - (37 / 8) * (31 / 16) = -1387 / 5760) ∧
    (8 + (95 : ℝ) / 96 - 2 * (97 / 720) - (35 / 2) * (31 / 16) = -9067 / 360) := by
  norm_num

theorem full_graph_tail_powers :
    (4 * ((1 : ℝ) / 720 - 1 / 12) = -59 / 180) ∧
    (1 + 4 * ((-1387 : ℝ) / 5760 - 1 / 12) = -427 / 1440) ∧
    (1 + 3 * ((127 : ℝ) / 16) - 9067 / 360 - 1 / 12 = -329 / 720) := by
  norm_num

theorem area_component_shell_powers :
    (1 + 4 * (8 - (13 / 6 : ℝ) * (4 - 1 / 24) - 1 / 12) = -59 / 36) ∧
    (1 + 4 * (8 + ((47 : ℝ) / 48) / 2 - 3 * (2 + 47 / 48 - 1 / 24) - 1 / 12) = -5 / 8) ∧
    (1 + 3 * ((127 : ℝ) / 16) + 8 + (47 / 48) / 2 - 1 / 12 -
      (23 / 2) * (2 + 47 / 48 - 1 / 24) = -9 / 16) := by
  norm_num

theorem revised_contact_tail_power :
    (17 - 28 * (4 - 1 : ℝ) = -67) ∧
    (1 + 3 * ((13 : ℝ) / 2) + 6 + 95 / 96 - 2 * (97 / 720) -
      28 * (2 * (95 / 96) - 1) = -283 / 1440) := by
  norm_num

end ImaginedCosmos.Census.GftSpinzeroPhase
