import Mathlib.Data.Real.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftRadialMellin

theorem oscillator_forcing (f second nu potential : ℝ)
    (h : second + (nu ^ 2 - potential) * f = 0) :
    second + nu ^ 2 * f = potential * f := by
  linear_combination h

theorem translated_mellin_weight (a x : ℝ) :
    Real.exp (-(a + x) / 2) = Real.exp (-a / 2) * Real.exp (-x / 2) := by
  rw [← Real.exp_add]
  congr 1
  ring

theorem gaussian_cross_term (a b : ℝ) :
    2 * a * b ≤ a ^ 2 + b ^ 2 := by
  nlinarith [sq_nonneg (a - b)]

theorem mellin_piece_scaling :
    ((3 : ℝ) / 2 - 1 / 4 = 5 / 4) ∧
    ((1 : ℝ) / 2 + (3 / 2) / 2 = 5 / 4) ∧
    ((5 : ℝ) / 4 - 1 = 1 / 4) := by
  norm_num

theorem mellin_full_line_powers :
    (2 - (1 : ℝ) / 4 + 1 / 2 + 1 / 4 = 5 / 2) ∧
    (2 * ((5 : ℝ) / 2) - 1 / 12 = 59 / 12) ∧
    ((5 : ℝ) - 2 = 3) := by
  norm_num

theorem mellin_exterior_shell_powers :
    (4 * (5 - (8 / 3 : ℝ) * (31 / 16) - 1 / 12) = -1) ∧
    (1 + 4 * (5 - (11 / 4 : ℝ) * (31 / 16) - 1 / 12) = -31 / 48) ∧
    (1 + 4 * ((59 : ℝ) / 12) - 11 * (31 / 16) = -31 / 48) := by
  norm_num

theorem mellin_contact_tail_power :
    1 + 4 * (3 : ℝ) - 14 * (47 / 48) = -17 / 24 := by
  norm_num

theorem mellin_limiting_thresholds :
    (5 - (118 / 47 : ℝ) * (47 / 24) = 1 / 12) ∧
    (1 + 4 * (5 - (124 / 47 : ℝ) * (47 / 24) - 1 / 12) = 0) ∧
    (1 + 4 * ((59 : ℝ) / 12) - (496 / 47) * (47 / 24) = 0) ∧
    (1 + 4 * (3 : ℝ) = 13) := by
  norm_num

end ImaginedCosmos.Census.GftRadialMellin
