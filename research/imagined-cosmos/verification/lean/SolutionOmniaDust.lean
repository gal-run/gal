import SolutionOmniaFlux
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.Calculus.Deriv.Slope
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.OmniaDust

open Filter Set MeasureTheory
open scoped Topology
open ImaginedCosmos.Census.OmniaFlux

noncomputable def clockRate (h : ℝ) : ℝ := 3*h/2

noncomputable def dustScale (A h t : ℝ) : ℝ :=
  A * Real.sinh (clockRate h*t) ^ (2/3:ℝ)

noncomputable def dustRate (h t : ℝ) : ℝ :=
  h * Real.cosh (clockRate h*t) / Real.sinh (clockRate h*t)

noncomputable def dustDensity (M h t : ℝ) : ℝ :=
  3*M^2*h^2 / (Real.sinh (clockRate h*t))^2

noncomputable def volumePrimitive (x : ℝ) : ℝ := Real.sinh (2*x) - 2*x

noncomputable def boundaryFactor (x : ℝ) : ℝ := Real.cosh x ^ 3 / Real.sinh x

noncomputable def regulatedDustRatio (h u v : ℝ) : ℝ :=
  48*h^4 * ((boundaryFactor u - boundaryFactor v) / (volumePrimitive u - volumePrimitive v))

private theorem sinh_linear_derivative (b t : ℝ) :
    HasDerivAt (fun x => Real.sinh (b*x)) (b*Real.cosh (b*t)) t := by
  convert (Real.hasDerivAt_sinh (b*t)).comp t ((hasDerivAt_id t).const_mul b) using 1
  · rfl
  · rw [mul_one,mul_comm]

private theorem cosh_linear_derivative (b t : ℝ) :
    HasDerivAt (fun x => Real.cosh (b*x)) (b*Real.sinh (b*t)) t := by
  convert (Real.hasDerivAt_cosh (b*t)).comp t ((hasDerivAt_id t).const_mul b) using 1
  · rfl
  · rw [mul_one,mul_comm]

theorem dust_scale_derivative (A h t : ℝ) (hh : 0<h) (ht : 0<t) :
    HasDerivAt (dustScale A h) (dustScale A h t*dustRate h t) t := by
  let b := clockRate h
  have hb : 0<b := by unfold b clockRate; positivity
  have hS : 0<Real.sinh (b*t) := Real.sinh_pos_iff.2 (mul_pos hb ht)
  have hRp := (((sinh_linear_derivative b t).rpow_const (p := (2/3:ℝ))
    (Or.inl hS.ne')).const_mul A)
  convert hRp using 1 <;> try rfl
  unfold dustScale dustRate
  change A * Real.sinh (b*t) ^ (2/3:ℝ)*(h*Real.cosh (b*t)/Real.sinh (b*t)) = _
  rw [Real.rpow_sub_one hS.ne']
  have hb' : b=3*h/2 := rfl
  rw [hb']
  field_simp [hS.ne']

theorem dust_scale_cube (A h t : ℝ) (hh : 0<h) (ht : 0<t) :
    (dustScale A h t)^3 = A^3*(Real.sinh (clockRate h*t))^2 := by
  have hb : 0<clockRate h := by unfold clockRate; positivity
  have hs : 0<Real.sinh (clockRate h*t) := Real.sinh_pos_iff.2 (mul_pos hb ht)
  unfold dustScale
  rw [mul_pow,← Real.rpow_mul_natCast hs.le]
  rw [show (2/3:ℝ)*(3:ℕ)=(2:ℕ) by norm_num,Real.rpow_natCast]

theorem dust_rate_derivative (h t : ℝ) (hh : 0<h) (ht : 0<t) :
    HasDerivAt (dustRate h) (-(3*h^2/2)/(Real.sinh (clockRate h*t))^2) t := by
  let b := clockRate h
  have hb : 0<b := by unfold b clockRate; positivity
  have hS : 0<Real.sinh (b*t) := Real.sinh_pos_iff.2 (mul_pos hb ht)
  have hd := ((cosh_linear_derivative b t).const_mul h).div (sinh_linear_derivative b t) hS.ne'
  convert hd using 1
  · rfl
  · let S := Real.sinh (b*t)
    let C := Real.cosh (b*t)
    have hNorm : S^2-C^2 = -1 := by nlinarith only [Real.cosh_sq_sub_sinh_sq (b*t)]
    change -(3*h^2/2)/S^2 = (h*(b*S)*S-(h*C)*(b*C))/S^2
    rw [show h*(b*S)*S-(h*C)*(b*C)=h*b*(S^2-C^2) by ring,hNorm]
    unfold b clockRate
    ring

theorem dust_background (A h M t : ℝ) (hA : 0<A) (hh : 0<h) (ht : 0<t) :
    hubble (dustScale A h) t = dustRate h t ∧
    3*M^2*(hubble (dustScale A h) t)^2 = dustDensity M h t + 3*M^2*h^2 ∧
    6*M^2*(deriv (deriv (dustScale A h)) t / dustScale A h t) = 2*(3*M^2*h^2)-dustDensity M h t := by
  let a := dustScale A h
  let b := clockRate h
  let S := Real.sinh (b*t)
  let C := Real.cosh (b*t)
  have hb : 0<b := by unfold b clockRate; positivity
  have hS : 0<S := Real.sinh_pos_iff.2 (mul_pos hb ht)
  have hNorm : C^2-S^2=1 := Real.cosh_sq_sub_sinh_sq _
  have hCosh : C^2=1+S^2 := by linarith only [hNorm]
  have ha : 0<a t := mul_pos hA (Real.rpow_pos_of_pos hS _)
  have hFirst := dust_scale_derivative A h t hh ht
  have hH : hubble a t=dustRate h t := by
    unfold hubble
    rw [hFirst.deriv]
    exact mul_div_cancel_left₀ _ ha.ne'
  have hNear : deriv a =ᶠ[𝓝 t] (fun u => a u*dustRate h u) := by
    filter_upwards [Ioi_mem_nhds ht] with u hu
    exact (dust_scale_derivative A h u hh hu).deriv
  have hSecond := (hFirst.mul (dust_rate_derivative h t hh ht)).congr_of_eventuallyEq hNear
  have hAcceleration : deriv (deriv a) t / a t = (dustRate h t)^2 - (3*h^2/2)/S^2 := by
    rw [hSecond.deriv]
    change (a t*dustRate h t*dustRate h t + a t*(-(3*h^2/2)/S^2))/a t = _
    field_simp [ha.ne',hS.ne']
    ring
  refine ⟨hH,?_,?_⟩
  · rw [hH]
    change 3*M^2*(h*C/S)^2 = 3*M^2*h^2/S^2+3*M^2*h^2
    rw [div_pow,mul_pow,hCosh]
    field_simp [hS.ne']
  · rw [hAcceleration]
    change 6*M^2*((h*C/S)^2-(3*h^2/2)/S^2) = 2*(3*M^2*h^2)-3*M^2*h^2/S^2
    rw [div_pow,mul_pow,hCosh]
    field_simp [hS.ne']
    ring

theorem dust_density_continuity (M h t : ℝ) (hh : 0<h) (ht : 0<t) :
    HasDerivAt (dustDensity M h) (-3*dustRate h t*dustDensity M h t) t := by
  let b := clockRate h
  have hb : 0<b := by unfold b clockRate; positivity
  have hS : 0<Real.sinh (b*t) := Real.sinh_pos_iff.2 (mul_pos hb ht)
  have hRho := (hasDerivAt_const t (3*M^2*h^2)).div ((sinh_linear_derivative b t).pow 2)
    (pow_ne_zero 2 hS.ne')
  convert hRho using 1
  · rfl
  · unfold dustRate dustDensity
    change -3*(h*Real.cosh (b*t)/Real.sinh (b*t))*(3*M^2*h^2/(Real.sinh (b*t))^2) = _
    simp only [Pi.pow_apply]
    field_simp [hS.ne']
    unfold b clockRate
    ring

theorem dust_finite_volume (A h s t : ℝ) (hh : 0<h) (hs : 0<s) (hst : s≤t) :
    volume (fun u => dustScale A h u ^ 3) s t =
      A^3/(4*clockRate h)*(volumePrimitive (clockRate h*t)-volumePrimitive (clockRate h*s)) := by
  let b := clockRate h
  have hb : 0<b := by unfold b clockRate; positivity
  let F := fun u => A^3/(4*b)*volumePrimitive (b*u)
  have hF (u : ℝ) : HasDerivAt F (A^3*(Real.sinh (b*u))^2) u := by
    have hTwo (u : ℝ) : Real.cosh (2*b*u) = 1+2*(Real.sinh (b*u))^2 := by
      rw [show 2*b*u=b*u+b*u by ring,Real.cosh_add]
      nlinarith only [Real.cosh_sq_sub_sinh_sq (b*u)]
    have h := ((sinh_linear_derivative (2*b) u).sub ((hasDerivAt_id u).const_mul (2*b))).const_mul (A^3/(4*b))
    convert h using 1
    · funext x
      unfold F volumePrimitive
      rw [show 2*(b*x)=(2*b)*x by ring]
      rfl
    · rw [hTwo,mul_one]
      field_simp [hb.ne']
      ring
  have hContinuous : Continuous (fun u : ℝ => A^3*(Real.sinh (b*u))^2) :=
    ((Real.continuous_sinh.comp (continuous_const.mul continuous_id)).pow 2).const_mul _
  calc
    _ = ∫ u in s..t,A^3*(Real.sinh (b*u))^2 := by
      unfold OmniaFlux.volume
      apply intervalIntegral.integral_congr
      intro u hu
      rw [uIcc_of_le hst] at hu
      exact dust_scale_cube A h u hh (hs.trans_le hu.1)
    _ = F t-F s := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hF u)
      (hContinuous.intervalIntegrable (μ := MeasureTheory.volume) s t)
    _ = _ := by unfold F b; ring

theorem dust_boundary_cube (A h t : ℝ) (hh : 0<h) (ht : 0<t) :
    (deriv (dustScale A h) t)^3 = A^3*h^3*boundaryFactor (clockRate h*t) := by
  have hb : 0<clockRate h := by unfold clockRate; positivity
  have hS : 0<Real.sinh (clockRate h*t) := Real.sinh_pos_iff.2 (mul_pos hb ht)
  rw [(dust_scale_derivative A h t hh ht).deriv,mul_pow,dust_scale_cube A h t hh ht]
  unfold dustRate boundaryFactor
  field_simp [hS.ne']

theorem dust_finite_gauss_bonnet_mean (A h s t : ℝ) (hA : 0<A) (hh : 0<h) (hs : 0<s) (hst : s≤t) :
    mean (fun u => dustScale A h u ^ 3) (gbDensity (dustScale A h) 0) s t =
      regulatedDustRatio h (clockRate h*t) (clockRate h*s) := by
  let a := dustScale A h
  let b := clockRate h
  have hb : 0<b := by unfold b clockRate; positivity
  have hNonzero (u : ℝ) (hu : 0<u) : a u ≠ 0 :=
    (mul_pos hA (Real.rpow_pos_of_pos (Real.sinh_pos_iff.2 (mul_pos hb hu)) _)).ne'
  let d := fun u => a u*(dustRate h u)^2-a u*(3*h^2/2)/(Real.sinh (b*u))^2
  have hD₂ (u : ℝ) (hu : 0<u) : HasDerivAt (deriv a) (d u) u := by
    have hNear : deriv a =ᶠ[𝓝 u] (fun x => a x*dustRate h x) := by
      filter_upwards [Ioi_mem_nhds hu] with x hx
      exact (dust_scale_derivative A h x hh hx).deriv
    have hd := ((dust_scale_derivative A h u hh hu).mul (dust_rate_derivative h u hh hu)).congr_of_eventuallyEq hNear
    convert hd using 1
    unfold d
    ring
  have hDerivative (u : ℝ) (hu : u∈uIcc s t) : HasDerivAt (fun x => 8*(deriv a x)^3)
      (a u^3*gbDensity a 0 u) u := by
    rw [uIcc_of_le hst] at hu
    have huPos := hs.trans_le hu.1
    have hd := ((hD₂ u huPos).pow 3).const_mul 8
    have hWeighted := weighted_gb_density a 0 u (hNonzero u huPos)
    rw [(hD₂ u huPos).deriv,add_zero] at hWeighted
    convert hd using 1
    rw [hWeighted]
    ring
  have hCont : ContinuousOn (fun u => a u^3*gbDensity a 0 u) (uIcc s t) := by
    have habs : ∀ u∈uIcc s t, 0<u := by
      intro u hu
      rw [uIcc_of_le hst] at hu
      exact hs.trans_le hu.1
    have ha : ContinuousOn a (uIcc s t) := fun u hu =>
      (dust_scale_derivative A h u hh (habs u hu)).continuousAt.continuousWithinAt
    have hRate : ContinuousOn (dustRate h) (uIcc s t) := fun u hu =>
      (dust_rate_derivative h u hh (habs u hu)).continuousAt.continuousWithinAt
    have hS : Continuous (fun u => Real.sinh (b*u)) :=
      Real.continuous_sinh.comp (continuous_const.mul continuous_id)
    have hd : ContinuousOn d (uIcc s t) := (ha.mul (hRate.pow 2)).sub
      ((ha.mul continuousOn_const).div (hS.pow 2).continuousOn (fun u hu =>
        pow_ne_zero 2 (Real.sinh_pos_iff.2 (mul_pos hb (habs u hu))).ne'))
    refine ((hd.const_mul 24).mul ((ha.mul hRate).pow 2)).congr ?_
    intro u hu
    change a u^3*gbDensity a 0 u=24*d u*(a u*dustRate h u)^2
    rw [weighted_gb_density a 0 u (hNonzero u (habs u hu)),(hD₂ u (habs u hu)).deriv,
      (dust_scale_derivative A h u hh (habs u hu)).deriv,add_zero]
  have hTotal := intervalIntegral.integral_eq_sub_of_hasDerivAt hDerivative
    (hCont.intervalIntegrable (μ := MeasureTheory.volume))
  unfold mean
  rw [hTotal,dust_boundary_cube A h t hh (hs.trans_le hst),dust_boundary_cube A h s hh hs,
    dust_finite_volume A h s t hh hs hst]
  unfold regulatedDustRatio
  have hCoeff : A^3/(4*clockRate h) ≠ 0 := by positivity
  have hA0 : A^3 ≠ 0 := pow_ne_zero 3 hA.ne'
  let Δ := volumePrimitive (clockRate h*t)-volumePrimitive (clockRate h*s)
  by_cases hΔ : Δ=0
  · simp [Δ] at hΔ
    rw [hΔ,mul_zero,div_zero,div_zero,mul_zero]
  · have hΔ' : volumePrimitive (clockRate h*t)-volumePrimitive (clockRate h*s)≠0 := hΔ
    field_simp [hA0,hb.ne',hΔ']
    unfold clockRate
    ring

private theorem decreasing_exponential_limit (r : ℝ) (hr : 0<r) :
    Tendsto (fun x : ℝ => Real.exp (-(r*x))) atTop (𝓝 0) := by
  let scale := (tendsto_const_mul_atTop_of_pos hr).2 (tendsto_id : Tendsto (id : ℝ → ℝ) atTop atTop)
  simpa only [Function.comp_def,id_eq] using Real.tendsto_exp_atBot.comp (tendsto_neg_atTop_atBot.comp scale)

private theorem normalized_cosh (x : ℝ) :
    Real.exp (-x)*Real.cosh x=(1+Real.exp (-2*x))/2 := by
  have h₁ : Real.exp (-x)*Real.exp x=1 := by rw [←Real.exp_add,neg_add_cancel,Real.exp_zero]
  have h₂ : Real.exp (-x)*Real.exp (-x)=Real.exp (-2*x) := by
    rw [←Real.exp_add,show -x+-x = -2*x by ring]
  rw [Real.cosh_eq]
  calc
    _ = (Real.exp (-x)*Real.exp x+Real.exp (-x)*Real.exp (-x))/2 := by ring
    _ = _ := by rw [h₁,h₂]

private theorem normalized_sinh (x : ℝ) :
    Real.exp (-x)*Real.sinh x=(1-Real.exp (-2*x))/2 := by
  have h₁ : Real.exp (-x)*Real.exp x=1 := by rw [←Real.exp_add,neg_add_cancel,Real.exp_zero]
  have h₂ : Real.exp (-x)*Real.exp (-x)=Real.exp (-2*x) := by
    rw [←Real.exp_add,show -x+-x = -2*x by ring]
  rw [Real.sinh_eq]
  calc
    _ = (Real.exp (-x)*Real.exp x-Real.exp (-x)*Real.exp (-x))/2 := by ring
    _ = _ := by rw [h₁,h₂]

theorem boundary_factor_late_limit :
    Tendsto (fun x => Real.exp (-2*x)*boundaryFactor x) atTop (𝓝 (1/4)) := by
  have hE : Tendsto (fun x : ℝ => Real.exp (-2*x)) atTop (𝓝 0) := by
    simpa only [neg_mul] using decreasing_exponential_limit 2 (by norm_num)
  have hC : Tendsto (fun x => Real.exp (-x)*Real.cosh x) atTop (𝓝 (1/2)) := by
    simpa only [add_zero] using ((hE.const_add 1).div_const 2).congr (fun x => (normalized_cosh x).symm)
  have hS : Tendsto (fun x => Real.exp (-x)*Real.sinh x) atTop (𝓝 (1/2)) := by
    have h := (hE.const_sub 1).div_const 2
    simpa only [sub_zero] using h.congr (fun x => (normalized_sinh x).symm)
  have hRatio := (hC.pow 3).div hS (by norm_num : (1/2:ℝ) ≠ 0)
  have hLimit : (1/2:ℝ)^3/(1/2)=1/4 := by norm_num
  rw [hLimit] at hRatio
  apply hRatio.congr'
  filter_upwards [eventually_gt_atTop (0:ℝ)] with x hx
  have hs := (Real.sinh_pos_iff.2 hx).ne'
  have he := (Real.exp_pos (-x)).ne'
  have hExp : Real.exp (-2*x)=(Real.exp (-x))^2 := by
    rw [pow_two,←Real.exp_add,show -2*x = -x+-x by ring]
  change (Real.exp (-x)*Real.cosh x)^3/(Real.exp (-x)*Real.sinh x) =
    Real.exp (-2*x)*(Real.cosh x^3/Real.sinh x)
  rw [hExp]
  field_simp [hs,he]

theorem volume_primitive_late_limit :
    Tendsto (fun x => Real.exp (-2*x)*volumePrimitive x) atTop (𝓝 (1/2)) := by
  have hScale : Tendsto (fun x : ℝ => 2*x) atTop atTop :=
    (tendsto_const_mul_atTop_of_pos (by norm_num : (0:ℝ)<2)).2 tendsto_id
  have hExp : Tendsto (fun x : ℝ => Real.exp (-4*x)) atTop (𝓝 0) := by
    simpa only [neg_mul] using decreasing_exponential_limit 4 (by norm_num)
  have hLin : Tendsto (fun x : ℝ => (2*x)*Real.exp (-2*x)) atTop (𝓝 0) := by
    simpa only [Function.comp_def,pow_one,neg_mul] using (Real.tendsto_pow_mul_exp_neg_atTop_nhds_zero 1).comp hScale
  have hLimit : Tendsto (fun x : ℝ => (1-Real.exp (-4*x))/2-(2*x)*Real.exp (-2*x)) atTop (𝓝 (1/2)) := by
    simpa only [sub_zero] using ((hExp.const_sub 1).div_const 2).sub hLin
  apply hLimit.congr
  intro x
  have h : Real.exp (-2*x)*Real.sinh (2*x)=(1-Real.exp (-4*x))/2 := by
    simpa only [show -(2*x) = -2*x by ring,show (-2:ℝ)*(2*x)=-4*x by ring] using normalized_sinh (2*x)
  change (1-Real.exp (-4*x))/2-(2*x)*Real.exp (-2*x) =
    Real.exp (-2*x)*volumePrimitive x
  unfold volumePrimitive
  rw [mul_sub,h,mul_comm (Real.exp (-2*x))]

theorem boundary_factor_early_limit :
    Tendsto (fun x => x*boundaryFactor x) (𝓝[>] (0:ℝ)) (𝓝 1) := by
  have hSlope : Tendsto (fun x => Real.sinh x/x) (𝓝[>] (0:ℝ)) (𝓝 1) := by
    simpa only [zero_add,Real.sinh_zero,sub_zero,Real.cosh_zero,smul_eq_mul,div_eq_mul_inv,mul_comm]
      using (Real.hasDerivAt_sinh 0).tendsto_slope_zero_right
  have hCos : Tendsto Real.cosh (𝓝[>] (0:ℝ)) (𝓝 1) := by
    have hCont : ContinuousWithinAt Real.cosh (Ioi 0) 0 := Real.continuous_cosh.continuousWithinAt
    change Tendsto Real.cosh (𝓝[>] (0:ℝ)) (𝓝 (Real.cosh 0)) at hCont
    simpa only [Real.cosh_zero] using hCont
  have hR := (hCos.pow 3).div hSlope (by norm_num : (1:ℝ)≠0)
  have hL : (1:ℝ)^3/1=1 := by norm_num
  rw [hL] at hR
  apply hR.congr'
  filter_upwards [self_mem_nhdsWithin] with x hx
  have hpos : 0<x := hx
  change Real.cosh x^3/(Real.sinh x/x)=x*(Real.cosh x^3/Real.sinh x)
  field_simp [hpos.ne',(Real.sinh_pos_iff.2 hpos).ne']

private theorem normalized_regulated_ratio (h u v : ℝ) :
    regulatedDustRatio h u v = (48*h^4)*
      ((Real.exp (-2*u)*boundaryFactor u-Real.exp (-2*u)*boundaryFactor v)/
       (Real.exp (-2*u)*volumePrimitive u-Real.exp (-2*u)*volumePrimitive v)) := by
  unfold regulatedDustRatio
  rw [←mul_sub_left_distrib,←mul_sub_left_distrib,mul_div_mul_left _ _ (Real.exp_pos _).ne']

theorem regulated_ratio_limit_from_boundary {ι : Type*} (l : Filter ι) (h k : ℝ) (u v : ι → ℝ)
    (hU : Tendsto u l atTop)
    (hD : Tendsto (fun i => Real.exp (-2*u i)*boundaryFactor (v i)) l (𝓝 k))
    (hW : Tendsto (fun i => Real.exp (-2*u i)*volumePrimitive (v i)) l (𝓝 0)) :
    Tendsto (fun i => regulatedDustRatio h (u i) (v i)) l (𝓝 (24*h^4-96*h^4*k)) := by
  have hNum := (boundary_factor_late_limit.comp hU).sub hD
  have hDen : Tendsto (fun i => Real.exp (-2*u i)*volumePrimitive (u i)-
      Real.exp (-2*u i)*volumePrimitive (v i)) l (𝓝 (1/2)) := by
    simpa only [Function.comp_def,sub_zero] using (volume_primitive_late_limit.comp hU).sub hW
  have hRatio := (hNum.div hDen (by norm_num : (1/2:ℝ)≠0)).const_mul (48*h^4)
  have hL : (48*h^4)*((1/4-k)/(1/2))=24*h^4-96*h^4*k := by ring
  rw [hL] at hRatio
  apply hRatio.congr
  intro i
  exact (normalized_regulated_ratio h (u i) (v i)).symm

theorem fixed_early_regulator_late_limit (h v : ℝ) :
    Tendsto (fun u => regulatedDustRatio h u v) atTop (𝓝 (24*h^4)) := by
  have hExp : Tendsto (fun u : ℝ => Real.exp (-2*u)) atTop (𝓝 0) := by
    simpa only [neg_mul] using decreasing_exponential_limit 2 (by norm_num)
  have hD : Tendsto (fun u : ℝ => Real.exp (-2*u)*boundaryFactor v) atTop (𝓝 0) := by
    simpa only [zero_mul] using hExp.mul_const (boundaryFactor v)
  have hW : Tendsto (fun u : ℝ => Real.exp (-2*u)*volumePrimitive v) atTop (𝓝 0) := by
    simpa only [zero_mul] using hExp.mul_const (volumePrimitive v)
  simpa only [id_eq,mul_zero,sub_zero] using
    regulated_ratio_limit_from_boundary atTop h 0 id (fun _ => v) tendsto_id hD hW

theorem joint_regulator_limit {ι : Type*} (l : Filter ι) (h k : ℝ) (u v : ι → ℝ)
    (hU : Tendsto u l atTop) (hV : Tendsto v l (𝓝[>] (0:ℝ)))
    (hK : Tendsto (fun i => Real.exp (-2*u i)/v i) l (𝓝 k)) :
    Tendsto (fun i => regulatedDustRatio h (u i) (v i)) l (𝓝 (24*h^4-96*h^4*k)) := by
  have hExp : Tendsto (fun i => Real.exp (-2*u i)) l (𝓝 0) := by
    simpa only [Function.comp_def,neg_mul] using (decreasing_exponential_limit 2 (by norm_num)).comp hU
  have hPrim : Continuous volumePrimitive := by
    unfold volumePrimitive
    exact (Real.continuous_sinh.comp (continuous_const.mul continuous_id)).sub
      (continuous_const.mul continuous_id)
  have hW : Tendsto (fun i => Real.exp (-2*u i)*volumePrimitive (v i)) l (𝓝 0) := by
    have hT := hPrim.continuousAt.tendsto.comp (hV.mono_right nhdsWithin_le_nhds)
    simpa only [Function.comp_def,zero_mul] using hExp.mul hT
  have hD : Tendsto (fun i => Real.exp (-2*u i)*boundaryFactor (v i)) l (𝓝 k) := by
    have hB := hK.mul (boundary_factor_early_limit.comp hV)
    rw [mul_one] at hB
    apply hB.congr'
    filter_upwards [hV (self_mem_nhdsWithin : Ioi (0:ℝ)∈𝓝[>] (0:ℝ))] with i hi
    change Real.exp (-2*u i)/v i*(v i*boundaryFactor (v i))= _
    rw [←mul_assoc,div_mul_cancel₀ _ (ne_of_gt hi)]
  exact regulated_ratio_limit_from_boundary l h k u v hU hD hW

theorem exponential_cutoff_realizes_finite_correction (h k : ℝ) (hk : 0<k) :
    (Tendsto (fun u : ℝ => Real.exp (-2*u)/k) atTop (𝓝[>] (0:ℝ))) ∧
    Tendsto (fun u => regulatedDustRatio h u (Real.exp (-2*u)/k)) atTop (𝓝 (24*h^4-96*h^4*k)) := by
  let v := fun u : ℝ => Real.exp (-2*u)/k
  have hExp : Tendsto (fun u : ℝ => Real.exp (-2*u)) atTop (𝓝 0) := by
    simpa only [neg_mul] using decreasing_exponential_limit 2 (by norm_num)
  have hV : Tendsto v atTop (𝓝[>] (0:ℝ)) := by
    apply tendsto_nhdsWithin_iff.2
    exact ⟨by simpa only [zero_div] using hExp.div_const k,
      Filter.Eventually.of_forall (fun u => div_pos (Real.exp_pos _) hk)⟩
  have hK : Tendsto (fun u : ℝ => Real.exp (-2*id u)/v u) atTop (𝓝 k) := by
    apply (tendsto_const_nhds (x := k)).congr
    intro u
    unfold v
    rw [id_eq]
    field_simp [(Real.exp_pos (-2*u)).ne',hk.ne']
  exact ⟨hV,joint_regulator_limit atTop h k id v tendsto_id hV hK⟩

theorem slower_removal_recovers_de_sitter_mean (h : ℝ) :
    (Tendsto (fun u : ℝ => Real.exp (-u)) atTop (𝓝[>] (0:ℝ))) ∧
    Tendsto (fun u => regulatedDustRatio h u (Real.exp (-u))) atTop (𝓝 (24*h^4)) := by
  let v := fun u : ℝ => Real.exp (-u)
  have hExp : Tendsto v atTop (𝓝 0) := by
    simpa only [v,one_mul] using decreasing_exponential_limit 1 (by norm_num)
  have hV : Tendsto v atTop (𝓝[>] (0:ℝ)) := tendsto_nhdsWithin_iff.2
    ⟨hExp,Filter.Eventually.of_forall (fun u => Real.exp_pos _)⟩
  have hK : Tendsto (fun u : ℝ => Real.exp (-2*id u)/v u) atTop (𝓝 0) := by
    apply hExp.congr
    intro u
    unfold v
    rw [id_eq,←Real.exp_sub,show -2*u - -u = -u by ring]
  refine ⟨hV,?_⟩
  simpa only [id_eq,mul_zero,sub_zero] using joint_regulator_limit atTop h 0 id v tendsto_id hV hK

theorem joint_cutoff_realizes_any_smaller_mean (h F : ℝ) (hh : 0<h) (hF : F<24*h^4) :
    ∃ k>0, Tendsto (fun u : ℝ => Real.exp (-2*u)/k) atTop (𝓝[>] (0:ℝ)) ∧
      Tendsto (fun u => regulatedDustRatio h u (Real.exp (-2*u)/k)) atTop (𝓝 F) := by
  let k := (24*h^4-F)/(96*h^4)
  have hk : 0<k := div_pos (sub_pos.mpr hF) (by positivity)
  have hVal : 24*h^4-96*h^4*k=F := by
    unfold k
    field_simp [hh.ne']
    ring
  obtain ⟨hEarly,hMean⟩ := exponential_cutoff_realizes_finite_correction h k hk
  rw [hVal] at hMean
  exact ⟨k,hk,hEarly,hMean⟩

theorem volume_primitive_positive (x : ℝ) (hx : 0<x) : 0<volumePrimitive x := by
  have hDerivative (u : ℝ) : HasDerivAt volumePrimitive (4*Real.sinh u^2) u := by
    have h := (sinh_linear_derivative 2 u).sub ((hasDerivAt_id u).const_mul 2)
    convert h using 1
    · rfl
    · rw [mul_one,show 2*u=u+u by ring,Real.cosh_add]
      nlinarith only [Real.cosh_sq_sub_sinh_sq u]
  have hC := (Real.continuous_sinh.pow 2).const_mul (4:ℝ)
  have hInt := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hDerivative u)
    (hC.intervalIntegrable (μ := MeasureTheory.volume) 0 x)
  have hPos : 0<∫ u in (0:ℝ)..x,4*Real.sinh u^2 := intervalIntegral.integral_pos hx
    hC.continuousOn (fun u _ => by positivity) ⟨x,⟨hx.le,le_refl _⟩,by
      exact mul_pos (by norm_num) (pow_pos (Real.sinh_pos_iff.2 hx) 2)⟩
  rw [hInt] at hPos
  simpa [volumePrimitive] using hPos

theorem fixed_late_regulator_early_normalized_limit (h u : ℝ) (hu : 0<u) :
    Tendsto (fun v => v*regulatedDustRatio h u v) (𝓝[>] (0:ℝ))
      (𝓝 (-(48*h^4)/volumePrimitive u)) := by
  have hW₀ : volumePrimitive 0=0 := by simp [volumePrimitive]
  have hWc : Continuous volumePrimitive := by
    unfold volumePrimitive
    exact (Real.continuous_sinh.comp (continuous_const.mul continuous_id)).sub
      (continuous_const.mul continuous_id)
  have hW : Tendsto volumePrimitive (𝓝[>] (0:ℝ)) (𝓝 0) := by
    have hCont : ContinuousWithinAt volumePrimitive (Ioi 0) 0 := hWc.continuousWithinAt
    change Tendsto volumePrimitive (𝓝[>] (0:ℝ)) (𝓝 (volumePrimitive 0)) at hCont
    simpa only [hW₀] using hCont
  have hV : Tendsto (id : ℝ→ℝ) (𝓝[>] (0:ℝ)) (𝓝 0) := tendsto_id.mono_left nhdsWithin_le_nhds
  have hNum : Tendsto (fun v => v*boundaryFactor u-v*boundaryFactor v) (𝓝[>] (0:ℝ)) (𝓝 (-1)) := by
    simpa only [id_eq,zero_mul,zero_sub] using (hV.mul_const (boundaryFactor u)).sub boundary_factor_early_limit
  have hDen : Tendsto (fun v => volumePrimitive u-volumePrimitive v) (𝓝[>] (0:ℝ)) (𝓝 (volumePrimitive u)) := by
    simpa only [sub_zero] using hW.const_sub (volumePrimitive u)
  have hRes := (hNum.div hDen (volume_primitive_positive u hu).ne').const_mul (48*h^4)
  have hLimit : (48*h^4)*(-1/volumePrimitive u)=-(48*h^4)/volumePrimitive u := by ring
  rw [hLimit] at hRes
  apply hRes.congr
  intro v
  change 48*h^4*((v*boundaryFactor u-v*boundaryFactor v)/(volumePrimitive u-volumePrimitive v)) =
    v*(48*h^4*((boundaryFactor u-boundaryFactor v)/(volumePrimitive u-volumePrimitive v)))
  ring

theorem fixed_late_regulator_early_diverges (h u : ℝ) (hh : 0<h) (hu : 0<u) :
    Tendsto (fun v => regulatedDustRatio h u v) (𝓝[>] (0:ℝ)) atBot := by
  let k := 48*h^4/volumePrimitive u
  have hk : 0<k := div_pos (by positivity) (volume_primitive_positive u hu)
  have hNorm : Tendsto (fun v => v*regulatedDustRatio h u v) (𝓝[>] (0:ℝ)) (𝓝 (-k)) := by
    simpa only [k,neg_div] using fixed_late_regulator_early_normalized_limit h u hu
  have hSmall : ∀ᶠ v in 𝓝[>] (0:ℝ), v*regulatedDustRatio h u v≤-(k/2) :=
    hNorm (Iic_mem_nhds (by linarith only [hk]))
  have hUpper : ∀ᶠ v in 𝓝[>] (0:ℝ), regulatedDustRatio h u v≤-((k/2)*v⁻¹) := by
    filter_upwards [self_mem_nhdsWithin,hSmall] with v hv hBound
    have hvPos : 0<v := hv
    have h := (le_div_iff₀ hvPos).2 (by simpa only [mul_comm v] using hBound)
    simpa only [div_eq_mul_inv,neg_mul] using h
  have hGrow : Tendsto (fun v : ℝ => (k/2)*v⁻¹) (𝓝[>] (0:ℝ)) atTop :=
    (tendsto_const_mul_atTop_of_pos (by positivity : 0<k/2)).2 tendsto_inv_nhdsGT_zero
  exact tendsto_atBot_mono' _ hUpper (tendsto_neg_atTop_atBot.comp hGrow)

theorem joint_cutoff_diverges_when_normalized_early_term_grows {ι : Type*} (l : Filter ι)
    (h : ℝ) (hh : 0<h) (u v : ι → ℝ) (hU : Tendsto u l atTop) (hV : Tendsto v l (𝓝[>] (0:ℝ)))
    (hK : Tendsto (fun i => Real.exp (-2*u i)/v i) l atTop) :
    Tendsto (fun i => regulatedDustRatio h (u i) (v i)) l atBot := by
  let k := fun i => Real.exp (-2*u i)/v i
  let D₁ := fun i => Real.exp (-2*u i)*boundaryFactor (u i)
  let D₂ := fun i => Real.exp (-2*u i)*boundaryFactor (v i)
  let W := fun i => Real.exp (-2*u i)*volumePrimitive (u i)-Real.exp (-2*u i)*volumePrimitive (v i)
  have hD₁ : Tendsto D₁ l (𝓝 (1/4)) := boundary_factor_late_limit.comp hU
  have hD₂ : Tendsto D₂ l atTop := by
    have hHalf : Tendsto (fun i => (1/2:ℝ)*k i) l atTop :=
      (tendsto_const_mul_atTop_of_pos (by norm_num : 0<(1/2:ℝ))).2 hK
    apply tendsto_atTop_mono' l _ hHalf
    have hEarly := boundary_factor_early_limit.comp hV
    filter_upwards [hEarly (Ici_mem_nhds (by norm_num : (1/2:ℝ)<1)), hK.eventually (eventually_ge_atTop (0:ℝ)),
      hV (self_mem_nhdsWithin : Ioi (0:ℝ)∈𝓝[>] (0:ℝ))] with i hi hk hv
    have hv' : 0<v i := hv
    calc
      _ ≤ k i*(v i*boundaryFactor (v i)) := by
        rw [mul_comm (1/2:ℝ)]
        exact mul_le_mul_of_nonneg_left hi hk
      _ = D₂ i := by unfold k D₂; rw [←mul_assoc,div_mul_cancel₀ _ hv'.ne']
  have hW : Tendsto W l (𝓝 (1/2)) := by
    have hE : Tendsto (fun i => Real.exp (-2*u i)) l (𝓝 0) := by
      simpa only [Function.comp_def,neg_mul] using (decreasing_exponential_limit 2 (by norm_num)).comp hU
    have hWc : Continuous volumePrimitive := by
      unfold volumePrimitive
      exact (Real.continuous_sinh.comp (continuous_const.mul continuous_id)).sub
        (continuous_const.mul continuous_id)
    have hEarly := hWc.continuousAt.tendsto.comp (hV.mono_right nhdsWithin_le_nhds)
    have hTail : Tendsto (fun i => Real.exp (-2*u i)*volumePrimitive (v i)) l (𝓝 0) := by
      simpa only [Function.comp_def,zero_mul] using hE.mul hEarly
    simpa only [W,Function.comp_def,sub_zero] using (volume_primitive_late_limit.comp hU).sub hTail
  apply tendsto_atBot.2
  intro B
  let c := 48*h^4
  have hc : 0<c := by unfold c; positivity
  filter_upwards [hD₁ (Iic_mem_nhds (by norm_num : (1/4:ℝ)<1)),
    hD₂.eventually (eventually_ge_atTop (1-min 0 (B/c))),
    hW (Ioo_mem_nhds (by norm_num : (0:ℝ)<1/2) (by norm_num : (1/2:ℝ)<1))] with i hi hj hw
  have h₁ : D₁ i≤1 := hi
  have hNum : D₁ i-D₂ i≤min 0 (B/c) := by linarith only [h₁,hj]
  have hNum0 := hNum.trans (min_le_left _ _)
  have hDivide : (D₁ i-D₂ i)/W i ≤ D₁ i-D₂ i := by
    apply (div_le_iff₀ hw.1).2
    exact le_of_sub_nonneg (show 0≤(D₁ i-D₂ i)*W i-(D₁ i-D₂ i) by
      rw [←mul_sub_one]
      exact mul_nonneg_of_nonpos_of_nonpos hNum0 (sub_nonpos.mpr hw.2.le))
  rw [normalized_regulated_ratio]
  change c*((D₁ i-D₂ i)/W i)≤B
  calc
    _ ≤ c*(B/c) := mul_le_mul_of_nonneg_left (hDivide.trans (hNum.trans (min_le_right _ _))) hc.le
    _ = _ := by field_simp [hc.ne']

end ImaginedCosmos.Census.OmniaDust
