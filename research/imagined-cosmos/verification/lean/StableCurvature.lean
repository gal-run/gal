import Mathlib

/-! Vacuum response of local four-dimensional metric f(R) at a positive constant-curvature solution.
S=2f-R f' is proportional to the vacuum source. All response ratios are relative to the
linear tensor coupling at the same background. -/
namespace StableCurvature
open Filter Set
open scoped Topology
noncomputable section

def source (f F : ℝ → ℝ) (r : ℝ) := 2*f r-r*F r

theorem trace_slope (f F : ℝ → ℝ) (r B : ℝ) (hf : HasDerivAt f (F r) r)
    (hF : HasDerivAt F B r) : HasDerivAt (source f F) (F r-r*B) r := by
  unfold source
  convert ((hf.const_mul 2).sub ((hasDerivAt_id r).mul hF)) using 1 <;>
    first | rfl | (simp only [id_eq]; ring)

theorem left_root_slope (S : ℝ → ℝ) (r D : ℝ) (hr : 0 < r)
    (hd : HasDerivAt S D r) (hz : S r=0)
    (hprev : ∀ x, 0 < x → x < r → 0 ≤ S x) : D ≤ 0 := by
  have hlim := (hasDerivAt_iff_tendsto_slope_left_right.mp hd).1
  apply le_of_tendsto hlim
  filter_upwards [self_mem_nhdsWithin,
    mem_nhdsWithin_of_mem_nhds (Ioi_mem_nhds hr)] with x hx hpos
  have hx' : x < r := hx
  have hp : 0 < x := hpos
  rw [slope_def_field, hz]
  apply div_nonpos_of_nonneg_of_nonpos
  · simpa using hprev x hp hx'
  · linarith

theorem first_root_mass (r F B D : ℝ) (hr : 0 < r) (hf : 0 < F)
    (eqn : D=F-r*B) (hd : D ≤ 0) :
    0 < B ∧ D/(3*B) ≤ 0 := by
  have hprod : 0 < r*B := by linarith
  have hb : 0 < B := pos_of_mul_pos_right hprod hr.le
  exact ⟨hb, div_nonpos_of_nonpos_of_nonneg hd (by positivity)⟩

theorem first_simple_unstable (r F B D : ℝ) (hr : 0 < r) (hf : 0 < F)
    (eqn : D=F-r*B) (hd : D < 0) : D/(3*B) < 0 := by
  have h := (first_root_mass r F B D hr hf eqn hd.le).1
  exact div_neg_of_neg_of_pos hd (by positivity)

theorem stable_response (r F B m2 : ℝ) (hB : B ≠ 0) (hm : m2 ≠ 0)
    (h : F-r*B=3*B*m2) : F/(F-r*B)=1+r/(3*m2) := by
  rw [h]
  field_simp
  nlinarith

theorem stable_enhancement (r F B m2 : ℝ) (hr : 0 < r) (hB : B ≠ 0)
    (hm : 0 < m2) (h : F-r*B=3*B*m2) : 1 < F/(F-r*B) := by
  rw [stable_response r F B m2 hB hm.ne' h]
  have hh : 0 < r/(3*m2) := by positivity
  linarith

theorem cubic_root (r a b : ℝ) :
    2*(r+a*r^2+b*r^3)-r*(1+2*a*r+3*b*r^2)=r*(1-b*r^2) := by ring

theorem cubic_unstable (r a b : ℝ) (hr : 0 < r) (hz : b*r^2=1)
    (hf : 0 < 1+2*a*r+3*b*r^2) :
    (1-3*b*r^2)/(3*(2*a+6*b*r)) < 0 := by
  apply first_simple_unstable r (1+2*a*r+3*b*r^2) (2*a+6*b*r) (1-3*b*r^2) hr hf <;> nlinarith

theorem quartic_trace (x : ℝ) :
    2*(x+x^2+(7/4)*x^3-(3/8)*x^4)-
    x*(1+2*x+(21/4)*x^2-(3/2)*x^3) =
    x*(x-1)*(x-2)*(3*x+2)/4 := by ring

theorem outer_stable :
    (4 : ℝ)/(3*5)>0 ∧ (14 : ℝ)/4=1+2/(3*(4/(3*5))) := by norm_num

-- Tight response to two endpoints on a regular stable segment, when the mean-value slope
-- is bounded by the largest tensor coefficient allowed between the endpoints.
theorem finite_shift (deltaR deltaS Fmax D : ℝ) (h : deltaS=D*deltaR)
    (hd : 0 < D) (hf : D ≤ Fmax) (hR : 0 ≤ deltaR) :
    deltaS ≤ Fmax*deltaR ∧ 0 ≤ deltaS := by
  rw [h]
  exact ⟨mul_le_mul_of_nonneg_right hf hR, mul_nonneg hd.le hR⟩

-- A positive anchor and the absence of an intervening zero propagate the sign
-- across an interval by the intermediate value theorem.
theorem sign_before_first (S : ℝ → ℝ) (r a : ℝ) (hc : Continuous S)
    (ha : 0 < a) (har : a < r) (hsa : 0 < S a)
    (hn : ∀ x, 0 < x → x < r → S x ≠ 0) :
    ∀ x, 0 < x → x < r → 0 ≤ S x := by
  intro x hx hxr
  by_contra! neg
  rcases le_total a x with h | h
  · obtain ⟨y, hy, hz⟩ := intermediate_value_Icc' h hc.continuousOn
        (show (0:ℝ) ∈ Set.Icc (S x) (S a) from ⟨neg.le,hsa.le⟩)
    exact hn y (lt_of_lt_of_le ha hy.1) (lt_of_le_of_lt hy.2 hxr) hz
  · obtain ⟨y, hy, hz⟩ := intermediate_value_Icc h hc.continuousOn
        (show (0:ℝ) ∈ Set.Icc (S x) (S a) from ⟨neg.le,hsa.le⟩)
    exact hn y (lt_of_lt_of_le hx hy.1) (lt_of_le_of_lt hy.2 har) hz

theorem finite_series_identity (x : ℝ) (N : ℕ) :
    (1-x)^2 * (∑ j ∈ Finset.range N, ((j:ℝ)+1)*x^(j+2)) =
    x^2*(1-((N:ℝ)+1)*x^N+(N:ℝ)*x^(N+1)) := by
  induction N with
  | zero => simp
  | succ N ih =>
    rw [Finset.sum_range_succ, mul_add, ih]
    push_cast
    simp only [pow_succ]
    ring

theorem series_scale_bound (x A : ℝ) (N : ℕ) (a : ℕ → ℝ)
    (hx : 0 < x) (hx1 : x < 1) (ha : 0 ≤ A)
    (hc : ∀ j ∈ Finset.range N, a j ≤ A)
    (hv : (∑ j ∈ Finset.range N, a j*(((j:ℝ)+1)*x^(j+2))) = 1) :
    (1-x)^2 ≤ A*x^2 := by
  have hsum : 1 ≤ A*(∑ j ∈ Finset.range N, ((j:ℝ)+1)*x^(j+2)) := by
    conv_lhs => rw [← hv]
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum
    intro i hi
    exact mul_le_mul_of_nonneg_right (hc i hi) (by positivity)
  have hh := mul_le_mul_of_nonneg_left hsum (sq_nonneg (1-x))
  have hi := finite_series_identity x N
  have tail : (N:ℝ)*x^(N+1) ≤ ((N:ℝ)+1)*x^N := by
    rw [pow_succ]
    have p : 0 ≤ (N:ℝ)*x^N := by positivity
    have q := mul_le_mul_of_nonneg_left hx1.le p
    nlinarith [show 0 ≤ x^N by positivity]
  have bound := mul_le_mul_of_nonneg_left tail (show 0 ≤ A*x^2 by positivity)
  calc (1-x)^2 ≤ A*((1-x)^2*(∑ j ∈ Finset.range N, ((j:ℝ)+1)*x^(j+2))) := by nlinarith only [hh]
       _ = A*(x^2*(1-((N:ℝ)+1)*x^N+(N:ℝ)*x^(N+1))) := by rw [hi]
       _ ≤ A*x^2 := by nlinarith only [bound]

theorem tensor_coupling_injective {F : ℝ → ℝ} {a b : ℝ}
    (h : StrictMonoOn F (Set.Icc a b)) (hab : a ≤ b) (eqc : F a=F b) : a=b := by
  exact h.injOn ⟨le_rfl,hab⟩ ⟨hab,le_rfl⟩ eqc

end
end StableCurvature

#print axioms StableCurvature.trace_slope
#print axioms StableCurvature.left_root_slope
#print axioms StableCurvature.first_root_mass
#print axioms StableCurvature.first_simple_unstable
#print axioms StableCurvature.stable_response
#print axioms StableCurvature.stable_enhancement
#print axioms StableCurvature.cubic_root
#print axioms StableCurvature.cubic_unstable
#print axioms StableCurvature.quartic_trace
#print axioms StableCurvature.outer_stable
#print axioms StableCurvature.finite_shift
#print axioms StableCurvature.sign_before_first
#print axioms StableCurvature.finite_series_identity
#print axioms StableCurvature.series_scale_bound
#print axioms StableCurvature.tensor_coupling_injective
