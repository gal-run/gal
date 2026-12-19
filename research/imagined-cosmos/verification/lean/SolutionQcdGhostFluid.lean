import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Sqrt

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.QcdGhostFluid

noncomputable def density (alpha beta : ℝ) (H : ℝ) : ℝ :=
  alpha*H+beta*H^2

noncomputable def dust (A alpha beta : ℝ) (H : ℝ) : ℝ :=
  A*H^2-density alpha beta H

noncomputable def attractor (A alpha beta : ℝ) : ℝ :=
  alpha/(A-beta)

noncomputable def hubbleRate (A alpha beta H : ℝ) : ℝ :=
  -3*H*dust A alpha beta H/deriv (dust A alpha beta) H

noncomputable def pressure (A alpha beta H : ℝ) : ℝ :=
  -density alpha beta H-deriv (density alpha beta) H*hubbleRate A alpha beta H/(3*H)

noncomputable def adiabaticSpeedSq (A alpha beta H : ℝ) : ℝ :=
  deriv (pressure A alpha beta) H/deriv (density alpha beta) H


open Filter Set
open scoped Topology

private theorem square_derivative (H : ℝ) :
    HasDerivAt (fun x : ℝ => x^2) (2*H) H := by
  have h := HasDerivAt.pow (hasDerivAt_id H) 2
  convert h using 1
  · funext x
    rfl
  · norm_num [id]

private theorem density_derivative (a b H : ℝ) :
    HasDerivAt (density a b) (a+2*b*H) H := by
  have h : HasDerivAt (density a b) (a*1+b*(2*H)) H :=
    HasDerivAt.add (HasDerivAt.const_mul a (hasDerivAt_id H))
      (HasDerivAt.const_mul b (square_derivative H))
  convert h using 1
  ring

private theorem dust_derivative (A a b H : ℝ) :
    HasDerivAt (dust A a b) (2*(A-b)*H-a) H := by
  have h : HasDerivAt (dust A a b) (A*(2*H)-(a+2*b*H)) H :=
    HasDerivAt.sub (HasDerivAt.const_mul A (square_derivative H)) (density_derivative a b H)
  convert h using 1
  ring

private theorem dust_factor (A a b H : ℝ) : dust A a b H = H*((A-b)*H-a) := by
  unfold dust density
  ring

private theorem branch_positive (A a b H : ℝ) (ha : 0 < a) (hb : b < A)
    (hBranch : attractor A a b < H) :
    0 < H ∧ 0 < (A-b)*H-a ∧ 0 < 2*(A-b)*H-a := by
  have hγ := sub_pos.mpr hb
  change a/(A-b) < H at hBranch
  have hH := (div_pos ha hγ).trans hBranch
  have hProduct := (div_lt_iff₀ hγ).1 hBranch
  refine ⟨hH,sub_pos.mpr (by simpa only [mul_comm] using hProduct),?_⟩
  nlinarith only [hProduct,ha]

private theorem pressure_formula (A a b H : ℝ) (ha : 0 < a) (hb : b < A)
    (hBranch : attractor A a b < H) :
    pressure A a b H = -(A*a*H^2)/(2*(A-b)*H-a) := by
  obtain ⟨hH,_,hD⟩ := branch_positive A a b H ha hb hBranch
  unfold pressure hubbleRate
  rw [(density_derivative a b H).deriv,(dust_derivative A a b H).deriv,dust_factor]
  let q := 2*(A-b)*H-a
  have hq : q ≠ 0 := hD.ne'
  change -(a*H+b*H^2)-(a+2*b*H)*(-3*H*(H*((A-b)*H-a))/q)/(3*H) =
    -(A*a*H^2)/q
  calc
    _ = (-(a*H+b*H^2)*q+(a+2*b*H)*H*((A-b)*H-a))/q := by
      field_simp [hH.ne',hq] <;> ring
    _ = _ := by
      congr 1
      dsimp only [q]
      ring

theorem dust_branch_equations (A alpha beta H : ℝ) (ha : 0 < alpha) (hγ : beta < A)
    (hBranch : attractor A alpha beta < H) :
    0 < dust A alpha beta H ∧
      deriv (dust A alpha beta) H = 2*(A-beta)*H-alpha ∧
      deriv (density alpha beta) H = alpha+2*beta*H ∧
      hubbleRate A alpha beta H = -3*H^2*((A-beta)*H-alpha)/(2*(A-beta)*H-alpha) ∧
      hubbleRate A alpha beta H < 0 ∧
      deriv (dust A alpha beta) H*hubbleRate A alpha beta H = -3*H*dust A alpha beta H ∧
      deriv (density alpha beta) H*hubbleRate A alpha beta H =
        -3*H*(density alpha beta H+pressure A alpha beta H) := by
  obtain ⟨hH,hFactor,hD⟩ := branch_positive A alpha beta H ha hγ hBranch
  have hm : 0 < dust A alpha beta H := by rw [dust_factor]; exact mul_pos hH hFactor
  have hd := (dust_derivative A alpha beta H).deriv
  have hρ := (density_derivative alpha beta H).deriv
  have hR : hubbleRate A alpha beta H =
      -3*H^2*((A-beta)*H-alpha)/(2*(A-beta)*H-alpha) := by
    unfold hubbleRate
    rw [hd,dust_factor]
    ring
  refine ⟨hm,hd,hρ,hR,?_,?_,?_⟩
  · rw [hR]
    exact div_neg_of_neg_of_pos
      (mul_neg_of_neg_of_pos (by nlinarith [sq_pos_of_ne_zero hH.ne']) hFactor) hD
  · unfold hubbleRate
    rw [hd]
    field_simp [hD.ne']
  · unfold pressure
    field_simp [hH.ne'] <;> ring

theorem pressure_derivative (A alpha beta H : ℝ) (ha : 0 < alpha) (hγ : beta < A)
    (hBranch : attractor A alpha beta < H) :
    pressure A alpha beta H = -(A*alpha*H^2)/(2*(A-beta)*H-alpha) ∧
      HasDerivAt (pressure A alpha beta)
        (-(2*A*alpha*H*((A-beta)*H-alpha))/(2*(A-beta)*H-alpha)^2) H := by
  obtain ⟨_,_,hPositive⟩ := branch_positive A alpha beta H ha hγ hBranch
  refine ⟨pressure_formula A alpha beta H ha hγ hBranch,?_⟩
  have hNear : pressure A alpha beta =ᶠ[𝓝 H]
      (fun x : ℝ => -(A*alpha*x^2)/(2*(A-beta)*x-alpha)) := by
    filter_upwards [Ioi_mem_nhds hBranch] with x hx
    exact pressure_formula A alpha beta x ha hγ hx
  have hi := hasDerivAt_id H
  have hNum : HasDerivAt (fun x : ℝ => -(A*alpha*x^2)) (-(2*A*alpha*H)) H := by
    have h : HasDerivAt (fun x : ℝ => -(A*alpha)*x^2) (-(A*alpha)*(2*H)) H :=
      HasDerivAt.const_mul (-(A*alpha)) (square_derivative H)
    convert h using 1
    · funext x
      ring
    · ring
  have hDen : HasDerivAt (fun x : ℝ => 2*(A-beta)*x-alpha) (2*(A-beta)) H := by
    have h : HasDerivAt (fun x : ℝ => 2*(A-beta)*x-alpha) (2*(A-beta)*1) H :=
      HasDerivAt.sub_const alpha (HasDerivAt.const_mul (2*(A-beta)) hi)
    simpa only [mul_one] using h
  have hRaw := hNum.div hDen hPositive.ne'
  have hConverted : HasDerivAt (fun x : ℝ => -(A*alpha*x^2)/(2*(A-beta)*x-alpha))
      (-(2*A*alpha*H*((A-beta)*H-alpha))/(2*(A-beta)*H-alpha)^2) H := by
    convert hRaw using 1 <;> ring
  exact hConverted.congr_of_eventuallyEq hNear

theorem density_sign_on_unbounded_branch (A alpha beta : ℝ) (ha : 0 < alpha) (hγ : beta < A) :
    (∀ H > attractor A alpha beta, 0 ≤ density alpha beta H) ↔ 0 ≤ beta := by
  constructor
  · intro hAll
    by_contra! hBeta
    let H := max (attractor A alpha beta) (alpha/(-beta))+1
    have hm : attractor A alpha beta < H :=
      (le_max_left _ _).trans_lt (lt_add_of_pos_right _ (by norm_num))
    have hn : alpha/(-beta) < H :=
      (le_max_right _ _).trans_lt (lt_add_of_pos_right _ (by norm_num))
    have hH := (branch_positive A alpha beta H ha hγ hm).1
    have hp := (div_lt_iff₀ (neg_pos.mpr hBeta)).1 hn
    have hNegative : alpha+beta*H < 0 := by nlinarith only [hp]
    have hFormula : density alpha beta H = H*(alpha+beta*H) := by unfold density; ring
    have hContr := hAll H hm
    rw [hFormula] at hContr
    exact (not_lt_of_ge hContr) (mul_neg_of_pos_of_neg hH hNegative)
  · intro hBeta H hBranch
    have hH := (branch_positive A alpha beta H ha hγ hBranch).1
    unfold density
    positivity

theorem adiabatic_instability (A alpha beta : ℝ) (hA : 0 < A) (ha : 0 < alpha) (hγ : beta < A)
    (hDensity : ∀ H > attractor A alpha beta, 0 ≤ density alpha beta H) :
    ∀ H > attractor A alpha beta, 0 < density alpha beta H ∧ adiabaticSpeedSq A alpha beta H < 0 := by
  have hBeta := (density_sign_on_unbounded_branch A alpha beta ha hγ).1 hDensity
  intro H hBranch
  obtain ⟨hH,hFactor,hD⟩ := branch_positive A alpha beta H ha hγ hBranch
  have hρ : 0 < density alpha beta H := by unfold density; positivity
  have hSlope : 0 < alpha+2*beta*H := by positivity
  refine ⟨hρ,?_⟩
  unfold adiabaticSpeedSq
  rw [(pressure_derivative A alpha beta H ha hγ hBranch).2.deriv,
    (density_derivative alpha beta H).deriv]
  exact div_neg_of_neg_of_pos (div_neg_of_neg_of_pos (neg_neg_of_pos (by positivity))
    (sq_pos_of_ne_zero hD.ne')) hSlope

/-- Positive adiabatic propagation throughout a dust interval reaching the
de Sitter state bounds the earlier Hubble rate if its dark density is positive. -/
theorem stable_positive_density_interval_bound (A alpha beta Hstart : ℝ)
    (hA : 0 < A) (ha : 0 < alpha) (hγ : beta < A)
    (hStart : attractor A alpha beta < Hstart)
    (hDensityStart : 0 < density alpha beta Hstart)
    (hStable : ∀ H, attractor A alpha beta < H → H < Hstart →
      0 < adiabaticSpeedSq A alpha beta H) :
    beta ≤ -A ∧ Hstart < 2*attractor A alpha beta := by
  let h := attractor A alpha beta
  have hg : 0 < A-beta := sub_pos.mpr hγ
  have hh : 0 < h := div_pos ha hg
  change h < Hstart at hStart
  have hAlpha : (A-beta)*h = alpha := by
    change (A-beta)*(alpha/(A-beta)) = alpha
    field_simp [hg.ne']
  have hSlope (H : ℝ) (hLower : h < H) (hUpper : H < Hstart) :
      alpha+2*beta*H < 0 := by
    obtain ⟨hH,hFactor,hDen⟩ := branch_positive A alpha beta H ha hγ hLower
    have hPressure := (pressure_derivative A alpha beta H ha hγ hLower).2
    have hNegative : deriv (pressure A alpha beta) H < 0 := by
      rw [hPressure.deriv]
      exact div_neg_of_neg_of_pos (neg_neg_of_pos (by positivity)) (sq_pos_of_ne_zero hDen.ne')
    have hValue := hStable H hLower hUpper
    unfold adiabaticSpeedSq at hValue
    rw [(density_derivative alpha beta H).deriv] at hValue
    by_contra! hNonneg
    exact (not_lt_of_ge (div_nonpos_of_nonpos_of_nonneg hNegative.le hNonneg)) hValue
  have hBetaNeg : beta < 0 := by
    by_contra! hBeta
    let H := (h+Hstart)/2
    have hLower : h < H := by dsimp only [H]; linarith
    have hUpper : H < Hstart := by dsimp only [H]; linarith
    have hH : 0 < H := hh.trans hLower
    have hNeg := hSlope H hLower hUpper
    have hPos : 0 < alpha+2*beta*H := by positivity
    linarith only [hNeg,hPos]
  have hBeta : beta ≤ -A := by
    by_contra! hTooHigh
    have hDen : 0 < -2*beta := by linarith
    let cutoff := alpha/(-2*beta)
    have hCeil : h < cutoff := by
      have hProduct := mul_lt_mul_of_pos_left (show -2*beta < A-beta by linarith) hh
      exact (lt_div_iff₀ hDen).2 (by nlinarith only [hProduct,hAlpha])
    let top := min Hstart cutoff
    have hTop : h < top := lt_min hStart hCeil
    let H := (h+top)/2
    have hLower : h < H := by dsimp only [H]; linarith
    have hUpper : H < top := by dsimp only [H]; linarith
    have hInitial : H < Hstart := hUpper.trans_le (min_le_left _ _)
    have hThreshold : H < cutoff := hUpper.trans_le (min_le_right _ _)
    have hScaled := (lt_div_iff₀ hDen).1 hThreshold
    have hNeg := hSlope H hLower hInitial
    nlinarith only [hScaled,hNeg]
  refine ⟨hBeta,?_⟩
  change Hstart < 2*h
  by_contra! hTooEarly
  have hAplus : A+beta ≤ 0 := by linarith
  have hAtTwice : alpha+2*beta*h ≤ 0 := by
    nlinarith only [hAlpha,mul_nonpos_of_nonneg_of_nonpos hh.le hAplus]
  have hProduct := mul_le_mul_of_nonpos_left hTooEarly hBetaNeg.le
  have hNonpos : alpha+beta*Hstart ≤ 0 := by nlinarith only [hAtTwice,hProduct]
  have hIdentity : density alpha beta Hstart = Hstart*(alpha+beta*Hstart) := by
    unfold density
    ring
  rw [hIdentity] at hDensityStart
  exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos (hh.trans hStart).le hNonpos)) hDensityStart

theorem stationary_response (A alpha beta Delta : ℝ) (ha : 0 < alpha) (hγ : beta < A)
    (hDelta : 0 ≤ Delta) :
    ∃ H, attractor A alpha beta ≤ H ∧ A*H^2 = Delta+density alpha beta H ∧
      H = (alpha+Real.sqrt (alpha^2+4*(A-beta)*Delta))/(2*(A-beta)) ∧
      ∀ H' ≥ attractor A alpha beta, A*H'^2 = Delta+density alpha beta H' → H' = H := by
  let g := A-beta
  have hg : 0 < g := sub_pos.mpr hγ
  let s := Real.sqrt (alpha^2+4*g*Delta)
  let H := (alpha+s)/(2*g)
  let h := attractor A alpha beta
  have hDisc : 0 ≤ alpha^2+4*g*Delta := by positivity
  have hSq : s^2 = alpha^2+4*g*Delta := Real.sq_sqrt hDisc
  have hs0 : 0 ≤ s := Real.sqrt_nonneg _
  have hAS : alpha ≤ s := by
    by_contra! hLt
    have hP := mul_pos (sub_pos.mpr hLt) (show 0 < alpha+s by linarith)
    have hNonneg : 0 ≤ 4*g*Delta := by positivity
    nlinarith only [hP,hSq,hNonneg]
  have hh : h ≤ H := by
    change alpha/g ≤ (alpha+s)/(2*g)
    have hEq : alpha/g = (2*alpha)/(2*g) := by field_simp [hg.ne']
    rw [hEq]
    exact div_le_div_of_nonneg_right (by linarith) (by positivity)
  have hRoot : g*H^2-alpha*H = Delta := by
    dsimp only [H]
    field_simp [hg.ne']
    nlinarith only [hSq]
  have hF : A*H^2 = Delta+density alpha beta H := by
    dsimp only [g] at hRoot
    unfold density
    nlinarith only [hRoot]
  refine ⟨H,hh,hF,rfl,?_⟩
  intro H' hH' hF'
  have hRoot' : g*H'^2-alpha*H' = Delta := by
    unfold density at hF'
    dsimp only [g]
    nlinarith only [hF']
  have hhAlpha : g*h = alpha := by
    change g*(alpha/g) = alpha
    field_simp [hg.ne']
  have hLower := mul_le_mul_of_nonneg_left hh hg.le
  have hLower' := mul_le_mul_of_nonneg_left hH' hg.le
  have hPositive : 0 < g*(H'+H)-alpha := by
    change g*h ≤ g*H' at hLower'
    nlinarith only [hLower,hLower',hhAlpha,ha]
  have hProduct : (H'-H)*(g*(H'+H)-alpha) = 0 := by
    nlinarith only [hRoot,hRoot']
  exact sub_eq_zero.mp ((mul_eq_zero.mp hProduct).resolve_right hPositive.ne')

theorem additive_response_bounds (A alpha beta Delta H : ℝ) (hA : 0 < A) (ha : 0 < alpha)
    (hγ : beta < A) (hH : attractor A alpha beta ≤ H)
    (hConstraint : A*H^2 = Delta+density alpha beta H) :
    0 ≤ Delta ∧
      (A/(A-beta))*Delta ≤ A*H^2-A*(attractor A alpha beta)^2 ∧
      A*H^2-A*(attractor A alpha beta)^2 ≤ (2*A/(A-beta))*Delta ∧
      (0 ≤ beta → Delta ≤ A*H^2-A*(attractor A alpha beta)^2) := by
  let g := A-beta
  let h := attractor A alpha beta
  have hg : 0 < g := sub_pos.mpr hγ
  have hh : 0 < h := div_pos ha hg
  have hH0 : 0 < H := hh.trans_le hH
  have hAlpha : g*h = alpha := by
    change g*(alpha/g) = alpha
    field_simp [hg.ne']
  have hDelta : Delta = g*H*(H-h) := by
    unfold density at hConstraint
    have hMul := congrArg (fun v : ℝ => v*H) hAlpha
    dsimp only [g] at hMul ⊢
    nlinarith only [hMul,hConstraint]
  have hδ0 : 0 ≤ Delta := by
    rw [hDelta]
    exact mul_nonneg (mul_nonneg hg.le hH0.le) (sub_nonneg.mpr hH)
  have hLo : (A/g)*Delta = A*(H-h)*H := by
    rw [hDelta]
    field_simp [hg.ne'] <;> ring
  have hHi : (2*A/g)*Delta = A*(H-h)*(2*H) := by
    rw [hDelta]
    field_simp [hg.ne'] <;> ring
  have hFactor : 0 ≤ A*(H-h) := mul_nonneg hA.le (sub_nonneg.mpr hH)
  have hLower : (A/g)*Delta ≤ A*H^2-A*h^2 := by
    rw [hLo]
    have hBound := mul_le_mul_of_nonneg_left (show H ≤ H+h by linarith) hFactor
    nlinarith only [hBound]
  have hUpper : A*H^2-A*h^2 ≤ (2*A/g)*Delta := by
    rw [hHi]
    have hBound := mul_le_mul_of_nonneg_left (show H+h ≤ 2*H by linarith) hFactor
    nlinarith only [hBound]
  refine ⟨hδ0,hLower,hUpper,?_⟩
  intro hBeta
  have hScale : 1 ≤ A/g := by
    apply (le_div_iff₀ hg).2
    dsimp only [g]
    linarith
  have hDeltaScale := mul_le_mul_of_nonneg_right hScale hδ0
  exact (by simpa only [one_mul] using hDeltaScale : Delta ≤ (A/g)*Delta).trans hLower

theorem smooth_local_curvature_has_zero_linear_response (f : ℝ → ℝ) (d : ℝ)
    (hf : HasDerivAt f d 0) :
    HasDerivAt (fun H : ℝ => f (12*H^2)-f 0) 0 0 := by
  let R : ℝ → ℝ := fun H => 12*H^2
  have hRaw : HasDerivAt R (12*(2*(0:ℝ))) 0 :=
    HasDerivAt.const_mul 12 (square_derivative 0)
  have hCurv : HasDerivAt R 0 0 := by simpa only [mul_zero] using hRaw
  have hR0 : R 0 = 0 := by dsimp [R]; ring
  have hBase : HasDerivAt f d (R 0) := by rw [hR0]; exact hf
  have h := HasDerivAt.sub_const (f 0) (HasDerivAt.comp 0 hBase hCurv)
  change HasDerivAt (fun H : ℝ => f (12*H^2)-f 0) (d*0) 0 at h
  simpa only [mul_zero] using h

end ImaginedCosmos.Census.QcdGhostFluid
