import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftGlobalFold

theorem polar_displacement_split (r q c u : ℝ) :
    (r-q*c^2*u)^2+q^2*c^2*(1-u^2) =
    (r-q*c^2)^2+2*r*q*c^2*(1-u)+q^2*c^2*(1-c^2)*(1-u^2) := by ring

theorem polar_displacement_bounds (r q c u : ℝ) (hr : 0 ≤ r) (hq : 0 ≤ q)
    (hu0 : -1 ≤ u) (hu1 : u ≤ 1) (hc : c^2 ≤ 1) :
    (r-q*c^2)^2 ≤ (r-q*c^2*u)^2+q^2*c^2*(1-u^2) := by
  rw [polar_displacement_split]
  have h1 : 0 ≤ 2*r*q*c^2*(1-u) := by
    exact mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg (by norm_num) hr) hq) (sq_nonneg c))
      (by linarith)
  have h2 : 0 ≤ q^2*c^2*(1-c^2)*(1-u^2) := by
    have h3 : 0 ≤ (1-u)*(1+u) := mul_nonneg (by linarith) (by linarith)
    have h4 : 0 ≤ 1-u^2 := by nlinarith only [h3]
    exact mul_nonneg (mul_nonneg (mul_nonneg (sq_nonneg q) (sq_nonneg c)) (by linarith)) h4
  linarith

theorem radial_reciprocal_residual (r q c : ℝ) (hr : r ≠ 0) :
    r-q*c^2 = r*(1-q*(c^2/r)) := by
  field_simp <;> ring

theorem lobe_amplitude_and_energy_powers :
    (1 : ℚ)-2 = -1 ∧ (-1 : ℚ)-2*3 = -7 ∧ 2*(-7 : ℚ)+3 = -11 := by norm_num

theorem summable_lobe_tail_powers :
    ((-11/2 : ℚ)+1)/3 = -3/2 ∧
    (3/2 : ℚ)/3+(-5/2)+1/2 = -3/2 := by norm_num

theorem growing_band_error_exponents :
    (-1/2 : ℚ)+(13/2)/32+7/32 = -5/64 ∧
    (-1 : ℚ)+(11/2)/32+6/32 = -41/64 := by norm_num

theorem normalized_band_infrared_shell_powers (s : ℝ) (hs : s < 1/2) :
    1+4*(-2) = (-7 : ℝ) ∧ -1+2*(-2)+4*s = -5+4*s ∧ -5+4*s < 0 := by
  refine ⟨by norm_num, by ring, by linarith⟩

theorem physical_band_scale_exponents :
    (3 : ℚ)*(2/3)=2 ∧ (1/32 : ℚ)-2 < 0 := by norm_num

end ImaginedCosmos.Census.GftGlobalFold
