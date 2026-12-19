import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hId : HasDerivAt (fun y : ℝ=>y) 1 x := hasDerivAt_id x
  have h2 : HasDerivAt (fun y : ℝ=>y^2) (2*x) x := by
    convert hId.pow 2 using 1 <;> norm_num <;> ring
  have h3 : HasDerivAt (fun y : ℝ=>y^3) (3*x^2) x := by
    convert hId.pow 3 using 1 <;> norm_num <;> ring
  have h4 : HasDerivAt (fun y : ℝ=>y^4) (4*x^3) x := by
    convert hId.pow 4 using 1 <;> norm_num <;> ring
  have hD := ((hId.sub (hasDerivAt_const x (2*u))).add (h2.const_mul d)).add
    ((((h3.const_mul 2).div_const (4*u)).sub (h4.div_const ((4*u)^2))).const_mul c)
  unfold curvaturePolynomial curvatureSlope
  convert hD using 1 <;> (try rfl) <;> ring

theorem curvature_slope_actual_second (u d c x : ℝ) :
    HasDerivAt (curvatureSlope u d c) (curvatureSecond u d c x) x := by
  have hId : HasDerivAt (fun y : ℝ=>y) 1 x := hasDerivAt_id x
  have h2 : HasDerivAt (fun y : ℝ=>y^2) (2*x) x := by
    convert hId.pow 2 using 1 <;> norm_num <;> ring
  have h3 : HasDerivAt (fun y : ℝ=>y^3) (3*x^2) x := by
    convert hId.pow 3 using 1 <;> norm_num <;> ring
  have hLinear : HasDerivAt (fun y : ℝ=>1+2*d*y) (2*d) x := by
    convert HasDerivAt.add (hasDerivAt_const x (1:ℝ)) (hId.const_mul (2*d)) using 1 <;>
      (try rfl) <;> ring
  have hD := hLinear.add
    ((((h2.const_mul 6).div_const (4*u)).sub
      ((h3.const_mul 4).div_const ((4*u)^2))).const_mul c)
  unfold curvatureSlope curvatureSecond
  convert hD using 1 <;> (try rfl) <;> ring

theorem lower_curvature_coefficients_fixed (u d c : ℝ) :
    curvaturePolynomial u d c 0= -2*u ∧
      deriv (curvaturePolynomial u d c) 0=1 ∧
      deriv (deriv (curvaturePolynomial u d c)) 0=2*d := by
  have hD : deriv (curvaturePolynomial u d c)=curvatureSlope u d c :=
    funext fun x=>(curvature_polynomial_actual_slope u d c x).deriv
  rw [hD,(curvature_slope_actual_second u d c 0).deriv]
  simp [curvaturePolynomial,curvatureSlope,curvatureSecond]

theorem primitive_round_saddle_is_preserved (u d c : ℝ) (hu : 0<u) :
    (4*u)*deriv (curvaturePolynomial u d c) (4*u)=
      2*curvaturePolynomial u d c (4*u) := by
  rw [(curvature_polynomial_actual_slope u d c (4*u)).deriv]
  unfold curvatureSlope curvaturePolynomial
  field_simp [hu.ne'] <;> ring

theorem primitive_saddle_scalar_and_tensor_signs (u d c : ℝ)
    (hu : 0<u) (hd : 0<d) (hc : 0<1+8*u*c) :
    0<curvatureSlope u d c (4*u) ∧
      curvatureSecond u d c (4*u)=2*d ∧
      scalarMassSquared u d c=(1+8*u*c)/(6*d) ∧ 0<scalarMassSquared u d c := by
  have hF : curvatureSlope u d c (4*u)=1+8*u*c+8*u*d := by
    unfold curvatureSlope
    field_simp [hu.ne'] <;> ring
  have hF2 : curvatureSecond u d c (4*u)=2*d := by
    unfold curvatureSecond
    field_simp [hu.ne'] <;> ring
  have hM : scalarMassSquared u d c=(1+8*u*c)/(6*d) := by
    unfold scalarMassSquared
    rw [hF,hF2]
    field_simp [hd.ne'] <;> ring
  refine ⟨?_,hF2,hM,?_⟩
  · rw [hF]
    exact add_pos hc (by positivity)
  · rw [hM]
    exact div_pos hc (by positivity)

theorem primitive_round_action_exact (u d c : ℝ) (hu : 0<u) :
    roundExponent u d c (4*u)=24*Real.pi^2/u+192*Real.pi^2*(d+c) := by
  unfold roundExponent curvaturePolynomial
  field_simp [hu.ne'] <;> ring

theorem sphere_action_shift_changes_with_curvature (u d c x : ℝ) (hu : 0<u) (hx : 0<x) :
    roundExponent u d c x-roundExponent u d 0 x=
      192*Real.pi^2*c*(2*x/(4*u)-x^2/(4*u)^2) := by
  unfold roundExponent curvaturePolynomial
  field_simp [hu.ne',hx.ne'] <;> ring

theorem common_constant_cannot_remove_both_action_shifts (u d c : ℝ)
    (hu : 0<u) (hc : c≠0) :
    ¬∃ a : ℝ, roundExponent u d c (4*u)=roundExponent u d 0 (4*u)+a ∧
      roundExponent u d c (2*u)=roundExponent u d 0 (2*u)+a := by
  intro ⟨a, h1, h2⟩
  have hFull := sphere_action_shift_changes_with_curvature u d c (4*u) hu (by positivity)
  have hHalf := sphere_action_shift_changes_with_curvature u d c (2*u) hu (by positivity)
  rw [h1] at hFull
  rw [h2] at hHalf
  have hFullFactor : 2*(4*u)/(4*u)-(4*u)^2/(4*u)^2=1 := by
    field_simp [hu.ne'] <;> ring
  have hHalfFactor : 2*(2*u)/(4*u)-(2*u)^2/(4*u)^2=3/4 := by
    field_simp [hu.ne'] <;> ring
  rw [hFullFactor,mul_one] at hFull
  rw [hHalfFactor] at hHalf
  have hA : a=192*Real.pi^2*c := by linarith only [hFull]
  have hA2 : a=144*Real.pi^2*c := by nlinarith only [hHalf]
  rw [hA] at hA2
  have h := calc
    48*Real.pi^2*c=192*Real.pi^2*c-144*Real.pi^2*c := by ring
    _=0 := sub_eq_zero.mpr hA2
  have hCoefficient : (0:ℝ)<48*Real.pi^2 := by positivity
  exact (mul_ne_zero hCoefficient.ne' hc) h

theorem compact_prediction_exact_response (amplitude u d c : ℝ) (hu : 0<u) :
    compactPrediction amplitude u d c=
      compactPrediction amplitude u d 0*exp (-(192*Real.pi^2*c)) := by
  have hArg : -(roundExponent u d c (4*u))=
      -(roundExponent u d 0 (4*u))+(-(192*Real.pi^2*c)) := by
    rw [primitive_round_action_exact u d c hu,primitive_round_action_exact u d 0 hu]
    ring
  unfold compactPrediction
  simp only [hArg,Real.exp_add,mul_assoc]

end ImaginedCosmos.Census.CompactAnomalyAction
