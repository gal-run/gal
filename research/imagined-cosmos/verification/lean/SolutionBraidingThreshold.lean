import SolutionBraidingStability
import SolutionBraidingUniform

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.BraidingThreshold

open Braiding BraidingStability BraidingUniform

/-- A single action is fixed by h and the chosen comparison rate H.
Its parameter is held fixed while rho varies. -/
noncomputable def alpha (h H : ℝ) : ℝ := 3 * h * H / 2

noncomputable def matter (h H : ℝ) : ℝ := 3 * h * (H - h)

noncomputable def velocity (h H rho : ℝ) : ℝ :=
  Real.exp (0 - (rho - 3 * h ^ 2) / (2 * alpha h H))

noncomputable def hubbleRate (h H : ℝ) : ℝ :=
  -(3 * h ^ 2 * (H - h)) / (2 * h - H)

noncomputable def velocityRate (h H u : ℝ) : ℝ :=
  -(3 * (H - h) ^ 2 * u) / (2 * h - H)


open Filter Set
open scoped Topology

private theorem log_has_slope (a s u : ℝ) (hu : 0 < u) :
    HasDerivAt (logK a s) (-(2 * a) / u) u := by
  have hRaw := HasDerivAt.const_mul (2 * a)
    ((hasDerivAt_const u s).sub (Real.hasDerivAt_log hu.ne'))
  change HasDerivAt (logK a s) (2 * a * (0 - u⁻¹)) u at hRaw
  convert hRaw using 1
  ring

private theorem alpha_window (h H : ℝ) (hh : 0 < h) (hAbove : h < H) (hBelow : H < 2 * h) :
    0 < alpha h H ∧ 3 * h ^ 2 / 4 ≤ alpha h H ∧ alpha h H < 3 * h ^ 2 := by
  have hH : 0 < H := hh.trans hAbove
  unfold alpha
  refine ⟨by positivity, ?_, ?_⟩
  · nlinarith [mul_pos hh (sub_pos.mpr hAbove)]
  · nlinarith [mul_pos hh (sub_pos.mpr hBelow)]

theorem logarithmic_derivatives_and_kinetic (a s h H u : ℝ)
    (hh : 0 < h) (hu : 0 < u) :
    HasDerivAt (logK a s) (-(2 * a) / u) u ∧
      HasDerivAt (deriv (logK a s)) ((2 * a) / u ^ 2) u ∧
      kinetic (logK a s) h H u = offKinetic a s h H u := by
  have hFirst := log_has_slope a s u hu
  have hSlopeNear : deriv (logK a s) =ᶠ[𝓝 u] (fun v => -(2 * a) * v⁻¹) := by
    filter_upwards [Ioi_mem_nhds hu] with v hv
    rw [(log_has_slope a s v hv).deriv, div_eq_mul_inv]
  have hSecond := HasDerivAt.congr_of_eventuallyEq
    (HasDerivAt.const_mul (-(2 * a)) (hasDerivAt_inv hu.ne')) hSlopeNear
  have hSecond' : HasDerivAt (deriv (logK a s)) ((2 * a) / u ^ 2) u := by
    convert hSecond using 1
    ring
  have hD := kinetic_formula (logK a s) h H u hh hSecond'.differentiableAt
  rw [hFirst.deriv, hSecond'.deriv] at hD
  refine ⟨hFirst, hSecond', ?_⟩
  rw [hD, (off_shell_coefficients a s h H u 0 hh hu).1]
  field_simp [hh.ne', hu.ne'] <;> ring

theorem matched_friedmann_states (h H rho : ℝ) (hh : 0 < h) (hAbove : h < H) :
    0 < matter h H ∧ vacuumBranch (alpha h H) 0 h rho h (velocity h H rho) ∧
      3 * H ^ 2 = rho + matter h H - logK (alpha h H) 0 (velocity h H rho) +
        velocity h H rho * scalarCurrent (alpha h H) 0 h H (velocity h H rho) := by
  have hH : 0 < H := hh.trans hAbove
  have ha : 0 < alpha h H := by unfold alpha; positivity
  have hm : 0 < matter h H := by
    unfold matter
    exact mul_pos (by positivity) (sub_pos.mpr hAbove)
  have hVac := (logarithmic_vacuum_branch (alpha h H) 0 h rho h (velocity h H rho) ha hh).2
    ⟨rfl, rfl⟩
  refine ⟨hm, hVac, ?_⟩
  have hLate := hVac.2.2
  rw [hVac.2.1, mul_zero, add_zero] at hLate
  rw [(logarithmic_current (alpha h H) 0 h H (velocity h H rho) hh hVac.1).1]
  have hProduct : velocity h H rho * (2 * alpha h H / velocity h H rho) =
      2 * alpha h H := by field_simp [hVac.1.ne']
  rw [← mul_assoc, hProduct]
  have hGeometry :
      3 * H ^ 2 = 3 * h ^ 2 + matter h H + 2 * alpha h H * (H / h - 1) := by
    unfold matter alpha
    field_simp [hh.ne'] <;> ring
  linarith only [hLate,hGeometry]

/-- Tangent vectors obtained from the dust continuity rate and the scalar and
metric equations at the matched comparison-rate state. -/
theorem matched_dust_tangent (h H rho : ℝ) (hh : 0 < h)
    (hAbove : h < H) (hBelow : H < 2 * h) :
    let a := alpha h H
    let m := matter h H
    let u := velocity h H rho
    let dH := hubbleRate h H
    let du := velocityRate h H u
    let dm := -3 * H * m
    (-2 * dH = m + u * scalarCurrent a 0 h H u - 2 * braidingStrength a h u * du ∧
      6 * H * dH = dm + (2 * a / h) * dH + (2 * a / u) * du ∧
      HasDerivAt (fun t : ℝ => scalarCurrent a 0 h (H + dH * t) (u + du * t))
        (-3 * H * scalarCurrent a 0 h H u) 0) := by
  dsimp only
  let a := alpha h H
  let m := matter h H
  let u := velocity h H rho
  let dH := hubbleRate h H
  let du := velocityRate h H u
  change -2 * dH = m + u * scalarCurrent a 0 h H u - 2 * braidingStrength a h u * du ∧
    6 * H * dH = -3 * H * m + (2 * a / h) * dH + (2 * a / u) * du ∧
    HasDerivAt (fun t : ℝ => scalarCurrent a 0 h (H + dH * t) (u + du * t))
      (-3 * H * scalarCurrent a 0 h H u) 0
  have hu : 0 < u := Real.exp_pos _
  have hDen : 0 < 2 * h - H := sub_pos.mpr hBelow
  have hCurrent := (logarithmic_current a 0 h H u hh hu).1
  have hBraiding := (current_and_braiding_derivatives a 0 h H u hh hu).1
  refine ⟨?_, ?_, ?_⟩
  · rw [hCurrent, hBraiding]
    dsimp [a, m, dH, du, alpha, matter, hubbleRate, velocityRate]
    field_simp [hh.ne', hu.ne', hDen.ne'] <;> ring
  · have hNormDen : 0 < -H + h * 2 := by linarith
    dsimp [a, m, dH, du, alpha, matter, hubbleRate, velocityRate]
    field_simp [hh.ne', hu.ne', hDen.ne'] <;> ring_nf
    field_simp [hNormDen.ne'] <;> ring
  · have hUDeriv : HasDerivAt (fun t : ℝ => u + du * t) du 0 := by
      simpa using ((hasDerivAt_id (0 : ℝ)).const_mul du).const_add u
    have hHDeriv : HasDerivAt (fun t : ℝ => H + dH * t) dH 0 := by
      simpa using ((hasDerivAt_id (0 : ℝ)).const_mul dH).const_add H
    have hNumerator := HasDerivAt.const_mul (2 * a / h) (hHDeriv.sub_const h)
    have hDivision := hNumerator.div hUDeriv (by simpa using hu.ne')
    have hHere : ∀ᶠ t : ℝ in 𝓝 0, 0 < u + du * t := by
      have hMem : Set.Ioi (0 : ℝ) ∈ 𝓝 ((fun t : ℝ => u + du * t) 0) :=
        Ioi_mem_nhds (by simpa using hu)
      exact hUDeriv.continuousAt hMem
    have hNear : (fun t : ℝ => scalarCurrent a 0 h (H + dH * t) (u + du * t)) =ᶠ[𝓝 0]
        (fun t : ℝ => (2 * a / h * ((H + dH * t) - h)) / (u + du * t)) := by
      filter_upwards [hHere] with t ht
      rw [(logarithmic_current a 0 h (H + dH * t) (u + du * t) hh ht).1]
      field_simp [hh.ne', ht.ne'] <;> ring
    have hDeriv : HasDerivAt (fun t : ℝ => scalarCurrent a 0 h (H + dH * t) (u + du * t))
        (((2 * a / h * dH) * u - (2 * a / h * (H - h)) * du) / u ^ 2) 0 := by
      have hExact : HasDerivAt (fun t : ℝ => (2 * a / h * ((H + dH * t) - h)) / (u + du * t))
          (((2 * a / h * dH) * u - (2 * a / h * (H - h)) * du) / u ^ 2) 0 := by
        convert hDivision using 1 <;> simp
      exact hExact.congr_of_eventuallyEq hNear
    convert hDeriv using 1
    rw [hCurrent]
    dsimp [a, dH, du, alpha, hubbleRate, velocityRate]
    field_simp [hh.ne', hu.ne', hDen.ne'] <;> ring

theorem matched_quadratic_stability (h H u : ℝ) (hh : 0 < h)
    (hAbove : h < H) (hBelow : H < 2 * h) (hu : 0 < u) :
    let a := alpha h H
    0 < offKinetic a 0 h H u ∧ 0 < offGradient a 0 h H u (velocityRate h H u) ∧
      mixingFactor a h H u = H / 2 ∧ 0 < offKinetic a 0 h h u ∧
      0 < deSitterSoundSq a 0 h u ∧ deSitterSoundSq a 0 h u ≤ 1 := by
  dsimp only
  obtain ⟨ha, hQuarter, hUpper⟩ := alpha_window h H hh hAbove hBelow
  have hH : 0 < H := hh.trans hAbove
  have hPole : 0 < alpha h H + 3 * h * (h - H) := by
    unfold alpha
    nlinarith [mul_pos hh (sub_pos.mpr hBelow)]
  have hDen : 0 < 2 * h - H := sub_pos.mpr hBelow
  have hRate : velocityRate h H u < 0 := by
    unfold velocityRate
    exact div_neg_of_neg_of_pos (neg_neg_of_pos
      (mul_pos (mul_pos (by norm_num) (sq_pos_of_ne_zero (sub_pos.mpr hAbove).ne')) hu)) hDen
  obtain ⟨hD, hF, hTheta⟩ :=
    off_shell_coefficients (alpha h H) 0 h H u (velocityRate h H u) hh hu
  have hKin : 0 < offKinetic (alpha h H) 0 h H u := by
    rw [hD]
    exact mul_pos (by positivity) hPole
  have hGrad : 0 < offGradient (alpha h H) 0 h H u (velocityRate h H u) := by
    have hScaledAlpha : alpha h H / (9 * h ^ 2) = H / (6 * h) := by
      unfold alpha
      field_simp [hh.ne'] <;> ring
    have hRatio : 1 < H / h := (lt_div_iff₀ hh).2 (by simpa using hAbove)
    have hCombined : 4 * H / (3 * h) - H / (6 * h) = (7 / 6) * (H / h) := by
      field_simp [hh.ne'] <;> ring
    have hInner : 0 < -1 + 4 * H / (3 * h) - H / (6 * h) := by
      linarith only [hRatio, hCombined]
    have hTail : velocityRate h H u / (3 * h * u) < 0 :=
      div_neg_of_neg_of_pos hRate (by positivity)
    rw [hF, hScaledAlpha]
    exact mul_pos (by positivity) (sub_pos.mpr (hTail.trans hInner))
  have hMix : mixingFactor (alpha h H) h H u = H / 2 := by
    rw [hTheta]
    unfold alpha
    field_simp [hh.ne'] <;> ring
  have hLateKin : 0 < offKinetic (alpha h H) 0 h h u := by
    apply ((ghost_boundary (alpha h H) 0 h h u ha hh hu).1).2
    unfold BraidingFlow.hubblePole
    exact lt_add_of_pos_right _ (by positivity)
  have hSound := ((de_sitter_sound_window (alpha h H) 0 h u ha hh hu).2).2 ⟨hQuarter,hUpper⟩
  exact ⟨hKin,hGrad,hMix,hLateKin,hSound⟩

/-- At every fixed comparison rate strictly between h and 2h, a continuous
matched family screens arbitrarily large rho and satisfies the two velocity
inequalities. The action is fixed before rho varies. -/
theorem sharp_hubble_threshold (h H rho0 : ℝ) (hh : 0 < h)
    (hAbove : h < H) (hBelow : H < 2 * h) :
    Continuous (velocity h H) ∧ StrictAnti (velocity h H) ∧
      ∀ rho ∈ Set.Ici rho0,
        let u := velocity h H rho
        let K := logK (alpha h H) 0
        u ∈ Set.Ioc 0 (velocity h H rho0) ∧ rho = 3 * h ^ 2 + K u ∧
          DifferentiableAt ℝ K u ∧ DifferentiableAt ℝ (deriv K) u ∧
          deriv K u < 0 ∧ -(6 * h ^ 2) < u * deriv K u ∧ 0 < kinetic K h H u := by
  obtain ⟨ha, _, hUpper⟩ := alpha_window h H hh hAbove hBelow
  have hDen : 0 < 2 * alpha h H := by positivity
  have hCont : Continuous (velocity h H) := by
    unfold velocity
    exact Real.continuous_exp.comp (continuous_const.sub
      ((continuous_id.sub continuous_const).div_const _))
  have hAnti : StrictAnti (velocity h H) := by
    intro x y hxy
    unfold velocity
    apply Real.exp_lt_exp.mpr
    apply sub_lt_sub_left
    exact div_lt_div_of_pos_right (sub_lt_sub_right hxy _) hDen
  refine ⟨hCont, hAnti, ?_⟩
  intro rho hRho
  dsimp only
  have hu : 0 < velocity h H rho := Real.exp_pos _
  obtain ⟨_, hVac, _⟩ := matched_friedmann_states h H rho hh hAbove
  have hConstraint := hVac.2.2
  rw [hVac.2.1, mul_zero, add_zero] at hConstraint
  obtain ⟨hSlope, hSecond, hKinetic⟩ :=
    logarithmic_derivatives_and_kinetic (alpha h H) 0 h H (velocity h H rho) hh hu
  have hNeg : deriv (logK (alpha h H) 0) (velocity h H rho) < 0 := by
    rw [hSlope.deriv]
    exact div_neg_of_neg_of_pos (neg_neg_of_pos hDen) hu
  have hBound : -(6 * h ^ 2) <
      velocity h H rho * deriv (logK (alpha h H) 0) (velocity h H rho) := by
    rw [hSlope.deriv, div_eq_mul_inv]
    rw [mul_left_comm, mul_inv_cancel₀ hu.ne', mul_one]
    linarith
  have hPositive : 0 < kinetic (logK (alpha h H) 0) h H (velocity h H rho) := by
    rw [hKinetic]
    exact (matched_quadratic_stability h H (velocity h H rho) hh hAbove hBelow hu).1
  exact ⟨⟨hu, hAnti.antitone hRho⟩, by linarith only [hConstraint],
    hSlope.differentiableAt, hSecond.differentiableAt, hNeg, hBound, hPositive⟩

end ImaginedCosmos.Census.BraidingThreshold
