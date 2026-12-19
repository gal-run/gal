import Mathlib

namespace ImaginedCosmos.Census.QT

def Eobs : ℝ := 2.24

noncomputable def remnant (C K Epl : ℝ) : ℝ := C * K ^ 3 / Epl ^ 2

noncomputable def gravDensity (C K Epl bare sSM sQ : ℝ) : ℝ :=
  remnant C K Epl + bare + sSM + sQ

def friedmannRHS (κ Λ ρ : ℝ) : ℝ := κ * ρ + Λ

theorem remnant_ratio (C K Epl C' K' Epl' : ℝ)
    (hC : 0 < C) (hK : 0 < K) (hE : 0 < Epl)
    (hC' : 0 < C') (hK' : 0 < K') (hE' : 0 < Epl') :
    remnant C' K' Epl' / remnant C K Epl
      = (C' / C) * (K' / K) ^ 3 * (Epl / Epl') ^ 2 := by
  unfold remnant
  field_simp [ne_of_gt hC, ne_of_gt hK, ne_of_gt hE, ne_of_gt hC', ne_of_gt hK', ne_of_gt hE']

theorem remnant_K_free (C Epl : ℝ) (hC : 0 < C) (hE : 0 < Epl) :
    ∀ rho : ℝ, 0 < rho → ∃ K : ℝ, 0 < K ∧ remnant C K Epl = rho := by
  intro rho hrho
  have hy : 0 < rho * Epl ^ 2 / C := div_pos (mul_pos hrho (pow_pos hE 2)) hC
  refine ⟨(rho * Epl ^ 2 / C) ^ ((1:ℝ)/3), Real.rpow_pos_of_pos hy _, ?_⟩
  unfold remnant
  have h3 : ((rho * Epl ^ 2 / C) ^ ((1:ℝ)/3)) ^ 3 = rho * Epl ^ 2 / C := by
    rw [← Real.rpow_natCast ((rho * Epl ^ 2 / C) ^ ((1:ℝ)/3)) 3,
      ← Real.rpow_mul (le_of_lt hy)]
    norm_num
  rw [h3]
  field_simp [ne_of_gt hC, ne_of_gt (pow_pos hE 2)]

theorem remnant_C_free (K Epl : ℝ) (hK : 0 < K) (hE : 0 < Epl) :
    ∀ rho : ℝ, 0 < rho → ∃ C : ℝ, 0 < C ∧ remnant C K Epl = rho := by
  intro rho hrho
  refine ⟨rho * Epl ^ 2 / K ^ 3, by positivity, ?_⟩
  unfold remnant
  field_simp [ne_of_gt (pow_pos hK 3), ne_of_gt (pow_pos hE 2)]

theorem remnant_fixed_predicts (C K Epl : ℝ)
    (hC : 0 < C) (hK : 0 < K) (hE : 0 < Epl)
    (h : remnant C K Epl = Eobs ^ 4) :
    C = Eobs ^ 4 * Epl ^ 2 / K ^ 3 := by
  have hK3 : (0:ℝ) < K ^ 3 := pow_pos hK 3
  have hE2 : (0:ℝ) < Epl ^ 2 := pow_pos hE 2
  unfold remnant at h
  rw [eq_div_iff (ne_of_gt hK3)]
  field_simp [ne_of_gt hE2] at h
  linarith [h]

theorem gravDensity_comp_free (C K Epl bare sSM : ℝ) :
    ∀ rho : ℝ, ∃ sQ : ℝ, gravDensity C K Epl bare sSM sQ = rho := by
  intro rho
  exact ⟨rho - remnant C K Epl - bare - sSM, by unfold gravDensity; ring⟩

theorem qt_a1_reapplies (C K Epl sQ Δ : ℝ) (κ τ : ℝ)
    (hκ : 0 < κ) (hΔ : 2 * τ < |κ * Δ|) :
    ∀ bare : ℝ, |gravDensity C K Epl bare (κ * Δ) sQ| ≤ τ →
      bare ∈ Set.Icc (-(remnant C K Epl) - κ * Δ - sQ - τ)
                     (-(remnant C K Epl) - κ * Δ - sQ + τ) := by
  intro bare hb
  have hb2 : |remnant C K Epl + bare + κ * Δ + sQ| ≤ τ := hb
  obtain ⟨h1, h2⟩ := abs_le.mp hb2
  rw [Set.mem_Icc]
  constructor <;> linarith

theorem qt_decouple_bound (C K Epl bare τ : ℝ) (sSM sQ : ℝ)
    (herr : |bare + sSM + sQ| ≤ τ - |remnant C K Epl - Eobs ^ 4|) :
    |gravDensity C K Epl bare sSM sQ - Eobs ^ 4| ≤ τ := by
  have h1 : gravDensity C K Epl bare sSM sQ - Eobs ^ 4
      = (remnant C K Epl - Eobs ^ 4) + (bare + sSM + sQ) := by
    unfold gravDensity; ring
  rw [h1]
  have habs := abs_add_le (remnant C K Epl - Eobs ^ 4) (bare + sSM + sQ)
  linarith [habs, herr]

theorem qt_lcdm_degenerate (C K Epl : ℝ)
    (h : remnant C K Epl = Eobs ^ 4) :
    ∀ κ ρm : ℝ, friedmannRHS κ (remnant C K Epl) ρm
      = friedmannRHS κ (Eobs ^ 4) ρm := by
  intro κ ρm
  rw [h]

end ImaginedCosmos.Census.QT
