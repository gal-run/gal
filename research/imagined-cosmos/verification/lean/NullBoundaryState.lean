import Mathlib

open MeasureTheory Set

namespace NullBoundaryState

/-- The spatial-volume and stereographic identities split the kernel into
    a strictly positive integral and a nonnegative change of null coordinate. -/
theorem spatial_kernel_decomposition (K r S C V fq fr : ℝ) (hk : K ≠ 0)
    (hv : 2*K*V = r-S*C) (hf : K*S^2*fr = 2*S*(1-C)) :
    2*V+S^2*fq/2 = (r-S)/K+S^2*(fq+fr)/2 := by
  field_simp
  nlinarith only [hv, hf]

/-- The lower bound (r-S_K(r))/K is the Green-function integral for S_K.
    Strict positivity holds up to the first conjugate point. -/
theorem spatial_lower_positive (r : ℝ) (hr : 0 < r) (S : ℝ → ℝ)
    (hc : ContinuousOn S (Icc 0 r)) (hn : ∀ x ∈ Icc 0 r, 0 ≤ S x)
    (hmid : 0 < S (r/2)) :
    0 < ∫ x in 0..r, (r-x)*S x := by
  apply intervalIntegral.integral_pos hr
  · exact (continuousOn_const.sub continuousOn_id).mul hc
  · intro x hx
    exact mul_nonneg (sub_nonneg.mpr hx.2) (hn x ⟨hx.1.le, hx.2⟩)
  · refine ⟨r/2, ⟨by linarith, by linarith⟩, ?_⟩
    exact mul_pos (by linarith) hmid

theorem positive_normalized_kernel (lower radial fq fr : ℝ)
    (hl : 0 < lower) (hm : -fr ≤ fq) :
    0 < lower + radial^2*(fq+fr)/2 := by
  have hz : 0 ≤ fq+fr := by linarith
  positivity

/-- After differentiation of the fixed-charge action, a positive weight and
    a nonzero curvature prohibit a stationary value on the expanding branch. -/
theorem positive_response_integral (T : ℝ) (ht : 0 < T) (a z w : ℝ → ℝ)
    (hc : ContinuousOn (fun x => 2*a x*z x*w x) (Icc 0 T))
    (hn : ∀ x ∈ Ioc 0 T, 0 ≤ 2*a x*z x*w x)
    (ha : 0 < a (T/2)) (hz : 0 < z (T/2)) (hw : 0 < w (T/2)) :
    0 < ∫ x in 0..T, 2*a x*z x*w x := by
  apply intervalIntegral.integral_pos ht hc hn
  exact ⟨T/2, ⟨by linarith, by linarith⟩, by positivity⟩

theorem nonzero_curvature_has_no_saddle (K J : ℝ) (hk : K ≠ 0) (hj : 0 < J) :
    K*J ≠ 0 ∧ (0 < K*J ↔ 0 < K) :=
  ⟨mul_ne_zero hk hj.ne', mul_pos_iff_of_pos_right hj⟩

theorem two_observers_rule_out_one_generator (K T₁ T₂ b : ℝ)
    (hk : K ≠ 0) (ht : T₁ ≠ T₂) (h₁ : b = K*T₁/2) :
    b ≠ K*T₂/2 := by
  intro h₂
  have he : K*(T₁-T₂) = 0 := by nlinarith only [h₁,h₂]
  exact ht (sub_eq_zero.mp ((mul_eq_zero.mp he).resolve_left hk))

theorem source_matches_radiation_only (t H : ℝ) :
    5*(1+t*H)/2 = 3+2*t*H ↔ t*H=1 := by constructor <;> intro h <;> linarith

theorem fixed_charge_stationarity_gap :
    (1/1400:ℝ) - 1/3150 = 1/2520 := by norm_num

end NullBoundaryState

#print axioms NullBoundaryState.spatial_kernel_decomposition
#print axioms NullBoundaryState.spatial_lower_positive
#print axioms NullBoundaryState.positive_normalized_kernel
#print axioms NullBoundaryState.positive_response_integral
#print axioms NullBoundaryState.nonzero_curvature_has_no_saddle
#print axioms NullBoundaryState.two_observers_rule_out_one_generator
#print axioms NullBoundaryState.source_matches_radiation_only
#print axioms NullBoundaryState.fixed_charge_stationarity_gap
