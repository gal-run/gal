import Mathlib

namespace CausalPast

def effective (bare vacuum : ℝ) : ℝ := bare + vacuum

theorem translated_effective (bare vacuum shift : ℝ) :
    effective (bare - shift) (vacuum + shift) = effective bare vacuum := by
  unfold effective
  ring

theorem translates_stationary_branch (stationary : ℝ → Prop) (bare vacuum shift : ℝ) :
    stationary (effective (bare - shift) (vacuum + shift)) ↔
      stationary (effective bare vacuum) := by
  rw [translated_effective]

theorem shifted_branch_can_exit_fixed_support (bare shift low : ℝ)
    (h : bare - low < shift) :
    bare - shift < low := by
  linarith

theorem smooth_fixed_bare_tidal_change (bare vacuum offset matter radiation : ℝ) :
    (effective bare (vacuum + offset) - matter / 2 - radiation) -
      (effective bare vacuum - matter / 2 - radiation) = offset := by
  unfold effective
  ring

theorem stationary_positive_curvature (k denominator source numerator : ℝ)
    (hd : 0 < denominator) (hs : 0 < source) (hn : 0 < numerator)
    (branch : 2 * k * denominator = source * numerator) :
    0 < k := by
  by_contra! hk
  have lhs : 2 * k * denominator ≤ 0 :=
    mul_nonpos_of_nonpos_of_nonneg (by linarith) (le_of_lt hd)
  have rhs : 0 < source * numerator := mul_pos hs hn
  linarith

theorem same_curvature_matching_source (k denominator numerator : ℝ)
    (hn : 0 < numerator) :
    2 * k * denominator = (2 * k * denominator / numerator) * numerator := by
  field_simp

theorem endpoint_can_move_while_stationarity_holds
    (fixed_partial endpoint_partial endpoint_speed : ℝ)
    (h : fixed_partial = 0) (hm : endpoint_partial * endpoint_speed ≠ 0) :
    fixed_partial + endpoint_partial * endpoint_speed ≠ 0 := by
  simpa [h] using hm

#print axioms translated_effective
#print axioms translates_stationary_branch
#print axioms shifted_branch_can_exit_fixed_support
#print axioms smooth_fixed_bare_tidal_change
#print axioms stationary_positive_curvature
#print axioms same_curvature_matching_source
#print axioms endpoint_can_move_while_stationarity_holds

end CausalPast
