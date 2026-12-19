import Mathlib

namespace ImaginedCosmos.Census.Relax

noncomputable def relaxGeom (L0 ε : ℝ) (n : ℕ) : ℝ := L0 * (1 - ε) ^ n

theorem relax_decay (L0 ε : ℝ) (hL0 : 0 < L0) (hε0 : 0 < ε) (hε1 : ε < 1) (n : ℕ) :
    0 < relaxGeom L0 ε n ∧ relaxGeom L0 ε (n + 1) < relaxGeom L0 ε n := by
  have hpos : 0 < relaxGeom L0 ε n :=
    mul_pos hL0 (pow_pos (by linarith) n)
  constructor
  · exact hpos
  · have hstep : relaxGeom L0 ε (n + 1) = relaxGeom L0 ε n * (1 - ε) := by
      unfold relaxGeom
      rw [pow_succ]
      ring
    rw [hstep]
    calc relaxGeom L0 ε n * (1 - ε) < relaxGeom L0 ε n * 1 :=
          mul_lt_mul_of_pos_left (by linarith) hpos
      _ = relaxGeom L0 ε n := mul_one _

theorem relax_small (L0 ε : ℝ) (hL0 : 0 < L0) (hε0 : 0 < ε) (hε1 : ε < 1) :
    ∀ target : ℝ, 0 < target → ∃ n : ℕ, relaxGeom L0 ε n < target := by
  intro target ht
  have hlim : Filter.Tendsto (fun n : ℕ => (1 - ε) ^ n) Filter.atTop (nhds 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one (by linarith) (by linarith)
  have hev : ∀ᶠ n : ℕ in Filter.atTop, (1 - ε) ^ n < target / L0 :=
    hlim.eventually (eventually_lt_nhds (div_pos ht hL0))
  obtain ⟨n, hn⟩ := hev.exists
  refine ⟨n, ?_⟩
  unfold relaxGeom
  have h2 : L0 * (1 - ε) ^ n < L0 * (target / L0) :=
    mul_lt_mul_of_pos_left hn hL0
  rwa [mul_div_cancel₀ target (ne_of_gt hL0)] at h2

theorem relax_scale_free (L0 target : ℝ) (ht0 : 0 < target) (htL : target < L0) :
    ∃ ε : ℝ, ∃ n : ℕ, 0 < ε ∧ ε < 1 ∧ relaxGeom L0 ε n = target := by
  have hL0 : 0 < L0 := lt_trans ht0 htL
  refine ⟨1 - target / L0, 1, by
    rw [sub_pos]
    exact (div_lt_one hL0).mpr htL, by
    have : target / L0 > 0 := div_pos ht0 hL0
    linarith, ?_⟩
  unfold relaxGeom
  have h1 : (1:ℝ) - (1 - target / L0) = target / L0 := by ring
  rw [h1]
  field_simp [ne_of_gt hL0]

theorem relax_never_zero (L0 ε : ℝ) (hL0 : 0 < L0) (hε0 : 0 < ε) (hε1 : ε < 1) (n : ℕ) :
    relaxGeom L0 ε n ≠ 0 :=
  ne_of_gt (mul_pos hL0 (pow_pos (by linarith) n))

end ImaginedCosmos.Census.Relax
