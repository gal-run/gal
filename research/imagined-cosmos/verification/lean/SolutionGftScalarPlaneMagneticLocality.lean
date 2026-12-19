import Mathlib.Data.Complex.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Order.Interval.Set.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftScalarPlaneMagneticLocality

theorem symmetric_axial_phase (p m n z : ℂ) :
    p * m / 2 + p * n / 2 - p * z = p * ((m + n) / 2 - z) := by
  ring

theorem symmetric_absolute_tilt (r s : ℝ) (hr : 0 ≤ r) (hs : 0 ≤ s) :
    |r + s| + |r - s| = 2 * max r s := by
  rw [abs_of_nonneg (add_nonneg hr hs)]
  rcases le_total s r with h | h
  · rw [abs_of_nonneg (sub_nonneg.mpr h), max_eq_left h]
    ring
  · rw [abs_of_nonpos (sub_nonpos.mpr h), max_eq_right h]
    ring

theorem split_tilt_area (r : ℝ) :
    2 * (r * r + ((1 / 2 : ℝ)^2 - r^2) / 2) = 1 / 4 + r^2 := by
  ring

theorem quadratic_tilt_optimum (q : ℝ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    IsGreatest ((fun r : ℝ => r * q - r^2) '' Set.Icc 0 (1 / 2)) (q^2 / 4) := by
  constructor
  · refine ⟨q / 2, ⟨?_, ?_⟩, ?_⟩
    · linarith
    · linarith
    · ring
  · rintro _ ⟨r, _, rfl⟩
    change r * q - r^2 ≤ q^2 / 4
    nlinarith [sq_nonneg (r - q / 2)]

theorem linear_tilt_optimum (q : ℝ) (hq : 1 ≤ q) :
    IsGreatest ((fun r : ℝ => r * q - r^2) '' Set.Icc 0 (1 / 2)) (q / 2 - 1 / 4) := by
  constructor
  · refine ⟨1 / 2, ⟨?_, le_rfl⟩, ?_⟩
    · norm_num
    · ring
  · rintro _ ⟨r, hr, rfl⟩
    change r * q - r^2 ≤ q / 2 - 1 / 4
    have hr' : r ≤ 1 / 2 := hr.2
    have hprod := mul_nonneg (show 0 ≤ 1 / 2 - r by linarith)
      (show 0 ≤ q - 1 / 2 - r by linarith)
    nlinarith

theorem joint_total_magnetic_bound (x y width₁ width₂ gap₁ gap₂ : ℝ)
    (hx : |x| ≤ width₁ - gap₁) (hy : |y| ≤ width₂ - gap₂) :
    |x + y| ≤ width₁ + width₂ - (gap₁ + gap₂) := by
  have hsum : |x + y| ≤ |x| + |y| := abs_add_le x y
  linarith

theorem rotor_stationary_ellipse (x q a b c s : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (hcircle : c^2 + s^2 = 1)
    (hx : x = -a * c) (hq : q = -b * s) :
    (x / a)^2 + (q / b)^2 = 1 := by
  rw [hx, hq]
  have hca : (-a * c) / a = -c := by
    apply (div_eq_iff ha).2
    ring
  have hsb : (-b * s) / b = -s := by
    apply (div_eq_iff hb).2
    ring
  rw [hca, hsb]
  nlinarith

theorem rotor_stationary_hessian_determinants (c d : ℝ) :
    (-c / 12) * (-c) - 0 * 0 = c^2 / 12 ∧ 0 * 0 - d * d = -d^2 := by
  constructor <;> ring

end ImaginedCosmos.Census.GftScalarPlaneMagneticLocality
