import SolutionBraidingFlow

/-!
# Off-shell scalar perturbations of the logarithmic braiding action

For the positive-velocity flat FLRW model `u = φ̇ > 0`, `X = u²/2` and reduced
Planck mass one, use the shift-symmetric specialization of Deffayet et al.
(arXiv:1008.0048), equations 24, 31, 35 and 36. The supplied kinetic and
spatial coefficients are `D = ∂J/∂u + 6κ²` (fixed H) and
`F = (J + 2(κ̇ + Hκ − uκ²))/u`, with `κ = X G_X` and `G_X = (dG/du)/u`.
In the scalar-metric sector, away from `Θ = H − uκ = 0`, the curvature
kinetic normalization is `u²D/Θ²` (arXiv:1712.10272, Eq. 2.22).
-/

namespace ImaginedCosmos.Census.BraidingStability

open ImaginedCosmos.Census.Braiding ImaginedCosmos.Census.BraidingFlow

noncomputable def braidingStrength (a h u : ℝ) : ℝ :=
  (u ^ 2 / 2) * (deriv (logG a h) u / u)

noncomputable def offKinetic (a s h H u : ℝ) : ℝ :=
  deriv (scalarCurrent a s h H) u + 6 * braidingStrength a h u ^ 2

noncomputable def offGradient (a s h H u du : ℝ) : ℝ :=
  (scalarCurrent a s h H u + 2 * (deriv (braidingStrength a h) u * du +
    H * braidingStrength a h u - u * braidingStrength a h u ^ 2)) / u

noncomputable def mixingFactor (a h H u : ℝ) : ℝ := H - u * braidingStrength a h u

noncomputable def curvatureKinetic (a s h H u : ℝ) : ℝ :=
  u ^ 2 * offKinetic a s h H u / mixingFactor a h H u ^ 2

noncomputable def deSitterSoundSq (a s h u : ℝ) : ℝ :=
  offGradient a s h h u 0 / offKinetic a s h h u

/-- The positive-velocity current and braiding strength have exact derivatives. -/
theorem current_and_braiding_derivatives (a s h H u : ℝ) (hh : 0 < h) (hu : 0 < u) :
    braidingStrength a h u = a / (3 * h * u) ∧
      deriv (braidingStrength a h) u = -(a / (3 * h * u ^ 2)) ∧
      deriv (scalarCurrent a s h H) u = (2 * a / u ^ 2) * (1 - H / h) := by
  sorry

/-- Direct evaluation of the supplied quadratic coefficients and the mixing factor. -/
theorem off_shell_coefficients (a s h H u du : ℝ) (hh : 0 < h) (hu : 0 < u) :
    offKinetic a s h H u = (2 * a / (3 * h ^ 2 * u ^ 2)) * (a + 3 * h * (h - H)) ∧
      offGradient a s h H u du = (2 * a / u ^ 2) *
        (-1 + 4 * H / (3 * h) - a / (9 * h ^ 2) - du / (3 * h * u)) ∧
      mixingFactor a h H u = H - a / (3 * h) := by
  sorry

/-- The Hubble coefficient root is precisely the no-ghost boundary with finite mixing. -/
theorem ghost_boundary (a s h H u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    (0 < offKinetic a s h H u ↔ H < hubblePole a h) ∧
      offKinetic a s h (hubblePole a h) u = 0 ∧
      mixingFactor a h (hubblePole a h) u = h ∧
      curvatureKinetic a s h (hubblePole a h) u = 0 := by
  sorry

/-- A high-Hubble state is a ghost for parameters with positive de Sitter gradient. -/
theorem high_hubble_ghost (a s h H u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u)
    (hStable : a < 3 * h ^ 2) (early : 2 * h ≤ H) :
    offKinetic a s h H u < 0 ∧ 0 < mixingFactor a h H u ∧ curvatureKinetic a s h H u < 0 := by
  sorry

/-- At de Sitter, positive subluminal scalar propagation has an exact parameter range. -/
theorem de_sitter_sound_window (a s h u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    deSitterSoundSq a s h u = (3 * h ^ 2 - a) / (3 * a) ∧
      ((0 < deSitterSoundSq a s h u ∧ deSitterSoundSq a s h u ≤ 1) ↔
        3 * h ^ 2 / 4 ≤ a ∧ a < 3 * h ^ 2) := by
  sorry

end ImaginedCosmos.Census.BraidingStability
