import Mathlib.Tactic

/-! Lensing potential of Deser and Woodard's 2019 nonlocal model (arXiv:1902.08075). Symbols as in `NonlocalGrowth`:
`F = 1 + U + f(Y)`, the potentials `Φ` and `Ψ`, the perturbation `dU` of `U`, and the source `S`, so that in general
relativity `Φ = Ψ = S`. `h1` is the time-time equation and `h2` the trace-free space-space equation at order `k²`. -/

namespace NonlocalLensing

/-- `(Ψ + Φ) F = 2 S`, whatever `dU` is: the lensing potential is the general-relativistic one divided by `F`. -/
theorem lensing_sum (F Φ Ψ dU S : ℝ) (h1 : F * Φ - dU / 2 = S) (h2 : F * (Φ - Ψ) = dU) :
    (Ψ + Φ) * F = 2 * S := by
  linear_combination 2 * h1 - h2

/-- With `F ≠ 0` and `S ≠ 0`: `Σ = (Ψ + Φ) / (2 S) = 1 / F`. -/
theorem sigma_eq (F Φ Ψ dU S : ℝ) (h1 : F * Φ - dU / 2 = S) (h2 : F * (Φ - Ψ) = dU) (hF : F ≠ 0)
    (hS : S ≠ 0) : (Ψ + Φ) / (2 * S) = 1 / F := by
  have h := lensing_sum F Φ Ψ dU S h1 h2
  have h2S : (2 : ℝ) * S ≠ 0 := mul_ne_zero two_ne_zero hS
  field_simp
  linear_combination h

/-- For `0 < F < 1` light is bent more than in general relativity: `1 < 1 / F`. -/
theorem sigma_gt_one (F : ℝ) (h0 : 0 < F) (h1 : F < 1) : 1 < 1 / F :=
  one_lt_one_div h0 h1

end NonlocalLensing
