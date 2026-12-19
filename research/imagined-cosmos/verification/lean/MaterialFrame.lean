import Mathlib
/-! The scalar has isotropic spatial stress in its local frame but may carry energy flux. -/
namespace MaterialFrame
noncomputable section

theorem radial_pressure_equation (rho j Pr Pt b : ℝ) (hv : b^2 < 1) :
    (Pr-2*b*j+b^2*rho)/(1-b^2)=Pt ↔ (rho+Pt)*b^2-2*j*b+(Pr-Pt)=0 := by
  rw [div_eq_iff (ne_of_gt (sub_pos.mpr hv))]
  constructor <;> intro h <;> nlinarith

theorem invariant_vacuum_shift (rho j Pr Pt V b : ℝ) :
    (rho+V+(Pt-V))*b^2-2*j*b+(Pr-V-(Pt-V)) =
    (rho+Pt)*b^2-2*j*b+(Pr-Pt) := by ring

theorem current_discriminant (A j d b : ℝ) (h : A*b^2-2*j*b+d=0) :
    (A*b-j)^2=j^2-A*d := by
  have hh := congrArg (fun q : ℝ => A*q) h
  nlinarith

theorem both_frames (J P b : ℝ) (h : b^2-2*J*b+P=0) :
    (2*J-b)^2-2*J*(2*J-b)+P=0 := by nlinarith

theorem vacuum_degeneracy (b V : ℝ) :
    (V+(-V))*b^2-2*0*b+((-V)-(-V))=0 := by ring

theorem normalized_root_envelope (b J P : ℝ) (h : b^2-2*J*b+P=0) :
    |b|^2 ≤ 2*|J| * |b|+|P| := by
  have h1 := le_abs_self (J*b)
  rw [abs_mul] at h1
  have h2 := neg_abs_le P
  rw [sq_abs]
  nlinarith

theorem no_large_frame (b J P cap : ℝ) (hc : 0 < cap)
    (h : b^2-2*J*b+P=0) (hsmall : 2*cap*|J|+|P| < cap^2) : |b| < cap := by
  have hbound := normalized_root_envelope b J P h
  have hp := abs_nonneg P
  have hj := abs_nonneg J
  have hJ : 2*|J| < cap := by
    by_contra! hx
    have hh := mul_le_mul_of_nonneg_left hx hc.le
    nlinarith
  by_contra! hx
  have hx' : 0 ≤ (|b|-cap)*(|b|+cap-2*|J|) :=
    mul_nonneg (sub_nonneg.mpr hx) (by linarith [abs_nonneg b])
  nlinarith

theorem split_budget (j p cap : ℝ) (hc : 0 < cap) (hj : j < cap/4) (hp : p < cap^2/2) :
    2*cap*j+p < cap^2 := by
  have h := mul_lt_mul_of_pos_left hj hc
  nlinarith
end
end MaterialFrame
#print axioms MaterialFrame.radial_pressure_equation
#print axioms MaterialFrame.invariant_vacuum_shift
#print axioms MaterialFrame.current_discriminant
#print axioms MaterialFrame.both_frames
#print axioms MaterialFrame.vacuum_degeneracy
#print axioms MaterialFrame.normalized_root_envelope
#print axioms MaterialFrame.no_large_frame
#print axioms MaterialFrame.split_budget
