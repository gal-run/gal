import SolutionBraiding
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Topology.Order.IntermediateValue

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
  sorry

/-- Differentiated current and fluid conservation give the un-divided Hubble equation. -/
theorem hubble_flow (a s h rho w : ℝ) (H m : ℝ → ℝ) (t dH : ℝ)
    (ha : 0 < a) (hh : 0 < h) (step : ConservesAt a s h rho w H m t dH) :
    (a + 3 * h * (h - H t)) * dH =
      -3 * h * (H t - h) * (a - (1 + w) * m t / 2) := by
  sorry

/-- The coefficient root can be visited by a regular solution only at a critical density. -/
theorem regular_pole_density (a s h rho w : ℝ) (H m : ℝ → ℝ) (t dH : ℝ)
    (ha : 0 < a) (hh : 0 < h) (step : ConservesAt a s h rho w H m t dH)
    (atPole : H t = hubblePole a h) :
    (1 + w) * m t = 2 * a := by
  sorry

/-- Current divided by positive dust density is constant on a regular history. -/
theorem dust_ratio_conserved (a s h rho : ℝ) (H m : ℝ → ℝ) (t₀ t₁ : ℝ)
    (ordered : t₀ ≤ t₁) (history : DustHistory a s h rho H m t₀ t₁) :
    dustRatio a s h rho H m t₀ = dustRatio a s h rho H m t₁ := by
  sorry

/-- A regular dust crossing from a high Hubble rate requires an exact initial ratio. -/
theorem dust_crossing_initial_ratio (a s h rho : ℝ) (H m : ℝ → ℝ) (t₀ t₁ : ℝ)
    (ha : 0 < a) (hh : 0 < h) (hStable : a < 3 * h ^ 2) (ordered : t₀ ≤ t₁)
    (history : DustHistory a s h rho H m t₀ t₁) (early : 2 * h ≤ H t₀)
    (late : H t₁ < hubblePole a h) :
    ∃ t ∈ Set.Icc t₀ t₁, H t = hubblePole a h ∧ m t = 2 * a ∧
      dustRatio a s h rho H m t₀ = reducedCurrent a s h rho (hubblePole a h) (2 * a) / (2 * a) := by
  sorry

end ImaginedCosmos.Census.BraidingFlow
