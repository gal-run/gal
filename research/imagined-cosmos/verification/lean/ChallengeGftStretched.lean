import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftStretched

theorem invariant_exponents (j k slack : ℝ) :
    2 * (j - k + slack) - slack + (2 * k - slack) = 2 * j := by
  sorry

theorem beta_binomial_total (j k slack : ℝ) :
    (2 * (j - k + slack) - slack + 1) + (2 * k - slack + 1) = 2 * (j + 1) := by
  sorry

theorem beta_binomial_variance (n a total : ℝ)
    (ht : total ≠ 0) (hs : total + 1 ≠ 0) :
    n * (n - 1) * a * (a + 1) / (total * (total + 1)) + n * a / total -
      (n * a / total) ^ 2 = n * a * (total - a) * (total + n) /
        (total ^ 2 * (total + 1)) := by
  sorry

theorem linear_phase_cancellation (k j u w : ℝ) (hj : j ≠ 0) :
    (2 * k) * w - (2 * j) * ((u + k * w) / j) = -2 * u := by
  sorry

theorem quadratic_phase_coefficient (k j : ℝ) (hk : k ≠ 0) (hj : j ≠ 0) :
    2 * k / k - 2 * j * ((k / j) ^ 2 / k) = 2 * (1 - k / j) := by
  sorry

theorem diagonal_excitation_factor (a b c d : ℝ) (h : a * d - b * c = 1) :
    a * d - 1 = b * c := by
  sorry

theorem laguerre_two_mixture (p x : ℝ) :
    (1 - p) ^ 2 + 2 * p * (1 - p) * (1 - x) + p ^ 2 * (1 - 2 * x + x ^ 2 / 2) =
      1 - 2 * (p * x) + (p * x) ^ 2 / 2 := by
  sorry

theorem stretched_variance_coefficient (tau slack : ℝ) :
    (3 / 8 : ℝ) * 8 * (1 - tau) * (slack + 1 / 2) =
      (3 / 2) * (1 - tau) * (2 * slack + 1) := by
  sorry

end ImaginedCosmos.Census.GftStretched

