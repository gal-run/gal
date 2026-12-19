import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftThinAnalytic

theorem replace_middle_determinant
    (ax ay az bx bY bz cx cy cz : ℝ) :
    ax * (bY * cz - bz * cy) + ay * (bz * cx - bx * cz) +
      az * (bx * cy - bY * cx) =
    ax * ((ay + bY + cy) * cz - (az + bz + cz) * cy) +
      ay * ((az + bz + cz) * cx - (ax + bx + cx) * cz) +
      az * ((ax + bx + cx) * cy - (ay + bY + cy) * cx) := by
  ring

theorem conditional_casimir_shift (j k m : ℝ) :
    ((j + m) * (j + m + 1) - j * (j + 1) - k * (k + 1)) / 2 =
      j * m + (m * (m + 1) - k * (k + 1)) / 2 := by
  ring

theorem casimir_area_factor (a b c : ℝ) :
    (a ^ 2 + b ^ 2 + c ^ 2) ^ 2 - 2 * (a ^ 4 + b ^ 4 + c ^ 4) =
      (a + b + c) * (-a + b + c) * (a - b + c) * (a + b - c) := by
  ring

theorem casimir_area_rearrangement (a b c : ℝ) :
    (a + b + c) ^ 2 - 2 * (a ^ 2 + b ^ 2 + c ^ 2) =
      -(a - b) ^ 2 + 2 * c * (a + b) - c ^ 2 := by
  ring

theorem thin_second_moment_leading (m ck : ℝ) :
    (3 / 8 : ℝ) * (-(2 * m) ^ 2 + 4 * ck) + (7 / 72) * 2 =
      (3 / 2) * (ck - m ^ 2) + 7 / 36 := by
  ring

theorem lattice_leakage_term (p q m : ℝ) (hp : 0 ≤ p)
    (hm : 1 ≤ |q - m|) :
    p ≤ p * (q - m) ^ 2 := by
  have hsq : 1 ≤ |q - m| ^ 2 := by
    have hpos : 0 ≤ |q - m| + 1 := by linarith [abs_nonneg (q - m)]
    nlinarith [mul_nonneg (sub_nonneg.mpr hm) hpos]
  have e : |q - m| ^ 2 = (q - m) ^ 2 := by
    rcases le_total 0 (q - m) with h | h
    · rw [abs_of_nonneg h]
    · rw [abs_of_nonpos h]
      ring
  rw [e] at hsq
  simpa using mul_le_mul_of_nonneg_left hsq hp

theorem adaptive_four_line_powers :
    ((-1 : ℝ) / 24 * 4 = -1 / 6) ∧
    ((-1 : ℝ) / 24 * 3 = -1 / 8) ∧
    ((-1 : ℝ) / 12 * 4 = -1 / 3) ∧
    ((-3 : ℝ) - 1 / 6 + 4 * (19 / 24) = 0) ∧
    ((-1 : ℝ) - 1 / 8 + 2 * (9 / 16) = 0) := by
  norm_num

theorem adaptive_rate_shell_power :
    (-3 : ℝ) + 1 = -2 := by
  norm_num

end ImaginedCosmos.Census.GftThinAnalytic
