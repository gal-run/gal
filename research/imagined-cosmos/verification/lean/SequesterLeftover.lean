import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Tactic

/-! The leftover that vacuum-energy sequestering forces in a universe of ordinary matter,
and a causal variant with a past-only average. Reduced Planck units. -/
namespace SequesterLeftover

/-- Flat dust with leftover `-lam`: `y = a^(3/2) = A sin (w t)`. -/
theorem flat_derivative (A w t : ℝ) :
    HasDerivAt (fun s => A * Real.sin (w * s)) (A * (Real.cos (w * t) * w)) t := by
  have h := (((hasDerivAt_id' t).const_mul w).sin).const_mul A
  simpa using h

/-- With `A² = M/lam` and `w² = 3 lam/4` that function solves the Friedmann equation
`y'² = (3/4)(M - lam y²)`. -/
theorem flat_friedmann (M lam A w c s : ℝ) (hl : 0 < lam) (hcs : c^2 + s^2 = 1)
    (hA : A^2 = M/lam) (hw : w^2 = 3*lam/4) :
    (A*(c*w))^2 = 3/4*(M - lam*(A*s)^2) := by
  have hne : lam ≠ 0 := hl.ne'
  have hc : c^2 = 1 - s^2 := by linarith
  have h : (A*(c*w))^2 = A^2*c^2*w^2 := by ring
  have h2 : lam*(A*s)^2 = lam*A^2*s^2 := by ring
  have h3 : lam*(M/lam) = M := by
    field_simp
  rw [h, h2, hA, hw, hc]
  have h4 : M/lam*(1 - s^2)*(3*lam/4) = 3/4*(lam*(M/lam))*(1 - s^2) := by ring
  rw [h4, h3]
  ring

/-- An antiderivative of `sin²`. -/
theorem sin_sq_antiderivative (x : ℝ) :
    HasDerivAt (fun y => (y - Real.sin y * Real.cos y)/2) (Real.sin x ^ 2) x := by
  have h : HasDerivAt (fun y => (y - Real.sin y * Real.cos y)/2)
      ((1 - (Real.cos x * Real.cos x + Real.sin x * -Real.sin x))/2) x :=
    ((hasDerivAt_id' x).sub ((Real.hasDerivAt_sin x).mul (Real.hasDerivAt_cos x))).div_const 2
  have e : Real.sin x ^ 2 = (1 - (Real.cos x * Real.cos x + Real.sin x * -Real.sin x))/2 := by
    linear_combination (1/2 : ℝ) * Real.sin_sq_add_cos_sq x
  rw [e]
  exact h

/-- Its increase over a half period, divided by the half period, is 1/2: the time average
of `a³ lam/M` for flat dust. -/
theorem half_period_average :
    ((Real.pi - Real.sin Real.pi * Real.cos Real.pi)/2 - (0 - Real.sin 0 * Real.cos 0)/2)/Real.pi = 1/2 := by
  have h := Real.pi_ne_zero
  rw [Real.sin_pi, Real.sin_zero, div_eq_iff h]
  ring

/-- Flat dust: the average of `a³` is `M/(2 lam)`, so the constraint `lam = ⟨ρ⟩/4`
has no positive solution. -/
theorem flat_no_leftover (M lam avg : ℝ) (hM : 0 < M) (hl : 0 < lam)
    (havg : avg = M/(2*lam)) (hc : lam = 1/4*(M/avg)) : False := by
  have hM' : M ≠ 0 := hM.ne'
  have hl' : lam ≠ 0 := hl.ne'
  have h : M/avg = 2*lam := by
    rw [havg]
    field_simp
  rw [h] at hc
  linarith

/-- The Friedmann numerator factors at the turning point (dust and curvature). -/
theorem turning_factor (b s : ℝ) : 1 - (1-b)*s - b*s^3 = (1-s)*(1 + b*s + b*s^2) := by ring

/-- The same with radiation `r`. -/
theorem turning_factor_radiation (b r s : ℝ) :
    r + s - (1+r-b)*s^2 - b*s^4 = (1-s)*(r + (1+r)*s + b*s^2 + b*s^3) := by ring

/-- At any epoch `s = a/a_max` the density fractions obey one relation fixed by `b`. -/
theorem fraction_relation (b r s Om Ok Ol : ℝ) (hk : Ok = -(1+r-b)*s*Om) (hl : Ol = -b*s^3*Om) :
    Ol*Om^2*(1+r-b)^3 = b*Ok^3 := by
  subst hk; subst hl; ring

/-- A negative leftover with ordinary matter never accelerates. -/
theorem never_accelerates (Om Or Ol : ℝ) (hm : 0 < Om) (hr : 0 ≤ Or) (hl : Ol ≤ 0) :
    0 < Om/2 + Or - Ol := by linarith

/-- Causal variant. With `a ∝ tⁿ` the past average of dust is `(3n+1)/(3n-1)` times its
present density, so the leftover is `-c ρ` with `4 c (3n-1) = 3n+1`; energy conservation
with the Friedmann equation gives `3n = 2 - 2c`. No real pair satisfies both. -/
theorem causal_no_power_law (n c : ℝ) (h1 : 4*c*(3*n-1) = 3*n+1) (h2 : 3*n = 2-2*c) : False := by
  have e1 : 3*n - 1 = 1 - 2*c := by linarith
  have e2 : 3*n + 1 = 3 - 2*c := by linarith
  rw [e1, e2] at h1
  nlinarith [sq_nonneg (c - 3/8)]

end SequesterLeftover
