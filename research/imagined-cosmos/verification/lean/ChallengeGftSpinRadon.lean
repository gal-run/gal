import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
open scoped BigOperators

namespace ImaginedCosmos.Census.GftSpinRadon

noncomputable def forwardDiff : ℕ → (ℕ → ℝ) → ℕ → ℝ
  | 0, f, k => f k
  | n + 1, f, k => forwardDiff n f (k + 1) - forwardDiff n f k

theorem integer_spin_shell_weight_sum (j : ℕ) :
    (∑ k ∈ Finset.range (j + 1), (2 * k + 1)) = (j + 1) ^ 2 := by
  sorry

theorem half_integer_spin_shell_weight_sum (m : ℕ) :
    (∑ k ∈ Finset.range m, (2 * (k + 1))) = m * (m + 1) := by
  sorry

theorem radial_negative_moment_in_transformed_coordinate (u c q : ℝ)
    (hu : 0 < u) (hq : 0 ≤ q) :
    (Real.sqrt (u ^ 2 + c ^ 2)) ^ (-q) ≤ u ^ (-q) := by
  sorry

theorem gaussian_eight_leg_spin_exponent :
    5 * (3 : ℚ) + 3 * (3 - (1 / 6)) = 47 / 2 := by
  sorry

theorem enough_local_subtractions_give_negative_shell_exponent (D alpha m : ℝ)
    (h : D < alpha * (m + 1)) :
    D - alpha * (m + 1) < 0 := by
  sorry

theorem mixed_spin_absolute_volume_window_width (J A t d : ℝ) :
    (((t - d) / (J * A)) - ((-t - d) / (J * A))) / 2 = t / (J * A) := by
  sorry

theorem iterated_exponential_forward_difference (A z : ℝ) (n k : ℕ) :
    forwardDiff n (fun r => A * z ^ r) k = A * z ^ k * (z - 1) ^ n := by
  sorry

theorem signed_exponential_forward_difference_pos (A z : ℝ) (n k : ℕ)
    (hA : 0 < A) (hz : 0 < z) (hz1 : z < 1) :
    0 < (-1 : ℝ) ^ n * forwardDiff n (fun r => A * z ^ r) k := by
  sorry

theorem dyadic_mixed_spin_harmonic_lower_bound (N : ℕ) (hN : 0 < N) :
    (1 / 2 : ℝ) ≤ ∑ k ∈ Finset.range N, 1 / ((N : ℝ) + k) := by
  sorry

theorem dyson_relative_norm_below_half (x : ℝ) (hx : |x| ≤ 1 / 2) :
    1 / 2 ≤ |1 - x| := by
  sorry

end ImaginedCosmos.Census.GftSpinRadon
