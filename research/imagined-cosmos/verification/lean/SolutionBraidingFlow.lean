import SolutionBraiding
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Expansion dynamics of the logarithmic kinetic gravity braiding action

For the positive-velocity action from `SolutionBraiding`, the supplied flat
FLRW relations are `3H² = ρ + m − K + uJ`, `J′ = −3HJ`, and
`m′ = −3H(1+w)m`, where `ρ` is constant vacuum density, `m` is the density
of one separately conserved fluid and `w` is its constant pressure ratio.
These are Bernardo (arXiv:2101.00965v2), equations 46, 69 and 88 with no
tadpole. The Friedmann constraint eliminates `u`. The regularity definition
uses the resulting current as a function of the actual Hubble and density
histories. It requires finite time derivatives at each stated point.
-/

namespace ImaginedCosmos.Census.BraidingFlow

open ImaginedCosmos.Census.Braiding

noncomputable def logVelocity (a s h rho H m : ℝ) : ℝ :=
  s + (3 * H ^ 2 - rho - m) / (2 * a) - (H / h - 1)

noncomputable def reducedCurrent (a s h rho H m : ℝ) : ℝ :=
  (2 * a / h) * ((H - h) * Real.exp (-(logVelocity a s h rho H m)))

noncomputable def hubblePole (a h : ℝ) : ℝ := h + a / (3 * h)

def ConservesAt (a s h rho w : ℝ) (H m : ℝ → ℝ) (t dH : ℝ) : Prop :=
  0 < H t ∧ HasDerivAt H dH t ∧
    HasDerivAt m (-3 * H t * (1 + w) * m t) t ∧
    HasDerivAt (fun x => reducedCurrent a s h rho (H x) (m x))
      (-3 * H t * reducedCurrent a s h rho (H t) (m t)) t

noncomputable def dustRatio (a s h rho : ℝ) (H m : ℝ → ℝ) (t : ℝ) : ℝ :=
  reducedCurrent a s h rho (H t) (m t) / m t

def DustHistory (a s h rho : ℝ) (H m : ℝ → ℝ) (t₀ t₁ : ℝ) : Prop :=
  ∀ t ∈ Set.Icc t₀ t₁, 0 < m t ∧ ∃ dH, ConservesAt a s h rho 0 H m t dH

/-- The actual action and Friedmann constraint fix the positive velocity and current. -/
theorem friedmann_elimination (a s h rho H m u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    (3 * H ^ 2 = rho + m - logK a s u + u * scalarCurrent a s h H u) ↔
      u = Real.exp (logVelocity a s h rho H m) ∧
      scalarCurrent a s h H u = reducedCurrent a s h rho H m := by
  have hJ := (logarithmic_current a s h H u hh hu).1
  have hUJ : u * scalarCurrent a s h H u = 2 * a * (H / h - 1) := by
    rw [hJ]
    field_simp [hu.ne', hh.ne'] <;> ring
  have hDen : (2 : ℝ) * a ≠ 0 := mul_ne_zero (by norm_num) ha.ne'
  constructor
  · intro hF
    rw [logK, hUJ] at hF
    have hDiv : (3 * H ^ 2 - rho - m) / (2 * a) = Real.log u - s + (H / h - 1) := by
      apply (div_eq_iff hDen).2
      nlinarith
    have hLog : Real.log u = logVelocity a s h rho H m := by
      unfold logVelocity
      rw [hDiv]
      ring
    have hU : u = Real.exp (logVelocity a s h rho H m) :=
      (Real.exp_log hu).symm.trans (congrArg Real.exp hLog)
    refine ⟨hU, ?_⟩
    rw [hJ, hU, reducedCurrent, Real.exp_neg]
    field_simp [hh.ne', (Real.exp_pos (logVelocity a s h rho H m)).ne'] <;> ring
  · rintro ⟨hU, _⟩
    have hLog : Real.log u = logVelocity a s h rho H m := by rw [hU, Real.log_exp]
    unfold logVelocity at hLog
    have hDiv : (3 * H ^ 2 - rho - m) / (2 * a) = Real.log u - s + (H / h - 1) := by
      linarith
    have hMul := (div_eq_iff hDen).1 hDiv
    rw [logK, hUJ]
    nlinarith

/-- Differentiated current and fluid conservation give the un-divided Hubble equation. -/
theorem hubble_flow (a s h rho w : ℝ) (H m : ℝ → ℝ) (t dH : ℝ)
    (ha : 0 < a) (hh : 0 < h) (step : ConservesAt a s h rho w H m t dH) :
    (a + 3 * h * (h - H t)) * dH =
      -3 * h * (H t - h) * (a - (1 + w) * m t / 2) := by
  obtain ⟨hHpos, hHd, hMd, hJd⟩ := step
  let dM := -3 * H t * (1 + w) * m t
  let dL := (3 * (2 * H t * dH) - dM) / (2 * a) - dH / h
  have hSq : HasDerivAt (fun x => H x ^ 2) (2 * H t * dH) t := by
    have hRaw := HasDerivAt.pow hHd 2
    change HasDerivAt (fun x => H x ^ 2) (((2 : ℕ) : ℝ) * (H t) ^ (2 - 1 : ℕ) * dH) t at hRaw
    simpa using hRaw
  have hLog : HasDerivAt (fun x => logVelocity a s h rho (H x) (m x)) dL t := by
    have hNum := HasDerivAt.sub (HasDerivAt.sub_const rho (HasDerivAt.const_mul 3 hSq)) hMd
    have hFirst := HasDerivAt.div_const hNum (2 * a)
    have hSecond := HasDerivAt.sub_const 1 (HasDerivAt.div_const hHd h)
    exact HasDerivAt.sub (HasDerivAt.const_add s hFirst) hSecond
  let e := Real.exp (-(logVelocity a s h rho (H t) (m t)))
  have hExp : HasDerivAt (fun x => Real.exp (-(logVelocity a s h rho (H x) (m x)))) (e * -dL) t :=
    HasDerivAt.comp t (Real.hasDerivAt_exp _) (HasDerivAt.neg hLog)
  have hActual : HasDerivAt (fun x => reducedCurrent a s h rho (H x) (m x))
      ((2 * a / h) * (dH * e + (H t - h) * (e * -dL))) t :=
    HasDerivAt.const_mul (2 * a / h) (HasDerivAt.mul (HasDerivAt.sub_const h hHd) hExp)
  have hEq := HasDerivAt.unique hActual hJd
  change (2 * a / h) * (dH * e + (H t - h) * (e * -dL)) =
    -3 * H t * ((2 * a / h) * ((H t - h) * e)) at hEq
  have hProduct : (dH + (H t - h) * (3 * H t - dL)) * ((2 * a / h) * e) = 0 := by
    linear_combination hEq
  have hNonzero : (2 * a / h) * e ≠ 0 := by
    exact mul_ne_zero (div_ne_zero (mul_ne_zero (by norm_num) ha.ne') hh.ne') (Real.exp_pos _).ne'
  have hZero := (mul_eq_zero.mp hProduct).resolve_right hNonzero
  have hFactorized : ((a + 3 * h * (h - H t)) * dH +
      3 * h * (H t - h) * (a - (1 + w) * m t / 2)) * (2 * H t / h) = 0 := by
    calc
      _ = (dH + (H t - h) * (3 * H t - dL)) * (2 * a) := by
        dsimp only [dL, dM]
        field_simp [ha.ne', hh.ne'] <;> ring
      _ = 0 := by rw [hZero, zero_mul]
  have hResult := (mul_eq_zero.mp hFactorized).resolve_right
    (div_ne_zero (mul_ne_zero (by norm_num) hHpos.ne') hh.ne')
  linear_combination hResult

/-- The coefficient root can be visited by a regular solution only at a critical density. -/
theorem regular_pole_density (a s h rho w : ℝ) (H m : ℝ → ℝ) (t dH : ℝ)
    (ha : 0 < a) (hh : 0 < h) (step : ConservesAt a s h rho w H m t dH)
    (atPole : H t = hubblePole a h) :
    (1 + w) * m t = 2 * a := by
  have hOffset : H t - h = a / (3 * h) := by
    rw [atPole, hubblePole]
    ring
  have hOffsetPos : 0 < H t - h := by
    rw [hOffset]
    exact div_pos ha (by positivity)
  have hCoeff : a + 3 * h * (h - H t) = 0 := by
    rw [atPole, hubblePole]
    field_simp [hh.ne'] <;> ring
  have hFlow := hubble_flow a s h rho w H m t dH ha hh step
  rw [hCoeff, zero_mul] at hFlow
  have hFirst : -3 * h * (H t - h) ≠ 0 :=
    (mul_neg_of_neg_of_pos (by linarith : -3 * h < 0) hOffsetPos).ne
  have hDensity := (mul_eq_zero.mp hFlow.symm).resolve_left hFirst
  linarith

/-- Current divided by positive dust density is constant on a regular history. -/
theorem dust_ratio_conserved (a s h rho : ℝ) (H m : ℝ → ℝ) (t₀ t₁ : ℝ)
    (ordered : t₀ ≤ t₁) (history : DustHistory a s h rho H m t₀ t₁) :
    dustRatio a s h rho H m t₀ = dustRatio a s h rho H m t₁ := by
  have hDerivative (t : ℝ) (ht : t ∈ Set.Icc t₀ t₁) :
      HasDerivAt (dustRatio a s h rho H m) 0 t := by
    obtain ⟨hm, dH, _, _, hMd, hJd⟩ := history t ht
    have hDust : HasDerivAt m (-3 * H t * m t) t := by simpa using hMd
    have hRaw := HasDerivAt.div hJd hDust hm.ne'
    change HasDerivAt (dustRatio a s h rho H m)
      (((-3 * H t * reducedCurrent a s h rho (H t) (m t)) * m t -
        reducedCurrent a s h rho (H t) (m t) * (-3 * H t * m t)) / m t ^ 2) t at hRaw
    convert hRaw using 1 <;> ring
  rcases lt_or_eq_of_le ordered with hStrict | hEqual
  · have hCont : ContinuousOn (dustRatio a s h rho H m) (Set.Icc t₀ t₁) :=
      fun t ht => (hDerivative t ht).continuousAt.continuousWithinAt
    have hDiff : DifferentiableOn ℝ (dustRatio a s h rho H m) (Set.Ioo t₀ t₁) :=
      fun t ht => (hDerivative t ⟨ht.1.le, ht.2.le⟩).differentiableAt.differentiableWithinAt
    obtain ⟨t, ht, hSlope⟩ := exists_deriv_eq_slope (dustRatio a s h rho H m) hStrict hCont hDiff
    rw [(hDerivative t ⟨ht.1.le, ht.2.le⟩).deriv] at hSlope
    have hNum : dustRatio a s h rho H m t₁ - dustRatio a s h rho H m t₀ = 0 := by
      by_contra hNonzero
      exact (div_ne_zero hNonzero (sub_ne_zero.mpr hStrict.ne')) hSlope.symm
    linarith
  · rw [hEqual]

/-- A regular dust crossing from a high Hubble rate requires an exact initial ratio. -/
theorem dust_crossing_initial_ratio (a s h rho : ℝ) (H m : ℝ → ℝ) (t₀ t₁ : ℝ)
    (ha : 0 < a) (hh : 0 < h) (hStable : a < 3 * h ^ 2) (ordered : t₀ ≤ t₁)
    (history : DustHistory a s h rho H m t₀ t₁) (early : 2 * h ≤ H t₀)
    (late : H t₁ < hubblePole a h) :
    ∃ t ∈ Set.Icc t₀ t₁, H t = hubblePole a h ∧ m t = 2 * a ∧
      dustRatio a s h rho H m t₀ = reducedCurrent a s h rho (hubblePole a h) (2 * a) / (2 * a) := by
  have hCont : ContinuousOn H (Set.Icc t₀ t₁) := by
    intro t ht
    obtain ⟨_, dH, _, hHd, _, _⟩ := history t ht
    exact hHd.continuousAt.continuousWithinAt
  have hSmall : a / (3 * h) < h := by
    apply (div_lt_iff₀ (by positivity : 0 < 3 * h)).2
    nlinarith
  have hBound : hubblePole a h < 2 * h := by
    unfold hubblePole
    linarith
  have between : hubblePole a h ∈ Set.Icc (H t₁) (H t₀) := ⟨late.le, hBound.le.trans early⟩
  obtain ⟨t, ht, hH⟩ := (intermediate_value_Icc' ordered hCont) between
  obtain ⟨_, dH, step⟩ := history t ht
  have hm : m t = 2 * a := by simpa using regular_pole_density a s h rho 0 H m t dH ha hh step hH
  have hSub : DustHistory a s h rho H m t₀ t :=
    fun x hx => history x ⟨hx.1, hx.2.trans ht.2⟩
  refine ⟨t, ht, hH, hm, ?_⟩
  rw [dust_ratio_conserved a s h rho H m t₀ t ht.1 hSub]
  unfold dustRatio
  rw [hH, hm]

end ImaginedCosmos.Census.BraidingFlow
