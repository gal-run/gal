import Mathlib

/-! Proper areal kinematics for spherical, pressureless material shells in units with G=1.
The variable m is the enclosed gravitational mass times G. -/
namespace GalaxyTides
noncomputable section

def acc (R m L : ℝ) := L*R - m/R^2
def jerk (R v m dm L dL : ℝ) := L*v+dL*R+2*m*v/R^3-dm/R^2
def observable (R v a j : ℝ) := j/R+2*(v/R)*(a/R)

theorem shell_derivative (r m l : ℝ → ℝ) (t v dm dl : ℝ)
    (hr : HasDerivAt r v t) (hm : HasDerivAt m dm t) (hl : HasDerivAt l dl t)
    (h : r t ≠ 0) :
    HasDerivAt (fun x => acc (r x) (m x) (l x)) (jerk (r t) v (m t) dm (l t) dl) t := by
  unfold acc jerk
  convert ((hl.mul hr).sub (hm.div (hr.pow 2) (pow_ne_zero 2 h))) using 1
  simp only [Pi.pow_apply]
  field_simp
  ring

theorem one_epoch_shift (R m L D : ℝ) (h : R ≠ 0) :
    acc R (m + D*R^3) (L+D) = acc R m L := by
  unfold acc
  field_simp
  ring

theorem annulus (r s m n L : ℝ) (hr : r ≠ 0) (hs : s ≠ 0) :
    s^2*acc s n L-r^2*acc r m L=(s^3-r^3)*L-(n-m) := by
  unfold acc
  field_simp
  ring

theorem flux_identity (r v m dm L dL : ℝ) (hr : r ≠ 0) :
    observable r v (acc r m L) (jerk r v m dm L dL) =
    3*(v/r)*L+dL-dm/r^3 := by
  unfold observable acc jerk
  field_simp
  ring

theorem two_shells (r s v w m n L dL : ℝ) (hr : r ≠ 0) (hs : s ≠ 0)
    (h : v/r ≠ w/s) :
    (observable r v (acc r m L) (jerk r v m 0 L dL) -
    observable s w (acc s n L) (jerk s w n 0 L dL)) / (3*(v/r-w/s)) = L := by
  rw [flux_identity _ _ _ _ _ _ hr, flux_identity _ _ _ _ _ _ hs]
  apply (div_eq_iff (mul_ne_zero (by norm_num) (sub_ne_zero.mpr h))).2
  ring

theorem equal_rates (H L dL D : ℝ) :
    3*H*(L+D)+(dL-3*H*D)=3*H*L+dL := by ring

theorem unmeasured_flux (r H L dL dm D : ℝ) (hr : r ≠ 0) :
    3*H*(L+D)+dL-(dm+3*H*D*r^3)/r^3=3*H*L+dL-dm/r^3 := by
  field_simp
  ring

theorem turnaround_jerk (r m L dL : ℝ) :
    jerk r 0 m 0 L dL=dL*r := by simp [jerk]

theorem turnaround_snap (r m L : ℝ) (hr : r ≠ 0) (ha : acc r m L ≠ 0) :
    ((2*m/r^3+L)*acc r m L/acc r m L+2*acc r m L/r)/3=L := by
  rw [mul_div_cancel_right₀ _ ha]
  unfold acc
  field_simp
  ring

theorem timelike_vacuum_tide (ell L D : ℝ) :
    (L+D)*ell-L*ell=D*ell := by ring

theorem null_vacuum_cancels (rho pressure D : ℝ) :
    (rho+D)+(pressure-D)=rho+pressure := by ring

end
end GalaxyTides

#print axioms GalaxyTides.shell_derivative
#print axioms GalaxyTides.one_epoch_shift
#print axioms GalaxyTides.annulus
#print axioms GalaxyTides.flux_identity
#print axioms GalaxyTides.two_shells
#print axioms GalaxyTides.equal_rates
#print axioms GalaxyTides.unmeasured_flux
#print axioms GalaxyTides.turnaround_jerk
#print axioms GalaxyTides.turnaround_snap
#print axioms GalaxyTides.timelike_vacuum_tide
#print axioms GalaxyTides.null_vacuum_cancels
