import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace ImaginedCosmos.Census.GftOuterShell

def volume (x y z : ℝ × ℝ × ℝ) : ℝ :=
  x.1 * (y.2.1 * z.2.2 - y.2.2 * z.2.1) -
    x.2.1 * (y.1 * z.2.2 - y.2.2 * z.1) +
      x.2.2 * (y.1 * z.2.1 - y.2.1 * z.1)

theorem shifted_axial_volume (r u v h x y k a b c : ℝ) :
    volume (-a, -b, r - c) (u - a, v - b, h - c)
      (x - a, y - b, k - c) =
      r * (u * y - v * x) -
        (a * (v * (k - r) - (h - r) * y) +
         b * ((h - r) * x - u * (k - r)) + c * (u * y - v * x)) := by
  unfold volume
  ring

theorem stereographic_axial_volume (r a b d e u v x y h k : ℝ) :
    volume (0, 0, r) (a * u / d, a * v / d, h) (b * x / e, b * y / e, k) =
      r * a * b * (u * y - v * x) / (d * e) := by
  unfold volume
  simp only [div_eq_mul_inv, mul_inv_rev]
  ring

theorem transverse_rotation_determinant (p q u v x y : ℝ)
    (h : p ^ 2 + q ^ 2 = 1) :
    (p * u - q * x) * (q * v + p * y) -
      (p * v - q * y) * (q * u + p * x) = u * y - v * x := by
  calc
    _ = (p ^ 2 + q ^ 2) * (u * y - v * x) := by ring
    _ = _ := by rw [h, one_mul]

theorem transverse_rotation_energy (p q u v x y : ℝ)
    (h : p ^ 2 + q ^ 2 = 1) :
    (p * u - q * x) ^ 2 + (p * v - q * y) ^ 2 +
      (q * u + p * x) ^ 2 + (q * v + p * y) ^ 2 =
        u ^ 2 + v ^ 2 + x ^ 2 + y ^ 2 := by
  calc
    _ = (p ^ 2 + q ^ 2) * (u ^ 2 + v ^ 2 + x ^ 2 + y ^ 2) := by ring
    _ = _ := by rw [h, one_mul]

theorem projected_sphere_gap (rho t beta gamma c : ℝ) :
    (rho * c - beta) ^ 2 + (rho ^ 2 - rho ^ 2 * c ^ 2) + (t - gamma) ^ 2 =
      (rho - beta) ^ 2 + (t - gamma) ^ 2 + 2 * rho * beta * (1 - c) := by
  ring

theorem transverse_spin_zero_shift (r x z a b c : ℝ) :
    (0 - b) * (z - c) - (r - c) * (0 - b) = (r - z) * b ∧
    (r - c) * (x - a) - (0 - a) * (z - c) =
      r * x - c * x - (r - z) * a := by
  constructor <;> ring

theorem transverse_projection_invertibility (r a t : ℝ)
    (ha : 0 ≤ a) (ht : -1 ≤ t) :
    r - a ≤ r + a * t := by
  nlinarith [mul_nonneg ha (show 0 ≤ t + 1 by linarith)]

theorem outer_shell_graph_powers :
    (3 : ℝ) - 4 - 4 * 2 = -9 ∧ (3 : ℝ) - 4 - 4 / 12 = -4 / 3 := by
  norm_num

end ImaginedCosmos.Census.GftOuterShell
