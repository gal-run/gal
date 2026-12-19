import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
# A self-tuning kinetic gravity braiding branch

We use Bernardo (arXiv:2101.00965v2), equations 35, 46, 69, 76–77 and 129–135.
Reduced Planck mass is one. On the positive-velocity branch let `u = φ̇ > 0`,
`X = u²/2`. An action `R/2 + K(X) − G(X) □φ` is specified by `K` and `G` as
functions of `u`. Since `dX/du = u`, `K_X = (dK/du)/u`. The shift current is
`J = dK/du + 3 H u dG/du`, and the vacuum-only Friedmann constraint is
`3H² = ρ − K + uJ`. We use the supplied quadratic coefficients evaluated at
constant `H = h` and constant `u`. Write `s = log u_ref` for the logarithm of
an arbitrary positive reference velocity, in fixed units.
-/

namespace ImaginedCosmos.Census.Braiding

noncomputable def logK (a s : ℝ) : ℝ → ℝ := fun u => 2 * a * (s - Real.log u)

noncomputable def logG (a h : ℝ) : ℝ → ℝ := fun u => -(2 * a / (3 * h)) * u⁻¹

noncomputable def scalarCurrent (a s h H u : ℝ) : ℝ :=
  deriv (logK a s) u + 3 * H * u * deriv (logG a h) u

noncomputable def slopeX (a s u : ℝ) : ℝ := deriv (logK a s) u / u

noncomputable def gradientCoeff (a s h u : ℝ) : ℝ :=
  -(slopeX a s u * (u ^ 2 * slopeX a s u + 6 * h ^ 2)) / (18 * h ^ 2)

noncomputable def kineticCoeff (a s h u : ℝ) : ℝ :=
  u ^ 2 * slopeX a s u ^ 2 / (6 * h ^ 2)

def vacuumBranch (a s h rho H u : ℝ) : Prop :=
  0 < u ∧ scalarCurrent a s h H u = 0 ∧
    3 * H ^ 2 = rho - logK a s u + u * scalarCurrent a s h H u

/-- Fixed exponential amplitude caps the screened density, and equation 135 has a counterexample. -/
theorem exponential_fixed_cap (c D h X rho : ℝ) (hc : 0 < c) (hD : 0 < D) (hX : 0 < X)
    (constraint : rho = 3 * h ^ 2 + c * Real.exp (-(X / D))) :
    rho < 3 * h ^ 2 + c ∧ (1 + (100 - 1) * Real.log (Real.exp (-1)) : ℝ) < 0 := by
  sorry

/-- The actual derivatives give the shift current and the kinetic-density slope. -/
theorem logarithmic_current (a s h H u : ℝ) (hh : 0 < h) (hu : 0 < u) :
    scalarCurrent a s h H u = (2 * a / u) * (H / h - 1) ∧
      slopeX a s u = -(2 * a) / u ^ 2 := by
  sorry

/-- Every finite vacuum density has one zero-current branch point with positive velocity. -/
theorem logarithmic_vacuum_branch (a s h rho H u : ℝ) (ha : 0 < a) (hh : 0 < h) :
    vacuumBranch a s h rho H u ↔
      H = h ∧ u = Real.exp (s - (rho - 3 * h ^ 2) / (2 * a)) := by
  sorry

/-- The scalar quadratic signs on the de Sitter branch give an exact amplitude interval. -/
theorem logarithmic_quadratic_signs (a s h u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    (0 < gradientCoeff a s h u ↔ a < 3 * h ^ 2) ∧ 0 < kineticCoeff a s h u := by
  sorry

/-- A positive lower bound on admissible velocity implies a finite vacuum screening range. -/
theorem logarithmic_cutoff (a s h rho H u uMin : ℝ) (ha : 0 < a) (hh : 0 < h)
    (hMin : 0 < uMin) (hBranch : vacuumBranch a s h rho H u) :
    uMin ≤ u ↔ rho ≤ 3 * h ^ 2 + 2 * a * (s - Real.log uMin) := by
  sorry

end ImaginedCosmos.Census.Braiding
