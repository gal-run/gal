import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.Real.Sqrt
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Probability.StrongLaw

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.EverpresentCone

open Filter Set MeasureTheory
open scoped Topology BigOperators

noncomputable def physicalRadius (a : ℝ → ℝ) (s t : ℝ) : ℝ :=
  a s * ∫ u in s..t, (a u)⁻¹

noncomputable def coneVolume (a : ℝ → ℝ) (t0 t : ℝ) : ℝ :=
  (4*Real.pi/3) * ∫ s in t0..t, (physicalRadius a s t)^3

noncomputable def deSitterScale (h t : ℝ) : ℝ := Real.exp (h*t)


private theorem exp_decay_continuous (h : ℝ) : Continuous (fun u : ℝ => Real.exp (-h*u)) := by
  fun_prop

private theorem integral_exp_decay (h a b : ℝ) (hh : 0<h) :
    (∫ u in a..b, Real.exp (-h*u))=(Real.exp (-h*a)-Real.exp (-h*b))/h := by
  let F := fun u : ℝ => Real.exp (-h*u)/(-h)
  have hD (u : ℝ) : HasDerivAt F (Real.exp (-h*u)) u := by
    have hLin : HasDerivAt (fun v : ℝ => -h*v) (-h) u := by
      have h := HasDerivAt.const_mul (-h) (hasDerivAt_id u)
      convert h using 1 <;> simp [id]
    have hExp := (Real.hasDerivAt_exp (-h*u)).comp u hLin
    have hRaw := hExp.div_const (-h)
    have hCoefficient : Real.exp (-h*u)*(-h)/(-h)=Real.exp (-h*u) := by
      field_simp [hh.ne']
    rw [hCoefficient] at hRaw
    exact hRaw
  calc
    _ = F b-F a := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun u _ => hD u) ((exp_decay_continuous h).intervalIntegrable a b)
    _ = _ := by unfold F; field_simp [hh.ne'] <;> ring

theorem de_sitter_slice_radius (h s t : ℝ) (hh : 0<h) :
    physicalRadius (deSitterScale h) s t=(1-Real.exp (-h*(t-s)))/h := by
  have hReciprocal : (fun u => (deSitterScale h u)⁻¹)=(fun u => Real.exp (-h*u)) := by
    funext u
    unfold deSitterScale
    rw [←Real.exp_neg]
    congr 1
    ring
  unfold physicalRadius
  rw [hReciprocal,integral_exp_decay h s t hh]
  unfold deSitterScale
  have hOne : Real.exp (h*s)*Real.exp (-h*s)=1 := by
    rw [←Real.exp_add,show h*s + -h*s=0 by ring,Real.exp_zero]
  have hExp : Real.exp (h*s)*Real.exp (-h*t)=Real.exp (-h*(t-s)) := by
    rw [←Real.exp_add]
    congr 1
    ring
  rw [←mul_div_assoc,mul_sub,hOne,hExp]

theorem de_sitter_cone_volume (h t : ℝ) (hh : 0<h) :
    coneVolume (deSitterScale h) 0 t = (4*Real.pi/(3*h^3)) *
      (t-(3/h)*(1-Real.exp (-h*t))+(3/(2*h))*(1-Real.exp (-(2*h)*t))-
        (1/(3*h))*(1-Real.exp (-(3*h)*t))) := by
  have hRad (s : ℝ) : (physicalRadius (deSitterScale h) s t)^3 =
      (1/h^3)*(1-Real.exp (-h*(t-s)))^3 := by
    rw [de_sitter_slice_radius h s t hh,div_pow]
    ring
  unfold coneVolume
  simp_rw [hRad]
  rw [intervalIntegral.integral_const_mul]
  have hReflection :
      (∫ s in 0..t, (1-Real.exp (-h*(t-s)))^3)=∫ u in 0..t, (1-Real.exp (-h*u))^3 := by
    simpa only [sub_self,sub_zero] using
      (intervalIntegral.integral_comp_sub_left
        (f := fun u : ℝ => (1-Real.exp (-h*u))^3) (a:=0) (b:=t) t)
  rw [hReflection]
  have hCubic (u : ℝ) : (1-Real.exp (-h*u))^3 =
      1-3*Real.exp (-h*u)+3*Real.exp (-(2*h)*u)-Real.exp (-(3*h)*u) := by
    have h2 : Real.exp (-(2*h)*u)=(Real.exp (-h*u))^2 := by
      rw [pow_two,←Real.exp_add]
      congr 1
      ring
    have h3 : Real.exp (-(3*h)*u)=(Real.exp (-h*u))^3 := by
      rw [pow_succ,←h2,←Real.exp_add]
      congr 1
      ring
    rw [h2,h3]
    ring
  simp_rw [hCubic]
  have h0 : IntervalIntegrable (fun _ : ℝ => (1:ℝ)) volume 0 t := intervalIntegrable_const
  have h1 : IntervalIntegrable (fun u : ℝ => 3*Real.exp (-h*u)) volume 0 t :=
    ((exp_decay_continuous h).const_mul 3).intervalIntegrable 0 t
  have h2 : IntervalIntegrable (fun u : ℝ => 3*Real.exp (-(2*h)*u)) volume 0 t :=
    ((exp_decay_continuous (2*h)).const_mul 3).intervalIntegrable 0 t
  have h3 := (exp_decay_continuous (3*h)).intervalIntegrable (μ := volume) 0 t
  rw [intervalIntegral.integral_sub ((h0.sub h1).add h2) h3,
    intervalIntegral.integral_add (h0.sub h1) h2,intervalIntegral.integral_sub h0 h1]
  simp_rw [intervalIntegral.integral_const_mul,integral_exp_decay h 0 t hh,
    integral_exp_decay (2*h) 0 t (by positivity),integral_exp_decay (3*h) 0 t (by positivity)]
  rw [intervalIntegral.integral_const]
  simp only [smul_eq_mul,sub_zero,mul_one,mul_zero,Real.exp_zero]
  ring

theorem scale_ratio_bound_of_hubble_upper (a : ℝ → ℝ) (T M : ℝ)
    (hPos : ∀ t, 0<a t) (hDiff : ∀ t≥T, DifferentiableAt ℝ a t)
    (hH : ∀ t≥T, deriv a t/a t≤M) :
    ∀ s≥T, ∀ u≥s, a u≤a s*Real.exp (M*(u-s)) := by
  intro s hs u hu
  rcases lt_or_eq_of_le hu with hsu | rfl
  · let f := fun x => Real.log (a x)-M*x
    have hD (x : ℝ) (hx : T≤x) : HasDerivAt f (deriv a x/a x-M) x := by
      have hLog := (Real.hasDerivAt_log (hPos x).ne').comp x (hDiff x hx).hasDerivAt
      have hLin : HasDerivAt (fun y : ℝ => M*y) M x := by
        have h := HasDerivAt.const_mul M (hasDerivAt_id x)
        convert h using 1 <;> simp [id]
      have hRaw := HasDerivAt.sub hLog hLin
      convert hRaw using 1
      · funext y
        rfl
      · simp only [div_eq_mul_inv, mul_comm]
    have hCont : ContinuousOn f (Icc s u) :=
      fun x hx => (hD x (hs.trans hx.1)).continuousAt.continuousWithinAt
    have hd : DifferentiableOn ℝ f (Ioo s u) :=
      fun x hx => (hD x (hs.trans hx.1.le)).differentiableAt.differentiableWithinAt
    obtain ⟨x,hx,hSlope⟩ := exists_deriv_eq_slope f hsu hCont hd
    have hNonpos : deriv f x≤0 := by
      rw [(hD x (hs.trans hx.1.le)).deriv]
      exact sub_nonpos.mpr (hH x (hs.trans hx.1.le))
    rw [hSlope] at hNonpos
    have hLe : f u≤f s := by
      have ht := (div_le_iff₀ (sub_pos.mpr hsu)).1 hNonpos
      linarith only [ht]
    have hLog : Real.log (a u)≤Real.log (a s)+M*(u-s) := by
      dsimp only [f] at hLe
      linarith only [hLe]
    calc
      _ = Real.exp (Real.log (a u)) := (Real.exp_log (hPos u)).symm
      _ ≤ Real.exp (Real.log (a s)+M*(u-s)) := Real.exp_le_exp.mpr hLog
      _ = _ := by rw [Real.exp_add,Real.exp_log (hPos s)]
  · simp

theorem cone_volume_lower_bound (a : ℝ → ℝ) (t0 T M t : ℝ)
    (hCont : Continuous a) (hPos : ∀ u, 0<a u) (hT : t0≤T) (hM : 0<M)
    (hExp : ∀ s≥T, ∀ u≥s, a u≤a s*Real.exp (M*(u-s))) (ht : T+1≤t) :
    (4*Real.pi/3)*(Real.exp (-M))^3*(t-1-T)≤coneVolume a t0 t := by
  have hInvC : Continuous (fun u => (a u)⁻¹) := hCont.inv₀ (fun u => (hPos u).ne')
  have hRadC : Continuous (fun s => physicalRadius a s t) := by
    have hC : Continuous (fun s => ∫ u in s..t, (a u)⁻¹) := by
      apply continuous_iff_continuousAt.mpr
      intro s
      exact (intervalIntegral.integral_hasDerivAt_left (hInvC.intervalIntegrable s t)
        (hInvC.stronglyMeasurableAtFilter volume (𝓝 s)) hInvC.continuousAt).continuousAt
    exact hCont.mul hC
  let E := Real.exp (-M)
  have hE : 0<E := Real.exp_pos _
  have hRadLower (s : ℝ) (hs : s∈Icc T (t-1)) : E≤physicalRadius a s t := by
    let f := fun u => a s*(a u)⁻¹
    have hC : Continuous f := continuous_const.mul hInvC
    have hEnd : s+1≤t := by linarith [hs.2]
    have hIntegrand (u : ℝ) (hu : u∈Icc s (s+1)) : E≤f u := by
      have hWorld := hExp s hs.1 u hu.1
      have hExponent : -M+M*(u-s)≤0 := by
        nlinarith only [mul_nonneg hM.le (show 0≤1-(u-s) by linarith [hu.2])]
      have hProd : E*a u≤a s := by
        calc
          _ ≤ E*(a s*Real.exp (M*(u-s))) := mul_le_mul_of_nonneg_left hWorld hE.le
          _ = a s*Real.exp (-M+M*(u-s)) := by unfold E; rw [Real.exp_add]; ring
          _ ≤ a s*1 := mul_le_mul_of_nonneg_left
            (by rw [←Real.exp_zero]; exact Real.exp_le_exp.mpr hExponent) (hPos s).le
          _ = _ := mul_one _
      change E≤a s*(a u)⁻¹
      rw [←div_eq_mul_inv]
      exact (le_div_iff₀ (hPos u)).2 hProd
    have hCompare : (∫ _ in s..s+1, E)≤∫ u in s..s+1, f u :=
      intervalIntegral.integral_mono_on (by linarith) intervalIntegrable_const
        (hC.intervalIntegrable s (s+1)) hIntegrand
    have hOne : (∫ _ in s..s+1,E)=E := by
      rw [intervalIntegral.integral_const]
      simp only [smul_eq_mul]
      ring
    rw [hOne] at hCompare
    have hTail : 0≤∫ u in s+1..t, f u :=
      intervalIntegral.integral_nonneg_of_forall hEnd (fun u =>
        mul_nonneg (hPos s).le (inv_nonneg.mpr (hPos u).le))
    have hAdd := intervalIntegral.integral_add_adjacent_intervals
      (hC.intervalIntegrable (μ := volume) s (s+1)) (hC.intervalIntegrable (s+1) t)
    unfold physicalRadius
    rw [←intervalIntegral.integral_const_mul]
    change E≤∫ u in s..t, f u
    linarith only [hCompare,hTail,hAdd]
  have hRadNonneg (s : ℝ) (hs : s≤t) : 0≤physicalRadius a s t :=
    mul_nonneg (hPos s).le (intervalIntegral.integral_nonneg_of_forall hs
      (fun u => inv_nonneg.mpr (hPos u).le))
  let g := fun s => (physicalRadius a s t)^3
  have hgc : Continuous g := hRadC.pow 3
  have hMid : T≤t-1 := by linarith
  have hLast : t-1≤t := by linarith
  have hLower : (∫ _ in T..t-1,E^3)≤∫ s in T..t-1,g s :=
    intervalIntegral.integral_mono_on hMid intervalIntegrable_const
      (hgc.intervalIntegrable T (t-1)) (fun s hs => pow_le_pow_left₀ hE.le (hRadLower s hs) 3)
  rw [intervalIntegral.integral_const,smul_eq_mul] at hLower
  have hFirst : 0≤∫ s in t0..T,g s :=
    intervalIntegral.integral_nonneg hT (fun s hs =>
      pow_nonneg (hRadNonneg s (hs.2.trans (by linarith))) _)
  have hFinal : 0≤∫ s in t-1..t,g s :=
    intervalIntegral.integral_nonneg hLast (fun s hs => pow_nonneg (hRadNonneg s hs.2) _)
  have hAddOne := intervalIntegral.integral_add_adjacent_intervals
    (hgc.intervalIntegrable (μ := volume) t0 T) (hgc.intervalIntegrable T (t-1))
  have hAddTwo := intervalIntegral.integral_add_adjacent_intervals
    (hgc.intervalIntegrable (μ := volume) t0 (t-1)) (hgc.intervalIntegrable (t-1) t)
  have hAll : (t-1-T)*E^3≤∫ s in t0..t,g s := by linarith only [hLower,hFirst,hFinal,hAddOne,hAddTwo]
  unfold coneVolume
  have hK : 0≤4*Real.pi/3 := by positivity
  convert mul_le_mul_of_nonneg_left hAll hK using 1
  unfold E
  ring

theorem asymptotic_hubble_implies_unbounded_cone (a : ℝ → ℝ) (t0 T h : ℝ)
    (hCont : Continuous a) (hPos : ∀ u, 0<a u) (hT : t0≤T) (hh : 0<h)
    (hDiff : ∀ u≥T, DifferentiableAt ℝ a u)
    (hHubble : Tendsto (fun u => deriv a u/a u) atTop (𝓝 h)) :
    Tendsto (coneVolume a t0) atTop atTop := by
  let M := h+1
  have hM : 0<M := by dsimp [M]; positivity
  have hhM : h<M := by dsimp only [M]; linarith
  have hNear : ∀ᶠ u in atTop, deriv a u/a u<M := hHubble (Iio_mem_nhds hhM)
  obtain ⟨T1,hT1⟩ := eventually_atTop.1 hNear
  let S := max T T1
  have hST : T≤S := le_max_left _ _
  have hST1 : T1≤S := le_max_right _ _
  have hBound (u : ℝ) (hu : S≤u) : deriv a u/a u≤M := (hT1 u (hST1.trans hu)).le
  have hGrowth := scale_ratio_bound_of_hubble_upper a S M hPos
    (fun u hu => hDiff u (hST.trans hu)) hBound
  let k := (4*Real.pi/3)*(Real.exp (-M))^3
  have hk : 0<k := by unfold k; positivity
  apply tendsto_atTop.2
  intro b
  filter_upwards [eventually_ge_atTop (S+1+(max b 0)/k)] with t ht
  have hThreshold : S+1≤t := by
    have hh0 : 0≤(max b 0)/k := div_nonneg (le_max_right _ _) hk.le
    linarith
  have hCV := cone_volume_lower_bound a t0 S M t hCont hPos (hT.trans hST) hM hGrowth hThreshold
  have hDiv : b/k≤(max b 0)/k := div_le_div_of_nonneg_right (le_max_left _ _) hk.le
  have hLarge : b/k≤t-1-S := by linarith only [ht,hDiv]
  have hMul := (div_le_iff₀ hk).1 hLarge
  exact (by simpa only [mul_comm] using hMul : b≤k*(t-1-S)).trans hCV

theorem decaying_envelope_excludes_positive_limit (A h C : ℝ) (a ordinary Lambda : ℝ → ℝ)
    (t0 T : ℝ) (hA : 0<A) (hh : 0<h) (hC : 0≤C)
    (hCont : Continuous a) (hPos : ∀ u, 0<a u) (hT : t0≤T)
    (hDiff : ∀ u≥T, DifferentiableAt ℝ a u)
    (hHubble : Tendsto (fun u => deriv a u/a u) atTop (𝓝 h))
    (hOrdinary : Tendsto ordinary atTop (𝓝 0))
    (hEnvelope : ∀ᶠ u in atTop, |Lambda u|≤C/Real.sqrt (coneVolume a t0 u))
    (hFriedmann : ∀ᶠ u in atTop, A*(deriv a u/a u)^2=ordinary u+Lambda u) :
    False := by
  have hVolume := asymptotic_hubble_implies_unbounded_cone a t0 T h hCont hPos hT hh hDiff hHubble
  let upper := fun u => C/Real.sqrt (coneVolume a t0 u)
  have hRecip := tendsto_inv_atTop_zero.comp (Real.tendsto_sqrt_atTop.comp hVolume)
  have hConst : Tendsto (fun _ : ℝ => C) atTop (𝓝 C) := tendsto_const_nhds
  have hUpper : Tendsto upper atTop (𝓝 0) := by
    simpa only [upper,Function.comp_def,div_eq_mul_inv,mul_zero] using hConst.mul hRecip
  have hLowerLimit : Tendsto (fun u => -upper u) atTop (𝓝 0) := by simpa using hUpper.neg
  have hLeOne : ∀ᶠ u in atTop, -upper u≤Lambda u := by
    filter_upwards [hEnvelope] with u hu
    have hAbs : -|Lambda u|≤Lambda u := by
      simpa only [abs_neg,neg_neg] using neg_le_neg (le_abs_self (-(Lambda u)))
    exact (neg_le_neg hu).trans hAbs
  have hLeTwo : ∀ᶠ u in atTop, Lambda u≤upper u := by
    filter_upwards [hEnvelope] with u hu
    exact (le_abs_self _).trans hu
  have hLambda : Tendsto Lambda atTop (𝓝 0) :=
    tendsto_of_tendsto_of_tendsto_of_le_of_le' hLowerLimit hUpper hLeOne hLeTwo
  have hALim : Tendsto (fun _ : ℝ => A) atTop (𝓝 A) := tendsto_const_nhds
  have hLHS : Tendsto (fun u => A*(deriv a u/a u)^2) atTop (𝓝 (A*h^2)) :=
    hALim.mul (hHubble.pow 2)
  have hRHS : Tendsto (fun u => ordinary u+Lambda u) atTop (𝓝 0) := by
    simpa using hOrdinary.add hLambda
  have hSwap : ∀ᶠ u in atTop, ordinary u+Lambda u=A*(deriv a u/a u)^2 := by
    filter_upwards [hFriedmann] with u hu
    exact hu.symm
  exact (by positivity : 0<A*h^2).ne' (tendsto_nhds_unique hLHS (hRHS.congr' hSwap))

theorem sublinear_element_action_limit (S : ℕ → ℝ) (N : ℝ → ℕ) (V : ℝ → ℝ) (q : ℝ)
    (hS : Tendsto (fun n : ℕ => S n/(n:ℝ)) atTop (𝓝 0))
    (hN : Tendsto N atTop atTop)
    (hCount : Tendsto (fun t => (N t:ℝ)/V t) atTop (𝓝 q)) :
    Tendsto (fun t => S (N t)/V t) atTop (𝓝 0) := by
  have hAction := hS.comp hN
  have hProduct := hAction.mul hCount
  have hBase :
      Tendsto (fun t => (S (N t)/(N t:ℝ))*((N t:ℝ)/V t)) atTop (𝓝 0) := by
    simpa only [Function.comp_def,zero_mul] using hProduct
  apply hBase.congr'
  filter_upwards [hN.eventually (eventually_ge_atTop (1:ℕ))] with t ht
  have hn : (N t:ℝ)≠0 := by exact_mod_cast (Nat.ne_of_gt (Nat.lt_of_lt_of_le (by decide : 0<1) ht))
  calc
    _ = (S (N t)/(N t:ℝ))*(N t:ℝ)/V t := by ring
    _ = _ := by rw [div_mul_cancel₀ _ hn]

/-- Centered independent marks give a pathwise result even when the growing
event count is chosen from the realized history. -/
theorem centered_marks_decay_on_growing_histories {Ω : Type*} [MeasurableSpace Ω]
    (μ : Measure Ω) (marks : ℕ → Ω → ℝ)
    (N : Ω → ℝ → ℕ) (V : Ω → ℝ → ℝ) (q : Ω → ℝ)
    (hInt : Integrable (marks 0) μ)
    (hIndependent : Pairwise (fun i j => ProbabilityTheory.IndepFun (marks i) (marks j) μ))
    (hSameLaw : ∀ i, ProbabilityTheory.IdentDistrib (marks i) (marks 0) μ μ)
    (hZero : ∫ ω, marks 0 ω ∂μ = 0)
    (hPaths : ∀ᵐ ω ∂μ, Tendsto (N ω) atTop atTop ∧
      Tendsto (fun t => (N ω t:ℝ)/V ω t) atTop (𝓝 (q ω))) :
    ∀ᵐ ω ∂μ, Tendsto
      (fun t => (∑ i ∈ Finset.range (N ω t), marks i ω) / V ω t) atTop (𝓝 0) := by
  have hLaw := ProbabilityTheory.strong_law_ae_real marks hInt hIndependent hSameLaw
  rw [hZero] at hLaw
  filter_upwards [hLaw,hPaths] with ω hAverage hPath
  exact sublinear_element_action_limit
    (fun n => ∑ i ∈ Finset.range n, marks i ω) (N ω) (V ω) (q ω) hAverage hPath.1 hPath.2

/-- The assumptions on expansion and count density are imposed only on the
realized history under consideration. The count may depend on the marks. -/
theorem centered_marks_exclude_positive_hubble_limit {Ω : Type*} [MeasurableSpace Ω]
    (μ : Measure Ω) (marks : ℕ → Ω → ℝ) (N : Ω → ℝ → ℕ) (q : Ω → ℝ)
    (a ordinary : Ω → ℝ → ℝ) (A t0 T : ℝ) (hA : 0<A) (hT : t0≤T)
    (hInt : Integrable (marks 0) μ)
    (hIndependent : Pairwise (fun i j => ProbabilityTheory.IndepFun (marks i) (marks j) μ))
    (hSameLaw : ∀ i, ProbabilityTheory.IdentDistrib (marks i) (marks 0) μ μ)
    (hZero : ∫ ω, marks 0 ω ∂μ = 0) :
    ∀ᵐ ω ∂μ, ∀ h>0, Continuous (a ω) → (∀ t, 0<a ω t) →
      (∀ t≥T, DifferentiableAt ℝ (a ω) t) →
      Tendsto (fun t => deriv (a ω) t/a ω t) atTop (𝓝 h) →
      Tendsto (ordinary ω) atTop (𝓝 0) → 0<q ω →
      Tendsto (fun t => (N ω t:ℝ)/coneVolume (a ω) t0 t) atTop (𝓝 (q ω)) →
      (∀ᶠ t in atTop, A*(deriv (a ω) t/a ω t)^2 =
        ordinary ω t+(∑ i ∈ Finset.range (N ω t), marks i ω)/coneVolume (a ω) t0 t) →
      False := by
  have hLaw := ProbabilityTheory.strong_law_ae_real marks hInt hIndependent hSameLaw
  rw [hZero] at hLaw
  filter_upwards [hLaw] with ω hAverage
  intro h hh hContinuous hPos hDiff hH hOrdinary hQ hCount hF
  let V := coneVolume (a ω) t0
  have hVolume : Tendsto V atTop atTop :=
    asymptotic_hubble_implies_unbounded_cone (a ω) t0 T h hContinuous hPos hT hh hDiff hH
  let r := q ω/2
  have hr : 0<r := by unfold r; positivity
  have hRq : r<q ω := by unfold r; linarith
  have hRatio : ∀ᶠ t in atTop, r<(N ω t:ℝ)/V t :=
    hCount (Ioi_mem_nhds hRq)
  have hN : Tendsto (N ω) atTop atTop := by
    apply tendsto_atTop.2
    intro n
    filter_upwards [hRatio,hVolume.eventually (eventually_ge_atTop (max 1 ((n:ℝ)/r)))]
      with t hRatioAt hVolumeAt
    have hVpos : 0<V t := zero_lt_one.trans_le ((le_max_left _ _).trans hVolumeAt)
    have hLower : (n:ℝ)/r≤V t := (le_max_right _ _).trans hVolumeAt
    have hProduct := (div_le_iff₀ hr).1 hLower
    have hRatioProduct := (lt_div_iff₀ hVpos).1 hRatioAt
    have hReal : (n:ℝ)≤(N ω t:ℝ) := by linarith only [hProduct,hRatioProduct]
    exact_mod_cast hReal
  have hΛ := sublinear_element_action_limit
    (fun n => ∑ i ∈ Finset.range n, marks i ω) (N ω) V (q ω) hAverage hN hCount
  have hConst : Tendsto (fun _ : ℝ => A) atTop (𝓝 A) := tendsto_const_nhds
  have hLeft : Tendsto (fun t => A*(deriv (a ω) t/a ω t)^2) atTop (𝓝 (A*h^2)) :=
    hConst.mul (hH.pow 2)
  have hRight : Tendsto (fun t => ordinary ω t+(∑ i ∈ Finset.range (N ω t), marks i ω)/V t)
      atTop (𝓝 0) := by simpa using hOrdinary.add hΛ
  have hEq : ∀ᶠ t in atTop, ordinary ω t+(∑ i ∈ Finset.range (N ω t), marks i ω)/V t =
      A*(deriv (a ω) t/a ω t)^2 := by
    filter_upwards [hF] with t ht
    exact ht.symm
  exact (by positivity : 0<A*h^2).ne' (tendsto_nhds_unique hLeft (hRight.congr' hEq))

end ImaginedCosmos.Census.EverpresentCone
