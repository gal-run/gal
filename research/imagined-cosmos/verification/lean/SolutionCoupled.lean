import Mathlib

namespace ImaginedCosmos.Census.Coupled

def transportedDensity (ρinit T : ℝ) : ℝ := ρinit * T

theorem coupled_scale_input (T L : ℝ) (hT : T ≠ 0) :
    ∃ ρinit : ℝ, transportedDensity ρinit T = L := by
  exact ⟨L / T, by unfold transportedDensity; field_simp⟩

theorem coupled_correction_bound (ρinit T δT C : ℝ) (h : |δT| ≤ C * |T|) :
    |transportedDensity ρinit (T + δT) - transportedDensity ρinit T|
      ≤ C * |transportedDensity ρinit T| := by
  unfold transportedDensity
  have h1 : ρinit * (T + δT) - ρinit * T = ρinit * δT := by ring
  rw [h1, abs_mul, abs_mul]
  calc |ρinit| * |δT| ≤ |ρinit| * (C * |T|) := mul_le_mul_of_nonneg_left h (abs_nonneg ρinit)
    _ = C * (|ρinit| * |T|) := by ring

end ImaginedCosmos.Census.Coupled
