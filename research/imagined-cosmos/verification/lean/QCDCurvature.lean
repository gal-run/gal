import Mathlib

open Filter MeasureTheory Set
open scoped Topology

namespace QCDCurvature

/-- Weight after subtracting and integrating the shifted radial kernel.
The absolute value allows ordinary finite measures over a real mass label. -/
noncomputable def weight (h m : ℝ) : ℝ :=
  h / (Real.sqrt (m ^ 2 + h ^ 2) + |m|)

theorem weight_zero (h : ℝ) (hh : 0 < h) : weight h 0 = 1 := by
  simp [weight, Real.sqrt_sq hh.le, hh.ne']

private theorem root_ge_h (h m : ℝ) (hh : 0 ≤ h) :
    h ≤ Real.sqrt (m ^ 2 + h ^ 2) := by
  calc
    h = Real.sqrt (h ^ 2) := (Real.sqrt_sq hh).symm
    _ ≤ Real.sqrt (m ^ 2 + h ^ 2) := Real.sqrt_le_sqrt (by nlinarith)

private theorem norm_weight_le_one (h m : ℝ) (hh : 0 < h) : ‖weight h m‖ ≤ 1 := by
  have h_le_den : h ≤ Real.sqrt (m ^ 2 + h ^ 2) + |m| :=
    (root_ge_h h m hh.le).trans (le_add_of_nonneg_right (abs_nonneg m))
  have den_pos := hh.trans_le h_le_den
  unfold weight
  rw [Real.norm_eq_abs, abs_of_nonneg (div_nonneg hh.le den_pos.le)]
  exact (div_le_one den_pos).2 h_le_den

theorem gap_bound (h m gap : ℝ) (hh : 0 < h) (hg : 0 < gap) (hm : gap ≤ |m|) :
    weight h m ≤ h / (2 * gap) := by
  have sqrt_bound : |m| ≤ Real.sqrt (m ^ 2 + h ^ 2) := by
    calc
      |m| = Real.sqrt (m ^ 2) := (Real.sqrt_sq_eq_abs m).symm
      _ ≤ Real.sqrt (m ^ 2 + h ^ 2) := Real.sqrt_le_sqrt (by nlinarith)
  exact div_le_div_of_nonneg_left hh.le (by positivity) (by linarith)

private theorem pointwise_limit (m : ℝ) :
    Tendsto (fun h => weight h m) (𝓝[>] (0 : ℝ))
      (𝓝 (({0} : Set ℝ).indicator (fun _ => (1 : ℝ)) m)) := by
  by_cases hm : m = 0
  · subst m
    have h_pos : ∀ᶠ h in 𝓝[>] (0 : ℝ), 0 < h := self_mem_nhdsWithin
    have h_eq : (fun h => (1 : ℝ)) =ᶠ[𝓝[>] (0 : ℝ)] (fun h => weight h 0) :=
      h_pos.mono fun h hh => (weight_zero h hh).symm
    simpa using tendsto_const_nhds.congr' h_eq
  · have denominator :
        ContinuousAt (fun h : ℝ => Real.sqrt (m ^ 2 + h ^ 2) + |m|) 0 := by
      fun_prop
    have nonzero : Real.sqrt (m ^ 2 + (0 : ℝ) ^ 2) + |m| ≠ 0 :=
      (add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) (abs_pos.mpr hm)).ne'
    have ratio : ContinuousAt (fun h => weight h m) 0 :=
      continuousAt_id.div denominator nonzero
    have outside : m ∉ ({0} : Set ℝ) := by simpa using hm
    rw [Set.indicator_of_notMem outside]
    simpa [weight] using
      ratio.tendsto.mono_left
        (nhdsWithin_le_nhds : (𝓝[>] (0 : ℝ)) ≤ 𝓝 (0 : ℝ))

/-- The limiting integrated slope is carried by the atom at zero.
A finite signed superposition follows by subtracting the positive and negative parts. -/
theorem integrated_limit (μ : Measure ℝ) [IsFiniteMeasure μ] :
    Tendsto (fun h => ∫ m, weight h m ∂μ) (𝓝[>] (0 : ℝ))
      (𝓝 ((μ ({0} : Set ℝ)).toReal)) := by
  have lim : Tendsto (fun h => ∫ m, weight h m ∂μ) (𝓝[>] (0 : ℝ))
      (𝓝 (∫ m, ({0} : Set ℝ).indicator (fun _ => (1 : ℝ)) m ∂μ)) := by
    apply tendsto_integral_filter_of_dominated_convergence (fun _ => (1 : ℝ))
    · exact Eventually.of_forall fun h => (show Measurable (weight h) by
        unfold weight
        fun_prop).aestronglyMeasurable
    · have h_pos : ∀ᶠ h in 𝓝[>] (0 : ℝ), 0 < h := self_mem_nhdsWithin
      exact h_pos.mono fun h hh => ae_of_all _ fun m => norm_weight_le_one h m hh
    · exact integrable_const _
    · exact ae_of_all _ pointwise_limit
  rw [integral_indicator (measurableSet_singleton _), setIntegral_const] at lim
  simpa [Measure.real] using lim

/-- The numerator of the four-curvature estimate cancels the local analytic terms. -/
theorem contrast (c0 c1 c2 c4 c6 h : ℝ) :
    let f := fun x : ℝ => c0 + c1*x + c2*x^2 + c4*x^4 + c6*x^6
    (-64)*f h + 84*f (2*h) - 21*f (4*h) + f (8*h) = 28*c1*h + 181440*c6*h^6 := by
  dsimp
  ring

/-- At the positive vacuum root of the linear-H equation, the susceptibility doubles. -/
theorem doubled_response (m b h : ℝ) (hm : 0 < m) (hh : 0 < h)
    (hequilibrium : 3 * m^2 * h = b) :
    2*h / (6*m^2*h-b) = 2 * (1/(3*m^2)) := by
  rw [← hequilibrium, show 6*m^2*h - 3*m^2*h = 3*m^2*h by ring]
  field_simp

theorem equal_expansion_requires_equal_vacuum (m b h r1 r2 : ℝ)
    (h1 : 3*m^2*h^2 = r1 + b*h) (h2 : 3*m^2*h^2 = r2 + b*h) :
    r1 = r2 := by linarith

#print axioms weight_zero
#print axioms gap_bound
#print axioms integrated_limit
#print axioms contrast
#print axioms doubled_response
#print axioms equal_expansion_requires_equal_vacuum

end QCDCurvature
