import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic.Linarith

open MeasureTheory Set

namespace OpticalAperture

/-- A distance window bounds the weighted curvature of any decreasing optical profile.
The slope bound is on the weight. The profile needs no pointwise curvature bound. -/
theorem weighted_curvature (k a kp ap app : ℝ → ℝ) (l r D : ℝ) (hlr : l ≤ r)
    (hk : ∀ x, HasDerivAt k (kp x) x)
    (ha : ∀ x, HasDerivAt a (ap x) x)
    (hv : ∀ x, HasDerivAt ap (app x) x)
    (hl : k l = 0) (hr : k r = 0)
    (hm : ∀ x ∈ Icc l r, ap x ≤ 0) (hs : ∀ x ∈ Icc l r, |kp x| ≤ D)
    (i₁ : IntervalIntegrable (fun x => kp x * ap x) volume l r)
    (i₂ : IntervalIntegrable (fun x => k x * app x) volume l r)
    (i₃ : IntervalIntegrable ap volume l r) :
    |∫ x in l..r, k x * app x| ≤ D * (a l - a r) := by
  have h₁ := intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun x (_ : x ∈ uIcc l r) => (hk x).mul (hv x)) (i₁.add i₂)
  change (∫ x in l..r, kp x * ap x + k x * app x) = k r * ap r - k l * ap l at h₁
  rw [intervalIntegral.integral_add i₁ i₂, hl, hr] at h₁
  have h₂ := intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun x (_ : x ∈ uIcc l r) => ha x) i₃
  have lower := intervalIntegral.integral_mono_on hlr (i₃.const_mul D) i₁
    (fun x hx => mul_le_mul_of_nonpos_right (abs_le.mp (hs x hx)).2 (hm x hx))
  have upper := intervalIntegral.integral_mono_on hlr i₁ (i₃.const_mul (-D))
    (fun x hx => mul_le_mul_of_nonpos_right (abs_le.mp (hs x hx)).1 (hm x hx))
  rw [intervalIntegral.integral_const_mul, h₂] at lower upper
  apply abs_le.mpr
  constructor <;> nlinarith

#print axioms weighted_curvature

end OpticalAperture
