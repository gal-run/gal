import SolutionBraidingThreshold
import Mathlib.Topology.MetricSpace.Pseudo.Defs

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
  sorry

theorem unique_phase_root (e x : ℝ) (he : 0 < e) (he1 : e < 1) (hx : x ∈ Set.Icc 0 e) :
    ∃ z ∈ Set.Icc (-Real.log (1 + e - x)) 0,
      phaseConstraint e x z = 0 ∧
      ∀ w ∈ Set.Icc (-Real.log (1 + e)) 0, phaseConstraint e x w = 0 → w = z := by
  sorry

theorem continuous_phase_branch (e : ℝ) (he : 0 < e) (he1 : e < 1) :
    ∃ z : ℝ → ℝ,
      (∀ x ∈ Set.Icc 0 e, z x ∈ Set.Icc (-Real.log (1 + e - x)) 0 ∧
        phaseConstraint e x (z x) = 0) ∧
      ContinuousOn z (Set.Icc 0 e) ∧ z 0 = 0 ∧ z e = 0 := by
  sorry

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
  sorry

theorem phase_scalar_coefficients (h e x z u : ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hx : x ∈ Set.Icc 0 e) (hz : z ∈ Set.Icc (-Real.log (1 + e - x)) 0) (hu : 0 < u) :
    let H := h * (1 + x)
    let a := alpha h (h * (1 + e))
    0 < offKinetic a 0 h H u ∧
      0 < offGradient a 0 h H u (u * logVelocityRate h e x z) ∧
      0 < mixingFactor a h H u := by
  sorry

theorem phase_matter_fraction (h e x z : ℝ) (hh : 0 < h) (he1 : e < 1)
    (hx : x ∈ Set.Icc 0 e) (hz : z ∈ Set.Icc (-Real.log (1 + e - x)) 0) :
    0 ≤ phaseMatter h x z / (3 * (h * (1 + x)) ^ 2) ∧
      phaseMatter h x z / (3 * (h * (1 + x)) ^ 2) < 1 / 3 := by
  sorry

end ImaginedCosmos.Census.BraidingPhase
