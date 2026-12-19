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


open Filter Set
open scoped Topology

private theorem strength_formula (a h u : ℝ) (hh : 0 < h) (hu : 0 < u) :
    braidingStrength a h u = a / (3 * h * u) := by
  have hSlope := (logarithmic_current a 0 h h u hh hu).2
  change deriv (logK a 0) u / u = -(2 * a) / u ^ 2 at hSlope
  have hK : deriv (logK a 0) u = -(2 * a) / u := by
    calc
      deriv (logK a 0) u = (deriv (logK a 0) u / u) * u :=
        (div_mul_cancel₀ _ hu.ne').symm
      _ = -(2 * a) / u := by
        rw [hSlope]
        field_simp [hu.ne'] <;> ring
  have hCurrent := (logarithmic_current a 0 h h u hh hu).1
  rw [div_self hh.ne', sub_self, mul_zero, scalarCurrent, hK] at hCurrent
  have hProduct : 3 * h * u * deriv (logG a h) u = 2 * a / u := by linear_combination hCurrent
  have hG : deriv (logG a h) u = 2 * a / (3 * h * u ^ 2) := by
    apply (eq_div_iff (by positivity : 3 * h * u ^ 2 ≠ 0)).2
    calc
      deriv (logG a h) u * (3 * h * u ^ 2) = (3 * h * u * deriv (logG a h) u) * u := by ring
      _ = 2 * a := by rw [hProduct, div_mul_cancel₀ _ hu.ne']
  unfold braidingStrength
  rw [hG]
  field_simp [hh.ne', hu.ne'] <;> ring

private theorem pole_factor (a h H : ℝ) (hh : 0 < h) :
    a + 3 * h * (h - H) = 3 * h * (hubblePole a h - H) := by
  unfold hubblePole
  field_simp [hh.ne'] <;> ring

/-- The positive-velocity current and braiding strength have exact derivatives. -/
theorem current_and_braiding_derivatives (a s h H u : ℝ) (hh : 0 < h) (hu : 0 < u) :
    braidingStrength a h u = a / (3 * h * u) ∧
      deriv (braidingStrength a h) u = -(a / (3 * h * u ^ 2)) ∧
      deriv (scalarCurrent a s h H) u = (2 * a / u ^ 2) * (1 - H / h) := by
  have hStrength : braidingStrength a h =ᶠ[nhds u] (fun v : ℝ => (a / (3 * h)) * v⁻¹) := by
    filter_upwards [Ioi_mem_nhds hu] with v hv
    have hvPos : 0 < v := hv
    rw [strength_formula a h v hh hvPos]
    field_simp [hh.ne', hvPos.ne']
  have hCurrent : scalarCurrent a s h H =ᶠ[nhds u]
      (fun v : ℝ => (2 * a * (H / h - 1)) * v⁻¹) := by
    filter_upwards [Ioi_mem_nhds hu] with v hv
    rw [(logarithmic_current a s h H v hh hv).1]
    simp only [div_eq_mul_inv]
    ring
  have hStrengthDeriv := HasDerivAt.congr_of_eventuallyEq
    (HasDerivAt.const_mul (a / (3 * h)) (hasDerivAt_inv hu.ne')) hStrength
  have hCurrentDeriv := HasDerivAt.congr_of_eventuallyEq
    (HasDerivAt.const_mul (2 * a * (H / h - 1)) (hasDerivAt_inv hu.ne')) hCurrent
  refine ⟨strength_formula a h u hh hu, ?_, ?_⟩
  · rw [hStrengthDeriv.deriv]
    field_simp [hh.ne', hu.ne'] <;> ring
  · rw [hCurrentDeriv.deriv]
    field_simp [hh.ne', hu.ne'] <;> ring

/-- Direct evaluation of the supplied quadratic coefficients and the mixing factor. -/
theorem off_shell_coefficients (a s h H u du : ℝ) (hh : 0 < h) (hu : 0 < u) :
    offKinetic a s h H u = (2 * a / (3 * h ^ 2 * u ^ 2)) * (a + 3 * h * (h - H)) ∧
      offGradient a s h H u du = (2 * a / u ^ 2) *
        (-1 + 4 * H / (3 * h) - a / (9 * h ^ 2) - du / (3 * h * u)) ∧
      mixingFactor a h H u = H - a / (3 * h) := by
  obtain ⟨hKappa, hKappaDeriv, hJDeriv⟩ := current_and_braiding_derivatives a s h H u hh hu
  have hJ := (logarithmic_current a s h H u hh hu).1
  refine ⟨?_, ?_, ?_⟩
  · unfold offKinetic
    rw [hJDeriv, hKappa]
    field_simp [hh.ne', hu.ne'] <;> ring
  · unfold offGradient
    rw [hJ, hKappaDeriv, hKappa]
    field_simp [hh.ne', hu.ne'] <;> ring
  · unfold mixingFactor
    rw [hKappa]
    field_simp [hh.ne', hu.ne'] <;> ring

/-- The Hubble coefficient root is precisely the no-ghost boundary with finite mixing. -/
theorem ghost_boundary (a s h H u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    (0 < offKinetic a s h H u ↔ H < hubblePole a h) ∧
      offKinetic a s h (hubblePole a h) u = 0 ∧
      mixingFactor a h (hubblePole a h) u = h ∧
      curvatureKinetic a s h (hubblePole a h) u = 0 := by
  have hD := (off_shell_coefficients a s h H u 0 hh hu).1
  have hPole := off_shell_coefficients a s h (hubblePole a h) u 0 hh hu
  have hZero : offKinetic a s h (hubblePole a h) u = 0 := by
    rw [hPole.1, pole_factor a h (hubblePole a h) hh]
    simp
  have hMix : mixingFactor a h (hubblePole a h) u = h := by
    rw [hPole.2.2]
    unfold hubblePole
    ring
  have hFactor : 0 < (2 * a) / (3 * h ^ 2 * u ^ 2) := by positivity
  refine ⟨?_, hZero, hMix, ?_⟩
  · rw [hD, pole_factor a h H hh]
    constructor
    · intro hPos
      by_contra! hNot
      have hTerm : 3 * h * (hubblePole a h - H) ≤ 0 :=
        mul_nonpos_of_nonneg_of_nonpos (by positivity) (sub_nonpos.mpr hNot)
      exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos hFactor.le hTerm)) hPos
    · intro hBefore
      exact mul_pos hFactor (mul_pos (by positivity) (sub_pos.mpr hBefore))
  · simp [curvatureKinetic, hZero]

/-- A high-Hubble state is a ghost for parameters with positive de Sitter gradient. -/
theorem high_hubble_ghost (a s h H u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u)
    (hStable : a < 3 * h ^ 2) (early : 2 * h ≤ H) :
    offKinetic a s h H u < 0 ∧ 0 < mixingFactor a h H u ∧ curvatureKinetic a s h H u < 0 := by
  have hSmall : a / (3 * h) < h := by
    apply (div_lt_iff₀ (by positivity : 0 < 3 * h)).2
    nlinarith
  have hPoleLt : hubblePole a h < H := by
    unfold hubblePole
    linarith
  obtain ⟨hD, _, hMix⟩ := off_shell_coefficients a s h H u 0 hh hu
  have hNegative : offKinetic a s h H u < 0 := by
    rw [hD, pole_factor a h H hh]
    exact mul_neg_of_pos_of_neg (by positivity)
      (mul_neg_of_pos_of_neg (by positivity) (sub_neg.mpr hPoleLt))
  have hPositiveMix : 0 < mixingFactor a h H u := by
    rw [hMix]
    linarith
  refine ⟨hNegative, hPositiveMix, ?_⟩
  unfold curvatureKinetic
  exact div_neg_of_neg_of_pos (mul_neg_of_pos_of_neg (by positivity) hNegative)
    (sq_pos_of_ne_zero hPositiveMix.ne')

/-- At de Sitter, positive subluminal scalar propagation has an exact parameter range. -/
theorem de_sitter_sound_window (a s h u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    deSitterSoundSq a s h u = (3 * h ^ 2 - a) / (3 * a) ∧
      ((0 < deSitterSoundSq a s h u ∧ deSitterSoundSq a s h u ≤ 1) ↔
        3 * h ^ 2 / 4 ≤ a ∧ a < 3 * h ^ 2) := by
  obtain ⟨hD, hF, _⟩ := off_shell_coefficients a s h h u 0 hh hu
  have hSound : deSitterSoundSq a s h u = (3 * h ^ 2 - a) / (3 * a) := by
    unfold deSitterSoundSq
    rw [hF, hD]
    simp only [zero_div, sub_zero, sub_self, mul_zero, add_zero]
    field_simp [ha.ne', hh.ne', hu.ne'] <;> ring
  have hDen : 0 < (3 : ℝ) * a := by positivity
  refine ⟨hSound, ?_⟩
  rw [hSound]
  constructor
  · rintro ⟨hPositive, hSubluminal⟩
    have hLo := (lt_div_iff₀ hDen).mp hPositive
    have hHi := (div_le_iff₀ hDen).mp hSubluminal
    constructor <;> linarith
  · rintro ⟨hLo, hHi⟩
    exact ⟨div_pos (sub_pos.mpr hHi) hDen, (div_le_iff₀ hDen).mpr (by linarith)⟩

end ImaginedCosmos.Census.BraidingStability
