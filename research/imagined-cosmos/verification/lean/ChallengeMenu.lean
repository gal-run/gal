import Mathlib

/-!
# Imagined Cosmos: discrete sector menu exclusion (bookkeeping)

At the Planck-unification coupling gU = 2 sqrt(pi)/5, a hidden sector
SU(N) with Nf fundamental Dirac flavours has b = (11N - 2Nf)/3 = k/3
(k a positive integer) and transmutation exponent c/gU^2 = 150 pi/k.
The required exponent for 2.24 meV at M = M_Pl is log(M_Pl/Eobs),
which lies in (69, 72). The menu exponents bracket it: k <= 6 gives
>= 25 pi > 72 and k >= 7 gives <= 150 pi/7 < 69. Hence no sector in
the menu computes the required exponent. Scope: bookkeeping; the
unification coupling condition and one-loop b are the named inputs.
-/

namespace ImaginedCosmos.Census.Menu

/-- Observed scale: rho_Lambda^(1/4) = 2.24 meV. -/
def Eobs : ℝ := 2.24

/-- Planck mass in meV (unreduced, 1.22089e19 GeV). -/
def MPl : ℝ := 1.22089e31

/-- Toy one-loop transmuted scale (same form as the A1 unit). -/
noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

/-- Menu exponent at the unification coupling: (8 pi^2/(k/3)) / (2 sqrt(pi)/5)^2 = 150 pi/k. -/
theorem menu_exponent_form (k : ℝ) (hk : 0 < k) :
    (8 * Real.pi ^ 2 / (k / 3)) / (2 * Real.sqrt Real.pi / 5) ^ 2
      = 150 * Real.pi / k := by
  sorry

/-- The required exponent log(M_Pl/Eobs) lies in (69, 72). -/
theorem menu_required_band :
    69 < Real.log (MPl / Eobs) ∧ Real.log (MPl / Eobs) < 72 := by
  sorry

/-- Every menu exponent misses the band: k <= 6 overshoots, k >= 7 undershoots. -/
theorem menu_bracket (k : ℕ) (hk : 0 < k) :
    150 * Real.pi / (k : ℝ) < 69 ∨ 72 < 150 * Real.pi / (k : ℝ) := by
  sorry

/-- No menu sector at the unification coupling produces the observed scale. -/
theorem menu_no_hit (c g : ℝ) (hc : 0 < c) (hg : 0 < g) (k : ℕ) (hk : 0 < k)
    (hexp : c / g ^ 2 = 150 * Real.pi / (k : ℝ)) :
    transmuteScale MPl c g ≠ Eobs := by
  sorry

end ImaginedCosmos.Census.Menu
