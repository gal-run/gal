import Mathlib.Data.Complex.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Order.Interval.Set.Basic
namespace ImaginedCosmos.Census.GftScalarPlaneMagneticLocality

theorem symmetric_axial_phase (p m n z : ℂ) :
    p * m / 2 + p * n / 2 - p * z = p * ((m + n) / 2 - z) := by
  sorry

theorem symmetric_absolute_tilt (r s : ℝ) (hr : 0 ≤ r) (hs : 0 ≤ s) :
    |r + s| + |r - s| = 2 * max r s := by
  sorry

theorem split_tilt_area (r : ℝ) :
    2 * (r * r + ((1 / 2 : ℝ)^2 - r^2) / 2) = 1 / 4 + r^2 := by
  sorry

theorem quadratic_tilt_optimum (q : ℝ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    IsGreatest ((fun r : ℝ => r * q - r^2) '' Set.Icc 0 (1 / 2)) (q^2 / 4) := by
  sorry

theorem linear_tilt_optimum (q : ℝ) (hq : 1 ≤ q) :
    IsGreatest ((fun r : ℝ => r * q - r^2) '' Set.Icc 0 (1 / 2)) (q / 2 - 1 / 4) := by
  sorry

theorem joint_total_magnetic_bound (x y width₁ width₂ gap₁ gap₂ : ℝ)
    (hx : |x| ≤ width₁ - gap₁) (hy : |y| ≤ width₂ - gap₂) :
    |x + y| ≤ width₁ + width₂ - (gap₁ + gap₂) := by
  sorry

theorem rotor_stationary_ellipse (x q a b c s : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (hcircle : c^2 + s^2 = 1)
    (hx : x = -a * c) (hq : q = -b * s) :
    (x / a)^2 + (q / b)^2 = 1 := by
  sorry

theorem rotor_stationary_hessian_determinants (c d : ℝ) :
    (-c / 12) * (-c) - 0 * 0 = c^2 / 12 ∧ 0 * 0 - d * d = -d^2 := by
  sorry

end ImaginedCosmos.Census.GftScalarPlaneMagneticLocality
