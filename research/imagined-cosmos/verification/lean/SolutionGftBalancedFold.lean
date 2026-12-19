import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftBalancedFold

theorem fold_transverse_factor (x q c : ℝ) (hc : c ≠ 0) (hq : q ≠ 0)
    (hx : x = q*c^2) :
    1-q*(c^2-c)/x = 1/c := by
  rw [hx]
  field_simp <;> ring

theorem fold_longitudinal_factor (x q c cp : ℝ) (hc : c ≠ 0)
    (hx : x = q*c^2) :
    c^2*(1/c^2-2*x*cp/c^3) = 1-2*q*c*cp := by
  rw [hx]
  field_simp <;> ring

theorem shell_fold_coefficient_powers :
    (3 : ℚ)+1+3/2 = 11/2 ∧ 2*(-11/2 : ℚ) < -1 := by norm_num

theorem gaussian_fold_rescaling_power :
    (3 : ℚ)-2-1/2 = 1/2 ∧ 2*(1/2 : ℚ)-1 = 0 := by norm_num

theorem semiclassical_flux_cutoff_margins (β : ℝ) (hb : β < 1/13) :
    -1/2+13*β/2 < 0 ∧ -1+11*β/2 < 0 := by
  constructor <;> linarith

theorem one_twenty_fourth_cutoff_error :
    (-1/2 : ℚ)+(13/2)/24 = -11/48 ∧ (-1 : ℚ)+(11/2)/24 = -37/48 := by norm_num

theorem positive_fold_energy_error_integral (R δ : ℝ) (hR : 0 < R) (hδ : 0 < δ) :
    (R-1/δ)/R ≤ 1 := by
  apply (div_le_iff₀ hR).mpr
  have hp : 0 ≤ 1/δ := div_nonneg zero_le_one hδ.le
  linarith

theorem compact_spectral_band_shell_exponent (s : ℝ) (hs : s < 1/2) :
    -4+3+2*(-2)+4*s = -5+4*s ∧ -5+4*s < 0 := by
  constructor <;> linarith

end ImaginedCosmos.Census.GftBalancedFold
