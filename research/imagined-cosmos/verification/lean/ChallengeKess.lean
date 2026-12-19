import Mathlib

/-!
# Imagined Cosmos: A4 k-essence coefficients from a named action

For K-essence K(X) = X^p the quadratic coefficients are computed by
the action: b = K_X = p X^(p-1) and a = K_X + 2X K_XX
= p (2p - 1) X^(p-1). At the normalized point X = 1: (a, b)
= (p (2p - 1), p), cs2 = 1 / (2p - 1). Questions: the X = X^2 case
exactly (cs2 = 1/3, stable); the cs2 formula; the exact stability
boundary in p; the subluminal band. Scope: coefficient algebra from
the named action's derivative formulas (the formulas are the action
input); background dynamics and the value of X today are out of scope.
-/

namespace ImaginedCosmos.Census.Kess

/-- Quadratic-sector sound speed squared cs2 = b/a (as in Stab/Dyn). -/
noncomputable def soundSpeedSq (a b : ℝ) : ℝ := b / a

/-- Stability predicate (as in Stab/Dyn). -/
def Stable (a b : ℝ) : Prop := 0 < a ∧ 0 ≤ soundSpeedSq a b

/-- K = X^2 at any X > 0: coefficients (6X, 2X), stable, cs2 = 1/3. -/
theorem kess_x2_stable (X : ℝ) (hX : 0 < X) :
    Stable (6 * X) (2 * X) ∧ soundSpeedSq (6 * X) (2 * X) = 1 / 3 := by
  sorry

/-- Normalized cs2 formula: at X = 1, cs2 = 1 / (2p - 1) for p not 0, 1/2. -/
theorem kess_cs2_form (p : ℝ) (hp0 : p ≠ 0) (hp2 : 2 * p - 1 ≠ 0) :
    soundSpeedSq (p * (2 * p - 1)) p = 1 / (2 * p - 1) := by
  sorry

/-- Exact stability boundary for the normalized family: stable iff p > 1/2. -/
theorem kess_stable_iff (p : ℝ) :
    Stable (p * (2 * p - 1)) p ↔ 1 / 2 < p := by
  sorry

/-- Subluminal band: p >= 1 gives 0 < cs2 <= 1 at the normalized point. -/
theorem kess_subluminal (p : ℝ) (hp : 1 ≤ p) :
    0 < soundSpeedSq (p * (2 * p - 1)) p ∧ soundSpeedSq (p * (2 * p - 1)) p ≤ 1 := by
  sorry

end ImaginedCosmos.Census.Kess
