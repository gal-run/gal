import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftRankOneRay

def detSym (a b c x y z : ℝ) : ℝ :=
  a * b * c + 2 * x * y * z - a * z ^ 2 - b * y ^ 2 - c * x ^ 2

def adjSum (a b c x y z : ℝ) : ℝ :=
  a * b + a * c + b * c - x ^ 2 - y ^ 2 - z ^ 2 +
    2 * (x * y + x * z + y * z - c * x - b * y - a * z)

theorem determinant_rank_one_shift (a b c x y z u : ℝ) :
    detSym (a + u) (b + u) (c + u) (x + u) (y + u) (z + u) =
      detSym a b c x y z + u * adjSum a b c x y z := by
  sorry

theorem rank_one_diagonal (a b c u : ℝ) :
    detSym (a + u) (b + u) (c + u) u u u =
      a * b * c + u * (a * b + a * c + b * c) := by
  sorry

theorem one_offdiagonal_adjugate (a b c x : ℝ) :
    adjSum a b c x 0 0 = a * b + a * c + b * c - x ^ 2 - 2 * c * x := by
  sorry

theorem total_factorial_index (m1 m2 m3 k e n : ℤ)
    (h : m1 + m2 + m3 + k + e = 3 * n) :
    (2 * m1) + (2 * m2) + (2 * m3) + (2 * k + 1) + (3 + 2 * e) =
      6 * n + 4 := by
  sorry

theorem finite_axis_phase_index (u v i j : ℝ) :
    (u - 2 * i) / 2 + (v - 2 * j) / 2 = (u + v - 2 * i - 2 * j) / 2 := by
  sorry

theorem common_dyadic_exponent (m1 m2 m3 k e n l : ℤ)
    (h : m1 + m2 + m3 + k + e = 3 * n) :
    (2 * l + 3) + (m1 + m2 + m3) + k + 2 * e =
      2 * l + 3 + 3 * n + e := by
  sorry

theorem determinant_support_improvement (a b c s : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hs : 0 ≤ s) :
    a * b * c + s * (a * b + a * c + b * c) ≤ (a + s) * (b + s) * (c + s) := by
  sorry

theorem denominator_product_increase (n : ℝ) (hn : 0 ≤ n) :
    (2*n+1)*(2*n+2)*(2*n+3) ≤ (2*n+3)*(2*n+4)*(2*n+5) := by
  sorry

end ImaginedCosmos.Census.GftRankOneRay
