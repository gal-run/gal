import Mathlib

/-!
# Imagined Cosmos census: everpresent Lambda (causal set), bookkeeping

Claim: Lambda fluctuates with spacetime volume, |Lambda| ~ 1/sqrt(V),
so today's value reflects the accumulated 4-volume. Bookkeeping form
everRho(V) = 1/sqrt(V) at density level. Questions: with V free, is
every density realised; is the map a bijection (volume equals
observation); exact sensitivity; at V = T^4 (age input) the scale is
1/T^2 exactly. Scope: scalar bookkeeping only; the causal-set
dynamics, sign fluctuations, and the H ~ 1/T identification are named
inputs, out of scope.
-/

namespace ImaginedCosmos.Census.Ever

/-- Everpresent density scale 1/sqrt(V) in bookkeeping units. -/
noncomputable def everRho (V : ℝ) : ℝ := 1 / Real.sqrt V

/-- With V free, every positive density is realised (kill form). -/
theorem ever_free :
    ∀ rho : ℝ, 0 < rho → ∃ V : ℝ, 0 < V ∧ everRho V = rho := by
  sorry

/-- The volume map bijects positives: inputting V is observing rho. -/
theorem ever_bij :
    Set.BijOn everRho {x | 0 < x} {y | 0 < y} := by
  sorry

/-- Exact sensitivity: relative volume change inverts at half power. -/
theorem ever_sensitivity (V e : ℝ) (hV : 0 < V) (he : -1 < e) :
    everRho (V * (1 + e)) / everRho V = 1 / Real.sqrt (1 + e) := by
  sorry

/-- At V = T^4 the scale is exactly 1/T^2: today's age is the input. -/
theorem ever_age_input (T : ℝ) (hT : 0 < T) :
    everRho (T ^ 4) = 1 / T ^ 2 := by
  sorry

end ImaginedCosmos.Census.Ever
