import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftFiniteProfile

theorem largest_leg_shift_parity (tau e u w : ℝ) :
    tau * ((-e) * (-w) + (-e) ^ 2 * u) = tau * (e * w + e ^ 2 * u) := by
  sorry

theorem least_leg_shift_parity (e w : ℝ) :
    (-e) * (-w) = e * w := by
  sorry

theorem normalized_beta_offsets (tau e d : ℝ) :
    (1 - tau + tau * e ^ 2 * (d - 1) / 2) +
      (tau + tau * e ^ 2 * (1 - d) / 2) = 1 := by
  sorry

theorem shifted_determinant_parity (tau e y z q a b c : ℝ) :
    (y - tau * (-e) ^ 2 * a) * (z - 3 * b) *
      (-q - (1 + tau) * (-e) * c) =
      -((y - tau * e ^ 2 * a) * (z - 3 * b) * (q - (1 + tau) * e * c)) := by
  sorry

theorem even_power_survives (x : ℝ) (n : ℕ) :
    (-x) ^ (2 * n) = x ^ (2 * n) := by
  sorry

theorem balanced_exact_square (k : ℝ) :
    (3 / 8 : ℝ) *
        (-(4 * k ^ 2 + 2 * k) ^ 2 + 4 * (4 * k ^ 2 + 2 * k) * (k ^ 2 + k)) +
        (7 / 72) * (6 * k ^ 2 + 4 * k) + 1 / 72 =
      3 * k ^ 3 + (25 / 12) * k ^ 2 + (7 / 18) * k + 1 / 72 := by
  sorry

theorem balanced_variance_gap (k : ℝ) :
    (3 / 2 : ℝ) * (k + 1) * (2 * k + 1) * k -
      (3 * k ^ 3 + (25 / 12) * k ^ 2 + (7 / 18) * k + 1 / 72) =
      (29 / 12) * k ^ 2 + (10 / 9) * k - 1 / 72 := by
  sorry

theorem balanced_variance_gap_positive (k : ℝ) (hk : 1 / 2 ≤ k) :
    0 < (29 / 12) * k ^ 2 + (10 / 9) * k - 1 / 72 := by
  sorry

end ImaginedCosmos.Census.GftFiniteProfile
