import Mathlib

/-!
# Imagined Cosmos census: quintessence-type candidates, bookkeeping form

A quintessence-type candidate in slow roll today: ρ_DE = V(φ₀) with the field frozen,
modelled here as ρ(V₀, m, φ) = V₀ + ½m²φ² (V₀ = potential height, m = scalar mass,
φ = today's field value). Scope: this is the bookkeeping form only — the field-theoretic
question (what protects m ~ H₀ against matter couplings) enters as the correction δ to m,
exactly as Δ entered for the vacuum. Three questions, mirroring the ν/A1 units:
is the scale derived, is a relatively bounded correction harmless, and is an unbounded
one fatal? Quintom/k-essence/phantom variants share this bookkeeping skeleton (their
differences are kinetic, not in today's density bookkeeping).
-/

namespace ImaginedCosmos.Census.Quint

/-- Bookkeeping density of a quintessence-type candidate today. -/
noncomputable def quintDensity (V0 m φ : ℝ) : ℝ := V0 + (1 / 2) * m ^ 2 * φ ^ 2

/-- The scale is an input: every target density is realised (take m = 0, V₀ = target). -/
theorem quint_scale_input (L : ℝ) :
    ∃ V0 m φ : ℝ, quintDensity V0 m φ = L := by
  sorry

/-- A relatively bounded mass correction is harmless: if |δ| ≤ m (m ≥ 0) the density shift is at most (3/2)·m·|δ|·φ². -/
theorem quint_correction_bound (V0 m δ φ : ℝ) (hm : 0 ≤ m) (hδ : |δ| ≤ m) :
    |quintDensity V0 (m + δ) φ - quintDensity V0 m φ| ≤ (3 / 2) * m * |δ| * φ ^ 2 := by
  sorry

/-- Without a bound the correction is fatal: some field excursion makes the shift exceed any stated scale. -/
theorem quint_correction_unbounded (V0 m K : ℝ) (hm : 0 < m) :
    ∃ δ φ : ℝ, K < |quintDensity V0 (m + δ) φ - quintDensity V0 m φ| := by
  sorry

end ImaginedCosmos.Census.Quint
