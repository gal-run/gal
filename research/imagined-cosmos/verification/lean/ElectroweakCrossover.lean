import Mathlib

namespace ElectroweakCrossover

/-- Eliminate the auxiliary vacuum displacement at fixed four-form integration constant. -/
theorem fixed_action_trace (K K₁ ε x R ρ Δ : ℝ)
    (stationary : ε*x = K₁*R)
    (metric : (K+K₁*x)*R = 2*(ρ+Δ+ε*x^2/2)) :
    K*R = 2*(ρ+Δ) := by
  calc
    K*R = (K+K₁*x)*R - (K₁*R)*x := by ring
    _ = 2*(ρ+Δ) := by rw [metric, ← stationary]; ring

/-- The same cancellation follows after integrating out the auxiliary variable. -/
theorem metric_trace (K A R : ℝ) :
    2*(K*R + A*R^2/2) - R*(K+A*R) = K*R := by ring

theorem unique_zero_curvature (K R : ℝ) (positive : 0 < K) (trace : K*R = 0) :
    R = 0 := by
  exact (mul_eq_zero.mp trace).resolve_left positive.ne'

/-- The Fermi-frame tidal acceleration in a de Sitter vacuum is its curvature over twelve. -/
theorem tidal_difference (K ρ Δ a b : ℝ)
    (first : K*(12*a) = 2*ρ) (second : K*(12*b) = 2*(ρ+Δ)) :
    6*K*(b-a) = Δ := by
  linarith

/-- A passive step maps the interval bounded by the maximum source to itself. -/
theorem passive_step_bounded (x s M θ : ℝ)
    (hx₀ : 0 ≤ x) (hxM : x ≤ M) (hs₀ : 0 ≤ s) (hsM : s ≤ M)
    (hθ₀ : 0 ≤ θ) (hθ₁ : θ ≤ 1) :
    0 ≤ (1-θ)*x+θ*s ∧ (1-θ)*x+θ*s ≤ M := by
  constructor
  · exact add_nonneg (mul_nonneg (by linarith) hx₀) (mul_nonneg hθ₀ hs₀)
  · have x_bound := mul_le_mul_of_nonneg_left hxM (show 0 ≤ 1-θ by linarith)
    have s_bound := mul_le_mul_of_nonneg_left hsM hθ₀
    linarith

/-- At fixed state, the largest permitted step turns off if the source is smaller. -/
theorem bounded_rate_optimum (x s θ cap : ℝ)
    (hθ : 0 ≤ θ) (hcap : θ ≤ cap) :
    x+θ*(s-x) ≤ x+cap*max (s-x) 0 := by
  by_cases load : x ≤ s
  · rw [max_eq_left (sub_nonneg.mpr load)]
    linarith only [mul_le_mul_of_nonneg_right hcap (sub_nonneg.mpr load)]
  · have hneg : s-x ≤ 0 := by linarith
    rw [max_eq_right hneg, mul_zero, add_zero]
    have product := mul_nonpos_of_nonneg_of_nonpos hθ hneg
    linarith

#print axioms fixed_action_trace
#print axioms metric_trace
#print axioms unique_zero_curvature
#print axioms tidal_difference
#print axioms passive_step_bounded
#print axioms bounded_rate_optimum

end ElectroweakCrossover
