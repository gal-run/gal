import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Tactic

/-! Local oriented material chart, positive clock norm u, and positive
projected material determinant. A fixed value of the label momentum
reduces the scalar principal part to a k-essence action on each background. -/
namespace HorizonShear
noncomputable section

theorem determinant_constraint (J u F : ℝ) (hJ : 0<J)
    (cubic : F^3*u=J^2) (lapse : F=u) : J=u^2 := by
  have sq : J^2=(u^2)^2 := by rw [← cubic,lapse];ring
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp sq with h | h
  · exact h
  · nlinarith [sq_nonneg u]

theorem shear_invariance (u a b c : ℝ) (vol : a*b*c=1) :
    (u*a)*(u*b)*(u*c)=u^3 := by linear_combination u^3*vol

theorem multiplier_reduction (K c l A u J F : ℝ) (h : F=u) (j : J=u^2) :
    -K*((c+l)*F-l*u)+A*J = A*u^2-K*c*u := by rw [h,j];ring

theorem correct_inertia (A u C : ℝ) :
    (2*A*u-C)+2*u*(2*A) = 3*(2*A*u-C)+2*C := by ring

theorem characteristic_when_enthalpy_negative (u Pu kinetic : ℝ)
    (hu : 0<u) (hk : 0<kinetic) (enthalpy : 2*u*Pu<0) : Pu/kinetic<0 := by
  apply div_neg_of_neg_of_pos _ hk
  by_contra! hn
  nlinarith [mul_nonneg hu.le hn]

theorem point_has_kinetic_but_zero_gradient (C u A : ℝ) (hc : 0<C)
    (fp : 2*A*u=C) : 0<6*A*u-C ∧ 2*A*u-C=0 := by
  constructor <;> linarith

theorem tensor_relation (c beta X T Ah R2 m2 : ℝ)
    (h : 3*X*R2=c) (mass : 6*R2*m2=4*c-beta+6*R2*Ah)
    (ratio : beta=T*c) (hR : R2≠0) : m2=(2-T/2)*X+Ah := by
  apply mul_left_cancel₀ (show (6:ℝ)*R2≠0 by exact mul_ne_zero (by norm_num) hR)
  linear_combination mass - (4-T)*h - ratio

theorem tensor_window (ratio X m2 A U : ℝ) (hx : 0<X)
    (mass : m2=(2-ratio/2)*X+A) (bound : |m2-A|≤U) :
    |4-ratio|≤2*U/X := by
  apply (le_div_iff₀ hx).mpr
  have hh : (4-ratio)*X=2*(m2-A) := by rw [mass];ring
  have h := congrArg abs hh
  rw [abs_mul,abs_mul,abs_of_pos hx] at h
  norm_num at h
  linarith

end
end HorizonShear

#print axioms HorizonShear.determinant_constraint
#print axioms HorizonShear.shear_invariance
#print axioms HorizonShear.multiplier_reduction
#print axioms HorizonShear.correct_inertia
#print axioms HorizonShear.characteristic_when_enthalpy_negative
#print axioms HorizonShear.point_has_kinetic_but_zero_gradient
#print axioms HorizonShear.tensor_relation
#print axioms HorizonShear.tensor_window
