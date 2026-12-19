import Mathlib.Analysis.Complex.Basic
namespace ImaginedCosmos.Census.GftDufloSimplicity

noncomputable def p2 (t : ℝ) : ℝ :=
  1693027707139 * t ^ 2 + 3658037485824 * t + 1693027707139

noncomputable def p4 (t : ℝ) : ℝ :=
  1283478573830282476265537045 * t ^ 4 + 1232090471331257795746572032 * t ^ 3 - 814018617298671686587253718 * t ^ 2 + 1232090471331257795746572032 * t + 1283478573830282476265537045

noncomputable def p6 (t : ℝ) : ℝ :=
  12461312658340700879565072903278027 * t ^ 6 - 37149246067215296273803218160253184 * t ^ 5 + 82600974451423369969874582868481057 * t ^ 4 - 99652555424428500374465043698299392 * t ^ 3 + 82600974451423369969874582868481057 * t ^ 2 - 37149246067215296273803218160253184 * t + 12461312658340700879565072903278027

def volumeLabel (i : Fin 3) : ℝ := if i = 0 then -1 else if i = 1 then 0 else 1

theorem four_face_closed_reduction (h c T symCross : ℝ)
    (hclosure : c ^ 2 = T + 2 * symCross) :
    4 * (h ^ 2 * (c ^ 2 / 2 - T / 3) + h ^ 4 * c / 12 + h ^ 6 / 288)
       - 2 * (h ^ 2 * T + h ^ 2 * (-4 * c ^ 2 - 4 * symCross) / 12 - h ^ 4 * c / 36) =
    h ^ 2 * (3 * c ^ 2 - 11 * T / 3) + 7 * h ^ 4 * c / 18 + h ^ 6 / 72 := by
  sorry

theorem spin_one_full_closed_volume_value :
    3 * (2 : ℝ) ^ 2 - 11 * 8 / 3 + 7 * 2 / 18 + 1 / 72 = -397 / 24 := by
  sorry

theorem chiral_zero_volume_square_negative (a b : ℝ) (hab : a ≠ 0 ∨ b ≠ 0) :
    (-397 / 24 : ℝ) * (a ^ 2 + b ^ 2) < 0 := by
  sorry

theorem half_beta_simplicity_channels :
    ((16 / 3 : ℚ) + 2 * (-16 / 15)) / 3 = 16 / 15 ∧
    ((-208 / 105 : ℚ) + 2 * (-16 / 15)) / 3 = -48 / 35 ∧
    ((-16 / 9 : ℚ) - (16 / 15) - 3 * (-48 / 35)) / 5 = 16 / 63 := by
  sorry

theorem simplicity_determinant_factor_2_positive (t : ℝ) (ht : 0 < t) : 0 < p2 t := by
  sorry

theorem simplicity_determinant_factor_4_positive (t : ℝ) (ht : 0 < t) : 0 < p4 t := by
  sorry

theorem simplicity_determinant_factor_6_positive (t : ℝ) (ht : 0 < t) : 0 < p6 t := by
  sorry

theorem generic_chiral_volume_zero_labels (a b : ℝ) (ha : a ≠ 0) (hb : b ≠ 0)
    (hne : a ≠ b) (hneg : a ≠ -b) (i j : Fin 3) :
    a * volumeLabel i - b * volumeLabel j = 0 ↔ i = 1 ∧ j = 1 := by
  sorry

theorem nonzero_phase_preserves_diagonal_kernel {ι : Type*}
    (g : (ι → ℂ) → (ι → ℂ)) (hg : Function.Injective g) (hg0 : g 0 = 0)
    (amplitude phase x : ι → ℂ)
    (hphase : ∀ i, phase i ≠ 0) :
    g (fun i => amplitude i * (phase i * x i)) = 0 ↔
      ∀ i, amplitude i = 0 ∨ x i = 0 := by
  sorry

end ImaginedCosmos.Census.GftDufloSimplicity
