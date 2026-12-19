import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic

/-! Exact statements behind the test of Stenflo's boundary condition (arXiv:2302.13820, arXiv:2506.12279).
`E` stands for `(ȧ/a)²` at the observer, `H2` for the square of the Hubble constant, `f` for the radial
derivative of a function of distance alone. -/
noncomputable section

namespace ObserverBoundary

/-- For a function of distance alone the three Cartesian components of the gradient, `f x/r`, `f y/r`,
`f z/r`, have squares that add up to one `f²`, not to three. -/
theorem gradient_norm (f x y z r : ℝ) (hr : r ≠ 0) (h : r ^ 2 = x ^ 2 + y ^ 2 + z ^ 2) :
    (f * x / r) ^ 2 + (f * y / r) ^ 2 + (f * z / r) ^ 2 = f ^ 2 := by
  have h2 : r ^ 2 ≠ 0 := pow_ne_zero 2 hr
  have : (f * x / r) ^ 2 + (f * y / r) ^ 2 + (f * z / r) ^ 2 = f ^ 2 * (x ^ 2 + y ^ 2 + z ^ 2) / r ^ 2 := by
    field_simp
  rw [this, ← h]
  field_simp

/-- The redshift `a0 / a (η0 - r) - 1` seen along any line of sight has gradient `a0 a'(η0) / a(η0)²`
at the observer. -/
theorem redshift_gradient (a : ℝ → ℝ) (a' η0 a0 : ℝ) (ha : HasDerivAt a a' η0) (h0 : a η0 ≠ 0) :
    HasDerivAt (fun r : ℝ => a0 / a (η0 - r) - 1) (a0 * a' / (a η0) ^ 2) 0 := by
  have h1 : HasDerivAt (fun r : ℝ => η0 - r) (-1) 0 := by
    simpa using (hasDerivAt_id (0 : ℝ)).const_sub η0
  have ha' : HasDerivAt a a' (η0 - 0) := by simpa using ha
  have h2 : HasDerivAt (fun r : ℝ => a (η0 - r)) (a' * (-1)) 0 := ha'.comp 0 h1
  have h0' : a (η0 - 0) ≠ 0 := by simpa using h0
  have h3 : HasDerivAt (fun r : ℝ => a0 / a (η0 - r)) ((0 * a (η0 - 0) - a0 * (a' * (-1))) / (a (η0 - 0)) ^ 2) 0 :=
    HasDerivAt.div (hasDerivAt_const (0 : ℝ) a0) h2 h0'
  have h4 := h3.sub_const 1
  convert h4 using 1
  simp

/-- With `H0² = 3 (ȧ/a)²` the part of `H0²` that does not come from the line of sight is two thirds of it. -/
theorem constant_two_thirds (E H2 : ℝ) (hE : E ≠ 0) (h : H2 = 3 * E) : (H2 - E) / H2 = 2 / 3 := by
  subst h
  field_simp
  ring

/-- With `d` directions in place of three the share is `(d - 1)/d`. -/
theorem constant_general (E H2 d : ℝ) (hE : E ≠ 0) (hd : d ≠ 0) (h : H2 = d * E) : (H2 - E) / H2 = (d - 1) / d := by
  subst h
  field_simp

/-- A matter universe with expansion rate `HF = H0 √(1 - Ω)` and age `t0 HF = 2/3` has `t0 H0 = 2/(3√(1 - Ω))`. -/
theorem intrinsic_age (t0 H0 HF Ω : ℝ) (hΩ : Ω < 1) (hF : HF = H0 * Real.sqrt (1 - Ω)) (ht : t0 * HF = 2 / 3) :
    t0 * H0 = 2 / (3 * Real.sqrt (1 - Ω)) := by
  have hs : 0 < Real.sqrt (1 - Ω) := Real.sqrt_pos.mpr (by linarith)
  have hne : Real.sqrt (1 - Ω) ≠ 0 := ne_of_gt hs
  rw [hF] at ht
  field_simp
  linarith [ht]

/-- That age is longer than two thirds of the Hubble time whenever `0 < Ω < 1`. -/
theorem intrinsic_age_exceeds (Ω : ℝ) (h0 : 0 < Ω) (h1 : Ω < 1) : 2 / 3 < 2 / (3 * Real.sqrt (1 - Ω)) := by
  have hs : 0 < Real.sqrt (1 - Ω) := Real.sqrt_pos.mpr (by linarith)
  have hlt : Real.sqrt (1 - Ω) < 1 := by
    have : Real.sqrt (1 - Ω) < Real.sqrt 1 := Real.sqrt_lt_sqrt (by linarith) (by linarith)
    simpa using this
  rw [div_lt_div_iff₀ (by norm_num) (by positivity)]
  nlinarith

/-- For `h = A + B r²`, `h'' = h'/r`: with `h' = 2 B r` and `h'' = 2 B`. -/
theorem curvature_profile (B r : ℝ) (hr : r ≠ 0) : 2 * B = 2 * B * r / r := by
  field_simp

end ObserverBoundary
