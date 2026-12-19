import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentFirstSource

theorem packet_phase_translation (u u₀ Y center : ℝ) :
    u*Y-(u-u₀)*center = u₀*Y+(u-u₀)*(Y-center) := by
  ring

theorem small_spatial_difference_exponent (a e : ℝ) (ha : 0 < a)
    (he : e < a/10) :
    3*e+5*(a/10)-2*a < -a := by
  linarith

theorem unresolved_cells_exponent (e : ℝ) :
    3*e+1+3*(-1/2+e) = -1/2+6*e := by
  ring

theorem unresolved_cells_decay (e : ℝ) (he : e < 1/12) : -1/2+6*e < 0 := by
  linarith

theorem compact_root_volume_exponent (e : ℝ) :
    3*e+3*(2*e)-2*(10*e) = -11*e := by
  ring

theorem regular_transverse_gaussian_scale (e : ℝ) (he : 0 < e) :
    0 < 2*(30*e)-4*(10*e) := by
  linarith

theorem center_shift_below_regular_threshold (e : ℝ) (he : e < 1/80) :
    -1/2+30*e < -(10*e) := by
  linarith

theorem high_derivative_power_balance
    (base loss spatial n : ℝ) (hn : 0 ≤ n) (hm : loss ≤ spatial/2) :
    base+loss*n-spatial*n ≤ base-(spatial/2)*n := by
  have hp := mul_nonneg (sub_nonneg.mpr hm) hn
  nlinarith

end ImaginedCosmos.Census.GftCoherentFirstSource
