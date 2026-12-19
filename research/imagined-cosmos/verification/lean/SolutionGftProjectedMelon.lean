import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace ImaginedCosmos.Census.GftProjectedMelon

theorem conditional_uniform_second_moment (tau radius : ℝ) (hr : radius ≠ 0) :
    ((tau + radius)^3 - (tau - radius)^3) / (6 * radius) =
      tau^2 + radius^2/3 := by
  field_simp
  ring

theorem face_dimensions_cancel_strong_raw_edge_factors (a b c d e f : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0) (hd : d ≠ 0)
    (he : e ≠ 0) (hf : f ≠ 0) :
    (a^2 * b^2 * c^2 * d^2 * e^2 * f^2) *
      ((1/(a*b*c)) * (1/(a*d*e)) * (1/(b*d*f)) * (1/(c*e*f))) = 1 := by
  field_simp

theorem recoupling_column_fourth_power_lower {ι : Type*} [Fintype ι] [Nonempty ι]
    (a : ι → ℝ) (ha : ∑ i, a i = 1) :
    1 / (Fintype.card ι : ℝ) ≤ ∑ i, (a i)^2 := by
  let d : ℝ := Fintype.card ι
  have hd : 0 < d := by
    dsimp [d]
    exact_mod_cast Fintype.card_pos
  have hsq : 0 ≤ ∑ i, (a i - 1/d)^2 :=
    Finset.sum_nonneg fun i _ => sq_nonneg _
  have he : ∀ i, (a i - 1/d)^2 = (a i)^2 - (2/d) * a i + 1/d^2 := by
    intro i
    ring
  simp_rw [he] at hsq
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, ha,
    Finset.sum_const, Finset.card_univ, nsmul_eq_mul] at hsq
  change 0 ≤ (∑ i, (a i)^2) - 2/d * 1 + d*(1/d^2) at hsq
  have h : d*(1/d^2) = 1/d := by field_simp
  have ht : 2/d*1 = 1/d + 1/d := by ring
  rw [h, ht] at hsq
  change 1 / d ≤ ∑ i, (a i)^2
  linarith

theorem recoupling_matrix_fourth_power_lower {ι : Type*} [Fintype ι] [Nonempty ι]
    (a : ι → ι → ℝ) (ha : ∀ j, ∑ i, a i j = 1) :
    1 ≤ ∑ j, ∑ i, (a i j)^2 := by
  have hd : 0 < (Fintype.card ι : ℝ) := by exact_mod_cast Fintype.card_pos
  calc
    (1 : ℝ) = ∑ _ : ι, 1/(Fintype.card ι : ℝ) := by
      rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
      field_simp
    _ ≤ ∑ j, ∑ i, (a i j)^2 := by
      exact Finset.sum_le_sum (fun j _ => recoupling_column_fourth_power_lower (fun i => a i j) (ha j))

theorem bounded_recoupling_dimensions_lower_tetrahedral_fourth_weight
    (a x y M : ℝ) (hx : 0 < x) (hy : 0 < y) (hMx : x ≤ M) (hMy : y ≤ M) :
    a^2/M^4 ≤ a^2/(x^2*y^2) := by
  have hM : 0 < M := lt_of_lt_of_le hx hMx
  have hxy : x*y ≤ M*M := mul_le_mul hMx hMy hy.le hM.le
  have hsq : (x*y)^2 ≤ (M*M)^2 := pow_le_pow_left₀ (by positivity) hxy 2
  apply (div_le_div_iff₀ (by positivity : 0 < M^4) (by positivity : 0 < x^2*y^2)).mpr
  have h := mul_le_mul_of_nonneg_left hsq (sq_nonneg a)
  nlinarith only [h]

theorem four_parallel_rates_amgm_power (a b c d : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d) :
    256*a*b*c*d ≤ (a+b+c+d)^4 := by
  have h1 : 4*a*b ≤ (a+b)^2 := by nlinarith [sq_nonneg (a-b)]
  have h2 : 4*c*d ≤ (c+d)^2 := by nlinarith [sq_nonneg (c-d)]
  have h3 : 4*(a+b)*(c+d) ≤ (a+b+c+d)^2 := by
    nlinarith [sq_nonneg ((a+b)-(c+d))]
  have h4 := mul_le_mul h1 h2 (by positivity : 0 ≤ 4*c*d) (sq_nonneg (a+b))
  have h5 := pow_le_pow_left₀ (by positivity : 0 ≤ 4*(a+b)*(c+d)) h3 2
  calc
    256*a*b*c*d = 16*((4*a*b)*(4*c*d)) := by ring
    _ ≤ 16*((a+b)^2*(c+d)^2) := mul_le_mul_of_nonneg_left h4 (by norm_num)
    _ = (4*(a+b)*(c+d))^2 := by ring
    _ ≤ ((a+b+c+d)^2)^2 := h5
    _ = (a+b+c+d)^4 := by ring

theorem equal_spin_bounded_rate_power_summable (delta : ℝ) (h : delta < 5/4) :
    4*delta - 6 < -1 := by linarith

theorem positive_rate_short_time_difference (w t : ℝ) (hw : 0 ≤ w) :
    0 ≤ 1 - Real.exp (-w*t^2) ∧ 1 - Real.exp (-w*t^2) ≤ w*t^2 := by
  have hwt : 0 ≤ w*t^2 := by positivity
  constructor
  · have h : -w*t^2 ≤ 0 := by nlinarith
    have hm := Real.exp_le_exp.mpr h
    rw [Real.exp_zero] at hm
    linarith
  · have hm := Real.add_one_le_exp (-w*t^2)
    nlinarith only [hm]

end ImaginedCosmos.Census.GftProjectedMelon
