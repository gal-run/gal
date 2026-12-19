import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
namespace ImaginedCosmos.Census.ElectroweakAxion

open Set
open scoped BigOperators

noncomputable def amplitude (c ε m M u : ℝ) : ℝ :=
  c * ε^10 * m^3 * M * Real.exp (-2 * Real.pi * u)

noncomputable def amplitudeWithThresholds {ι : Type*} (indices : Finset ι)
    (r q z : ι → ℝ) (c ε m M u : ℝ) : ℝ :=
  amplitude c ε m M (u + (∑ i ∈ indices, q i * Real.log (r i)) / (2 * Real.pi)) *
    ∏ i ∈ indices, (r i) ^ (z i)

noncomputable def potential (B A f φ : ℝ) : ℝ :=
  B + A * (1 - Real.cos (φ / f))

noncomputable def growingExponent (H μ : ℝ) : ℝ :=
  (Real.sqrt (9 * H^2 + 4 * μ) - 3 * H) / 2

theorem threshold_residual {ι : Type*} (indices : Finset ι) (r q z : ι → ℝ)
    (c ε m M u : ℝ) (hr : ∀ i ∈ indices, 0 < r i) :
    amplitudeWithThresholds indices r q z c ε m M u =
      amplitude c ε m M u * Real.exp (∑ i ∈ indices, (z i - q i) * Real.log (r i)) := by
  sorry

theorem matched_thresholds_cancel {ι : Type*} (indices : Finset ι) (r q : ι → ℝ)
    (c ε m M u : ℝ) (hr : ∀ i ∈ indices, 0 < r i) :
    amplitudeWithThresholds indices r q q c ε m M u = amplitude c ε m M u := by
  sorry

theorem threshold_residual_bound {ι : Type*} (indices : Finset ι) (r q z : ι → ℝ)
    (η : ℝ) (hη : ∀ i ∈ indices, |z i - q i| ≤ η) :
    |∑ i ∈ indices, (z i-q i) * Real.log (r i)| ≤
      η * ∑ i ∈ indices, |Real.log (r i)| := by
  sorry

theorem amplitude_log_sensitivity (c₁ ε₁ m₁ M₁ u₁ c₂ ε₂ m₂ M₂ u₂ : ℝ)
    (hc₁ : 0 < c₁) (hε₁ : 0 < ε₁) (hm₁ : 0 < m₁) (hM₁ : 0 < M₁)
    (hc₂ : 0 < c₂) (hε₂ : 0 < ε₂) (hm₂ : 0 < m₂) (hM₂ : 0 < M₂) :
    Real.log (amplitude c₂ ε₂ m₂ M₂ u₂ / amplitude c₁ ε₁ m₁ M₁ u₁) =
      Real.log (c₂/c₁) + 10*Real.log (ε₂/ε₁) + 3*Real.log (m₂/m₁) +
        Real.log (M₂/M₁) - 2*Real.pi*(u₂-u₁) := by
  sorry

theorem matching_coefficient_unique (ε m M u f φ target : ℝ)
    (hε : 0 < ε) (hm : 0 < m) (hM : 0 < M) (hφ : 0 < 1 - Real.cos (φ/f))
    (htarget : 0 < target) : ∃! c : ℝ, 0 < c ∧ potential 0 (amplitude c ε m M u) f φ = target := by
  sorry

theorem cosine_phase_range (B A f target : ℝ) (hA : 0 < A) (hf : 0 < f) :
    (∃ φ ∈ Icc 0 (Real.pi*f), potential B A f φ = target) ↔ B≤target ∧ target≤B+2*A := by
  sorry

theorem potential_derivatives (B A f φ : ℝ) (hf : f ≠ 0) :
    HasDerivAt (potential B A f) (A/f*Real.sin (φ/f)) φ ∧
    HasDerivAt (deriv (potential B A f)) (A/f^2*Real.cos (φ/f)) φ := by
  sorry

theorem stationary_nonnegative_curvature_density (B A f φ : ℝ) (hA : 0 < A) (hf : 0 < f)
    (hStationary : deriv (potential B A f) φ = 0)
    (hCurvature : 0 ≤ deriv (deriv (potential B A f)) φ) :
    potential B A f φ = B ∧ deriv (deriv (potential B A f)) φ = A/f^2 := by
  sorry

theorem additive_vacuum_response (B Δ A f φ : ℝ) (hf : f ≠ 0) :
    potential (B+Δ) A f φ = potential B A f φ + Δ ∧
    deriv (potential (B+Δ) A f) φ = deriv (potential B A f) φ ∧
    deriv (deriv (potential (B+Δ) A f)) φ = deriv (deriv (potential B A f)) φ := by
  sorry

theorem friedmann_vacuum_response (B Δ A f φ M H Hshift : ℝ) (hf : f ≠ 0)
    (hInitial : 3*M^2*H^2 = potential B A f φ)
    (hShifted : 3*M^2*Hshift^2 = potential (B+Δ) A f φ) :
    3*M^2*(Hshift^2-H^2) = Δ := by
  sorry

theorem hilltop_stationarity_and_curvature (B A f : ℝ) (hf : f ≠ 0) :
    potential B A f (Real.pi*f) = B+2*A ∧
    deriv (potential B A f) (Real.pi*f) = 0 ∧
    deriv (deriv (potential B A f)) (Real.pi*f) = -(A/f^2) := by
  sorry

theorem growing_exponent_positive_root (H μ : ℝ) (hH : 0 ≤ H) (hμ : 0 < μ) :
    0 < growingExponent H μ ∧
    (growingExponent H μ)^2 + 3*H*growingExponent H μ = μ := by
  sorry

theorem hilltop_growing_mode (H A f : ℝ) (hH : 0 ≤ H) (hA : 0 < A) (hf : 0 < f) :
    let rate := growingExponent H (A/f^2)
    let δ := fun t : ℝ => Real.exp (rate*t)
    0 < rate ∧ ∀ t, deriv (deriv δ) t + 3*H*deriv δ t = A/f^2*δ t := by
  sorry

theorem stable_stationary_de_sitter_requires_positive_offset (B A f M : ℝ)
    (hA : 0 < A) (hf : 0 < f) (hM : 0 < M) :
    (∃ φ H : ℝ, 0 < H ∧ deriv (potential B A f) φ = 0 ∧
      0 ≤ deriv (deriv (potential B A f)) φ ∧ 3*M^2*H^2 = potential B A f φ) ↔ 0 < B := by
  sorry

theorem zero_offset_hilltop_growth_ratio (H A f M : ℝ) (hH : 0 < H) (hf : 0 < f)
    (hFriedmann : 3*M^2*H^2 = 2*A) :
    growingExponent H (A/f^2)/H = (Real.sqrt (9+6*(M/f)^2)-3)/2 := by
  sorry

theorem hilltop_growth_under_decay_constant_bound (H A f M S : ℝ)
    (hH : 0 < H) (hf : 0 < f) (hS : 0 ≤ S) (hfS : f*S ≤ M)
    (hFriedmann : 3*M^2*H^2 = 2*A) :
    (Real.sqrt (9+6*S^2)-3)/2 ≤ growingExponent H (A/f^2)/H := by
  sorry

theorem growing_mode_initial_displacement (δ₀ R t rate : ℝ)
    (hWindow : |δ₀ * Real.exp (rate*t)| ≤ R) :
    |δ₀| ≤ R * Real.exp (-(rate*t)) := by
  sorry

end ImaginedCosmos.Census.ElectroweakAxion
