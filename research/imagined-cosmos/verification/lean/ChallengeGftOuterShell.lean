import Mathlib.Data.Real.Basic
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
  sorry

theorem stereographic_axial_volume (r a b d e u v x y h k : ℝ) :
    volume (0, 0, r) (a * u / d, a * v / d, h) (b * x / e, b * y / e, k) =
      r * a * b * (u * y - v * x) / (d * e) := by
  sorry

theorem transverse_rotation_determinant (p q u v x y : ℝ)
    (h : p ^ 2 + q ^ 2 = 1) :
    (p * u - q * x) * (q * v + p * y) -
      (p * v - q * y) * (q * u + p * x) = u * y - v * x := by
  sorry

theorem transverse_rotation_energy (p q u v x y : ℝ)
    (h : p ^ 2 + q ^ 2 = 1) :
    (p * u - q * x) ^ 2 + (p * v - q * y) ^ 2 +
      (q * u + p * x) ^ 2 + (q * v + p * y) ^ 2 =
        u ^ 2 + v ^ 2 + x ^ 2 + y ^ 2 := by
  sorry

theorem projected_sphere_gap (rho t beta gamma c : ℝ) :
    (rho * c - beta) ^ 2 + (rho ^ 2 - rho ^ 2 * c ^ 2) + (t - gamma) ^ 2 =
      (rho - beta) ^ 2 + (t - gamma) ^ 2 + 2 * rho * beta * (1 - c) := by
  sorry

theorem transverse_spin_zero_shift (r x z a b c : ℝ) :
    (0 - b) * (z - c) - (r - c) * (0 - b) = (r - z) * b ∧
    (r - c) * (x - a) - (0 - a) * (z - c) =
      r * x - c * x - (r - z) * a := by
  sorry

theorem transverse_projection_invertibility (r a t : ℝ)
    (ha : 0 ≤ a) (ht : -1 ≤ t) :
    r - a ≤ r + a * t := by
  sorry

theorem outer_shell_graph_powers :
    (3 : ℝ) - 4 - 4 * 2 = -9 ∧ (3 : ℝ) - 4 - 4 / 12 = -4 / 3 := by
  sorry

end ImaginedCosmos.Census.GftOuterShell
