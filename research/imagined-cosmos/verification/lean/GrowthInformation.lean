import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic

namespace GrowthInformation
open BigOperators
noncomputable section

/-- Any normalized nonnegative measurement kernel contracts the L1 distance
of the two calibrated matter distributions. Applies to arbitrary finite bins. -/
theorem measurement_contracts_distance {ι κ : Type*} [Fintype ι] [Fintype κ]
    (K : κ → ι → ℝ) (p q : ι → ℝ) (hpos : ∀ j i, 0 ≤ K j i)
    (hnorm : ∀ i, ∑ j, K j i = 1) :
    ∑ j, |∑ i, K j i * (p i - q i)| ≤ ∑ i, |p i - q i| := by
  calc
    _ ≤ ∑ j, ∑ i, |K j i * (p i-q i)| := by
      apply Finset.sum_le_sum
      intro j _
      exact Finset.abs_sum_le_sum_abs _ _
    _ = ∑ i, ∑ j, K j i * |p i-q i| := by
      simp_rw [abs_mul,abs_of_nonneg (hpos _ _)]
      exact Finset.sum_comm
    _ = _ := by
      simp_rw [← Finset.sum_mul, hnorm, one_mul]

theorem equal_prior_accuracy (p q : ℝ) :
    max p q / 2 = (p+q+|p-q|)/4 := by
  rcases le_total p q with h | h
  · rw [max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)];ring
  · rw [max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)];ring

theorem raychaudhuri_and_slip (u om orad enthalpy mu : ℝ)
    (ray : u= -(3*om/2+2*orad+enthalpy)) (slip : mu=1-enthalpy) :
    mu=1+u+3*om/2+2*orad := by linarith

theorem lensing_dynamics_identity (om0 sig mu f eg : ℝ) (hf : f ≠ 0)
    (metric : 2*sig=1+mu) (obs : eg=om0*sig/f) :
    2*eg*f=om0*(1+mu) := by
  rw [obs,←metric];field_simp

/-- Eliminate the modified Poisson strength between growth and the Weyl
potential in the specified short-wavelength two-potential theory. -/
theorem reconstructed_matter_constant (o E2 a3 f fp u mu eg : ℝ)
    (growth : (fp+f^2+(2+u)*f)*(E2*a3)=3/2*o*mu)
    (weyl : 2*eg*f=o*(1+mu)) :
    o=2*eg*f-(2/3)*(a3*E2)*(fp+f^2+(2+u)*f) := by
  nlinarith

theorem positive_window_bounds {ι : Type*} [Fintype ι] (w y : ι → ℝ)
    (low high : ℝ) (hw : ∀ i, 0 ≤ w i) (hs : 0 < ∑ i, w i)
    (hy : ∀ i, low ≤ y i ∧ y i ≤ high) :
    low ≤ (∑ i, w i * y i)/(∑ i, w i) ∧
    (∑ i, w i * y i)/(∑ i, w i) ≤ high := by
  constructor
  · apply (le_div_iff₀ hs).2
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum
    intro i _
    rw [mul_comm low]
    exact mul_le_mul_of_nonneg_left (hy i).1 (hw i)
  · apply (div_le_iff₀ hs).2
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum
    intro i _
    rw [mul_comm high]
    exact mul_le_mul_of_nonneg_left (hy i).2 (hw i)

end
end GrowthInformation

#print axioms GrowthInformation.measurement_contracts_distance
#print axioms GrowthInformation.equal_prior_accuracy
#print axioms GrowthInformation.raychaudhuri_and_slip
#print axioms GrowthInformation.lensing_dynamics_identity
#print axioms GrowthInformation.reconstructed_matter_constant
#print axioms GrowthInformation.positive_window_bounds
