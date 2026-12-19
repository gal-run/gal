import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftTurningShell

theorem symmetric_row (j ePrev eNext b uPrev u uNext : ℝ)
    (hj : j ≠ 0) (hjNext : j + 1 ≠ 0)
    (h : (j + 1) * ePrev * uPrev + j * eNext * uNext = b * u) :
    ePrev / j * uPrev + eNext / (j + 1) * uNext =
      b / (j * (j + 1)) * u := by
  sorry

theorem transfer_det {𝕜 : Type*} [Field 𝕜] (t r : 𝕜) (hr : r ≠ 0) :
    (2 * t) * 0 - (-1 / r) * r = 1 := by
  sorry

theorem transfer_eigenvector {𝕜 : Type*} [Field 𝕜] (t r lam : 𝕜)
    (hr : r ≠ 0) (h : lam ^ 2 - 2 * t * lam + 1 = 0) :
    2 * t * (lam / r) - 1 / r = lam * (lam / r) ∧
      r * (lam / r) = lam := by
  sorry

theorem connection_diagonal_correction (m n : ℝ) (hm : 0 ≤ m)
    (h : m ^ 2 - n ^ 2 = 1) :
    0 ≤ m - 1 ∧ m - 1 ≤ n ^ 2 := by
  sorry

theorem transfer_correction_cancel {R : Type*} [Ring R]
    (phase off corr z zNext : R) (h : phase * z - z * phase = -off) :
    (phase + off + corr) * (1 + z) - (1 + zNext) * phase =
      (z - zNext) * phase + corr + (off + corr) * z := by
  sorry

theorem turning_difference (a aNext b uPrev u uNext : ℝ)
    (h : aNext * uNext + a * uPrev = b * u) :
    aNext * (uNext - u) = a * (u - uPrev) + (b - a - aNext) * u := by
  sorry

theorem scaled_turning_step (q p v u eps bound : ℝ)
    (heps : 0 ≤ eps) (hq : |q| ≤ 1 + eps) (hp : |p| ≤ eps)
    (hv : |v| ≤ bound) (hu : |u| ≤ bound) :
    |q * v + p * u| ≤ (1 + 2 * eps) * bound := by
  sorry

theorem turning_shell_exponents :
    (-(3 : ℝ) / 2 + (2 / 3) / 4 = -4 / 3) ∧
    (-(3 : ℝ) / 2 - (2 / 3) / 4 = -5 / 3) ∧
    ((-4 / 3 : ℝ) * 4 + 1 / 3 = -5) ∧
    ((-3 / 2 : ℝ) * 4 + 1 = -5) ∧
    ((-1 : ℝ) + (2 / 3) * (3 / 2) = 0) := by
  sorry

theorem gram_edge_derivative (a b c d e f h : ℝ) :
    (a * b * c + 2 * (d - h / 2) * e * f - a * f ^ 2 -
      b * e ^ 2 - c * (d - h / 2) ^ 2) -
      (a * b * c + 2 * d * e * f - a * f ^ 2 - b * e ^ 2 - c * d ^ 2) =
      h * (c * d - e * f) - c * h ^ 2 / 4 := by
  sorry

end ImaginedCosmos.Census.GftTurningShell
