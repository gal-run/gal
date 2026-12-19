import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSignedPackets

theorem fourth_difference_cubic (a b c d x h : ℝ) :
    (a * (x + 4 * h) ^ 3 + b * (x + 4 * h) ^ 2 + c * (x + 4 * h) + d) -
      4 * (a * (x + 3 * h) ^ 3 + b * (x + 3 * h) ^ 2 + c * (x + 3 * h) + d) +
      6 * (a * (x + 2 * h) ^ 3 + b * (x + 2 * h) ^ 2 + c * (x + 2 * h) + d) -
      4 * (a * (x + h) ^ 3 + b * (x + h) ^ 2 + c * (x + h) + d) +
      (a * x ^ 3 + b * x ^ 2 + c * x + d) = 0 := by
  ring

theorem centered_difference_multiplier (x y : ℝ) :
    x ^ 4 - 4 * x ^ 3 * y + 6 * x ^ 2 * y ^ 2 - 4 * x * y ^ 3 + y ^ 4 =
      (x - y) ^ 4 := by
  ring

theorem lattice_tail_budget :
    (3 : ℝ) + 8 * (1 / (3 / 2) ^ 2 + 1 / (3 / 2)) < 12 := by
  norm_num

theorem near_origin_envelope (t s p : ℝ)
    (hs : s ≤ 1 - t ^ 2 / 8) (hp : p ≤ 16 * t ^ 2) :
    s + p / 256 ≤ 1 := by
  nlinarith [sq_nonneg t]

theorem far_from_origin_envelope (s p : ℝ) (hs : s ≤ 7 / 8) (hp : p ≤ 16) :
    s + p / 256 ≤ 1 := by
  linarith

theorem disjoint_frequency_windows (a z : ℝ) (h : a < z) :
    2 * z + a < 4 * z - a := by
  linarith

theorem rescaled_noise_phase (z j s : ℝ) (hj : j ≠ 0) (hs : s ≠ 0) :
    z / j * (j / s) = z / s := by
  field_simp [hj, hs]
  <;> ring

theorem squared_band_lower (t a : ℝ) (ha : 0 ≤ a) (ht : 1 + a ≤ t) :
    (1 + a) ^ 2 ≤ t ^ 2 := by
  have hsum : 0 ≤ t + (1 + a) := by linarith
  nlinarith [mul_nonneg (sub_nonneg.mpr ht) hsum]

end ImaginedCosmos.Census.GftSignedPackets
