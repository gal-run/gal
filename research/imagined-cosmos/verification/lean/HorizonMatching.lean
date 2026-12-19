import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic

/-! Matter matching with the spacetime metric and the clock source varied
independently. The polarized quadratic form lemma uses positivity in every
direction, not just positivity along the homogeneous clock velocity. -/
namespace HorizonMatching
noncomputable section

theorem fixed_metric_matter (W : ℝ → ℝ) (g q : ℝ) :
    HasDerivAt (fun _ : ℝ => W g) 0 q := hasDerivAt_const q (W g)

theorem finite_counterterm_independent (P : ℝ → ℝ) (q z v : ℝ)
    (h : HasDerivAt P v q) : HasDerivAt (fun x => P x + z) v q := h.add_const z

theorem constant_curvature_requires_running (c₁ c₂ b₁ b₂ E : ℝ)
    (lo : (1-c₁/6)*E=b₁) (hi : (1-c₂/6)*E=b₂) :
    (c₂-c₁)*E= -6*(b₂-b₁) := by linear_combination 6*lo-6*hi

theorem positive_form_null_direction (cross diagonal : ℝ)
    (pos : ∀ t : ℝ, 0≤2*t*cross+diagonal) : cross=0 := by
  by_contra hn
  -- Use the exact value of the expression without multiplying the inequality by a signed factor.
  have v : 2*(-(diagonal+1)/(2*cross))*cross+diagonal= -1 := by
    field_simp [hn]
    ring
  have bad := pos (-(diagonal+1)/(2*cross))
  rw [v] at bad
  norm_num at bad

theorem stationary_clock_no_screening (response δvac dP M2 : ℝ) (hp : dP=0)
    (einstein : 3*M2*response=δvac-dP) : 3*M2*response=δvac := by linarith

theorem finite_threshold_slope (q : ℝ) (hq : 0<q) :
    HasDerivAt (fun x : ℝ => 2*Real.log x) (2/q) q := by
  convert (Real.hasDerivAt_log hq.ne').const_mul 2 using 1
  ring

end
end HorizonMatching

#print axioms HorizonMatching.fixed_metric_matter
#print axioms HorizonMatching.finite_counterterm_independent
#print axioms HorizonMatching.constant_curvature_requires_running
#print axioms HorizonMatching.positive_form_null_direction
#print axioms HorizonMatching.stationary_clock_no_screening
#print axioms HorizonMatching.finite_threshold_slope
