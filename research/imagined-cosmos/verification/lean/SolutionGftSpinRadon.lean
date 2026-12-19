import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace ImaginedCosmos.Census.GftSpinRadon

noncomputable def forwardDiff : ℕ → (ℕ → ℝ) → ℕ → ℝ
  | 0, f, k => f k
  | n + 1, f, k => forwardDiff n f (k + 1) - forwardDiff n f k

theorem integer_spin_shell_weight_sum (j : ℕ) :
    (∑ k ∈ Finset.range (j + 1), (2 * k + 1)) = (j + 1) ^ 2 := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [Finset.sum_range_succ, ih]
    ring

theorem half_integer_spin_shell_weight_sum (m : ℕ) :
    (∑ k ∈ Finset.range m, (2 * (k + 1))) = m * (m + 1) := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Finset.sum_range_succ, ih]
    ring

theorem radial_negative_moment_in_transformed_coordinate (u c q : ℝ)
    (hu : 0 < u) (hq : 0 ≤ q) :
    (Real.sqrt (u ^ 2 + c ^ 2)) ^ (-q) ≤ u ^ (-q) := by
  have hb : u ^ 2 ≤ u ^ 2 + c ^ 2 := by nlinarith [sq_nonneg c]
  have h := Real.sqrt_le_sqrt hb
  rw [Real.sqrt_sq hu.le] at h
  exact Real.rpow_le_rpow_of_nonpos hu h (neg_nonpos.mpr hq)

theorem gaussian_eight_leg_spin_exponent :
    5 * (3 : ℚ) + 3 * (3 - (1 / 6)) = 47 / 2 := by
  norm_num

theorem enough_local_subtractions_give_negative_shell_exponent (D alpha m : ℝ)
    (h : D < alpha * (m + 1)) :
    D - alpha * (m + 1) < 0 := by linarith

theorem mixed_spin_absolute_volume_window_width (J A t d : ℝ) :
    (((t - d) / (J * A)) - ((-t - d) / (J * A))) / 2 = t / (J * A) := by
  ring

theorem iterated_exponential_forward_difference (A z : ℝ) (n k : ℕ) :
    forwardDiff n (fun r => A * z ^ r) k = A * z ^ k * (z - 1) ^ n := by
  induction n generalizing k with
  | zero => simp [forwardDiff]
  | succ n ih =>
    simp only [forwardDiff, ih, pow_succ]
    ring

theorem signed_exponential_forward_difference_pos (A z : ℝ) (n k : ℕ)
    (hA : 0 < A) (hz : 0 < z) (hz1 : z < 1) :
    0 < (-1 : ℝ) ^ n * forwardDiff n (fun r => A * z ^ r) k := by
  calc
    0 < A * z ^ k * (1 - z) ^ n := by positivity
    _ = A * z ^ k * ((-1) * (z - 1)) ^ n := by congr 2 <;> ring
    _ = (-1 : ℝ) ^ n * forwardDiff n (fun r => A * z ^ r) k := by
      rw [iterated_exponential_forward_difference, mul_pow]
      ring

theorem dyadic_mixed_spin_harmonic_lower_bound (N : ℕ) (hN : 0 < N) :
    (1 / 2 : ℝ) ≤ ∑ k ∈ Finset.range N, 1 / ((N : ℝ) + k) := by
  have hN0 : 0 < (N : ℝ) := by exact_mod_cast hN
  have hNnz : (N : ℝ) ≠ 0 := ne_of_gt hN0
  calc
    (1 / 2 : ℝ) = ∑ _ ∈ Finset.range N, 1 / (2 * (N : ℝ)) := by
      rw [Finset.sum_const, Finset.card_range, nsmul_eq_mul]
      field_simp
    _ ≤ ∑ k ∈ Finset.range N, 1 / ((N : ℝ) + k) := by
      apply Finset.sum_le_sum
      intro k hk
      have hk' : (k : ℝ) < N := by exact_mod_cast Finset.mem_range.mp hk
      apply (div_le_div_iff₀ (by positivity : 0 < 2 * (N : ℝ))
        (by positivity : 0 < (N : ℝ) + k)).mpr
      linarith

theorem dyson_relative_norm_below_half (x : ℝ) (hx : |x| ≤ 1 / 2) :
    1 / 2 ≤ |1 - x| := by
  have hx' := (abs_le.mp hx).2
  have hpos : 0 ≤ 1 - x := by linarith
  rw [abs_of_nonneg hpos]
  linarith

end ImaginedCosmos.Census.GftSpinRadon
