import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftTurningShell

theorem symmetric_row (j ePrev eNext b uPrev u uNext : ℝ)
    (hj : j ≠ 0) (hjNext : j + 1 ≠ 0)
    (h : (j + 1) * ePrev * uPrev + j * eNext * uNext = b * u) :
    ePrev / j * uPrev + eNext / (j + 1) * uNext =
      b / (j * (j + 1)) * u := by
  field_simp [hj, hjNext]
  linear_combination h

theorem transfer_det {𝕜 : Type*} [Field 𝕜] (t r : 𝕜) (hr : r ≠ 0) :
    (2 * t) * 0 - (-1 / r) * r = 1 := by
  field_simp [hr]
  ring

theorem transfer_eigenvector {𝕜 : Type*} [Field 𝕜] (t r lam : 𝕜)
    (hr : r ≠ 0) (h : lam ^ 2 - 2 * t * lam + 1 = 0) :
    2 * t * (lam / r) - 1 / r = lam * (lam / r) ∧
      r * (lam / r) = lam := by
  constructor
  · field_simp [hr]
    linear_combination -h
  · field_simp [hr]

theorem connection_diagonal_correction (m n : ℝ) (hm : 0 ≤ m)
    (h : m ^ 2 - n ^ 2 = 1) :
    0 ≤ m - 1 ∧ m - 1 ≤ n ^ 2 := by
  have hm1 : 1 ≤ m := by
    by_contra! hn
    nlinarith [mul_pos (sub_pos.mpr hn) (show 0 < 1 + m by linarith),
      sq_nonneg n]
  constructor
  · linarith
  · nlinarith [sq_nonneg (m - 1)]

theorem transfer_correction_cancel {R : Type*} [Ring R]
    (phase off corr z zNext : R) (h : phase * z - z * phase = -off) :
    (phase + off + corr) * (1 + z) - (1 + zNext) * phase =
      (z - zNext) * phase + corr + (off + corr) * z := by
  calc
    _ = (phase * z - z * phase + off) +
        ((z - zNext) * phase + corr + (off + corr) * z) := by noncomm_ring
    _ = _ := by rw [h, neg_add_cancel, zero_add]

theorem turning_difference (a aNext b uPrev u uNext : ℝ)
    (h : aNext * uNext + a * uPrev = b * u) :
    aNext * (uNext - u) = a * (u - uPrev) + (b - a - aNext) * u := by
  linear_combination h

theorem scaled_turning_step (q p v u eps bound : ℝ)
    (heps : 0 ≤ eps) (hq : |q| ≤ 1 + eps) (hp : |p| ≤ eps)
    (hv : |v| ≤ bound) (hu : |u| ≤ bound) :
    |q * v + p * u| ≤ (1 + 2 * eps) * bound := by
  calc
    _ ≤ |q * v| + |p * u| := abs_add_le _ _
    _ = |q| * |v| + |p| * |u| := by simp only [abs_mul]
    _ ≤ (1 + eps) * bound + eps * bound :=
      add_le_add (mul_le_mul hq hv (abs_nonneg _) (by linarith))
        (mul_le_mul hp hu (abs_nonneg _) heps)
    _ = _ := by ring

theorem turning_shell_exponents :
    (-(3 : ℝ) / 2 + (2 / 3) / 4 = -4 / 3) ∧
    (-(3 : ℝ) / 2 - (2 / 3) / 4 = -5 / 3) ∧
    ((-4 / 3 : ℝ) * 4 + 1 / 3 = -5) ∧
    ((-3 / 2 : ℝ) * 4 + 1 = -5) ∧
    ((-1 : ℝ) + (2 / 3) * (3 / 2) = 0) := by
  norm_num

theorem gram_edge_derivative (a b c d e f h : ℝ) :
    (a * b * c + 2 * (d - h / 2) * e * f - a * f ^ 2 -
      b * e ^ 2 - c * (d - h / 2) ^ 2) -
      (a * b * c + 2 * d * e * f - a * f ^ 2 - b * e ^ 2 - c * d ^ 2) =
      h * (c * d - e * f) - c * h ^ 2 / 4 := by
  ring

end ImaginedCosmos.Census.GftTurningShell
