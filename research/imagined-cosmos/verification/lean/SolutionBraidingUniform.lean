import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Topology.Order.IntermediateValue

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.BraidingUniform

/-- Positive-velocity coordinates for the vanishing-current tuning.
The reduced Planck mass is one. The derivative in the kinetic term holds H fixed. -/
noncomputable def tunedCurrent (K : ℝ → ℝ) (h H u : ℝ) : ℝ :=
  (1 - H / h) * deriv K u

noncomputable def tunedKappa (K : ℝ → ℝ) (h u : ℝ) : ℝ :=
  -(deriv K u) / (6 * h)

noncomputable def kinetic (K : ℝ → ℝ) (h H u : ℝ) : ℝ :=
  deriv (tunedCurrent K h H) u + 6 * tunedKappa K h u ^ 2

noncomputable def inverseGap (K : ℝ → ℝ) (h u : ℝ) : ℝ :=
  1 / (-(deriv K u)) - u / (6 * h ^ 2)

/-- The de Sitter scalar inequalities and the FLRW no-ghost inequality at the
same velocity for at least one H ≥ 2h. The FLRW state need only pass the kinetic test. -/
def PassesVelocityTests (K : ℝ → ℝ) (h u : ℝ) : Prop :=
  DifferentiableAt ℝ K u ∧ DifferentiableAt ℝ (deriv K) u ∧
    deriv K u < 0 ∧ -(6 * h ^ 2) < u * deriv K u ∧
      ∃ H, 2 * h ≤ H ∧ 0 < kinetic K h H u

theorem kinetic_formula (K : ℝ → ℝ) (h H u : ℝ) (hh : 0 < h)
    (hSecond : DifferentiableAt ℝ (deriv K) u) :
    kinetic K h H u =
      (1 - H / h) * deriv (deriv K) u + (deriv K u) ^ 2 / (6 * h ^ 2) := by
  have hCurrent :
      HasDerivAt (tunedCurrent K h H) ((1 - H / h) * deriv (deriv K) u) u :=
    HasDerivAt.const_mul (1 - H / h) hSecond.hasDerivAt
  unfold kinetic tunedKappa
  rw [hCurrent.deriv]
  field_simp [hh.ne']

theorem inverse_gap_at_velocity (K : ℝ → ℝ) (h u : ℝ) (hh : 0 < h)
    (hu : 0 < u) (hPass : PassesVelocityTests K h u) :
    DifferentiableAt ℝ (inverseGap K h) u ∧
      0 < inverseGap K h u ∧ deriv (inverseGap K h) u < 0 := by
  obtain ⟨_, hSecond, hNeg, hGradient, H, hEarly, hGhost⟩ := hPass
  have hC : 0 < 6 * h ^ 2 := by positivity
  have hSlope : 0 < -(deriv K u) := neg_pos.mpr hNeg
  have hBound : u * (-(deriv K u)) < 6 * h ^ 2 := by linarith
  have hGap : 0 < inverseGap K h u := by
    unfold inverseGap
    apply sub_pos.mpr
    apply (div_lt_div_iff₀ hC hSlope).2
    simpa using hBound
  have hInv :
      HasDerivAt (fun w => 1 / (-(deriv K w)))
        (deriv (deriv K) u / (deriv K u) ^ 2) u := by
    convert (hasDerivAt_const u (1 : ℝ)).div hSecond.hasDerivAt.neg hSlope.ne' using 1 <;>
      simp only [Pi.neg_apply, zero_mul, zero_sub, one_mul, neg_neg, neg_sq]
  have hLin : HasDerivAt (fun w : ℝ => w / (6 * h ^ 2)) (1 / (6 * h ^ 2)) u :=
    (hasDerivAt_id u).div_const _
  have hGapDerivative :
      HasDerivAt (inverseGap K h)
        (deriv (deriv K) u / (deriv K u) ^ 2 - 1 / (6 * h ^ 2)) u :=
    hInv.sub hLin
  refine ⟨hGapDerivative.differentiableAt, hGap, ?_⟩
  rw [hGapDerivative.deriv]
  apply sub_neg.mpr
  have hRatio : 1 ≤ H / h - 1 := by
    have hTwo : (2 : ℝ) ≤ H / h := (le_div_iff₀ hh).2 hEarly
    linarith
  rw [kinetic_formula K h H u hh hSecond] at hGhost
  by_contra! hTooLarge
  have hSq : 0 < (deriv K u) ^ 2 := sq_pos_of_ne_zero hNeg.ne
  have hSecondGe : (deriv K u) ^ 2 / (6 * h ^ 2) ≤ deriv (deriv K) u := by
    apply (div_le_iff₀ hC).2
    have hProduct := (le_div_iff₀ hSq).1 hTooLarge
    calc
      (deriv K u) ^ 2 = (1 / (6 * h ^ 2) * (deriv K u) ^ 2) * (6 * h ^ 2) := by
        field_simp [hC.ne'] <;> ring
      _ ≤ deriv (deriv K) u * (6 * h ^ 2) := mul_le_mul_of_nonneg_right hProduct hC.le
  have hSecondNonneg : 0 ≤ deriv (deriv K) u :=
    le_trans (div_nonneg hSq.le hC.le) hSecondGe
  have hWeighted : deriv (deriv K) u ≤ (H / h - 1) * deriv (deriv K) u := by
    simpa using mul_le_mul_of_nonneg_right hRatio hSecondNonneg
  linarith only [hGhost, hWeighted, hSecondGe]

theorem kinetic_potential_contrast (K : ℝ → ℝ) (h uStar v : ℝ) (hh : 0 < h)
    (hv : 0 < v) (hLe : v ≤ uStar)
    (hPass : ∀ u ∈ Set.Ioc 0 uStar, PassesVelocityTests K h u) :
    K v - K uStar ≤ (uStar - v) / inverseGap K h uStar := by
  have hStarPass := hPass uStar ⟨hv.trans_le hLe, le_rfl⟩
  have hGapPos := (inverse_gap_at_velocity K h uStar hh (hv.trans_le hLe) hStarPass).2.1
  rcases lt_or_eq_of_le hLe with hLt | rfl
  · have hSubset : Set.Icc v uStar ⊆ Set.Ioc 0 uStar :=
      fun _ hu => ⟨hv.trans_le hu.1, hu.2⟩
    have hInterior : Set.Ioo v uStar ⊆ Set.Ioc 0 uStar :=
      fun _ hu => ⟨hv.trans hu.1, hu.2.le⟩
    have hGapDiff (w : ℝ) (hw : w ∈ Set.Ioc 0 uStar) :=
      (inverse_gap_at_velocity K h w hh hw.1 (hPass w hw)).1
    have hGapCont : ContinuousOn (inverseGap K h) (Set.Icc v uStar) :=
      fun w hw => (hGapDiff w (hSubset hw)).continuousAt.continuousWithinAt
    have hGapDiffOn : DifferentiableOn ℝ (inverseGap K h) (Set.Ioo v uStar) :=
      fun w hw => (hGapDiff w (hInterior hw)).differentiableWithinAt
    have gap_at_least_endpoint (w : ℝ) (hw : w ∈ Set.Icc v uStar) :
        inverseGap K h uStar ≤ inverseGap K h w := by
      rcases lt_or_eq_of_le hw.2 with hBefore | rfl
      · have hSubInterval : Set.Icc w uStar ⊆ Set.Icc v uStar :=
          fun _ hx => ⟨hw.1.trans hx.1, hx.2⟩
        have hSubInterior : Set.Ioo w uStar ⊆ Set.Ioc 0 uStar :=
          fun _ hx => ⟨hv.trans_le (hw.1.trans hx.1.le), hx.2.le⟩
        have hSubDiff : DifferentiableOn ℝ (inverseGap K h) (Set.Ioo w uStar) :=
          fun x hx => (hGapDiff x (hSubInterior hx)).differentiableWithinAt
        obtain ⟨t, ht, hSlope⟩ :=
          exists_deriv_eq_slope (inverseGap K h) hBefore (hGapCont.mono hSubInterval) hSubDiff
        have ht' := hSubInterior ht
        have hFall := (inverse_gap_at_velocity K h t hh ht'.1 (hPass t ht')).2.2
        rw [hSlope] at hFall
        have hDiff := (div_lt_iff₀ (sub_pos.mpr hBefore)).1 hFall
        linarith
      · exact le_rfl
    have hKCont : ContinuousOn K (Set.Icc v uStar) :=
      fun w hw => (hPass w (hSubset hw)).1.continuousAt.continuousWithinAt
    have hKDiff : DifferentiableOn ℝ K (Set.Ioo v uStar) :=
      fun w hw => (hPass w (hInterior hw)).1.differentiableWithinAt
    obtain ⟨t, ht, hSlope⟩ := exists_deriv_eq_slope K hLt hKCont hKDiff
    have ht' := hInterior ht
    have hNeg : 0 < -(deriv K t) := neg_pos.mpr (hPass t ht').2.2.1
    have hGapLe := gap_at_least_endpoint t ⟨ht.1.le, ht.2.le⟩
    have hRecip : inverseGap K h uStar ≤ 1 / (-(deriv K t)) := by
      refine hGapLe.trans ?_
      unfold inverseGap
      exact sub_le_self _ (div_nonneg ht'.1.le (by positivity))
    have hDerivativeBound : -(deriv K t) ≤ 1 / inverseGap K h uStar := by
      apply (le_div_iff₀ hGapPos).2
      have hProduct := (le_div_iff₀ hNeg).1 hRecip
      simpa only [mul_comm] using hProduct
    rw [hSlope, ← neg_div, neg_sub] at hDerivativeBound
    calc
      K v - K uStar ≤ (1 / inverseGap K h uStar) * (uStar - v) :=
        (div_le_iff₀ (sub_pos.mpr hLt)).1 hDerivativeBound
      _ = (uStar - v) / inverseGap K h uStar := by ring
  · simp

theorem vacuum_density_cap (K : ℝ → ℝ) (h uStar v rho : ℝ) (hh : 0 < h)
    (hv : 0 < v) (hLe : v ≤ uStar)
    (hPass : ∀ u ∈ Set.Ioc 0 uStar, PassesVelocityTests K h u)
    (hFriedmann : rho = 3 * h ^ 2 + K v) :
    rho < 3 * h ^ 2 + K uStar + uStar / inverseGap K h uStar := by
  have hGap := (inverse_gap_at_velocity K h uStar hh (hv.trans_le hLe)
    (hPass uStar ⟨hv.trans_le hLe, le_rfl⟩)).2.1
  have hContrast := kinetic_potential_contrast K h uStar v hh hv hLe hPass
  have hStrict : (uStar - v) / inverseGap K h uStar < uStar / inverseGap K h uStar :=
    div_lt_div_of_pos_right (by linarith) hGap
  linarith only [hContrast, hStrict, hFriedmann]

/-- The interval below the starting velocity is covered by any continuous matched
branch reaching arbitrarily large vacuum density, so the local velocity tests on
selected points suffice. No monotonicity of the selected velocity is assumed. -/
theorem no_unbounded_continuous_screening (K velocity : ℝ → ℝ) (h uStar rho0 : ℝ)
    (hh : 0 < h) (huStar : 0 < uStar)
    (hK : ContinuousOn K (Set.Ioc 0 uStar))
    (hVelocity : ContinuousOn velocity (Set.Ici rho0))
    (hStart : velocity rho0 = uStar)
    (hMatched : ∀ rho ∈ Set.Ici rho0,
      velocity rho ∈ Set.Ioc 0 uStar ∧ rho = 3 * h ^ 2 + K (velocity rho) ∧
        PassesVelocityTests K h (velocity rho)) :
    False := by
  have hAll : ∀ u ∈ Set.Ioc 0 uStar, PassesVelocityTests K h u := by
    intro u hu
    have hIncl : Set.Icc u uStar ⊆ Set.Ioc 0 uStar :=
      fun _ hw => ⟨hu.1.trans_le hw.1, hw.2⟩
    have hCompact : IsCompact (K '' Set.Icc u uStar) :=
      isCompact_Icc.image_of_continuousOn (hK.mono hIncl)
    obtain ⟨upper, hUpper⟩ := hCompact.bddAbove
    let rho1 := max rho0 (3 * h ^ 2 + upper) + 1
    have hLate : rho0 ≤ rho1 := by
      dsimp [rho1]
      linarith [le_max_left rho0 (3 * h ^ 2 + upper)]
    have hBig : 3 * h ^ 2 + upper < rho1 := by
      dsimp [rho1]
      linarith [le_max_right rho0 (3 * h ^ 2 + upper)]
    obtain ⟨hRange, hEq, _⟩ := hMatched rho1 hLate
    have hSmall : velocity rho1 < u := by
      by_contra! hTooHigh
      have hVal : K (velocity rho1) ∈ K '' Set.Icc u uStar :=
        ⟨velocity rho1, ⟨hTooHigh, hRange.2⟩, rfl⟩
      have hBound := hUpper hVal
      linarith only [hBound, hEq, hBig]
    have hCont : ContinuousOn velocity (Set.Icc rho0 rho1) :=
      hVelocity.mono (fun _ hx => hx.1)
    have hBetween : u ∈ Set.Icc (velocity rho1) (velocity rho0) :=
      ⟨hSmall.le, by rw [hStart]; exact hu.2⟩
    obtain ⟨rho, hRho, hVel⟩ := intermediate_value_Icc' hLate hCont hBetween
    rw [← hVel]
    exact (hMatched rho hRho.1).2.2
  let cap := 3 * h ^ 2 + K uStar + uStar / inverseGap K h uStar
  let rho := max rho0 cap
  have hRho : rho ∈ Set.Ici rho0 := le_max_left rho0 cap
  obtain ⟨hRange, hEq, _⟩ := hMatched rho hRho
  have hBelow : rho < cap :=
    vacuum_density_cap K h uStar (velocity rho) rho hh hRange.1 hRange.2 hAll hEq
  exact (not_lt_of_ge (le_max_right rho0 cap)) hBelow

end ImaginedCosmos.Census.BraidingUniform
