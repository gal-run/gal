import Mathlib

namespace ColdCharge

/-- Velocity dependence of a fixed-occupation proper-time gas. -/
theorem proper_sign (u : ℝ) (hu : 0 ≤ u) :
    0 ≤ (1 + 2*u/3) * Real.sqrt (1-u) := by
  positivity

/-- Velocity dependence after projecting onto canonical comoving momentum. -/
theorem momentum_sign (u : ℝ) (hu : u ≤ 1) :
    0 ≤ (1-u/3) * Real.sqrt (1-u) := by
  exact mul_nonneg (by linarith) (Real.sqrt_nonneg _)

/-- Multiplying by any positive distribution and positive geometric response preserves the sign. -/
theorem occupations_sign {ι : Type*} (s : Finset ι) (n v z : ι → ℝ)
    (hn : ∀ i ∈ s, 0 ≤ n i) (hv : ∀ i ∈ s, 0 ≤ v i) (hz : ∀ i ∈ s, 0 ≤ z i) :
    0 ≤ ∑ i ∈ s, n i*v i*z i := by
  exact Finset.sum_nonneg (fun i hi => mul_nonneg (mul_nonneg (hn i hi) (hv i hi)) (hz i hi))

/-- At least three mass radians suffice in the static circular control. -/
theorem long_static_window (x : ℝ) (hx : 3 ≤ x) :
    0 ≤ 1 - 9 / x^2 + 9 * (Real.sin x)^2 / x^4 := by
  have hx2 : (9:ℝ) ≤ x^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr hx) (show 0 ≤ x+3 by linarith)]
  have hp : 0 < x^2 := by linarith
  have hh : (9:ℝ)/x^2 ≤ 1 := (div_le_one hp).2 hx2
  exact add_nonneg (sub_nonneg.mpr hh) (by positivity)

/-- The coordinate-to-momentum transform removes the final phase once. -/
theorem same_state (q dx energy : ℝ) : (q*dx-energy)-q*dx = -energy := by ring

/-- Even the most adverse positive time weights cannot overturn a signed integral below P/N. -/
theorem reweighted_sign (P N lo hi pos neg : ℝ)
    (hP : lo*P ≤ pos) (hN : neg ≤ hi*N) (h : hi*N < lo*P) : 0 < pos-neg := by
  linarith

end ColdCharge

#print axioms ColdCharge.proper_sign
#print axioms ColdCharge.momentum_sign
#print axioms ColdCharge.occupations_sign
#print axioms ColdCharge.long_static_window
#print axioms ColdCharge.same_state

#print axioms ColdCharge.reweighted_sign
