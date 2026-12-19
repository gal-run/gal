import Mathlib

namespace ImaginedCosmos.CC.Nu

theorem nu_shift_effect (κ ν δν ρΛ0 H0sq H2 : ℝ) (hκ : κ ≠ 0) :
    (ρΛ0 + 3 * (ν + δν) * (H2 - H0sq) / κ) - (ρΛ0 + 3 * ν * (H2 - H0sq) / κ)
      = 3 * δν * (H2 - H0sq) / κ := by
  field_simp
  ring

theorem nu_shift_today_zero (κ ν δν ρΛ0 H0sq : ℝ) :
    (ρΛ0 + 3 * (ν + δν) * (H0sq - H0sq) / κ) - (ρΛ0 + 3 * ν * (H0sq - H0sq) / κ) = 0 := by
  simp

theorem nu_shift_relative_bound (κ ν δν H0sq H2 C : ℝ) (hκ : 0 < κ) (hC : 0 ≤ C)
    (h : |δν| ≤ C * |ν|) :
    |3 * δν * (H2 - H0sq) / κ| ≤ C * |3 * ν * (H2 - H0sq) / κ| := by
  simp only [abs_div, abs_mul, abs_of_pos hκ]
  have hY : (0:ℝ) ≤ |3| * |H2 - H0sq| / κ := by positivity
  calc |3| * |δν| * |H2 - H0sq| / κ = |δν| * (|3| * |H2 - H0sq| / κ) := by ring
    _ ≤ (C * |ν|) * (|3| * |H2 - H0sq| / κ) := mul_le_mul_of_nonneg_right h hY
    _ = C * (|3| * |ν| * |H2 - H0sq| / κ) := by ring

theorem nu_shift_unbounded (κ δν K : ℝ) (hκ : 0 < κ) (hδ : δν ≠ 0) :
    ∃ H0sq H2 : ℝ, K < |3 * δν * (H2 - H0sq) / κ| := by
  refine ⟨0, (|K| + 1) * κ / (3 * δν), ?_⟩
  have hval : 3 * δν * (((|K| + 1) * κ / (3 * δν)) - 0) / κ = |K| + 1 := by
    field_simp
    ring
  rw [hval, abs_of_nonneg (by positivity : (0:ℝ) ≤ |K| + 1)]
  exact lt_of_le_of_lt (le_abs_self K) (lt_add_one (|K|))

end ImaginedCosmos.CC.Nu
