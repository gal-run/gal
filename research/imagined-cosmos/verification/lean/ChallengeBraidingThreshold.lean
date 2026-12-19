import SolutionBraidingStability
import SolutionBraidingUniform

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

theorem logarithmic_derivatives_and_kinetic (a s h H u : ℝ)
    (hh : 0 < h) (hu : 0 < u) :
    HasDerivAt (logK a s) (-(2 * a) / u) u ∧
      HasDerivAt (deriv (logK a s)) ((2 * a) / u ^ 2) u ∧
      kinetic (logK a s) h H u = offKinetic a s h H u := by
  sorry

theorem matched_friedmann_states (h H rho : ℝ) (hh : 0 < h) (hAbove : h < H) :
    0 < matter h H ∧ vacuumBranch (alpha h H) 0 h rho h (velocity h H rho) ∧
      3 * H ^ 2 = rho + matter h H - logK (alpha h H) 0 (velocity h H rho) +
        velocity h H rho * scalarCurrent (alpha h H) 0 h H (velocity h H rho) := by
  sorry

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
  sorry

theorem matched_quadratic_stability (h H u : ℝ) (hh : 0 < h)
    (hAbove : h < H) (hBelow : H < 2 * h) (hu : 0 < u) :
    let a := alpha h H
    0 < offKinetic a 0 h H u ∧ 0 < offGradient a 0 h H u (velocityRate h H u) ∧
      mixingFactor a h H u = H / 2 ∧ 0 < offKinetic a 0 h h u ∧
      0 < deSitterSoundSq a 0 h u ∧ deSitterSoundSq a 0 h u ≤ 1 := by
  sorry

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
  sorry

end ImaginedCosmos.Census.BraidingThreshold
