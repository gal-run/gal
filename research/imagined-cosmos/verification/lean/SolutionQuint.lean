import Mathlib

namespace ImaginedCosmos.Census.Quint

noncomputable def quintDensity (V0 m φ : ℝ) : ℝ := V0 + (1 / 2) * m ^ 2 * φ ^ 2

theorem quint_scale_input (L : ℝ) :
    ∃ V0 m φ : ℝ, quintDensity V0 m φ = L := by
  exact ⟨L, 0, 0, by unfold quintDensity; ring⟩

theorem quint_correction_bound (V0 m δ φ : ℝ) (hm : 0 ≤ m) (hδ : |δ| ≤ m) :
    |quintDensity V0 (m + δ) φ - quintDensity V0 m φ| ≤ (3 / 2) * m * |δ| * φ ^ 2 := by
  unfold quintDensity
  have h1 : (V0 + (1 / 2) * (m + δ) ^ 2 * φ ^ 2) - (V0 + (1 / 2) * m ^ 2 * φ ^ 2)
      = (1 / 2) * (2 * m * δ + δ ^ 2) * φ ^ 2 := by ring
  have h2 : |(1 / 2 : ℝ)| = 1 / 2 := by norm_num
  rw [h1, abs_mul, abs_mul, h2]
  have h3 : |2 * m * δ + δ ^ 2| ≤ 3 * m * |δ| := by
    calc |2 * m * δ + δ ^ 2| ≤ |2 * m * δ| + |δ ^ 2| := abs_add_le _ _
      _ = 2 * m * |δ| + |δ| * |δ| := by
          rw [abs_mul, abs_mul, abs_of_nonneg hm, abs_pow, pow_two]
          norm_num
      _ ≤ 2 * m * |δ| + m * |δ| :=
          by have hh := mul_le_mul_of_nonneg_right hδ (abs_nonneg δ); linarith [hh]
      _ = 3 * m * |δ| := by ring
  calc (1 / 2) * |2 * m * δ + δ ^ 2| * |φ ^ 2|
      ≤ (1 / 2) * (3 * m * |δ|) * |φ ^ 2| := by
        apply mul_le_mul_of_nonneg_right _ (abs_nonneg _)
        exact mul_le_mul_of_nonneg_left h3 (by norm_num)
    _ = (3 / 2) * m * |δ| * φ ^ 2 := by rw [abs_of_nonneg (sq_nonneg φ)]; ring

theorem quint_correction_unbounded (V0 m K : ℝ) (hm : 0 < m) :
    ∃ δ φ : ℝ, K < |quintDensity V0 (m + δ) φ - quintDensity V0 m φ| := by
  refine ⟨m, Real.sqrt ((|K| + 1) * 2 / (3 * m ^ 2)), ?_⟩
  unfold quintDensity
  have hm2 : (0:ℝ) < 3 * m ^ 2 := by positivity
  have hsq : (Real.sqrt ((|K| + 1) * 2 / (3 * m ^ 2))) ^ 2 = (|K| + 1) * 2 / (3 * m ^ 2) :=
    Real.sq_sqrt (div_nonneg (by positivity) (le_of_lt hm2))
  have hm' : (m : ℝ) ≠ 0 := ne_of_gt hm
  have hval : (V0 + (1 / 2) * (m + m) ^ 2 * (Real.sqrt ((|K| + 1) * 2 / (3 * m ^ 2))) ^ 2)
      - (V0 + (1 / 2) * m ^ 2 * (Real.sqrt ((|K| + 1) * 2 / (3 * m ^ 2))) ^ 2) = |K| + 1 := by
    rw [hsq]
    field_simp
    ring
  rw [hval, abs_of_nonneg (by have hnn := abs_nonneg K; linarith : (0:ℝ) ≤ |K| + 1)]
  exact lt_of_le_of_lt (le_abs_self K) (lt_add_one _)

end ImaginedCosmos.Census.Quint
