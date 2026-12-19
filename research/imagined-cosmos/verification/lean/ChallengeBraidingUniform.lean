import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Topology.Order.IntermediateValue

namespace ImaginedCosmos.Census.BraidingUniform

/-- Positive-velocity coordinates for the vanishing-current tuning.
The reduced Planck mass is one. The derivative in the kinetic term holds H fixed. -/
noncomputable def tunedCurrent (K : ℝ → ℝ) (h H u : ℝ) : ℝ :=
  (1 - H / h) * deriv K u

noncomputable def tunedKappa (K : ℝ → ℝ) (h u : ℝ) : ℝ :=
  -(deriv K u) / (6 * h)

noncomputable def kinetic (K : ℝ → ℝ) (h H u : ℝ) : ℝ :=
  deriv (tunedCurrent K h H) u + 6 * tunedKappa K h u ^ 2

noncomputable def inverseGap (K : ℝ → ℝ) (h u : ℝ) : ℝ :=
  1 / (-(deriv K u)) - u / (6 * h ^ 2)

/-- The de Sitter scalar inequalities and the FLRW no-ghost inequality at the
same velocity for at least one H ≥ 2h. The FLRW state need only pass the kinetic test. -/
def PassesVelocityTests (K : ℝ → ℝ) (h u : ℝ) : Prop :=
  DifferentiableAt ℝ K u ∧ DifferentiableAt ℝ (deriv K) u ∧
    deriv K u < 0 ∧ -(6 * h ^ 2) < u * deriv K u ∧
      ∃ H, 2 * h ≤ H ∧ 0 < kinetic K h H u

theorem kinetic_formula (K : ℝ → ℝ) (h H u : ℝ) (hh : 0 < h)
    (hSecond : DifferentiableAt ℝ (deriv K) u) :
    kinetic K h H u =
      (1 - H / h) * deriv (deriv K) u + (deriv K u) ^ 2 / (6 * h ^ 2) := by
  sorry

theorem inverse_gap_at_velocity (K : ℝ → ℝ) (h u : ℝ) (hh : 0 < h)
    (hu : 0 < u) (hPass : PassesVelocityTests K h u) :
    DifferentiableAt ℝ (inverseGap K h) u ∧
      0 < inverseGap K h u ∧ deriv (inverseGap K h) u < 0 := by
  sorry

theorem kinetic_potential_contrast (K : ℝ → ℝ) (h uStar v : ℝ) (hh : 0 < h)
    (hv : 0 < v) (hLe : v ≤ uStar)
    (hPass : ∀ u ∈ Set.Ioc 0 uStar, PassesVelocityTests K h u) :
    K v - K uStar ≤ (uStar - v) / inverseGap K h uStar := by
  sorry

theorem vacuum_density_cap (K : ℝ → ℝ) (h uStar v rho : ℝ) (hh : 0 < h)
    (hv : 0 < v) (hLe : v ≤ uStar)
    (hPass : ∀ u ∈ Set.Ioc 0 uStar, PassesVelocityTests K h u)
    (hFriedmann : rho = 3 * h ^ 2 + K v) :
    rho < 3 * h ^ 2 + K uStar + uStar / inverseGap K h uStar := by
  sorry

/-- The interval below the starting velocity is covered by any continuous matched
branch reaching arbitrarily large vacuum density, so the local velocity tests on
selected points suffice. No monotonicity of the selected velocity is assumed. -/
theorem no_unbounded_continuous_screening (K velocity : ℝ → ℝ) (h uStar rho0 : ℝ)
    (hh : 0 < h) (huStar : 0 < uStar)
    (hK : ContinuousOn K (Set.Ioc 0 uStar))
    (hVelocity : ContinuousOn velocity (Set.Ici rho0))
    (hStart : velocity rho0 = uStar)
    (hMatched : ∀ rho ∈ Set.Ici rho0,
      velocity rho ∈ Set.Ioc 0 uStar ∧ rho = 3 * h ^ 2 + K (velocity rho) ∧
        PassesVelocityTests K h (velocity rho)) :
    False := by
  sorry

end ImaginedCosmos.Census.BraidingUniform
