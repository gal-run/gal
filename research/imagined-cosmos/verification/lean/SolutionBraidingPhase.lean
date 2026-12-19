import SolutionBraidingThreshold
import Mathlib.Topology.MetricSpace.Pseudo.Defs

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.BraidingPhase

open Braiding BraidingStability BraidingThreshold

/-- e is the starting Hubble excess in units of h.
The instantaneous excess is x and z is the log of the relative scalar velocity. -/
noncomputable def phaseConstraint (e x z : ℝ) : ℝ :=
  x * Real.exp (-z) + (1 + e) * z - x * (1 - e + x)

noncomputable def phaseMatter (h x z : ℝ) : ℝ :=
  3 * h ^ 2 * x * Real.exp (-z)

noncomputable def excessRate (h e x z : ℝ) : ℝ :=
  -(3 * h * x * (1 + e - x * Real.exp (-z))) / (1 + e - 2 * x)

noncomputable def logVelocityRate (h e x z : ℝ) : ℝ :=
  -(3 * h * x * (1 - e + 2 * x - Real.exp (-z))) / (1 + e - 2 * x)


open Set

private theorem exp_neg_le_of_range (b z : ℝ) (hb : 0 < b) (hz : -Real.log b ≤ z) :
    Real.exp (-z) ≤ b := by
  rw [← Real.exp_log hb]
  exact Real.exp_le_exp.mpr (by linarith)

private theorem phase_has_deriv (e x z : ℝ) :
    HasDerivAt (phaseConstraint e x) (1 + e - x * Real.exp (-z)) z := by
  have hNeg := (hasDerivAt_id z).neg
  have hExp := (Real.hasDerivAt_exp (-z)).comp z hNeg
  have hLinear : HasDerivAt (fun w : ℝ => (1 + e) * w) (1 + e) z := by
    convert HasDerivAt.const_mul (1 + e) (hasDerivAt_id z) using 1 <;> simp
  have hRaw := ((HasDerivAt.const_mul x hExp).add hLinear).sub_const (x * (1 - e + x))
  convert hRaw using 1
  · funext w
    rfl
  · ring

private theorem phase_continuous (e x : ℝ) : Continuous (phaseConstraint e x) :=
  continuous_iff_continuousAt.mpr (fun z => (phase_has_deriv e x z).continuousAt)

private theorem phase_increases (e x l r : ℝ) (he : 0 < e) (he1 : e < 1)
    (hx : x ∈ Icc 0 e) (hl : -Real.log (1 + e) ≤ l) (hle : l ≤ r) :
    (1 - e ^ 2) * (r - l) ≤ phaseConstraint e x r - phaseConstraint e x l := by
  rcases lt_or_eq_of_le hle with hLt | rfl
  · have hDiff : DifferentiableOn ℝ (phaseConstraint e x) (Ioo l r) :=
      fun t _ => (phase_has_deriv e x t).differentiableAt.differentiableWithinAt
    obtain ⟨t, ht, hSlope⟩ := exists_deriv_eq_slope (phaseConstraint e x) hLt
      (phase_continuous e x).continuousOn hDiff
    rw [(phase_has_deriv e x t).deriv] at hSlope
    have hExp := exp_neg_le_of_range (1 + e) t (by linarith) (hl.trans ht.1.le)
    have hProduct : x * Real.exp (-t) ≤ e * (1 + e) :=
      (mul_le_mul_of_nonneg_left hExp hx.1).trans
        (mul_le_mul_of_nonneg_right hx.2 (by linarith))
    apply (le_div_iff₀ (sub_pos.mpr hLt)).1
    rw [← hSlope]
    nlinarith only [hProduct]
  · simp

private theorem global_root_range (e x z : ℝ) (he : 0 < e) (hx : x ∈ Icc 0 e)
    (hz : z ∈ Icc (-Real.log (1 + e - x)) 0) :
    z ∈ Icc (-Real.log (1 + e)) 0 := by
  have hArg : 0 < 1 + e - x := by linarith [hx.2]
  have hLog := Real.log_le_log hArg (by linarith [hx.1] : 1 + e - x ≤ 1 + e)
  exact ⟨(neg_le_neg hLog).trans hz.1, hz.2⟩

private theorem phase_parameter_difference (e x y z : ℝ) (he : 0 < e) (he1 : e < 1)
    (hx : x ∈ Icc 0 e) (hy : y ∈ Icc 0 e) (hz : -Real.log (1 + e) ≤ z) :
    |phaseConstraint e x z - phaseConstraint e y z| ≤ 2 * |x - y| := by
  have hIdentity :
      phaseConstraint e x z - phaseConstraint e y z =
        (x - y) * (Real.exp (-z) - (1 - e + x + y)) := by unfold phaseConstraint; ring
  have hExp := exp_neg_le_of_range (1 + e) z (by linarith) hz
  have hGap : |Real.exp (-z) - (1 - e + x + y)| ≤ 2 := by
    rw [abs_le]
    constructor <;> linarith [Real.exp_pos (-z), hx.1, hx.2, hy.1, hy.2]
  rw [hIdentity, abs_mul, mul_comm 2]
  exact mul_le_mul_of_nonneg_left hGap (abs_nonneg _)

theorem normalized_friedmann_and_current (h e x z rho : ℝ) (hh : 0 < h)
    (he : 0 < e) :
    let H := h * (1 + x)
    let a := alpha h (h * (1 + e))
    let u0 := velocity h (h * (1 + e)) rho
    let u := u0 * Real.exp z
    let m := phaseMatter h x z
    (3 * H ^ 2 = rho + m - logK a 0 u + u * scalarCurrent a 0 h H u ↔
      phaseConstraint e x z = 0) ∧
      scalarCurrent a 0 h H u = ((1 + e) / u0) * m := by
  dsimp only
  let H := h * (1 + x)
  let a := alpha h (h * (1 + e))
  let u0 := velocity h (h * (1 + e)) rho
  let u := u0 * Real.exp z
  let m := phaseMatter h x z
  change (3 * H ^ 2 = rho + m - logK a 0 u + u * scalarCurrent a 0 h H u ↔
    phaseConstraint e x z = 0) ∧ scalarCurrent a 0 h H u = ((1 + e) / u0) * m
  have ha : 0 < a := by
    have hb : 0 < 1 + e := by linarith
    dsimp [a,alpha]
    positivity
  have hu0 : 0 < u0 := Real.exp_pos _
  have hu : 0 < u := mul_pos hu0 (Real.exp_pos _)
  have hVac := (logarithmic_vacuum_branch a 0 h rho h u0 ha hh).2 ⟨rfl,rfl⟩
  have hLate := hVac.2.2
  rw [hVac.2.1, mul_zero, add_zero] at hLate
  have hK : logK a 0 u = logK a 0 u0 - 2 * a * z := by
    unfold logK
    dsimp only [u]
    rw [Real.log_mul hu0.ne' (Real.exp_pos z).ne', Real.log_exp]
    ring
  have hH : H / h - 1 = x := by
    dsimp only [H]
    field_simp [hh.ne'] <;> ring
  have hCurrent := (logarithmic_current a 0 h H u hh hu).1
  rw [hH] at hCurrent
  have hProduct : u * scalarCurrent a 0 h H u = 2 * a * x := by
    rw [hCurrent, ← mul_assoc]
    field_simp [hu.ne'] <;> ring
  refine ⟨?_, ?_⟩
  · rw [hK, hProduct]
    have hResidual :
        (rho + m - (logK a 0 u0 - 2 * a * z) + 2 * a * x) - 3 * H ^ 2 =
          (3 * h ^ 2) * phaseConstraint e x z := by
      calc
        _ = (rho - logK a 0 u0) + m + 2 * a * z + 2 * a * x - 3 * H ^ 2 := by ring
        _ = 3 * h ^ 2 + m + 2 * a * z + 2 * a * x - 3 * H ^ 2 := by rw [← hLate]
        _ = _ := by dsimp [m,a,H,phaseMatter,alpha,phaseConstraint]; ring
    constructor
    · intro hEq
      have hZero : (3 * h ^ 2) * phaseConstraint e x z = 0 := by linarith only [hEq,hResidual]
      exact (mul_eq_zero.mp hZero).resolve_left (by positivity)
    · intro hZero
      rw [hZero,mul_zero] at hResidual
      linarith only [hResidual]
  · rw [hCurrent]
    dsimp only [u,m,a,alpha,phaseMatter]
    rw [Real.exp_neg]
    field_simp [hu0.ne', (Real.exp_pos z).ne'] <;> ring

theorem unique_phase_root (e x : ℝ) (he : 0 < e) (he1 : e < 1) (hx : x ∈ Set.Icc 0 e) :
    ∃ z ∈ Set.Icc (-Real.log (1 + e - x)) 0,
      phaseConstraint e x z = 0 ∧
      ∀ w ∈ Set.Icc (-Real.log (1 + e)) 0, phaseConstraint e x w = 0 → w = z := by
  let b := 1 + e - x
  have hGap : 0 ≤ e - x := sub_nonneg.mpr hx.2
  have hb : 0 < b := by dsimp [b]; linarith
  have hb1 : 1 ≤ b := by dsimp [b]; linarith
  have hLogNonneg : 0 ≤ Real.log b := Real.log_nonneg hb1
  have hLog : (e - x) / b ≤ Real.log b := by
    have hLower := Real.one_sub_inv_le_log_of_pos hb
    have hEq : (e - x) / b = 1 - b⁻¹ := by
      field_simp [hb.ne']
      dsimp [b]
      ring
    rwa [hEq]
  have hXLimit : x * b ≤ e := by
    dsimp only [b]
    nlinarith only [mul_nonneg hGap (by linarith [hx.2] : 0 ≤ 1-x)]
  have hTwoLimit : 2 * x * b ≤ 1 + e := by nlinarith only [hXLimit, he1]
  have hNeeded : 2 * x * (e - x) ≤ (1 + e) * Real.log b := by
    calc
      _ ≤ (1 + e) * ((e - x) / b) := by
        rw [← mul_div_assoc]
        apply (le_div_iff₀ hb).2
        nlinarith only [mul_le_mul_of_nonneg_right hTwoLimit hGap]
      _ ≤ _ := mul_le_mul_of_nonneg_left hLog (by linarith)
  have hLeft : phaseConstraint e x (-Real.log b) ≤ 0 := by
    unfold phaseConstraint
    rw [neg_neg, Real.exp_log hb]
    dsimp only [b] at hNeeded ⊢
    nlinarith only [hNeeded]
  have hRight : 0 ≤ phaseConstraint e x 0 := by
    simp only [phaseConstraint,neg_zero,Real.exp_zero,mul_one,mul_zero,add_zero]
    nlinarith only [mul_nonneg hx.1 hGap]
  obtain ⟨z,hz,hEq⟩ := intermediate_value_Icc (neg_nonpos.mpr hLogNonneg)
    (phase_continuous e x).continuousOn (show 0 ∈ Icc _ _ from ⟨hLeft,hRight⟩)
  have hz' : z ∈ Icc (-Real.log (1 + e - x)) 0 := hz
  have hzGlobal := global_root_range e x z he hx hz'
  have hC : 0 < 1-e^2 := by nlinarith only [mul_pos (sub_pos.mpr he1) (show 0 < 1+e by linarith)]
  refine ⟨z,hz',hEq,?_⟩
  intro w hw hW
  by_contra hNe
  rcases lt_or_gt_of_ne hNe with hL | hR
  · have hInc := phase_increases e x w z he he1 hx hw.1 hL.le
    rw [hEq,hW,sub_zero] at hInc
    exact (not_le_of_gt (mul_pos hC (sub_pos.mpr hL))) hInc
  · have hInc := phase_increases e x z w he he1 hx hzGlobal.1 hR.le
    rw [hEq,hW,sub_zero] at hInc
    exact (not_le_of_gt (mul_pos hC (sub_pos.mpr hR))) hInc

theorem continuous_phase_branch (e : ℝ) (he : 0 < e) (he1 : e < 1) :
    ∃ z : ℝ → ℝ,
      (∀ x ∈ Set.Icc 0 e, z x ∈ Set.Icc (-Real.log (1 + e - x)) 0 ∧
        phaseConstraint e x (z x) = 0) ∧
      ContinuousOn z (Set.Icc 0 e) ∧ z 0 = 0 ∧ z e = 0 := by
  classical
  let z : ℝ → ℝ := fun x =>
    if hx : x ∈ Icc 0 e then Classical.choose (unique_phase_root e x he he1 hx) else 0
  have hz (x : ℝ) (hx : x ∈ Icc 0 e) :
      z x ∈ Icc (-Real.log (1 + e - x)) 0 ∧ phaseConstraint e x (z x) = 0 ∧
        ∀ w ∈ Icc (-Real.log (1 + e)) 0, phaseConstraint e x w = 0 → w = z x := by
    simp only [z, dif_pos hx]
    exact Classical.choose_spec (unique_phase_root e x he he1 hx)
  have hC : 0 < 1-e^2 := by nlinarith only [mul_pos (sub_pos.mpr he1) (show 0<1+e by linarith)]
  have hCompare (x y : ℝ) (hx : x ∈ Icc 0 e) (hy : y ∈ Icc 0 e) (hle : z x ≤ z y) :
      (1-e^2) * (z y - z x) ≤ 2 * |x - y| := by
    have hzX := global_root_range e x (z x) he hx (hz x hx).1
    have hzY := global_root_range e y (z y) he hy (hz y hy).1
    have hInc := phase_increases e x (z x) (z y) he he1 hx hzX.1 hle
    rw [(hz x hx).2.1,sub_zero] at hInc
    have hParam := phase_parameter_difference e x y (z y) he he1 hx hy hzY.1
    rw [(hz y hy).2.1,sub_zero] at hParam
    exact hInc.trans ((le_abs_self _).trans hParam)
  have hCont : ContinuousOn z (Icc 0 e) := by
    rw [Metric.continuousOn_iff]
    intro x hx ε hε
    refine ⟨ε * (1-e^2) / 2, by positivity, ?_⟩
    intro y hy hNear
    rw [Real.dist_eq] at hNear ⊢
    have hComparison : (1-e^2) * |z y-z x| ≤ 2 * |y-x| := by
      rcases le_total (z x) (z y) with hxy | hyx
      · rw [abs_of_nonneg (sub_nonneg.mpr hxy), abs_sub_comm y x]
        exact hCompare x y hx hy hxy
      · rw [abs_of_nonpos (sub_nonpos.mpr hyx), neg_sub]
        exact hCompare y x hy hx hyx
    have hStrict : (1-e^2) * |z y-z x| < (1-e^2) * ε :=
      hComparison.trans_lt (by linarith only [hNear])
    by_contra! hNot
    exact (not_le_of_gt hStrict) (mul_le_mul_of_nonneg_left hNot hC.le)
  have hAtZero : z 0 = 0 := by
    have hZero : (0 : ℝ) ∈ Icc 0 e := ⟨le_rfl,he.le⟩
    have hIn : (0 : ℝ) ∈ Icc (-Real.log (1+e)) 0 :=
      ⟨neg_nonpos.mpr (Real.log_nonneg (by linarith)),le_rfl⟩
    exact ((hz 0 hZero).2.2 0 hIn (by simp [phaseConstraint])).symm
  have hAtEnd : z e = 0 := by
    have hEnd := (hz e ⟨he.le,le_rfl⟩).1
    have hArg : 1 + e - e = 1 := by ring
    rw [hArg, Real.log_one, neg_zero] at hEnd
    exact le_antisymm hEnd.2 hEnd.1
  exact ⟨z,fun x hx => ⟨(hz x hx).1,(hz x hx).2.1⟩,hCont,hAtZero,hAtEnd⟩

/-- The prescribed rates are tangent to the constraint and satisfy the
dust and metric equations pointwise. -/
theorem phase_field_rates (h e x z u : ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hx : x ∈ Set.Icc 0 e) (hz : z ∈ Set.Icc (-Real.log (1 + e - x)) 0) (hu : 0 < u) :
    let H := h * (1 + x)
    let a := alpha h (h * (1 + e))
    let dx := excessRate h e x z
    let dz := logVelocityRate h e x z
    (Real.exp (-z) - (1 - e + 2 * x)) * dx + (1 + e - x * Real.exp (-z)) * dz = 0 ∧
      3 * h ^ 2 * Real.exp (-z) * (dx - x * dz) = -3 * H * phaseMatter h x z ∧
      (-2 * (h * dx) = phaseMatter h x z + u * scalarCurrent a 0 h H u -
        2 * braidingStrength a h u * (u * dz)) ∧ (0 < x → dx < 0) := by
  dsimp only
  let H := h * (1 + x)
  let a := alpha h (h * (1 + e))
  let dx := excessRate h e x z
  let dz := logVelocityRate h e x z
  let p := Real.exp (-z)
  let d := 1+e-2*x
  change (p - (1 - e + 2 * x)) * dx + (1 + e - x * p) * dz = 0 ∧
    3 * h ^ 2 * p * (dx - x * dz) = -3 * H * phaseMatter h x z ∧
    (-2 * (h * dx) = phaseMatter h x z + u * scalarCurrent a 0 h H u -
      2 * braidingStrength a h u * (u * dz)) ∧ (0 < x → dx < 0)
  have hD : 0 < d := by dsimp [d]; linarith [hx.2]
  have hp := exp_neg_le_of_range (1+e-x) z (by linarith [hx.2]) hz.1
  have hProduct : x*p ≤ e := by
    have hExpProduct := mul_le_mul_of_nonneg_left hp hx.1
    dsimp only [p]
    nlinarith only [hExpProduct, mul_nonneg (sub_nonneg.mpr hx.2)
      (show 0 ≤ 1-x by linarith [hx.2])]
  have hH : H / h - 1 = x := by dsimp only [H]; field_simp [hh.ne'] <;> ring
  have hCurrent := (logarithmic_current a 0 h H u hh hu).1
  rw [hH] at hCurrent
  have hStrength := (current_and_braiding_derivatives a 0 h H u hh hu).1
  refine ⟨?_,?_,?_,?_⟩
  · change (p - (1-e+2*x)) * (-(3*h*x*(1+e-x*p))/d) +
      (1+e-x*p) * (-(3*h*x*(1-e+2*x-p))/d) = 0
    field_simp [hD.ne'] <;> ring
  · change 3*h^2*p * ((-(3*h*x*(1+e-x*p))/d) - x*(-(3*h*x*(1-e+2*x-p))/d)) =
      -3 * (h*(1+x)) * (3*h^2*x*p)
    field_simp [hD.ne']
    dsimp only [d]
    ring
  · rw [hCurrent,hStrength]
    change -2 * (h * (-(3*h*x*(1+e-x*p))/d)) =
      3*h^2*x*p + u * (2*(3*h*(h*(1+e))/2)/u*x) -
        2 * ((3*h*(h*(1+e))/2)/(3*h*u)) * (u * (-(3*h*x*(1-e+2*x-p))/d))
    field_simp [hD.ne',hh.ne',hu.ne']
    dsimp only [d]
    ring
  · intro hx0
    change -(3*h*x*(1+e-x*p))/d < 0
    have hFactor : 0 < 1+e-x*p := by linarith
    exact div_neg_of_neg_of_pos (neg_neg_of_pos (by positivity)) hD

theorem phase_scalar_coefficients (h e x z u : ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hx : x ∈ Set.Icc 0 e) (hz : z ∈ Set.Icc (-Real.log (1 + e - x)) 0) (hu : 0 < u) :
    let H := h * (1 + x)
    let a := alpha h (h * (1 + e))
    0 < offKinetic a 0 h H u ∧
      0 < offGradient a 0 h H u (u * logVelocityRate h e x z) ∧
      0 < mixingFactor a h H u := by
  dsimp only
  let H := h*(1+x)
  let a := alpha h (h*(1+e))
  let p := Real.exp (-z)
  let d := 1+e-2*x
  let dz := logVelocityRate h e x z
  change 0 < offKinetic a 0 h H u ∧ 0 < offGradient a 0 h H u (u*dz) ∧
    0 < mixingFactor a h H u
  have hB : 0 < 1+e := by linarith
  have ha : 0 < a := by dsimp [a,alpha]; positivity
  have hD : 0 < d := by dsimp [d]; linarith [hx.2]
  have hExp : p ≤ 1+e-x := exp_neg_le_of_range (1+e-x) z (by linarith [hx.2]) hz.1
  obtain ⟨hKin,hGrad,hMix⟩ := off_shell_coefficients a 0 h H u (u*dz) hh hu
  refine ⟨?_,?_,?_⟩
  · rw [hKin]
    have hForm : a + 3*h*(h-H) = 3*h^2*d/2 := by dsimp [a,H,alpha,d]; ring
    rw [hForm]
    positivity
  · rw [hGrad]
    apply mul_pos (by positivity)
    have hNormal : -1 + 4*H/(3*h) - a/(9*h^2) - u*dz/(3*h*u) =
        ((1-e)/6 + 4*x/3) + x*(1-e+2*x-p)/d := by
      change -1 + 4*(h*(1+x))/(3*h) - (3*h*(h*(1+e))/2)/(9*h^2) -
        u*(-(3*h*x*(1-e+2*x-p))/d)/(3*h*u) = _
      field_simp [hh.ne',hu.ne',hD.ne']
      ring
    rw [hNormal]
    have hCombined : ((1-e)/6+4*x/3) + x*(1-e+2*x-p)/d =
        (((1-e)/6+4*x/3)*d+x*(1-e+2*x-p))/d := by
      field_simp [hD.ne'] <;> ring
    rw [hCombined]
    apply div_pos _ hD
    have hPTerm := mul_le_mul_of_nonneg_left hExp hx.1
    have hLower :
        (1+e)*(1-e)/6 + x*(1-e/3) + x^2/3 ≤
          ((1-e)/6+4*x/3)*d + x*(1-e+2*x-p) := by
      dsimp only [d]
      nlinarith only [hPTerm]
    have hPositive : 0 < (1+e)*(1-e)/6 + x*(1-e/3) + x^2/3 := by
      have hFirst : 0 < (1+e)*(1-e)/6 := by
        exact div_pos (mul_pos hB (sub_pos.mpr he1)) (by norm_num)
      have hSecond : 0 ≤ x*(1-e/3) := mul_nonneg hx.1 (by linarith)
      linarith only [hFirst,hSecond,sq_nonneg x]
    exact hPositive.trans_le hLower
  · rw [hMix]
    have hForm : H - a/(3*h) = h*(1+x-(1+e)/2) := by
      dsimp [H,a,alpha]
      field_simp [hh.ne'] <;> ring
    rw [hForm]
    exact mul_pos hh (by linarith [hx.1])

theorem phase_matter_fraction (h e x z : ℝ) (hh : 0 < h) (he1 : e < 1)
    (hx : x ∈ Set.Icc 0 e) (hz : z ∈ Set.Icc (-Real.log (1 + e - x)) 0) :
    0 ≤ phaseMatter h x z / (3 * (h * (1 + x)) ^ 2) ∧
      phaseMatter h x z / (3 * (h * (1 + x)) ^ 2) < 1 / 3 := by
  have hOne : 0 < 1+x := by linarith [hx.1]
  have hNorm : phaseMatter h x z / (3 * (h*(1+x))^2) =
      x*Real.exp (-z)/(1+x)^2 := by
    unfold phaseMatter
    field_simp [hh.ne',hOne.ne'] <;> ring
  rw [hNorm]
  have hNonneg : 0 ≤ x*Real.exp (-z) := mul_nonneg hx.1 (Real.exp_pos _).le
  refine ⟨div_nonneg hNonneg (sq_nonneg _),?_⟩
  apply (div_lt_iff₀ (sq_pos_of_ne_zero hOne.ne')).2
  rcases hx.1.eq_or_lt with hZero | hPos
  · have hx0 : x = 0 := hZero.symm
    norm_num [hx0]
  · have hExp := exp_neg_le_of_range (1+e-x) z (by linarith [hx.2]) hz.1
    have hStrict : x * Real.exp (-z) < x * (2-x) :=
      mul_lt_mul_of_pos_left (hExp.trans_lt (by linarith)) hPos
    nlinarith only [hStrict,sq_nonneg (2*x-1)]

end ImaginedCosmos.Census.BraidingPhase
