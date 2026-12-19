import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace ImaginedCosmos.Census.GftProjectedDeterminant

def volume (x y z : ℝ × ℝ × ℝ) : ℝ :=
  x.1 * (y.2.1 * z.2.2 - y.2.2 * z.2.1) -
    x.2.1 * (y.1 * z.2.2 - y.2.2 * z.1) +
      x.2.2 * (y.1 * z.2.1 - y.2.1 * z.1)

theorem projection_in_plane (r a b c d e f : ℝ) :
    volume (0, 0, r) (a, b, c) (d, e, f) =
      r * volume (0, 0, 1) (a, b, 0) (d, e, 0) := by
  unfold volume
  ring

theorem transverse_shift_identity (a b c d h k : ℝ) :
    (a - h) * (d - k) - (b - k) * (c - h) =
      a * d - b * c + h * (b - d) + k * (c - a) := by
  ring

theorem bounded_tilt_denominator (r u v : ℝ) (hr : 1 ≤ r)
    (hu : 0 ≤ u) (hv : u + v ≤ 1 / 2) :
    r / 2 ≤ r - u - v := by
  linarith

theorem binomial_difference_identity (j m p q : ℝ)
    (h : (j + m + 1) * q = (j - m) * p) :
    (j + m + 1) * (p - q) = (2 * m + 1) * p := by
  calc
    _ = (j + m + 1) * p - (j + m + 1) * q := by ring
    _ = _ := by rw [h]; ring

theorem weighted_difference_power (m g : ℝ) :
    g / 2 + (1 - g - (m + 1)) / 2 = -m / 2 := by
  ring

theorem plane_variation_gain :
    (-1 : ℝ) / 2 + (1 - 1 / (3 / 2)) = -1 / 6 := by
  norm_num

theorem relative_mode_volume (a b x y u v : ℝ) (h : a ^ 2 + b ^ 2 = 1) :
    (a * x - b * u) * (b * y + a * v) -
      (a * y - b * v) * (b * x + a * u) = x * v - y * u := by
  calc
    _ = (a ^ 2 + b ^ 2) * (x * v - y * u) := by ring
    _ = _ := by rw [h, one_mul]

theorem fractional_projection_indices :
    (1 - 1 / (5 / 2 : ℝ)) * 3 < 2 ∧ (3 : ℝ) - 4 - 4 / 12 = -4 / 3 := by
  norm_num

end ImaginedCosmos.Census.GftProjectedDeterminant
