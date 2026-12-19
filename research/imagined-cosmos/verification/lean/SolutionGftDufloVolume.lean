import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace ImaginedCosmos.Census.GftDufloVolume

def alternatingSymbol (a b c : Fin 3) : ℤ :=
  if a = b ∨ b = c ∨ a = c then 0
  else if (a.val + 1) % 3 = b.val then 1 else -1

def identitySymbol (a b : Fin 3) : ℤ := if a = b then 1 else 0

noncomputable def closureDefect (h total pairSquares casimirPairs casimirSum : ℝ) : ℝ :=
  h ^ 2 * total ^ 2 / 4 - h ^ 2 * pairSquares / 3 + h ^ 2 * casimirPairs / 12
    - h ^ 4 * total / 24 + h ^ 4 * casimirSum / 72 + h ^ 6 / 288

noncomputable def rawDefect (h total pairSquares symCross casimirPairs casimirSum : ℝ) : ℝ :=
  h ^ 2 * symCross / 2 + (h ^ 2 / 12) * (casimirPairs - pairSquares - h ^ 2 * total / 2)
    + 2 * (h ^ 2 / 12) ^ 2 * casimirSum + 6 * (h ^ 2 / 12) ^ 3

theorem single_alternating_contraction : ∀ b c e f : Fin 3,
    (∑ a : Fin 3, alternatingSymbol a b c * alternatingSymbol a e f) =
      identitySymbol b e * identitySymbol c f - identitySymbol b f * identitySymbol c e := by
  decide

set_option maxHeartbeats 1500000 in
theorem double_commutator_alternating_contraction : ∀ c f g h : Fin 3,
    (∑ a : Fin 3, ∑ b : Fin 3, ∑ d : Fin 3, ∑ e : Fin 3,
      alternatingSymbol a b c * alternatingSymbol d e f *
        alternatingSymbol a d g * alternatingSymbol b e h) =
      identitySymbol c g * identitySymbol f h + identitySymbol c h * identitySymbol f g := by
  decide

theorem closure_reduces_duflo_square_defect (h total pairSquares symCross casimirPairs casimirSum : ℝ)
    (hclosure : total ^ 2 = pairSquares + 2 * symCross) :
    rawDefect h total pairSquares symCross casimirPairs casimirSum =
      closureDefect h total pairSquares casimirPairs casimirSum := by
  unfold rawDefect closureDefect
  rw [hclosure]
  ring

theorem spin_half_duflo_square_value :
    (6 : ℝ) * (1 / 3) ^ 3 = 2 / 9 := by norm_num

theorem spin_one_zero_volume_defect_negative :
    (625 : ℝ) / 288 -
      ((5 / 9) * (20 / 3) + (4 / 9) * (19 / 3) + 40 / 27) / 3 =
      -143 / 288 := by norm_num

theorem spin_one_even_block_determinant_negative :
    (369 : ℝ) * 497 / 82944 - 320 / 81 = -144287 / 82944 := by norm_num

theorem left_endpoint_squared_ratio_bounds (x : ℝ) (hx : 1 ≤ x) :
    (x - 1) / x ≤ ((2 * x - 1) / (2 * x)) ^ 2 ∧
      ((2 * x - 1) / (2 * x)) ^ 2 ≤ x / (x + 1) := by
  have hx0 : 0 < x := by linarith
  have htwo : 0 < (2 * x) ^ 2 := by positivity
  rw [div_pow]
  constructor
  · apply (div_le_div_iff₀ hx0 htwo).mpr
    nlinarith only [hx0]
  · apply (div_le_div_iff₀ htwo (by linarith : 0 < x + 1)).mpr
    nlinarith only [hx]

theorem dual_area_is_duflo_shifted_radius (j : ℝ) (hj : 0 ≤ j) :
    Real.sqrt (j * (j + 1) + 1 / 4) = j + 1 / 2 := by
  rw [show j * (j + 1) + 1 / 4 = (j + 1 / 2) ^ 2 by ring, Real.sqrt_sq]
  positivity

theorem shifted_four_face_rates_stay_positive (j1 j2 j3 j4 : ℝ)
    (h1 : 0 ≤ j1) (h2 : 0 ≤ j2) (h3 : 0 ≤ j3) (h4 : 0 ≤ j4) :
    2 ≤ (j1 + 1 / 2) + (j2 + 1 / 2) + (j3 + 1 / 2) + (j4 + 1 / 2) := by
  linarith

theorem compressed_nondegenerate_volume_stays_positive (n c error moment : ℝ)
    (hn : 0 < n) (hc : 0 < c)
    (hscale : 2 * error ≤ c ^ 2 * n ^ 2)
    (hmoment : c ^ 2 * n ^ 6 ≤ moment) :
    (c ^ 2 * n ^ 6) / 2 ≤ moment - error * n ^ 4 := by
  have h := mul_le_mul_of_nonneg_right hscale (show 0 ≤ n ^ 4 by positivity)
  nlinarith only [h, hmoment]

theorem orthogonal_flux_fresnel_star_defect (n rho : ℝ) (hn : n ≠ 0) :
    (((-2 : ℂ) + Complex.I * rho) / (12 * (n : ℂ) ^ 3)) ^ 2 *
        ((n : ℂ) ^ 4 / 4) =
      ((-2 : ℂ) + Complex.I * rho) ^ 2 / (576 * (n : ℂ) ^ 2) := by
  have hnc : (n : ℂ) ≠ 0 := by exact_mod_cast hn
  field_simp <;> ring

theorem zero_clock_momentum_star_defect_nonzero (n : ℝ) (hn : 0 < n) :
    0 < 1 / (144 * n ^ 2) := by positivity

end ImaginedCosmos.Census.GftDufloVolume
