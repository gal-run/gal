import SolutionQcdGhostFluid
import Mathlib.Analysis.Calculus.Deriv.Slope
import Mathlib.Analysis.Calculus.ContDiff.Deriv
import Mathlib.Analysis.Calculus.ContDiff.Operations
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.QcdReconstruction

open QcdGhostFluid

/-- A regular field coordinate at the de Sitter endpoint.
Its positive half follows the expanding dust branch. -/
noncomputable def regularH (A alpha beta y : ℝ) : ℝ :=
  attractor A alpha beta+y^2

noncomputable def enthalpyFactor (A alpha beta y : ℝ) : ℝ :=
  let H := regularH A alpha beta y
  (alpha+2*beta*H)*H*(A-beta)/(2*(A-beta)*H-alpha)

noncomputable def decayRate (A alpha beta y : ℝ) : ℝ :=
  let H := regularH A alpha beta y
  3*(A-beta)*H^2/(2*(2*(A-beta)*H-alpha))

noncomputable def fieldVelocity (A alpha beta y : ℝ) : ℝ :=
  -(decayRate A alpha beta y)*y

noncomputable def fieldNormalization (A alpha beta y : ℝ) : ℝ :=
  enthalpyFactor A alpha beta y/(decayRate A alpha beta y)^2

noncomputable def potential (A alpha beta y : ℝ) : ℝ :=
  density alpha beta (regularH A alpha beta y)-y^2*enthalpyFactor A alpha beta y/2

noncomputable def fieldPressure (A alpha beta y X : ℝ) : ℝ :=
  fieldNormalization A alpha beta y*X-potential A alpha beta y

noncomputable def fieldDensity (A alpha beta y X : ℝ) : ℝ :=
  2*X*deriv (fieldPressure A alpha beta y) X-fieldPressure A alpha beta y X

/-- Integrating the positive square root of the kinetic normalization
gives a canonical field coordinate. -/
noncomputable def canonicalField (A alpha beta y : ℝ) : ℝ :=
  ∫ z in 0..y, Real.sqrt (fieldNormalization A alpha beta z)


open Filter Set MeasureTheory
open scoped Topology

private theorem regular_attractor_relation (A a b : ℝ) (hg : b < A) :
    (A-b)*attractor A a b = a := by
  unfold attractor
  field_simp [(sub_pos.mpr hg).ne']

private theorem regular_parameter_bounds (A a b y : ℝ) (ha : 0 < a) (hb : 0 ≤ b) (hg : b < A) :
    0 < regularH A a b y ∧ 0 < 2*(A-b)*regularH A a b y-a ∧
      0 < enthalpyFactor A a b y ∧ 0 < decayRate A a b y ∧
      0 < fieldNormalization A a b y := by
  let H := regularH A a b y
  have hG : 0 < A-b := sub_pos.mpr hg
  have hh : 0 < attractor A a b := div_pos ha hG
  have hH : 0 < H := by unfold H regularH; positivity
  have hBalance : (A-b)*H = a+(A-b)*y^2 := by
    unfold H regularH
    rw [mul_add,regular_attractor_relation A a b hg]
  have hd : 0 < 2*(A-b)*H-a := by nlinarith only [hBalance,ha,mul_nonneg hG.le (sq_nonneg y)]
  have hB : 0 < enthalpyFactor A a b y := by
    change 0 < (a+2*b*H)*H*(A-b)/(2*(A-b)*H-a)
    positivity
  have hr : 0 < decayRate A a b y := by
    change 0 < 3*(A-b)*H^2/(2*(2*(A-b)*H-a))
    positivity
  exact ⟨hH,hd,hB,hr,div_pos hB (sq_pos_of_ne_zero hr.ne')⟩

private theorem regular_H_smooth (A a b : ℝ) : ContDiff ℝ 2 (regularH A a b) := by
  change ContDiff ℝ 2 (fun y : ℝ => attractor A a b+y^2)
  fun_prop

private theorem regular_coefficients_smooth (A a b : ℝ)
    (ha : 0 < a) (hb : 0 ≤ b) (hg : b < A) :
    ContDiff ℝ 2 (enthalpyFactor A a b) ∧ ContDiff ℝ 2 (decayRate A a b) := by
  let H := regularH A a b
  have hH : ContDiff ℝ 2 H := regular_H_smooth A a b
  have hd : ContDiff ℝ 2 (fun y => 2*(A-b)*H y-a) := by fun_prop
  have hd0 (y : ℝ) : 0 < 2*(A-b)*H y-a :=
    (regular_parameter_bounds A a b y ha hb hg).2.1
  constructor
  · have hN : ContDiff ℝ 2 (fun y => (a+2*b*H y)*H y*(A-b)) := by fun_prop
    exact hN.div hd (fun y => (hd0 y).ne')
  · have hN : ContDiff ℝ 2 (fun y => 3*(A-b)*(H y)^2) := by fun_prop
    have hD : ContDiff ℝ 2 (fun y => 2*(2*(A-b)*H y-a)) := by fun_prop
    exact hN.div hD (fun y => (mul_pos (by norm_num : 0<(2:ℝ)) (hd0 y)).ne')

private theorem field_factor_smooth (A a b : ℝ)
    (ha : 0 < a) (hb : 0 ≤ b) (hg : b < A) :
    ContDiff ℝ 2 (fieldNormalization A a b) := by
  obtain ⟨hB,hr⟩ := regular_coefficients_smooth A a b ha hb hg
  exact hB.div (hr.pow 2) (fun y =>
    pow_ne_zero 2 (regular_parameter_bounds A a b y ha hb hg).2.2.2.1.ne')

private theorem regular_square_derivative (y : ℝ) : HasDerivAt (fun z : ℝ => z^2) (2*y) y := by
  have h := HasDerivAt.pow (hasDerivAt_id y) 2
  convert h using 1
  · funext z
    rfl
  · norm_num [id]

private theorem regular_H_derivative (A a b y : ℝ) :
    HasDerivAt (regularH A a b) (2*y) y :=
  (regular_square_derivative y).const_add (attractor A a b)

private theorem kinetic_match (A a b y : ℝ) (hr : 0 < decayRate A a b y) :
    fieldNormalization A a b y*(fieldVelocity A a b y)^2 =
      y^2*enthalpyFactor A a b y := by
  let r := decayRate A a b y
  let B := enthalpyFactor A a b y
  change (B/r^2)*(-r*y)^2=y^2*B
  calc
    _ = ((B/r^2)*r^2)*y^2 := by ring
    _ = _ := by rw [div_mul_cancel₀ _ (pow_ne_zero 2 hr.ne')]; ring


private theorem potential_profile_smooth (A a b : ℝ)
    (ha : 0 < a) (hb : 0 ≤ b) (hg : b < A) :
    ContDiff ℝ 2 (potential A a b) := by
  have hHS := regular_H_smooth A a b
  have hBS := (regular_coefficients_smooth A a b ha hb hg).1
  change ContDiff ℝ 2 (fun x : ℝ =>
    a*regularH A a b x+b*(regularH A a b x)^2
      -x^2*enthalpyFactor A a b x/2)
  fun_prop

theorem canonical_field_normalization (A alpha beta : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) :
    StrictMono (canonicalField A alpha beta) ∧
      ∀ y, HasDerivAt (canonicalField A alpha beta)
        (Real.sqrt (fieldNormalization A alpha beta y)) y ∧
        0 < deriv (canonicalField A alpha beta) y ∧
        ∀ X, fieldPressure A alpha beta y X =
          (deriv (canonicalField A alpha beta) y)^2*X-potential A alpha beta y := by
  let K := fieldNormalization A alpha beta
  have hK (y : ℝ) : 0 < K y := (regular_parameter_bounds A alpha beta y ha hb hγ).2.2.2.2
  have hKC : Continuous K := (field_factor_smooth A alpha beta ha hb hγ).continuous
  let f := fun y => Real.sqrt (K y)
  have hf : Continuous f := Real.continuous_sqrt.comp hKC
  have hD (y : ℝ) : HasDerivAt (canonicalField A alpha beta) (Real.sqrt (K y)) y :=
    intervalIntegral.integral_hasDerivAt_right (hf.intervalIntegrable 0 y)
      (hf.stronglyMeasurableAtFilter volume (𝓝 y)) hf.continuousAt
  have hPositive (y : ℝ) : 0 < deriv (canonicalField A alpha beta) y := by
    rw [(hD y).deriv]
    exact Real.sqrt_pos.2 (hK y)
  refine ⟨strictMono_of_deriv_pos hPositive,?_⟩
  intro y
  refine ⟨hD y,hPositive y,?_⟩
  intro X
  rw [(hD y).deriv,Real.sq_sqrt (hK y).le]
  rfl

theorem regular_coordinate_conservation (A alpha beta y : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hy : 0 < y) :
    let H := regularH A alpha beta y
    let B := enthalpyFactor A alpha beta y
    let r := decayRate A alpha beta y
    let v := fieldVelocity A alpha beta y
    0 < B ∧ 0 < r ∧ v < 0 ∧
      density alpha beta H+pressure A alpha beta H = y^2*B ∧ 2*y*v = hubbleRate A alpha beta H := by
  dsimp only
  let h := attractor A alpha beta
  let H := regularH A alpha beta y
  let B := enthalpyFactor A alpha beta y
  let r := decayRate A alpha beta y
  let v := fieldVelocity A alpha beta y
  change 0<B ∧ 0<r ∧ v<0 ∧
    density alpha beta H+pressure A alpha beta H=y^2*B ∧
    2*y*v=hubbleRate A alpha beta H
  have hG : 0<A-beta := sub_pos.mpr hγ
  have hh : 0<h := div_pos ha hG
  have hHForm : H = h+y^2 := rfl
  have hBranch : h<H := by rw [hHForm]; linarith [sq_pos_of_ne_zero hy.ne']
  have hH : 0<H := hh.trans hBranch
  have hBase : (A-beta)*h=alpha := by change (A-beta)*(alpha/(A-beta))=alpha; field_simp [hG.ne']
  have hMatter : (A-beta)*H-alpha=(A-beta)*y^2 := by
    rw [hHForm]; nlinarith only [hBase]
  let d := 2*(A-beta)*H-alpha
  have hd : 0<d := by dsimp only [d]; linarith [hMatter, mul_nonneg hG.le (sq_nonneg y)]
  have hB : 0<B := by
    change 0<(alpha+2*beta*H)*H*(A-beta)/d
    positivity
  have hr : 0<r := by
    change 0<3*(A-beta)*H^2/(2*d)
    positivity
  have hv : v<0 := mul_neg_of_neg_of_pos (neg_neg_of_pos hr) hy
  have hp := (pressure_derivative A alpha beta H ha hγ hBranch).1
  have hR := (dust_branch_equations A alpha beta H ha hγ hBranch).2.2.2.1
  refine ⟨hB,hr,hv,?_,?_⟩
  · rw [hp]
    change (alpha*H+beta*H^2)+(-(A*alpha*H^2))/d =
      y^2*((alpha+2*beta*H)*H*(A-beta)/d)
    calc
      _ = ((alpha+2*beta*H)*H*((A-beta)*H-alpha))/d := by
        field_simp [hd.ne']
        dsimp only [d]
        ring
      _ = _ := by rw [hMatter]; ring
  · rw [hR,hMatter]
    change 2*y*(-(3*(A-beta)*H^2/(2*d))*y)=
      -3*H^2*((A-beta)*y^2)/d
    field_simp [hd.ne'] <;> ring

theorem reconstructed_field_stress_and_speed (A alpha beta y : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hy : 0 < y) :
    let H := regularH A alpha beta y
    let X := (fieldVelocity A alpha beta y)^2/2
    fieldDensity A alpha beta y X = density alpha beta H ∧
      fieldPressure A alpha beta y X = pressure A alpha beta H ∧
      0 < deriv (fieldPressure A alpha beta y) X ∧
      0 < deriv (fieldDensity A alpha beta y) X ∧
      deriv (fieldPressure A alpha beta y) X/deriv (fieldDensity A alpha beta y) X = 1 := by
  dsimp only
  let H := regularH A alpha beta y
  let B := enthalpyFactor A alpha beta y
  let r := decayRate A alpha beta y
  let K := fieldNormalization A alpha beta y
  let V := potential A alpha beta y
  let X := (fieldVelocity A alpha beta y)^2/2
  change fieldDensity A alpha beta y X=density alpha beta H ∧
    fieldPressure A alpha beta y X=pressure A alpha beta H ∧
    0<deriv (fieldPressure A alpha beta y) X ∧
    0<deriv (fieldDensity A alpha beta y) X ∧
    deriv (fieldPressure A alpha beta y) X/deriv (fieldDensity A alpha beta y) X=1
  obtain ⟨hB,hr,_,hEnthalpy,_⟩ :=
    regular_coordinate_conservation A alpha beta y ha hb hγ hy
  have hK : 0<K := div_pos hB (sq_pos_of_ne_zero hr.ne')
  have hPressure (x : ℝ) : HasDerivAt (fieldPressure A alpha beta y) K x := by
    have h : HasDerivAt (fun t : ℝ => K*t-V) (K*1) x :=
      HasDerivAt.sub_const V (HasDerivAt.const_mul K (hasDerivAt_id x))
    have hEq : (fun t : ℝ => K*t-V)=fieldPressure A alpha beta y := by
      funext t
      rfl
    rw [hEq,mul_one] at h
    exact h
  have hDensityVal (x : ℝ) : fieldDensity A alpha beta y x=K*x+V := by
    unfold fieldDensity
    rw [(hPressure x).deriv]
    change 2*x*K-(K*x-V)=K*x+V
    ring
  have hDensityDeriv : HasDerivAt (fieldDensity A alpha beta y) K X := by
    have h : HasDerivAt (fun t : ℝ => K*t+V) (K*1) X :=
      HasDerivAt.add_const V (HasDerivAt.const_mul K (hasDerivAt_id X))
    have hEq : (fun t : ℝ => K*t+V)=fieldDensity A alpha beta y :=
      funext (fun x => (hDensityVal x).symm)
    rw [hEq,mul_one] at h
    exact h
  have hProduct : K*X=y^2*B/2 := by
    change (B/r^2)*((-r*y)^2/2)=y^2*B/2
    calc
      _ = ((B/r^2)*r^2)*(y^2/2) := by ring
      _ = _ := by rw [div_mul_cancel₀ _ (pow_ne_zero 2 hr.ne')]; ring
  have hDensity : fieldDensity A alpha beta y X=density alpha beta H := by
    rw [hDensityVal,hProduct]
    change y^2*B/2+(density alpha beta H-y^2*B/2)=density alpha beta H
    ring
  have hP : fieldPressure A alpha beta y X=pressure A alpha beta H := by
    change K*X-(density alpha beta H-y^2*B/2)=pressure A alpha beta H
    rw [hProduct]
    linarith only [hEnthalpy]
  refine ⟨hDensity,hP,?_,?_,?_⟩
  · rw [(hPressure X).deriv]
    exact hK
  · rw [hDensityDeriv.deriv]
    exact hK
  · rw [(hPressure X).deriv,hDensityDeriv.deriv,div_self hK.ne']

theorem reconstructed_scalar_equation (A alpha beta y : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hy : 0 < y) :
    let H := regularH A alpha beta y
    let v := fieldVelocity A alpha beta y
    let K := fieldNormalization A alpha beta
    K y * (deriv (fieldVelocity A alpha beta) y * v) +
      3*H*K y*v+deriv K y*v^2/2+deriv (potential A alpha beta) y = 0 := by
  dsimp only
  let H := regularH A alpha beta y
  let v := fieldVelocity A alpha beta
  let K := fieldNormalization A alpha beta
  let V := potential A alpha beta
  change K y * (deriv v y * v y) + 3*H*K y*v y + deriv K y*(v y)^2/2+deriv V y = 0
  let h := attractor A alpha beta
  have hH : h < H := by
    change h < h+y^2
    linarith [sq_pos_of_ne_zero hy.ne']
  obtain ⟨_,hr,hv,hEnthalpy,hRate⟩ :=
    regular_coordinate_conservation A alpha beta y ha hb hγ hy
  obtain ⟨hBS,hrS⟩ := regular_coefficients_smooth A alpha beta ha hb hγ
  have hVS : ContDiff ℝ 2 v := by
    change ContDiff ℝ 2 (fun z : ℝ => -(decayRate A alpha beta z)*z)
    fun_prop
  have hKS : ContDiff ℝ 2 K := field_factor_smooth A alpha beta ha hb hγ
  have hPS : ContDiff ℝ 2 V := potential_profile_smooth A alpha beta ha hb hγ
  have hvD : HasDerivAt v (deriv v y) y := (hVS.differentiable (by norm_num) y).hasDerivAt
  have hKD : HasDerivAt K (deriv K y) y := (hKS.differentiable (by norm_num) y).hasDerivAt
  have hVD : HasDerivAt V (deriv V y) y := (hPS.differentiable (by norm_num) y).hasDerivAt
  let ρ := fun z => K z*(v z)^2/2+V z
  have hρ (z : ℝ) : ρ z = density alpha beta (regularH A alpha beta z) := by
    have hDrift := (regular_parameter_bounds A alpha beta z ha hb hγ).2.2.2.1
    change fieldNormalization A alpha beta z*(fieldVelocity A alpha beta z)^2/2+
      (density alpha beta (regularH A alpha beta z)-z^2*enthalpyFactor A alpha beta z/2) =
        density alpha beta (regularH A alpha beta z)
    rw [kinetic_match A alpha beta z hDrift]
    ring
  have hρFun : ρ = fun z => density alpha beta (regularH A alpha beta z) := funext hρ
  have hρSlope : deriv ρ y = (alpha+2*beta*H)*(2*y) := by
    have hDiff : DifferentiableAt ℝ (density alpha beta) H := by
      unfold density
      fun_prop
    have hD := hDiff.hasDerivAt.comp y (regular_H_derivative A alpha beta y)
    have hFormula := (dust_branch_equations A alpha beta H ha hγ hH).2.2.1
    rw [hFormula] at hD
    rw [hρFun]
    exact hD.deriv
  have hMechanical :
      deriv ρ y = deriv K y*(v y)^2/2+K y*deriv v y*v y+deriv V y := by
    have hRaw := HasDerivAt.add ((HasDerivAt.mul hKD (HasDerivAt.pow hvD 2)).div_const 2) hVD
    have hDeriv : HasDerivAt ρ (deriv K y*(v y)^2/2+K y*deriv v y*v y+deriv V y) y := by
      convert hRaw using 1
      simp only [Pi.pow_apply, Nat.cast_ofNat, Nat.reduceSub, pow_one]
      ring
    exact hDeriv.deriv
  have hTarget : (deriv ρ y)*v y = -3*H*(K y*(v y)^2) := by
    have hDust := (dust_branch_equations A alpha beta H ha hγ hH)
    have hContinuity := hDust.2.2.2.2.2.2
    rw [hDust.2.2.1] at hContinuity
    have hKV : K y*(v y)^2=density alpha beta H+pressure A alpha beta H :=
      (kinetic_match A alpha beta y hr).trans hEnthalpy.symm
    calc
      _ = (alpha+2*beta*H)*(2*y*v y) := by rw [hρSlope]; ring
      _ = _ := by rw [hRate,hKV]; exact hContinuity
  have hFactor : v y*(K y*(deriv v y*v y)+3*H*K y*v y+deriv K y*(v y)^2/2+deriv V y) = 0 := by
    calc
      _ = (deriv ρ y)*v y+3*H*(K y*(v y)^2) := by rw [hMechanical]; ring
      _ = _ := by rw [hTarget]; ring
  exact (mul_eq_zero.mp hFactor).resolve_left hv.ne

/-- Normalize the quadratic field perturbation at the stationary endpoint. -/
theorem reconstructed_de_sitter_mass (A alpha beta : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) :
    let h := attractor A alpha beta
    let S := alpha+2*beta*h
    let V := potential A alpha beta
    V 0 = A*h^2 ∧ IsLocalMin V 0 ∧ HasDerivAt V 0 0 ∧
      HasDerivAt (deriv V) S 0 ∧
      0 < fieldNormalization A alpha beta 0 ∧
      deriv (deriv V) 0/fieldNormalization A alpha beta 0 = 9*h^2/4 := by
  dsimp only
  let h := attractor A alpha beta
  let S := alpha+2*beta*h
  let H := regularH A alpha beta
  let B := enthalpyFactor A alpha beta
  let r := decayRate A alpha beta
  let K := fieldNormalization A alpha beta
  let V := potential A alpha beta
  let U := fun y : ℝ => alpha+beta*(H y+h)-B y/2
  change V 0=A*h^2 ∧ IsLocalMin V 0 ∧ HasDerivAt V 0 0 ∧
    HasDerivAt (deriv V) S 0 ∧ 0<K 0 ∧ deriv (deriv V) 0/K 0=9*h^2/4
  have hg : 0 < A-beta := sub_pos.mpr hγ
  have hh : 0 < h := div_pos ha hg
  have hS : 0 < S := by unfold S; positivity
  have hRelation : (A-beta)*h=alpha := regular_attractor_relation A alpha beta hγ
  have hMul := congrArg (fun x : ℝ => x*h) hRelation
  have hH0 : H 0=h := by unfold H regularH; simp [h]
  have hd : 2*(A-beta)*h-alpha=alpha := by linarith only [hRelation]
  have hB0 : B 0=S := by
    change (alpha+2*beta*H 0)*H 0*(A-beta)/(2*(A-beta)*H 0-alpha)=S
    rw [hH0,hd]
    field_simp [ha.ne']
    dsimp only [S]
    nlinarith only [congrArg (fun x : ℝ => (alpha+2*beta*h)*x) hRelation]
  have hr0 : r 0=3*h/2 := by
    change 3*(A-beta)*(H 0)^2/(2*(2*(A-beta)*H 0-alpha))=3*h/2
    rw [hH0,hd]
    field_simp [ha.ne']
    linarith only [hRelation]
  have hK0 : K 0=S/(3*h/2)^2 := by
    change B 0/(r 0)^2=_
    rw [hB0,hr0]
  have hVK : V 0=density alpha beta h := by
    change density alpha beta (H 0)-0^2*B 0/2=density alpha beta h
    rw [hH0]
    ring
  have hV0 : V 0=A*h^2 := by
    rw [hVK]
    unfold density
    nlinarith only [hMul]
  have hU0 : U 0=S/2 := by
    change alpha+beta*(H 0+h)-B 0/2=S/2
    rw [hH0,hB0]
    dsimp only [S]
    ring
  have hValue (y : ℝ) : V y=V 0+y^2*U y := by
    rw [hVK]
    change density alpha beta (h+y^2)-y^2*B y/2=
      density alpha beta h+y^2*(alpha+beta*((h+y^2)+h)-B y/2)
    unfold density
    ring
  have hHC := regular_H_smooth A alpha beta
  have hBC := (regular_coefficients_smooth A alpha beta ha hb hγ).1
  have hUC : ContDiff ℝ 2 U := by
    change ContDiff ℝ 2 (fun y : ℝ =>
      alpha+beta*(regularH A alpha beta y+h)-enthalpyFactor A alpha beta y/2)
    fun_prop
  have hUpos : 0 < U 0 := by rw [hU0]; positivity
  have hMin : IsLocalMin V 0 := by
    change ∀ᶠ y in 𝓝 (0:ℝ), V 0 ≤ V y
    have hNear : ∀ᶠ y in 𝓝 (0:ℝ), U y ∈ Ioi (0:ℝ) :=
      hUC.continuous.continuousAt (Ioi_mem_nhds hUpos)
    filter_upwards [hNear] with y hy
    rw [hValue y]
    exact le_add_of_nonneg_right (mul_nonneg (sq_nonneg _) hy.le)
  have hUD (y : ℝ) : HasDerivAt U (deriv U y) y :=
    (hUC.differentiable (by norm_num) y).hasDerivAt
  have hVPoint (y : ℝ) : HasDerivAt V ((2*y)*U y+y^2*deriv U y) y := by
    have h := (HasDerivAt.mul (regular_square_derivative y) (hUD y)).const_add (V 0)
    convert h using 1
    funext z
    exact hValue z
  have hVFirst : HasDerivAt V 0 0 := by simpa using hVPoint 0
  have hVPrime : deriv V=fun y => (2*y)*U y+y^2*deriv U y :=
    funext (fun y => (hVPoint y).deriv)
  have hVSecond : HasDerivAt (deriv V) S 0 := by
    have hLin : HasDerivAt (fun y : ℝ => 2*y) 2 0 := by
      have h := HasDerivAt.const_mul (2:ℝ) (hasDerivAt_id (0:ℝ))
      convert h using 1 <;> norm_num [id]
    have hLeft := HasDerivAt.mul hLin (hUD 0)
    have hRight := HasDerivAt.mul (regular_square_derivative 0)
      (hUC.differentiable_deriv_two 0).hasDerivAt
    have h := HasDerivAt.add hLeft hRight
    rw [hVPrime]
    convert h using 1 <;> simp [hU0] <;> ring
  have hK : 0<K 0 := (regular_parameter_bounds A alpha beta 0 ha hb hγ).2.2.2.2
  refine ⟨hV0,hMin,hVFirst,hVSecond,hK,?_⟩
  rw [hVSecond.deriv,hK0]
  calc
    _ = (3*h/2)^2 := by field_simp [hS.ne',hh.ne']
    _ = _ := by ring

theorem reconstructed_additive_shift (A alpha beta Delta : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hDelta : 0 ≤ Delta) :
    let h := attractor A alpha beta
    let V := potential A alpha beta
    let W := fun y => V y+Delta
    IsLocalMin W 0 ∧ HasDerivAt W 0 0 ∧
      deriv (deriv W) 0/fieldNormalization A alpha beta 0 = 9*h^2/4 ∧
      ∃ H > 0, A*H^2 = W 0 ∧ A*H^2-A*h^2 = Delta := by
  dsimp only
  let h := attractor A alpha beta
  let V := potential A alpha beta
  let W := fun y => V y+Delta
  change IsLocalMin W 0 ∧ HasDerivAt W 0 0 ∧
    deriv (deriv W) 0/fieldNormalization A alpha beta 0=9*h^2/4 ∧
    ∃ H>0, A*H^2=W 0 ∧ A*H^2-A*h^2=Delta
  obtain ⟨hV0,hMin,hFirst,hSecond,hK,hMass⟩ :=
    reconstructed_de_sitter_mass A alpha beta ha hb hγ
  have hWMin : IsLocalMin W 0 := by
    change ∀ᶠ y in 𝓝 (0:ℝ), W 0 ≤ W y
    have hNear : ∀ᶠ y in 𝓝 (0:ℝ), V 0 ≤ V y := hMin
    filter_upwards [hNear] with y hy
    change V 0+Delta ≤ V y+Delta
    linarith only [hy]
  have hWD : HasDerivAt W 0 0 := HasDerivAt.add_const Delta hFirst
  have hVC := potential_profile_smooth A alpha beta ha hb hγ
  have hPrime : deriv W=deriv V := by
    funext y
    have hy : HasDerivAt V (deriv V y) y := (hVC.differentiable (by norm_num) y).hasDerivAt
    exact (HasDerivAt.add_const Delta hy).deriv
  have hA : 0<A := hb.trans_lt hγ
  have hh : 0<h := div_pos ha (sub_pos.mpr hγ)
  have hArgument : 0<(A*h^2+Delta)/A := by positivity
  let H := Real.sqrt ((A*h^2+Delta)/A)
  have hH : 0<H := Real.sqrt_pos.2 hArgument
  have hIdentity : A*H^2=A*h^2+Delta := by
    dsimp only [H]
    rw [Real.sq_sqrt hArgument.le]
    field_simp [hA.ne']
  refine ⟨hWMin,hWD,?_,H,hH,?_,?_⟩
  · rw [hPrime]
    exact hMass
  · change A*H^2=V 0+Delta
    rw [show V 0=A*h^2 from hV0]
    exact hIdentity
  · linarith only [hIdentity]

end ImaginedCosmos.Census.QcdReconstruction
