import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.OmniaFlux

open Filter Set MeasureTheory
open scoped Topology Interval

noncomputable def hubble (a : ℝ → ℝ) (t : ℝ) : ℝ := deriv a t / a t

noncomputable def gbDensity (a : ℝ → ℝ) (κ t : ℝ) : ℝ :=
  24 * (deriv (deriv a) t / a t) * (hubble a t ^ 2 + κ / a t ^ 2)

noncomputable def gbBoundary (v κ : ℝ) : ℝ := 8 * (v^3 + 3*κ*v)

noncomputable def volume (w : ℝ → ℝ) (s t : ℝ) : ℝ := ∫ u in s..t, w u

noncomputable def mean (w f : ℝ → ℝ) (s t : ℝ) : ℝ :=
  (∫ u in s..t, w u * f u) / volume w s t

noncomputable def fluxRatio (μ σ σhat c chat : ℝ) : ℝ := -(μ^4 * (σhat*chat)) / (σ*c)

theorem weighted_gb_density (a : ℝ → ℝ) (κ t : ℝ) (ha : a t ≠ 0) :
    a t ^ 3 * gbDensity a κ t = 24 * deriv (deriv a) t * ((deriv a t)^2 + κ) := by
  unfold gbDensity hubble
  field_simp [ha]

theorem integrated_gb_boundary (a : ℝ → ℝ) (κ s t : ℝ)
    (ha : ∀ u, a u ≠ 0) (hD : Differentiable ℝ (deriv a))
    (hDD : Continuous (deriv (deriv a))) :
    (∫ u in s..t, a u ^ 3 * gbDensity a κ u) =
      gbBoundary (deriv a t) κ - gbBoundary (deriv a s) κ := by
  let v := deriv a
  let F := fun u => gbBoundary (v u) κ
  let d := fun u => 24 * deriv v u * ((v u)^2 + κ)
  have hF (u : ℝ) : HasDerivAt F (d u) u := by
    have hd : HasDerivAt v (deriv v u) u := (hD u).hasDerivAt
    have h := ((hd.pow 3).add (hd.const_mul (3*κ))).const_mul 8
    convert h using 1 <;> first | rfl | (unfold d v; ring)
  calc
    _ = ∫ u in s..t, d u := intervalIntegral.integral_congr (fun u _ => weighted_gb_density a κ u (ha u))
    _ = _ := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hF u)
      (((hDD.const_mul 24).mul ((hD.continuous.pow 2).add continuous_const)).intervalIntegrable
        (μ := MeasureTheory.volume) s t)

theorem regulated_flux_ratio (w g : ℝ → ℝ) (s t μ σ σhat c chat : ℝ)
    (hμ : μ ≠ 0) (_hDenominator : σ*c ≠ 0)
    (hVolume : σ*c/μ^4 = volume w s t)
    (hGaussBonnet : σhat*chat = -(∫ u in s..t, w u * g u)) :
    mean w g s t = fluxRatio μ σ σhat c chat := by
  unfold mean fluxRatio
  rw [←hVolume,hGaussBonnet]
  field_simp [hμ]

theorem pointwise_gb_history_quadratic (a ρ p : ℝ → ℝ) (M Λ κ t : ℝ)
    (hF : 3*M^2*(hubble a t ^ 2 + κ/a t^2) = ρ t+Λ)
    (hA : 6*M^2*(deriv (deriv a) t/a t) = 2*Λ-ρ t-3*p t) :
    (3*M^4/8)*gbDensity a κ t =
      Λ^2 + (Λ/2)*(ρ t-3*p t) - ρ t*(ρ t+3*p t)/2 := by
  calc
    _ = ((3*M^2)*(hubble a t ^ 2 + κ/a t^2)) *
        ((6*M^2)*(deriv (deriv a) t/a t))/2 := by unfold gbDensity; ring
    _ = _ := by rw [hF,hA]; ring

theorem historical_average_affine (w g k : ℝ → ℝ) (s t A B C : ℝ)
    (hw : Continuous w) (hg : Continuous g) (hk : Continuous k) (hV : volume w s t ≠ 0) :
    mean w (fun u => A+B*g u+C*k u) s t = A+B*mean w g s t+C*mean w k s t := by
  unfold mean volume at *
  have hF : (fun u => w u*(A+B*g u+C*k u)) =
      fun u => A*w u + B*(w u*g u) + C*(w u*k u) := by
    funext u
    ring
  have h₁ : IntervalIntegrable (fun u => A*w u) MeasureTheory.volume s t := (hw.const_mul A).intervalIntegrable s t
  have h₂ : IntervalIntegrable (fun u => B*(w u*g u)) MeasureTheory.volume s t := ((hw.mul hg).const_mul B).intervalIntegrable s t
  have h₃ : IntervalIntegrable (fun u => C*(w u*k u)) MeasureTheory.volume s t := ((hw.mul hk).const_mul C).intervalIntegrable s t
  rw [hF,intervalIntegral.integral_add (h₁.add h₂) h₃,intervalIntegral.integral_add h₁ h₂]
  simp only [intervalIntegral.integral_const_mul]
  field_simp [hV]

theorem historical_average_smul (w g : ℝ → ℝ) (s t C : ℝ) :
    mean w (fun u => C*g u) s t = C*mean w g s t := by
  unfold mean
  have hProduct : (fun u => w u*(C*g u)) = fun u => C*(w u*g u) := by
    funext u
    ring
  rw [hProduct,intervalIntegral.integral_const_mul,mul_div_assoc]

theorem averaged_gb_history_quadratic (a ρ p : ℝ → ℝ) (M Λ κ s t : ℝ)
    (ha : Continuous a) (hρ : Continuous ρ) (hp : Continuous p)
    (hV : volume (fun u => a u^3) s t ≠ 0)
    (hF : ∀ u, 3*M^2*(hubble a u ^ 2 + κ/a u^2) = ρ u+Λ)
    (hA : ∀ u, 6*M^2*(deriv (deriv a) u/a u) = 2*Λ-ρ u-3*p u) :
    (3*M^4/8)*mean (fun u => a u^3) (gbDensity a κ) s t =
      Λ^2 + (Λ/2)*mean (fun u => a u^3) (fun u => ρ u-3*p u) s t -
      mean (fun u => a u^3) (fun u => ρ u*(ρ u+3*p u)) s t/2 := by
  let w := fun u => a u^3
  let g := fun u => ρ u-3*p u
  let k := fun u => ρ u*(ρ u+3*p u)
  have hEq : (fun u => (3*M^4/8)*gbDensity a κ u) =
      fun u => Λ^2+(Λ/2)*g u+(-1/2)*k u := by
    funext u
    rw [pointwise_gb_history_quadratic a ρ p M Λ κ u (hF u) (hA u)]
    unfold g k
    ring
  have hg : Continuous g := hρ.sub (hp.const_mul 3)
  have hk : Continuous k := hρ.mul (hρ.add (hp.const_mul 3))
  change (3*M^4/8)*mean w (gbDensity a κ) s t = Λ^2 + (Λ/2)*mean w g s t - mean w k s t/2
  rw [←historical_average_smul w (gbDensity a κ) s t,hEq,
    historical_average_affine w g k s t (Λ^2) (Λ/2) (-1/2) (ha.pow 3) hg hk hV]
  ring

theorem residual_branches (M Λ F X Y : ℝ)
    (hConstraint : (3*M^4/8)*F = Λ^2 + (Λ/2)*X - Y/2) :
    let D := (3*M^4/8)*F + X^2/16 + Y/2
    0 ≤ D ∧ (Λ = -X/4 + Real.sqrt D ∨ Λ = -X/4 - Real.sqrt D) := by
  dsimp only
  let D := (3*M^4/8)*F + X^2/16 + Y/2
  have hD : D = (Λ + X/4)^2 := by dsimp [D]; nlinarith only [hConstraint]
  change 0≤D ∧ (Λ = -X/4+Real.sqrt D ∨ Λ = -X/4-Real.sqrt D)
  rw [hD,Real.sqrt_sq_eq_abs]
  refine ⟨sq_nonneg _,?_⟩
  rcases le_total 0 (Λ+X/4) with hPos | hNeg
  · left
    rw [abs_of_nonneg hPos]
    ring
  · right
    rw [abs_of_nonpos hNeg]
    ring

theorem vacuum_trace_cancellation (component metric trace vacuum : ℝ) :
    (component-vacuum*metric)-((trace-4*vacuum)/4)*metric = component-(trace/4)*metric := by ring

theorem trace_variance_invariant_under_shift (w f : ℝ → ℝ) (s t C : ℝ)
    (hw : Continuous w) (hf : Continuous f) (hV : volume w s t ≠ 0) :
    mean w (fun u => (f u+C)^2) s t - (mean w (fun u => f u+C) s t)^2 =
      mean w (fun u => (f u)^2) s t - (mean w f s t)^2 := by
  have hEq₁ : (fun u => f u+C) = fun u => C+1*f u+0*f u := by
    funext u
    ring
  have hMean : mean w (fun u => f u+C) s t = C+mean w f s t := by
    rw [hEq₁,historical_average_affine w f f s t C 1 0 hw hf hf hV]
    ring
  have hEq₂ : (fun u => (f u+C)^2) = fun u => C^2+(2*C)*f u+1*(f u)^2 := by
    funext u
    ring
  rw [hMean,hEq₂,historical_average_affine w f (fun u => (f u)^2) s t (C^2) (2*C) 1 hw hf (hf.pow 2) hV]
  ring

theorem scale_unbounded_of_positive_hubble_limit (a : ℝ → ℝ) (h : ℝ)
    (ha : ∀ t, 0 < a t) (hD : Differentiable ℝ a) (hh : 0 < h)
    (hH : Tendsto (hubble a) atTop (𝓝 h)) : Tendsto a atTop atTop := by
  have hEventually : ∀ᶠ t in atTop, h/2≤hubble a t :=
    hH (Ici_mem_nhds (by linarith only [hh]))
  obtain ⟨S, hS⟩ := eventually_atTop.1 hEventually
  have hGrowth (t : ℝ) (ht : S≤t) : (h/2)*a t≤deriv a t :=
    (le_div_iff₀ (ha t)).1 (hS t ht)
  have hMono : MonotoneOn a (Ici S) :=
    monotoneOn_of_deriv_nonneg (convex_Ici _) hD.continuous.continuousOn hD.differentiableOn
      (fun t ht => (mul_nonneg (by positivity : 0≤h/2) (ha t).le).trans (hGrowth t (interior_subset ht)))
  let c := (h/2)*a S
  have hc : 0 < c := mul_pos (by positivity : 0<h/2) (ha S)
  let F := fun t => a t-c*t
  have hF (t : ℝ) : HasDerivAt F (deriv a t-c) t := by
    convert (hD t).hasDerivAt.sub ((hasDerivAt_id t).const_mul c) using 1
    · rfl
    · rw [mul_one]
  have hFmono : MonotoneOn F (Ici S) :=
    monotoneOn_of_deriv_nonneg (convex_Ici _) ((hD.continuous.sub (continuous_const.mul continuous_id)).continuousOn)
      (fun t _ => (hF t).differentiableAt.differentiableWithinAt) (fun t ht => by
        have htS : S≤t := interior_subset ht
        rw [(hF t).deriv]
        exact sub_nonneg.mpr ((mul_le_mul_of_nonneg_left (hMono (le_refl S) htS htS) (by positivity : 0≤h/2)).trans (hGrowth t htS)))
  have hLinear : Tendsto (fun t => c*t+(a S-c*S)) atTop atTop :=
    tendsto_atTop_add_const_right atTop _ ((tendsto_const_mul_atTop_of_pos hc).2 tendsto_id)
  apply tendsto_atTop_mono' atTop _ hLinear
  filter_upwards [eventually_ge_atTop S] with t ht
  have hLower := hFmono (le_refl S) ht ht
  dsimp [F] at hLower
  linarith only [hLower]

theorem cubic_volume_unbounded (a : ℝ → ℝ) (s : ℝ) (ha : ∀ t, 0≤a t)
    (hC : Continuous a) (hA : Tendsto a atTop atTop) :
    Tendsto (volume (fun u => a u^3) s) atTop atTop := by
  obtain ⟨r,hr⟩ := eventually_atTop.1 (hA.eventually (eventually_ge_atTop (1:ℝ)))
  let T := max r s
  have hsT : s≤T := le_max_right _ _
  have hPow : Continuous (fun u => a u^3) := hC.pow 3
  apply tendsto_atTop_mono' atTop _ (tendsto_atTop_add_const_right atTop (-T) tendsto_id)
  filter_upwards [eventually_ge_atTop T] with t ht
  have hBefore : 0≤volume (fun u => a u^3) s T :=
    intervalIntegral.integral_nonneg hsT (fun u _ => pow_nonneg (ha u) 3)
  have hTail : (∫ _ in T..t, (1:ℝ))≤volume (fun u => a u^3) T t := by
    apply intervalIntegral.integral_mono_on ht intervalIntegrable_const (hPow.intervalIntegrable (μ := MeasureTheory.volume) T t)
    intro u hu
    calc
      _ = (1:ℝ)^3 := by norm_num
      _ ≤ _ := pow_le_pow_left₀ zero_le_one (hr u ((le_max_left r s).trans hu.1)) 3
  rw [intervalIntegral.integral_const,smul_eq_mul,mul_one] at hTail
  have hAdd := intervalIntegral.integral_add_adjacent_intervals
    (hPow.intervalIntegrable (μ := MeasureTheory.volume) s T)
    (hPow.intervalIntegrable (μ := MeasureTheory.volume) T t)
  change volume (fun u => a u^3) s T + volume (fun u => a u^3) T t = volume (fun u => a u^3) s t at hAdd
  change t + -T ≤ volume (fun u => a u^3) s t
  linarith only [hBefore,hTail,hAdd]

theorem weighted_mean_limit (w f : ℝ → ℝ) (s L : ℝ)
    (hw : Continuous w) (hf : Continuous f) (hNonneg : ∀ u, 0≤w u)
    (hV : Tendsto (volume w s) atTop atTop) (hF : Tendsto f atTop (𝓝 L)) :
    Tendsto (mean w f s) atTop (𝓝 L) := by
  apply Metric.tendsto_nhds.2
  intro ε hε
  have hSmall : ∀ᶠ u in atTop, |f u-L|<ε/2 := by
    have hNear : ∀ᶠ u in atTop, f u∈Metric.ball L (ε/2) := hF (Metric.ball_mem_nhds L (by positivity))
    filter_upwards [hNear] with u hu
    simpa only [Metric.mem_ball,Real.dist_eq] using hu
  obtain ⟨R, hR⟩ := eventually_atTop.1 hSmall
  let T := max s R
  have hsT : s≤T := le_max_left _ _
  let E := fun u => w u*(f u-L)
  have hE : Continuous E := hw.mul (hf.sub continuous_const)
  let C := |∫ u in s..T, E u|
  filter_upwards [eventually_ge_atTop T,hV.eventually (eventually_gt_atTop (max 0 (C/(ε/2))))] with t ht hLarge
  have hVpos : 0 < volume w s t := lt_of_le_of_lt (le_max_left _ _) hLarge
  have hBound : |∫ u in T..t, E u| ≤ (ε/2)*volume w T t := by
    calc
      _ ≤ ∫ u in T..t, |E u| := intervalIntegral.abs_integral_le_integral_abs ht
      _ ≤ ∫ u in T..t, (ε/2)*w u := by
        apply intervalIntegral.integral_mono_on ht
          (hE.abs.intervalIntegrable (μ := MeasureTheory.volume) T t)
          ((hw.const_mul (ε/2)).intervalIntegrable (μ := MeasureTheory.volume) T t)
        intro u hu
        unfold E
        rw [abs_mul,abs_of_nonneg (hNonneg u),mul_comm (w u)]
        exact mul_le_mul_of_nonneg_right (hR u ((le_max_right s R).trans hu.1)).le (hNonneg u)
      _ = _ := by rw [intervalIntegral.integral_const_mul]; rfl
  have hBoundV : volume w T t≤volume w s t := by
    have h₀ : 0≤volume w s T := intervalIntegral.integral_nonneg hsT (fun u _ => hNonneg u)
    have hAdd := intervalIntegral.integral_add_adjacent_intervals
      (hw.intervalIntegrable (μ := MeasureTheory.volume) s T)
      (hw.intervalIntegrable (μ := MeasureTheory.volume) T t)
    change volume w s T+volume w T t=volume w s t at hAdd
    linarith only [h₀,hAdd]
  have hTerms := intervalIntegral.integral_add_adjacent_intervals
    (hE.intervalIntegrable (μ := MeasureTheory.volume) s T)
    (hE.intervalIntegrable (μ := MeasureTheory.volume) T t)
  have hTotal : |∫ u in s..t,E u|≤C+(ε/2)*volume w s t := by
    rw [←hTerms]
    exact (abs_add_le _ _).trans (add_le_add_right (hBound.trans
      (mul_le_mul_of_nonneg_left hBoundV (by positivity))) _)
  have hDiff : mean w f s t-L=(∫ u in s..t,E u)/volume w s t := by
    have hProduct : E = fun u => w u*f u-L*w u := by funext u; unfold E; ring
    have hInt : IntervalIntegrable (fun u => w u*f u) MeasureTheory.volume s t :=
      (hw.mul hf).intervalIntegrable s t
    unfold mean
    rw [hProduct,intervalIntegral.integral_sub hInt
      ((hw.const_mul L).intervalIntegrable (μ := MeasureTheory.volume) s t),
      intervalIntegral.integral_const_mul]
    change _ = ((_ : ℝ)-L*volume w s t)/volume w s t
    field_simp [hVpos.ne']
  have hSmallHead : C < (ε/2)*volume w s t :=
    (div_lt_iff₀ (by positivity : 0<ε/2)).1 ((le_max_right _ _).trans_lt hLarge) |>.trans_eq (mul_comm _ _)
  rw [Real.dist_eq,hDiff,abs_div,abs_of_pos hVpos]
  apply (div_lt_iff₀ hVpos).2
  linarith only [hTotal,hSmallHead]

theorem expanding_flrw_gauss_bonnet_limit (a ρ p : ℝ → ℝ) (M Λ κ s h : ℝ)
    (hM : 0<M) (ha : ∀ t, 0<a t) (hDa : Differentiable ℝ a)
    (hρC : Continuous ρ) (hpC : Continuous p) (hh : 0<h)
    (hH : Tendsto (hubble a) atTop (𝓝 h)) (hρ : Tendsto ρ atTop (𝓝 0))
    (hp : Tendsto p atTop (𝓝 0))
    (hF : ∀ t, 3*M^2*(hubble a t ^ 2+κ/a t^2)=ρ t+Λ)
    (hA : ∀ t, 6*M^2*(deriv (deriv a) t/a t)=2*Λ-ρ t-3*p t) :
    Λ = 3*M^2*h^2 ∧ Tendsto (mean (fun u => a u^3) (gbDensity a κ) s) atTop (𝓝 (24*h^4)) := by
  have hScale := scale_unbounded_of_positive_hubble_limit a h ha hDa hh hH
  have hVol := cubic_volume_unbounded a s (fun t => (ha t).le) hDa.continuous hScale
  have hInv := tendsto_inv_atTop_zero.comp hScale
  have hCurv : Tendsto (fun t => κ/a t^2) atTop (𝓝 0) := by
    simpa only [Function.comp_def,div_eq_mul_inv,inv_pow,zero_pow (by decide : 2 ≠ 0),mul_zero] using
      (hInv.pow 2).const_mul κ
  have hLeft : Tendsto (fun t => 3*M^2*(hubble a t ^ 2+κ/a t^2)) atTop (𝓝 (3*M^2*h^2)) := by
    simpa only [add_zero] using ((hH.pow 2).add hCurv).const_mul (3*M^2)
  have hRight : Tendsto (fun t => ρ t+Λ) atTop (𝓝 Λ) := by
    simpa only [zero_add] using hρ.add_const Λ
  have hSame : Tendsto (fun t => ρ t+Λ) atTop (𝓝 (3*M^2*h^2)) :=
    hLeft.congr' (Filter.Eventually.of_forall hF)
  have hΛ := tendsto_nhds_unique hRight hSame
  refine ⟨hΛ,?_⟩
  let N := fun t => Λ^2+(Λ/2)*(ρ t-3*p t)-ρ t*(ρ t+3*p t)/2
  have hCpos : 0 < 3*M^4/8 := by positivity
  have hGB : gbDensity a κ = fun t => N t/(3*M^4/8) := by
    funext t
    apply (eq_div_iff hCpos.ne').2
    rw [mul_comm,pointwise_gb_history_quadratic a ρ p M Λ κ t (hF t) (hA t)]
  have hNC : Continuous N := ((continuous_const.add (((hρC.sub (hpC.const_mul 3))).const_mul (Λ/2))).sub
    ((hρC.mul (hρC.add (hpC.const_mul 3))).div_const 2))
  have hN : Tendsto N atTop (𝓝 (Λ^2)) := by
    have hTrace : Tendsto (fun t => ρ t-3*p t) atTop (𝓝 0) := by
      simpa using hρ.sub (hp.const_mul (3:ℝ))
    have hQuadratic : Tendsto (fun t => ρ t*(ρ t+3*p t)/2) atTop (𝓝 0) := by
      simpa using (hρ.mul (hρ.add (hp.const_mul (3:ℝ)))).div_const (2:ℝ)
    have hConst : Tendsto (fun _ : ℝ => Λ^2) atTop (𝓝 (Λ^2)) := tendsto_const_nhds
    simpa [N] using (hConst.add (hTrace.const_mul (Λ/2))).sub hQuadratic
  have hLimit : Λ^2/(3*M^4/8)=24*h^4 := by
    rw [hΛ]
    field_simp [hM.ne']
    ring
  have hGL : Tendsto (gbDensity a κ) atTop (𝓝 (24*h^4)) := by
    rw [hGB,←hLimit]
    exact hN.div_const _
  rw [hGB] at hGL ⊢
  exact weighted_mean_limit (fun u => a u^3) _ s _ (hDa.continuous.pow 3) (hNC.div_const _)
    (fun u => pow_nonneg (ha u).le 3) hVol hGL

theorem late_flux_selects_hubble_rate (a ρ p : ℝ → ℝ) (M Λ κ s h F : ℝ)
    (hM : 0<M) (ha : ∀ t, 0<a t) (hDa : Differentiable ℝ a)
    (hρC : Continuous ρ) (hpC : Continuous p) (hh : 0<h)
    (hH : Tendsto (hubble a) atTop (𝓝 h)) (hρ : Tendsto ρ atTop (𝓝 0))
    (hp : Tendsto p atTop (𝓝 0))
    (hF : ∀ t, 3*M^2*(hubble a t ^ 2+κ/a t^2)=ρ t+Λ)
    (hA : ∀ t, 6*M^2*(deriv (deriv a) t/a t)=2*Λ-ρ t-3*p t)
    (hFlux : Tendsto (mean (fun u => a u^3) (gbDensity a κ) s) atTop (𝓝 F)) :
    F=24*h^4 ∧ Λ=3*M^2*h^2 := by
  obtain ⟨hΛ,hGB⟩ := expanding_flrw_gauss_bonnet_limit a ρ p M Λ κ s h hM ha hDa hρC hpC hh hH hρ hp hF hA
  exact ⟨tendsto_nhds_unique hFlux hGB,hΛ⟩

theorem positive_rate_unique_at_fixed_flux (F h₁ h₂ : ℝ)
    (h₁pos : 0<h₁) (h₂pos : 0<h₂) (hF₁ : F=24*h₁^4) (hF₂ : F=24*h₂^4) : h₁=h₂ := by
  have hProduct : (h₁-h₂)*(h₁+h₂)*(h₁^2+h₂^2)=0 := by nlinarith only [hF₁,hF₂]
  have hSum : 0<h₁+h₂ := add_pos h₁pos h₂pos
  have hSquares : 0<h₁^2+h₂^2 := by positivity
  exact sub_eq_zero.mp (((mul_eq_zero.mp hProduct).resolve_right hSquares.ne' |> mul_eq_zero.mp).resolve_right hSum.ne')

noncomputable def deSitter (h t : ℝ) : ℝ := Real.exp (h*t)

theorem flat_de_sitter_geometry (h : ℝ) :
    hubble (deSitter h) = (fun _ => h) ∧
    gbDensity (deSitter h) 0 = (fun _ => 24*h^4) := by
  have hD (t : ℝ) : HasDerivAt (deSitter h) (h*deSitter h t) t := by
    have h := (Real.hasDerivAt_exp (h*t)).comp t ((hasDerivAt_id t).const_mul h)
    convert h using 1
    · rfl
    · unfold deSitter
      rw [mul_one,mul_comm]
  have hFirst : deriv (deSitter h) = fun t => h*deSitter h t := by
    funext t
    exact (hD t).deriv
  have hSecond (t : ℝ) : deriv (fun u => h*deSitter h u) t=h^2*deSitter h t := by
    rw [((hD t).const_mul h).deriv]
    ring
  have hH : hubble (deSitter h) = fun _ => h := by
    funext t
    unfold hubble
    rw [hFirst]
    exact mul_div_cancel_right₀ h (Real.exp_pos _).ne'
  refine ⟨hH,?_⟩
  funext t
  unfold gbDensity
  rw [hH,hFirst,hSecond,mul_div_cancel_right₀ _ (show deSitter h t ≠ 0 from (Real.exp_pos _).ne'),zero_div,add_zero]
  ring

theorem flat_de_sitter_realizes_every_positive_density (M target μ σ σhat s t : ℝ)
    (hM : 0<M) (hTarget : 0<target) (hμ : 0<μ) (hσ : 0<σ) (hσhat : σhat≠0) (hst : s<t) :
    ∃ h c chat : ℝ, 0<h ∧ 0<c ∧ 3*M^2*h^2=target ∧
      σ*c/μ^4=volume (fun u => deSitter h u ^ 3) s t ∧
      σhat*chat = -(∫ u in s..t, deSitter h u ^ 3 * gbDensity (deSitter h) 0 u) ∧
      fluxRatio μ σ σhat c chat = 24*h^4 := by
  let h := Real.sqrt (target/(3*M^2))
  have hpos : 0<h := Real.sqrt_pos.2 (by positivity)
  have hrho : 3*M^2*h^2=target := by
    unfold h
    rw [Real.sq_sqrt (by positivity : 0≤target/(3*M^2))]
    field_simp [hM.ne']
  let w := fun u => deSitter h u ^ 3
  have hw : Continuous w := (Real.continuous_exp.comp (continuous_const.mul continuous_id)).pow 3
  have hwpos (u : ℝ) : 0<w u := by unfold w deSitter; positivity
  have hV : 0<volume w s t := intervalIntegral.integral_pos hst hw.continuousOn
    (fun u _ => (hwpos u).le) ⟨s,⟨le_refl _,hst.le⟩,hwpos s⟩
  let c := μ^4*volume w s t/σ
  let chat := -(∫ u in s..t, w u*gbDensity (deSitter h) 0 u)/σhat
  have hc : 0<c := by unfold c; positivity
  have hCv : σ*c/μ^4=volume w s t := by
    unfold c
    field_simp [hσ.ne',hμ.ne']
  have hCg : σhat*chat = -(∫ u in s..t, w u*gbDensity (deSitter h) 0 u) := by
    unfold chat
    field_simp [hσhat]
  refine ⟨h,c,chat,hpos,hc,hrho,hCv,hCg,?_⟩
  rw [←regulated_flux_ratio w (gbDensity (deSitter h) 0) s t μ σ σhat c chat hμ.ne'
    (mul_pos hσ hc).ne' hCv hCg, (flat_de_sitter_geometry h).2]
  unfold mean
  rw [intervalIntegral.integral_mul_const]
  change volume w s t*(24*h^4)/volume w s t=24*h^4
  exact mul_div_cancel_left₀ _ hV.ne'

end ImaginedCosmos.Census.OmniaFlux
