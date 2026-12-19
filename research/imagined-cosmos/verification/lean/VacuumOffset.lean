import Mathlib

open Set MeasureTheory

namespace ImaginedCosmos.VacuumOffset

/-- A constant, minimally coupled vacuum term changes acceleration in GR. -/
theorem gr_acceleration_offset (coupling rho pressure offset : ℝ) :
    -(coupling / 6) * ((rho + offset) + 3 * (pressure - offset)) =
      -(coupling / 6) * (rho + 3 * pressure) + coupling * offset / 3 := by
  ring

/-- Differentiate the constant-curvature trace without inserting a solution. -/
theorem trace_derivative {f F : ℝ → ℝ} {R FR : ℝ}
    (hf : HasDerivAt f (F R) R) (hF : HasDerivAt F FR R) :
    HasDerivAt (fun x => 2 * f x - x * F x) (F R - R * FR) R := by
  have h := (hf.const_mul 2).sub ((hasDerivAt_id R).mul hF)
  change HasDerivAt (fun x => 2 * f x - x * F x)
    (2 * F R - (1 * F R + R * FR)) R at h
  convert h using 1
  ring

/-- The local vacuum response normalized to the spin-two coupling. -/
theorem stable_response_gain {R F FR : ℝ}
    (hR : 0 ≤ R) (hFR : 0 ≤ FR) (stable : 0 < F - R * FR) :
    1 ≤ F / (F - R * FR) := by
  have hProduct : 0 ≤ R * FR := mul_nonneg hR hFR
  apply (le_div_iff₀ stable).2
  linarith

/-- Apply to the intermediate trace derivative supplied by the mean value theorem. -/
theorem finite_shift_lower_bound {R₁ R₂ ρ₁ ρ₂ coupling slope Fmax : ℝ}
    (hR : R₁ ≤ R₂) (hF : 0 < Fmax) (hSlope : slope ≤ Fmax)
    (traceDifference : 4 * coupling * (ρ₂ - ρ₁) = slope * (R₂ - R₁)) :
    4 * coupling * (ρ₂ - ρ₁) / Fmax ≤ R₂ - R₁ := by
  rw [traceDifference]
  apply (div_le_iff₀ hF).2
  simpa [mul_comm] using mul_le_mul_of_nonneg_right hSlope (sub_nonneg.mpr hR)

/-- The finite-scale obstruction once the growing solution's affine lower bound holds. -/
theorem designer_kinetic_sign {a v alpha u : ℝ}
    (ha : 0 ≤ alpha) (barrier : 1 + v * (a-1) ≤ u)
    (reached : 1 ≤ alpha * (1 + v * (a-1))) :
    1 - alpha * u ≤ 0 := by
  have hMul := mul_le_mul_of_nonneg_left barrier ha
  linarith

/-- With at most a doubling of curvature, increasing F costs at least as
much trace response as it can gain. -/
theorem anchored_modest_curvature {ratio calibration : ℝ}
    (hRatio : ratio ≤ 2) (hCalibration : 1 ≤ calibration) :
    calibration * (ratio - calibration) ≤ ratio - 1 := by
  have h : 0 ≤ (calibration-1)*(calibration+1-ratio) :=
    mul_nonneg (by linarith) (by linarith)
  nlinarith

/-- The sharp unconstrained maximum when the curvature ratio is large. -/
theorem anchored_quadratic_curvature (ratio calibration : ℝ) :
    calibration * (ratio - calibration) ≤ ratio^2 / 4 := by
  nlinarith [sq_nonneg (calibration-ratio/2)]

/-- Integrate the strongest pointwise two-endpoint cap on the tensor normalization. -/
theorem normalized_integrated_envelope {F : ℝ → ℝ} {b r : ℝ}
    (hb : 1 ≤ b) (hr : b ≤ r)
    (hF : ContinuousOn F (Icc 1 r))
    (lo : ∀ x ∈ Icc 1 b, F x ≤ x) (hi : ∀ x ∈ Icc b r, F x ≤ b) :
    2 * (∫ x in 1..r, F x) - r * b + 1 ≤ b * (r-b) := by
  have ht₁ : IntervalIntegrable F volume 1 b := ContinuousOn.intervalIntegrable (by
    rw [uIcc_of_le hb]
    exact hF.mono (Icc_subset_Icc le_rfl hr))
  have ht₂ : IntervalIntegrable F volume b r := ContinuousOn.intervalIntegrable (by
    rw [uIcc_of_le hr]
    exact hF.mono (Icc_subset_Icc hb le_rfl))
  have hLow := intervalIntegral.integral_mono_on hb ht₁ (continuous_id.intervalIntegrable _ _) lo
  have hHigh := intervalIntegral.integral_mono_on hr ht₂ (continuous_const.intervalIntegrable _ _) hi
  simp only [id] at hLow
  rw [integral_id] at hLow
  rw [intervalIntegral.integral_const, smul_eq_mul] at hHigh
  rw [← intervalIntegral.integral_add_adjacent_intervals ht₁ ht₂]
  nlinarith

/-- Normalize the first curvature and its value of F to one. Monotone F and
antitone F/R are the integrated viability conditions on this interval. -/
theorem normalized_trace_envelope {f F : ℝ → ℝ} {b r : ℝ}
    (hr : 1 ≤ r) (start : F 1 = 1) (finish : F r = b)
    (hF : ContinuousOn F (Icc 1 r))
    (monotone : MonotoneOn F (Icc 1 r))
    (ratio : AntitoneOn (fun x => F x / x) (Icc 1 r))
    (derivative : ∀ x ∈ Icc 1 r, HasDerivAt f (F x) x) :
    (2 * f r - r * F r) - (2 * f 1 - F 1) ≤ b * (r-b) := by
  have h1 : (1 : ℝ) ∈ Icc 1 r := ⟨le_rfl, hr⟩
  have h2 : r ∈ Icc 1 r := ⟨hr, le_rfl⟩
  have hb : 1 ≤ b := by simpa only [start, finish] using monotone h1 h2 hr
  have rPos : 0 < r := by linarith
  have hb₂ : b ≤ r := by
    have h := ratio h1 h2 hr
    simp only [start, finish, div_one] at h
    simpa only [one_mul] using (div_le_iff₀ rPos).mp h
  have lower : ∀ x ∈ Icc 1 b, F x ≤ x := by
    intro x hx
    have hx' : x ∈ Icc 1 r := ⟨hx.1, hx.2.trans hb₂⟩
    have xpos : 0 < x := by linarith [hx.1]
    have hd := ratio h1 hx' hx.1
    simp only [start, div_one] at hd
    simpa only [one_mul] using (div_le_iff₀ xpos).mp hd
  have upper : ∀ x ∈ Icc b r, F x ≤ b := by
    intro x hx
    have hx' : x ∈ Icc 1 r := ⟨hb.trans hx.1, hx.2⟩
    simpa only [finish] using monotone hx' h2 hx.2
  have bound := normalized_integrated_envelope hb hb₂ hF lower upper
  have hIn : IntervalIntegrable F volume 1 r :=
    ContinuousOn.intervalIntegrable (by simpa only [uIcc_of_le hr] using hF)
  have hDeriv : ∀ x ∈ uIcc 1 r, HasDerivAt f (F x) x := by
    simpa only [uIcc_of_le hr] using derivative
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hDeriv hIn] at bound
  rw [start, finish]
  linarith

#print axioms gr_acceleration_offset
#print axioms trace_derivative
#print axioms stable_response_gain
#print axioms finite_shift_lower_bound
#print axioms designer_kinetic_sign
#print axioms anchored_modest_curvature
#print axioms anchored_quadratic_curvature
#print axioms normalized_integrated_envelope
#print axioms normalized_trace_envelope

end ImaginedCosmos.VacuumOffset
