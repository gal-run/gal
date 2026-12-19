import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

namespace ImaginedCosmos.Census.GftCoherentPolarTransition

theorem radial_difference_eliminates_linear (x a tau : ℝ) :
    tau * (x+a) - (tau*x+tau^2*a) = tau*(1-tau)*a := by
  ring

theorem normalized_axial_projection (E F X Y : ℝ) :
    (E^2+F^2)*(1+X^2+Y^2)-(E+F*X)^2 =
      (F-E*X)^2+(E*Y)^2+(F*Y)^2 := by
  ring

theorem transition_matrix_determinant (ell tau : ℝ) :
    -(tau*(ell+tau)) + tau*(ell+1) = tau*(1-tau) := by
  ring

theorem transition_affine_zero (ell tau s x : ℝ) (ht : tau ≠ 1)
    (h₁ : s+ell+1-(ell+1)*x=0)
    (hτ : s+tau*ell+tau^2-(ell+tau)*x=0) :
    s=(ell+1)*(ell+tau) ∧ x=ell+1+tau := by
  have hprod : (1-tau)*(x-(ell+1+tau))=0 := by nlinarith [h₁, hτ]
  have hx : x-(ell+1+tau)=0 := (mul_eq_zero.mp hprod).resolve_left (sub_ne_zero.mpr (Ne.symm ht))
  have hx' : x=ell+1+tau := sub_eq_zero.mp hx
  constructor
  · rw [hx'] at h₁
    nlinarith [h₁]
  · exact hx'

theorem transition_y_coefficient_floor (ell tau : ℝ) (ht : 0 ≤ tau) (ht' : tau ≤ 1) :
    (tau*(1-tau))^2 ≤ 2*((ell+1)^2+(tau*(ell+tau))^2) := by
  have hs : tau^2 ≤ 1 := by nlinarith [mul_nonneg ht (sub_nonneg.mpr ht')]
  have hm := mul_le_mul_of_nonneg_right hs (sq_nonneg (ell+1))
  have hid : 2*((tau*(ell+1))^2+(tau*(ell+tau))^2)-(tau*(1-tau))^2 =
      (tau*(2*ell+1+tau))^2 := by ring
  nlinarith [sq_nonneg (tau*(2*ell+1+tau))]

theorem self_consistent_sinc_detunings (tau : ℝ) :
    let ell := -2*tau
    let s := (ell+1)*(ell+tau)
    s = -tau*(1-2*tau) ∧
      s+tau*ell+tau^2 = -tau*(1-tau) ∧
      s+ell+1 = (1-tau)*(1-2*tau) ∧
      3*s+(1+tau)*ell+(1+tau)^2/3 = (13*tau^2-13*tau+1)/3 := by
  dsimp
  constructor
  · ring
  constructor
  · ring
  constructor <;> ring

theorem equal_radius_midpoint_perpendicular (r a z : ℝ)
    (h : 2*r*z+z^2+a^2=0) :
    (r+z/2)*z + a^2/2 = 0 := by
  nlinarith

theorem transition_weight_scale (A r : ℝ) (hr : r ≠ 0) :
    ((A/r)^2 * (A^2/r) * r^2) * (A^2/r^2)^4 = A^12/r^9 := by
  field_simp

end ImaginedCosmos.Census.GftCoherentPolarTransition
