import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSpectralExterior

open scoped BigOperators

theorem translated_distance_factor (r z u v : ℝ) :
    (r * v) ^ 2 + (z * v) ^ 2 = (r ^ 2 + z ^ 2) * v ^ 2 ∧
      (r - u) ^ 2 + z ^ 2 = r ^ 2 + u ^ 2 + z ^ 2 - 2 * r * u := by
  constructor <;> ring

theorem shell_quartic_bound {ι : Type*} (s : Finset ι) (d f : ι → ℝ)
    (J B : ℝ) (hJ : 0 ≤ J) (hd : ∀ i ∈ s, J ≤ d i)
    (hf : ∀ i ∈ s, 0 ≤ f i) (hmass : ∑ i ∈ s, d i * f i ≤ B) :
    J ^ 2 * (∑ i ∈ s, (f i) ^ 2) ≤ B ^ 2 := by
  have hsum : 0 ≤ ∑ i ∈ s, f i := Finset.sum_nonneg hf
  have hJsum : J * (∑ i ∈ s, f i) ≤ B := by
    rw [Finset.mul_sum]
    exact le_trans (Finset.sum_le_sum (fun i hi =>
      mul_le_mul_of_nonneg_right (hd i hi) (hf i hi))) hmass
  have hsq : (∑ i ∈ s, (f i) ^ 2) ≤ (∑ i ∈ s, f i) ^ 2 := by
    calc
      _ ≤ ∑ i ∈ s, (∑ j ∈ s, f j) * f i := Finset.sum_le_sum (fun i hi => by
        rw [pow_two]
        exact mul_le_mul_of_nonneg_right (Finset.single_le_sum hf hi) (hf i hi))
      _ = _ := by rw [← Finset.mul_sum, pow_two]
  have hnonnegative : 0 ≤ J * (∑ i ∈ s, f i) := mul_nonneg hJ hsum
  have hB := le_trans hnonnegative hJsum
  calc
    _ ≤ J ^ 2 * (∑ i ∈ s, f i) ^ 2 := mul_le_mul_of_nonneg_left hsq (sq_nonneg J)
    _ = (J * (∑ i ∈ s, f i)) ^ 2 := by ring
    _ ≤ B ^ 2 := by
      nlinarith [mul_nonneg (sub_nonneg.mpr hJsum) (add_nonneg hB hnonnegative)]

theorem opposite_bin_cancellation (N J : ℝ) (hN : N ≠ 0) (hJ : J ≠ 0) :
    (N ^ 3 * J ^ 2) / (N ^ 2 * J ^ 2) = N := by
  field_simp [hN, hJ]

theorem angular_loss_orders (q : ℝ) (hq : 0 < q) (hq1 : q < 1) :
    0 < 3 / 2 - q ∧ 0 < 2 - q ∧
    2 * q / 3 ≤ 2 - q / 2 := by
  constructor
  · linarith
  constructor <;> linarith

theorem radial_exponent_sum (q : ℝ) :
    (3 - q + (q / 2 - 1) = 2 - q / 2) ∧
    (3 - q - 1 = 2 - q) ∧
    (2 * q + (2 - q / 2) + (2 - q) = 4 + q / 2) := by
  constructor
  · ring
  constructor <;> ring

theorem weighted_clock_scaling :
    ((-2 : ℝ) / (6 * 4) = -1 / 12) ∧
    ((-1 : ℝ) + 1 / (6 * 4) = -23 / 24) := by
  norm_num

theorem exterior_frequency_exponents :
    (2 * (47 : ℝ) / 48 - 1 / 24 = 23 / 12) ∧
    (8 + (47 : ℝ) / 48 - (14 / 3) * (23 / 12) = 5 / 144) ∧
    (8 + (47 : ℝ) / 48 - (24 / 5) * (23 / 12) = -53 / 240) ∧
    (8 + (47 : ℝ) / 48 - (1 / 2) * (23 / 12) = 8 + 1 / 48) := by
  norm_num

theorem exterior_graph_exponents :
    (4 * ((5 : ℝ) / 144 - 1 / 12) = -7 / 36) ∧
    (1 + 4 * ((-53 : ℝ) / 240 - 1 / 12) = -13 / 60) ∧
    (8 + (1 : ℝ) / 48 - 1 / 12 = 127 / 16) ∧
    (1 + 3 * ((127 : ℝ) / 16) + (8 + 47 / 48 - 1 / 12) -
      18 * (23 / 12) = -19 / 24) ∧
    5 / (144 : ℝ) < 1 / 12 := by
  norm_num

end ImaginedCosmos.Census.GftSpectralExterior
