import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftRadialTensors

theorem diagonal_casimir_coefficients (j m : ℝ) :
    (j * (j + 1) - m * (m + 1)) + (j * (j + 1) - m * (m - 1)) =
      2 * (j * (j + 1) - m ^ 2) := by
  ring

theorem adjacent_jump_square (a b : ℝ) :
    (a - b) ^ 2 ≤ 2 * a ^ 2 + 2 * b ^ 2 := by
  nlinarith [sq_nonneg (a + b)]

theorem radial_dual_weight (u : ℝ) (hu : u ≠ 0) (hv : 1 - u ^ 2 ≠ 0) :
    1 / (u ^ 2 * (1 - u ^ 2)) = 1 / u ^ 2 + 1 / (1 - u ^ 2) := by
  field_simp [hu, hv] <;> ring

theorem radial_inverse_power (d : ℝ) (hd : d ≠ 0) :
    d ^ 2 * (1 / d ^ 2) = 1 := by
  field_simp [hd]

theorem tensor_conditioned_scaling :
    ((3 : ℝ) / 2 - 1 = 1 / 2) ∧
    (2 - (1 : ℝ) / 4 + 1 / 2 + 1 / 2 = 11 / 4) ∧
    (2 * ((11 : ℝ) / 4) - 1 / 12 = 65 / 12) ∧
    ((11 : ℝ) / 2 - 2 = 7 / 2) := by
  norm_num

theorem tensor_exterior_graph_powers :
    (4 * ((11 : ℝ) / 2 - (17 / 6) * (31 / 16) - 1 / 12) = -7 / 24) ∧
    (1 + 4 * ((11 : ℝ) / 2 - 3 * (31 / 16) - 1 / 12) = -7 / 12) ∧
    (1 + 4 * ((65 : ℝ) / 12) - 12 * (31 / 16) = -7 / 12) ∧
    (1 + 4 * ((7 : ℝ) / 2) - 16 * (47 / 48) = -2 / 3) := by
  norm_num

theorem tensor_limiting_thresholds :
    ((11 : ℝ) / 2 - (130 / 47) * (47 / 24) = 1 / 12) ∧
    (1 + 4 * ((11 : ℝ) / 2 - (136 / 47) * (47 / 24) - 1 / 12) = 0) ∧
    (1 + 4 * ((65 : ℝ) / 12) - (544 / 47) * (47 / 24) = 0) ∧
    (1 + 4 * ((7 : ℝ) / 2) = 15) := by
  norm_num

theorem weighted_legendre_energy_bound (ell : ℝ) (hell : 0 ≤ ell) :
    2 * ell * (ell + 1) / (2 * ell + 1) ≤ 2 * ell := by
  apply (div_le_iff₀ (show 0 < 2 * ell + 1 by linarith)).2
  nlinarith [sq_nonneg ell]

end ImaginedCosmos.Census.GftRadialTensors
