import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators
open Set

namespace ImaginedCosmos.Census.GftLiteralClock

theorem cartesian_pairing_metric_symmetric_norm :
    3 * (9 : ℝ) + 6 * 3 = 45 := by norm_num

theorem primitive_character_cubes_to_one (w : ℂ) (hw : w ^ 2 + w + 1 = 0) :
    w ^ 3 = 1 := by
  linear_combination (w - 1) * hw

theorem cyclic_block_character_eigenvector (a b c w : ℂ) (hw : w ^ 3 = 1) :
    c + a * w + b * w ^ 2 = (a + b * w + c * w ^ 2) * w ∧
      b + c * w + a * w ^ 2 = (a + b * w + c * w ^ 2) * w ^ 2 := by
  constructor
  · linear_combination -c * hw
  · linear_combination -(b + c * w) * hw

theorem different_characters_prevent_mixing (u v a : ℂ) (hne : u ≠ v)
    (hcomm : u * a = v * a) : a = 0 := by
  have hz : (u - v) * a = 0 := by rw [sub_mul, hcomm, sub_self]
  exact (mul_eq_zero.mp hz).resolve_left (sub_ne_zero.mpr hne)

theorem paired_fresnel_sum_real {ι : Type*} [Fintype ι]
    (pair : ι ≃ ι) (weights : ι → ℂ)
    (h : ∀ i, (starRingEnd ℂ) (weights (pair i)) = weights i) :
    (starRingEnd ℂ) (∑ i, weights i) = ∑ i, weights i := by
  rw [map_sum]
  calc
    (∑ i, (starRingEnd ℂ) (weights i)) =
        ∑ i, (starRingEnd ℂ) (weights (pair i)) :=
      (pair.sum_comp (fun i => (starRingEnd ℂ) (weights i))).symm
    _ = ∑ i, weights i := Finset.sum_congr rfl (fun i _ => h i)

theorem compact_geometry_bounds_chiral_flux (a b f g M : ℝ)
    (hf : |f| ≤ M) (hg : |g| ≤ M) :
    |a * f - b * g| ≤ (|a| + |b|) * M := by
  calc
    |a * f - b * g| ≤ |a * f| + |b * g| := by
      simpa using abs_sub_le (a * f) (0 : ℝ) (b * g)
    _ = |a| * |f| + |b| * |g| := by rw [abs_mul, abs_mul]
    _ ≤ (|a| + |b|) * M := by
      rw [add_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left hf (abs_nonneg a))
        (mul_le_mul_of_nonneg_left hg (abs_nonneg b))

theorem compact_rate_has_positive_reciprocal_frequency_gap (r M : ℝ)
    (hr : 0 < r) (hM : r ≤ M) :
    0 < 1 / (4 * M) ∧ 1 / (4 * M) ≤ 1 / (4 * r) := by
  have hM0 : 0 < M := lt_of_lt_of_le hr hM
  constructor
  · positivity
  · apply (div_le_div_iff₀ (by positivity : 0 < 4 * M) (by positivity : 0 < 4 * r)).mpr
    linarith

theorem opposite_signs_force_positive_clock_momentum (F : ℝ → ℝ) (l r : ℝ)
    (hl : 0 < l) (hlr : l ≤ r) (hF : ContinuousOn F (Icc l r))
    (hleft : 0 < F l) (hright : F r < 0) :
    ∃ p : ℝ, 0 < p ∧ p ^ 2 ∈ Icc l r ∧ F (p ^ 2) = 0 := by
  have hneg : ContinuousOn (fun x => -F x) (Icc l r) := hF.neg
  have hz : (0 : ℝ) ∈ Icc (-F l) (-F r) := ⟨by linarith, by linarith⟩
  obtain ⟨s, hs, hsZ⟩ := intermediate_value_Icc hlr hneg hz
  have hspos : 0 < s := lt_of_lt_of_le hl hs.1
  refine ⟨Real.sqrt s, Real.sqrt_pos.2 hspos, ?_, ?_⟩
  · simpa only [Real.sq_sqrt hspos.le] using hs
  · rw [Real.sq_sqrt hspos.le]
    dsimp at hsZ
    linarith

theorem zero_kinetic_channel_precludes_reciprocity {V : Type*} [Zero V]
    (K P : V → V) (u : V) (hu : u ≠ 0) (hK : K u = 0) (hP : P 0 = 0) :
    P ∘ K ≠ id := by
  intro hid
  have h := congrFun hid u
  simp only [Function.comp_apply, id_eq, hK, hP] at h
  exact hu h.symm

theorem bounded_propagator_controls_product (k P C epsilon : ℝ)
    (hC : 0 < C) (hP : |P| ≤ C) (hk : |k| ≤ epsilon / C) :
    |k * P| ≤ epsilon := by
  rw [abs_mul]
  calc
    |k| * |P| ≤ |k| * C := mul_le_mul_of_nonneg_left hP (abs_nonneg k)
    _ ≤ (epsilon / C) * C := mul_le_mul_of_nonneg_right hk hC.le
    _ = epsilon := div_mul_cancel₀ _ (ne_of_gt hC)

end ImaginedCosmos.Census.GftLiteralClock
