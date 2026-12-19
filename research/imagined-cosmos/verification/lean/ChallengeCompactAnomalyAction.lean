import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
namespace ImaginedCosmos.Census.CompactAnomalyAction

open Real

noncomputable def curvaturePolynomial (u d c x : ℝ) : ℝ :=
  x-2*u+d*x^2+c*(2*x^3/(4*u)-x^4/(4*u)^2)

noncomputable def curvatureSlope (u d c x : ℝ) : ℝ :=
  1+2*d*x+c*(6*x^2/(4*u)-4*x^3/(4*u)^2)

noncomputable def curvatureSecond (u d c x : ℝ) : ℝ :=
  2*d+c*(12*x/(4*u)-12*x^2/(4*u)^2)

noncomputable def roundExponent (u d c x : ℝ) : ℝ :=
  192*Real.pi^2*curvaturePolynomial u d c x/x^2

noncomputable def compactPrediction (amplitude u d c : ℝ) : ℝ :=
  amplitude*exp (-(roundExponent u d c (4*u)))

noncomputable def scalarMassSquared (u d c : ℝ) : ℝ :=
  (curvatureSlope u d c (4*u)-4*u*curvatureSecond u d c (4*u))/
    (3*curvatureSecond u d c (4*u))

theorem curvature_polynomial_actual_slope (u d c x : ℝ) :
    HasDerivAt (curvaturePolynomial u d c) (curvatureSlope u d c x) x := by
  sorry

theorem curvature_slope_actual_second (u d c x : ℝ) :
    HasDerivAt (curvatureSlope u d c) (curvatureSecond u d c x) x := by
  sorry

theorem lower_curvature_coefficients_fixed (u d c : ℝ) :
    curvaturePolynomial u d c 0= -2*u ∧
      deriv (curvaturePolynomial u d c) 0=1 ∧
      deriv (deriv (curvaturePolynomial u d c)) 0=2*d := by
  sorry

theorem primitive_round_saddle_is_preserved (u d c : ℝ) (hu : 0<u) :
    (4*u)*deriv (curvaturePolynomial u d c) (4*u)=
      2*curvaturePolynomial u d c (4*u) := by
  sorry

theorem primitive_saddle_scalar_and_tensor_signs (u d c : ℝ)
    (hu : 0<u) (hd : 0<d) (hc : 0<1+8*u*c) :
    0<curvatureSlope u d c (4*u) ∧
      curvatureSecond u d c (4*u)=2*d ∧
      scalarMassSquared u d c=(1+8*u*c)/(6*d) ∧ 0<scalarMassSquared u d c := by
  sorry

theorem primitive_round_action_exact (u d c : ℝ) (hu : 0<u) :
    roundExponent u d c (4*u)=24*Real.pi^2/u+192*Real.pi^2*(d+c) := by
  sorry

theorem sphere_action_shift_changes_with_curvature (u d c x : ℝ) (hu : 0<u) (hx : 0<x) :
    roundExponent u d c x-roundExponent u d 0 x=
      192*Real.pi^2*c*(2*x/(4*u)-x^2/(4*u)^2) := by
  sorry

theorem common_constant_cannot_remove_both_action_shifts (u d c : ℝ)
    (hu : 0<u) (hc : c≠0) :
    ¬∃ a : ℝ, roundExponent u d c (4*u)=roundExponent u d 0 (4*u)+a ∧
      roundExponent u d c (2*u)=roundExponent u d 0 (2*u)+a := by
  sorry

theorem compact_prediction_exact_response (amplitude u d c : ℝ) (hu : 0<u) :
    compactPrediction amplitude u d c=
      compactPrediction amplitude u d 0*exp (-(192*Real.pi^2*c)) := by
  sorry

end ImaginedCosmos.Census.CompactAnomalyAction
