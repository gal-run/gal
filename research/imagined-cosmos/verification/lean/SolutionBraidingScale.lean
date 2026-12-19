import SolutionBraidingTime

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.BraidingScale

open Filter Set
open scoped Topology
open Braiding BraidingStability BraidingThreshold BraidingPhase BraidingTime

theorem proper_clock_scale (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (s : ℝ) :
    clockDensity h e z s = (1/h)*clockDensity 1 e z s ∧
      properClock h e z s = (1/h)*properClock 1 e z s := by
  have hDensity (v : ℝ) :
      clockDensity h e z v = (1/h)*clockDensity 1 e z v := by
    unfold clockDensity
    dsimp only
    let q := 1+e-normalizedExcess e v*Real.exp (-(z (normalizedExcess e v)))
    change (1+e-2*normalizedExcess e v)/(3*h*q) =
      (1/h)*((1+e-2*normalizedExcess e v)/(3*(1:ℝ)*q))
    by_cases hq : q = 0
    · simp [hq]
    · field_simp [hh.ne',hq] <;> ring
  refine ⟨hDensity s,?_⟩
  unfold properClock
  simp_rw [hDensity]
  rw [intervalIntegral.integral_const_mul]

theorem common_normalized_clock (e : ℝ) (z : ℝ → ℝ)
    (he : 0 < e) (he1 : e < 1) (hz : InRootBand e z)
    (hCont : ContinuousOn z (Icc 0 e)) :
    ∃ s : ℝ → ℝ, ContinuousOn s (Ici 0) ∧ StrictMonoOn s (Ici 0) ∧
      s 0 = 0 ∧ Tendsto s atTop atTop ∧
      ∀ h > 0, ∀ t ≥ 0, 0 ≤ s (h*t) ∧ properClock h e z (s (h*t)) = t := by
  obtain ⟨s,hSC,hSM,hS0,hS,_,hLim⟩ := clock_inverse 1 e z (by norm_num) he he1 hz hCont
  refine ⟨s,hSC,hSM,hS0,hLim,?_⟩
  intro h hh t ht
  obtain ⟨hs,hClock⟩ := hS (h*t) (mul_nonneg hh.le ht)
  refine ⟨hs,?_⟩
  rw [(proper_clock_scale h e z hh (s (h*t))).2,hClock]
  field_simp [hh.ne'] <;> ring

theorem fixed_bare_vacuum_action_scaling (rho e h1 h2 z : ℝ)
    (he : 0 < e) (hh1 : 0 < h1) (hh2 : 0 < h2) :
    let c := h2/h1
    let a1 := alpha h1 (h1*(1+e))
    let a2 := alpha h2 (h2*(1+e))
    let u1 := velocity h1 (h1*(1+e)) rho
    let u2 := velocity h2 (h2*(1+e)) rho
    let k := u2/u1
    let v1 := u1*Real.exp z
    let v2 := u2*Real.exp z
    0 < k ∧ a2 = c^2*a1 ∧ v2 = k*v1 ∧
      logK a2 0 v2 = c^2*logK a1 0 v1 + (1-c^2)*rho ∧
      logG a2 h2 v2 = (c/k)*logG a1 h1 v1 := by
  dsimp only
  let c := h2/h1
  let a1 := alpha h1 (h1*(1+e))
  let a2 := alpha h2 (h2*(1+e))
  let u1 := velocity h1 (h1*(1+e)) rho
  let u2 := velocity h2 (h2*(1+e)) rho
  let k := u2/u1
  let v1 := u1*Real.exp z
  let v2 := u2*Real.exp z
  change 0 < k ∧ a2 = c^2*a1 ∧ v2 = k*v1 ∧
    logK a2 0 v2 = c^2*logK a1 0 v1 + (1-c^2)*rho ∧
    logG a2 h2 v2 = (c/k)*logG a1 h1 v1
  have hu1 : 0 < u1 := Real.exp_pos _
  have hu2 : 0 < u2 := Real.exp_pos _
  have hv1 : 0 < v1 := mul_pos hu1 (Real.exp_pos _)
  have hk : 0 < k := div_pos hu2 hu1
  have hc : 0 < c := div_pos hh2 hh1
  have hH : h2 = c*h1 := by unfold c; field_simp [hh1.ne']
  have hAlpha : a2 = c^2*a1 := by
    unfold a1 a2 alpha
    rw [hH]
    ring
  have hV : v2 = k*v1 := by
    unfold v1 v2 k
    field_simp [hu1.ne'] <;> ring
  have hBeta (h : ℝ) (hh : 0 < h) :
      logK (alpha h (h*(1+e))) 0 (velocity h (h*(1+e)) rho*Real.exp z) =
        rho-3*h^2-2*alpha h (h*(1+e))*z := by
    let a := alpha h (h*(1+e))
    let u := velocity h (h*(1+e)) rho
    change logK a 0 (u*Real.exp z) = rho-3*h^2-2*a*z
    have he' : 0 < 1+e := by linarith
    have ha : 0 < a := by dsimp [a,alpha]; positivity
    have hu : 0 < u := Real.exp_pos _
    have hVac := (logarithmic_vacuum_branch a 0 h rho h u ha hh).2 ⟨rfl,rfl⟩
    have hConstraint := hVac.2.2
    rw [hVac.2.1,mul_zero,add_zero] at hConstraint
    have hTrans : logK a 0 (u*Real.exp z) = logK a 0 u - 2*a*z := by
      unfold logK
      rw [Real.log_mul hu.ne' (Real.exp_pos z).ne',Real.log_exp]
      ring
    linarith only [hTrans,hConstraint]
  refine ⟨hk,hAlpha,hV,?_,?_⟩
  · have h1Value : logK a1 0 v1 = rho-3*h1^2-2*a1*z := hBeta h1 hh1
    have h2Value : logK a2 0 v2 = rho-3*h2^2-2*a2*z := hBeta h2 hh2
    rw [h1Value,h2Value,hAlpha,hH]
    ring
  · unfold logG
    rw [hAlpha,hV,hH]
    field_simp [hc.ne',hk.ne',hh1.ne',hv1.ne'] <;> ring

/-- At fixed bare vacuum density the Friedmann and metric residuals and
the scalar coefficients scale homogeneously between two actions in the family. -/
theorem fixed_vacuum_field_scaling (rho e h1 h2 H u m dH du : ℝ)
    (he : 0 < e) (hh1 : 0 < h1) (hh2 : 0 < h2) (hu : 0 < u) :
    let c := h2/h1
    let a1 := alpha h1 (h1*(1+e))
    let a2 := alpha h2 (h2*(1+e))
    let k := velocity h2 (h2*(1+e)) rho / velocity h1 (h1*(1+e)) rho
    let J1 := scalarCurrent a1 0 h1 H u
    let J2 := scalarCurrent a2 0 h2 (c*H) (k*u)
    let κ1 := braidingStrength a1 h1 u
    let κ2 := braidingStrength a2 h2 (k*u)
    J2 = (c^2/k)*J1 ∧ κ2 = (c/k)*κ1 ∧
      rho+c^2*m-logK a2 0 (k*u)+(k*u)*J2-3*(c*H)^2 =
        c^2*(rho+m-logK a1 0 u+u*J1-3*H^2) ∧
      (-2*(c^2*dH)-(c^2*m+(k*u)*J2-2*κ2*(c*k*du)) =
        c^2*(-2*dH-(m+u*J1-2*κ1*du))) ∧
      offKinetic a2 0 h2 (c*H) (k*u) = (c^2/k^2)*offKinetic a1 0 h1 H u ∧
      offGradient a2 0 h2 (c*H) (k*u) (c*k*du) = (c^2/k^2)*offGradient a1 0 h1 H u du ∧
      mixingFactor a2 h2 (c*H) (k*u) = c*mixingFactor a1 h1 H u := by
  dsimp only
  let c := h2/h1
  let a1 := alpha h1 (h1*(1+e))
  let a2 := alpha h2 (h2*(1+e))
  let v1 := velocity h1 (h1*(1+e)) rho
  let v2 := velocity h2 (h2*(1+e)) rho
  let k := v2/v1
  let J1 := scalarCurrent a1 0 h1 H u
  let J2 := scalarCurrent a2 0 h2 (c*H) (k*u)
  let κ1 := braidingStrength a1 h1 u
  let κ2 := braidingStrength a2 h2 (k*u)
  change J2 = (c^2/k)*J1 ∧ κ2 = (c/k)*κ1 ∧
    rho+c^2*m-logK a2 0 (k*u)+(k*u)*J2-3*(c*H)^2 =
      c^2*(rho+m-logK a1 0 u+u*J1-3*H^2) ∧
    (-2*(c^2*dH)-(c^2*m+(k*u)*J2-2*κ2*(c*k*du)) =
      c^2*(-2*dH-(m+u*J1-2*κ1*du))) ∧
    offKinetic a2 0 h2 (c*H) (k*u) = (c^2/k^2)*offKinetic a1 0 h1 H u ∧
    offGradient a2 0 h2 (c*H) (k*u) (c*k*du) = (c^2/k^2)*offGradient a1 0 h1 H u du ∧
    mixingFactor a2 h2 (c*H) (k*u) = c*mixingFactor a1 h1 H u
  have hv1 : 0 < v1 := Real.exp_pos _
  have hv2 : 0 < v2 := Real.exp_pos _
  have hk : 0 < k := div_pos hv2 hv1
  have hc : 0 < c := div_pos hh2 hh1
  have hu2 : 0 < k*u := mul_pos hk hu
  have hH : h2 = c*h1 := by
    dsimp only [c]
    field_simp [hh1.ne']
  let z := Real.log (u/v1)
  have hVelocity : v1*Real.exp z = u := by
    dsimp only [z]
    rw [Real.exp_log (div_pos hu hv1)]
    field_simp [hv1.ne']
  obtain ⟨_,hAlpha,hRelation,hAction,_⟩ := fixed_bare_vacuum_action_scaling rho e h1 h2 z he hh1 hh2
  change a2 = c^2*a1 at hAlpha
  change v2*Real.exp z = k*(v1*Real.exp z) at hRelation
  rw [hVelocity] at hRelation
  change logK a2 0 (v2*Real.exp z) =
    c^2*logK a1 0 (v1*Real.exp z)+(1-c^2)*rho at hAction
  rw [hRelation,hVelocity] at hAction
  have hRatio : (c*H)/h2 - 1 = H/h1 - 1 := by
    rw [hH]
    field_simp [hc.ne',hh1.ne'] <;> ring
  have hCurrent : J2 = (c^2/k)*J1 := by
    dsimp only [J2,J1]
    rw [(logarithmic_current a2 0 h2 (c*H) (k*u) hh2 hu2).1,
      (logarithmic_current a1 0 h1 H u hh1 hu).1,hAlpha,hRatio]
    field_simp [hk.ne',hu.ne'] <;> ring
  have hStrength : κ2 = (c/k)*κ1 := by
    dsimp only [κ2,κ1]
    rw [(current_and_braiding_derivatives a2 0 h2 (c*H) (k*u) hh2 hu2).1,
      (current_and_braiding_derivatives a1 0 h1 H u hh1 hu).1,hAlpha,hH]
    field_simp [hc.ne',hk.ne',hh1.ne',hu.ne'] <;> ring
  refine ⟨hCurrent,hStrength,?_,?_,?_,?_,?_⟩
  · rw [hAction,hCurrent]
    field_simp [hk.ne'] <;> ring
  · rw [hCurrent,hStrength]
    field_simp [hk.ne'] <;> ring
  · rw [(off_shell_coefficients a2 0 h2 (c*H) (k*u) (c*k*du) hh2 hu2).1,
      (off_shell_coefficients a1 0 h1 H u du hh1 hu).1,hAlpha,hH]
    field_simp [hc.ne',hk.ne',hh1.ne',hu.ne'] <;> ring
  · rw [(off_shell_coefficients a2 0 h2 (c*H) (k*u) (c*k*du) hh2 hu2).2.1,
      (off_shell_coefficients a1 0 h1 H u du hh1 hu).2.1,hAlpha,hH]
    field_simp [hc.ne',hk.ne',hh1.ne',hu.ne'] <;> ring
  · rw [(off_shell_coefficients a2 0 h2 (c*H) (k*u) (c*k*du) hh2 hu2).2.2,
      (off_shell_coefficients a1 0 h1 H u du hh1 hu).2.2,hAlpha,hH]
    field_simp [hc.ne',hh1.ne'] <;> ring

theorem normalized_scalar_coefficients (h e x z u : ℝ) (hh : 0 < h) (he : 0 < e)
    (he1 : e < 1) (hx : x ∈ Icc 0 e) (hu : 0 < u) :
    let H := h*(1+x)
    let a := alpha h (h*(1+e))
    let du := u*logVelocityRate h e x z
    offKinetic a 0 h H u * u^2/(2*a) = (1+e)/2-x ∧
      offGradient a 0 h H u du * u^2/(2*a) =
        (1-e)/6+4*x/3+x*(1-e+2*x-Real.exp (-z))/(1+e-2*x) ∧
      mixingFactor a h H u / h = 1+x-(1+e)/2 := by
  dsimp only
  let H := h*(1+x)
  let a := alpha h (h*(1+e))
  let p := Real.exp (-z)
  let d := 1+e-2*x
  let dz := logVelocityRate h e x z
  change offKinetic a 0 h H u*u^2/(2*a) = (1+e)/2-x ∧
    offGradient a 0 h H u (u*dz)*u^2/(2*a) =
      (1-e)/6+4*x/3+x*(1-e+2*x-p)/d ∧ mixingFactor a h H u/h = 1+x-(1+e)/2
  have he' : 0 < 1+e := by linarith
  have ha : 0 < a := by dsimp [a,alpha]; positivity
  have hd : 0 < d := by dsimp [d]; linarith [hx.2]
  obtain ⟨hD,hF,hTheta⟩ := off_shell_coefficients a 0 h H u (u*dz) hh hu
  rw [hD,hF,hTheta]
  refine ⟨?_,?_,?_⟩
  · field_simp [hh.ne',hu.ne',ha.ne']
    dsimp [a,H,alpha]
    ring
  · change ((2*a/u^2)*(-1+4*(h*(1+x))/(3*h)-a/(9*h^2)-
      u*(-(3*h*x*(1-e+2*x-p))/d)/(3*h*u)))*u^2/(2*a) = _
    field_simp [hh.ne',hu.ne',ha.ne',hd.ne']
    dsimp only [a,alpha]
    ring
  · field_simp [hh.ne']
    dsimp [H,a,alpha]
    ring

/-- All actions in this family use the same dimensionless branch.
The value 3 h² is free even when the bare vacuum density is held fixed. -/
theorem every_positive_de_sitter_scale (rho e : ℝ) (he : 0 < e) (he1 : e < 1) :
    ∃ z s : ℝ → ℝ, InRootBand e z ∧ ContinuousOn z (Icc 0 e) ∧
      (∀ x ∈ Icc 0 e, phaseConstraint e x (z x) = 0) ∧
      ContinuousOn s (Ici 0) ∧ s 0 = 0 ∧ Tendsto s atTop atTop ∧
      ∀ target > 0, ∃ h > 0, 3*h^2 = target ∧
        Tendsto (fun t => h*(1+normalizedExcess e (s (h*t)))) atTop (𝓝 h) ∧
        (∀ t ≥ 0, 0 ≤ s (h*t) ∧ properClock h e z (s (h*t)) = t ∧
          vacuumBranch (alpha h (h*(1+e))) 0 h rho h (velocity h (h*(1+e)) rho)) := by
  obtain ⟨z,hRoot,hCont,_,_⟩ := continuous_phase_branch e he he1
  have hz : InRootBand e z := fun x hx => (hRoot x hx).1
  obtain ⟨s,hSC,_,hS0,hLim,hClock⟩ := common_normalized_clock e z he he1 hz hCont
  refine ⟨z,s,hz,hCont,fun x hx => (hRoot x hx).2,hSC,hS0,hLim,?_⟩
  intro target ht
  let h := Real.sqrt (target/3)
  have htThird : 0 < target/3 := by positivity
  have hh : 0 < h := Real.sqrt_pos.2 htThird
  have hTarget : 3*h^2 = target := by
    dsimp [h]
    rw [Real.sq_sqrt htThird.le]
    ring
  have he' : 0 < 1+e := by linarith
  have ha : 0 < alpha h (h*(1+e)) := by unfold alpha; positivity
  have hVac := (logarithmic_vacuum_branch (alpha h (h*(1+e))) 0 h rho h
    (velocity h (h*(1+e)) rho) ha hh).2 ⟨rfl,rfl⟩
  have hScaleTime : Tendsto (fun t : ℝ => h*t) atTop atTop := by
    apply tendsto_atTop.2
    intro b
    filter_upwards [eventually_ge_atTop (b/h)] with t hT
    simpa only [mul_comm] using (div_le_iff₀ hh).1 hT
  have hNeg := tendsto_neg_atTop_atBot.comp (hLim.comp hScaleTime)
  have hExp := Real.tendsto_exp_atBot.comp hNeg
  have hET : Tendsto (fun _ : ℝ => e) atTop (𝓝 e) := tendsto_const_nhds
  have hXT : Tendsto (fun t => normalizedExcess e (s (h*t))) atTop (𝓝 0) := by
    simpa only [normalizedExcess,Function.comp_def,mul_zero] using hET.mul hExp
  have hHT : Tendsto (fun t => h*(1+normalizedExcess e (s (h*t)))) atTop (𝓝 h) := by
    have hConstant : Tendsto (fun _ : ℝ => h) atTop (𝓝 h) := tendsto_const_nhds
    have hOne : Tendsto (fun _ : ℝ => 1) atTop (𝓝 (1:ℝ)) := tendsto_const_nhds
    simpa only [add_zero,mul_one] using hConstant.mul (hOne.add hXT)
  refine ⟨h,hh,hTarget,hHT,?_⟩
  intro t hNonneg
  exact ⟨(hClock h hh t hNonneg).1,(hClock h hh t hNonneg).2,hVac⟩

end ImaginedCosmos.Census.BraidingScale
