import Mathlib

namespace OneBaryonPhase

/-- The oriented endpoint charge is additive when two histories are glued. -/
theorem clock_gluing (α m N t₀ t₁ t₂ : ℝ) :
    α*m*N*(t₁-t₀) + α*m*N*(t₂-t₁) = α*m*N*(t₂-t₀) := by ring

/-- A pair of histories with the same boundary readings has no relative shift. -/
theorem equal_clock_interference (s₁ s₂ b : ℝ) :
    (s₁ + b) - (s₂ + b) = s₁ - s₂ := by ring

/-- Adding the specified clock phase changes the sign convention to ζ = 1 − α. -/
theorem clock_coefficient (m t α : ℝ) : -m*t + α*m*t = -(1-α)*m*t := by ring

/-- For two comoving dust species, any homogeneous kernel measures one linear combination. -/
theorem all_windows_blind (B C ζb ζc ε : ℝ) (window : ℝ → ℝ) (epoch : ℝ) :
    window epoch * (B*(ζb+C*ε) + C*(ζc-B*ε)) =
    window epoch * (B*ζb+C*ζc) := by ring

/-- A nonnegative cold term imposes a lower bound on the applied baryon clock phase. -/
theorem minimum_clock (B C α ζc response : ℝ) (hB : 0 < B)
    (hC : 0 ≤ C) (hc : 0 ≤ ζc) (h : response = B*(1-α)+C*ζc) :
    1-response/B ≤ α := by
  have hn : 0 ≤ C*ζc := mul_nonneg hC hc
  have hx : 1-α ≤ response/B := (le_div_iff₀ hB).2 (by nlinarith [h])
  linarith

/-- A single independently known coefficient restores species identification. -/
theorem fixed_cold_injective (B C x y c : ℝ) (hb : 0 < B)
    (h : B*x + C*c = B*y + C*c) : x=y := by
  have he : B*(x-y)=0 := by linarith [show B*(x-y)=B*x-B*y by ring]
  rcases mul_eq_zero.mp he with hz|hz
  · linarith
  · linarith

/-- A continuous additive lift of a stationary clock phase has only one coefficient. -/
theorem additive_clock_linear (b : ℝ →+ ℝ) (hc : Continuous b) (t : ℝ) :
    b t = t * b 1 := by
  let L := b.toRealLinearMap hc
  have h := L.map_smul t (1 : ℝ)
  change b (t * 1) = t * b 1 at h
  simpa using h

end OneBaryonPhase

#print axioms OneBaryonPhase.clock_gluing
#print axioms OneBaryonPhase.equal_clock_interference
#print axioms OneBaryonPhase.clock_coefficient
#print axioms OneBaryonPhase.all_windows_blind
#print axioms OneBaryonPhase.minimum_clock
#print axioms OneBaryonPhase.fixed_cold_injective
#print axioms OneBaryonPhase.additive_clock_linear
