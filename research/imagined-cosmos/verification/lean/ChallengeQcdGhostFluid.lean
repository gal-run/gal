import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Sqrt

namespace ImaginedCosmos.Census.QcdGhostFluid

noncomputable def density (alpha beta : ℝ) (H : ℝ) : ℝ :=
  alpha*H+beta*H^2

noncomputable def dust (A alpha beta : ℝ) (H : ℝ) : ℝ :=
  A*H^2-density alpha beta H

noncomputable def attractor (A alpha beta : ℝ) : ℝ :=
  alpha/(A-beta)

noncomputable def hubbleRate (A alpha beta H : ℝ) : ℝ :=
  -3*H*dust A alpha beta H/deriv (dust A alpha beta) H

noncomputable def pressure (A alpha beta H : ℝ) : ℝ :=
  -density alpha beta H-deriv (density alpha beta) H*hubbleRate A alpha beta H/(3*H)

noncomputable def adiabaticSpeedSq (A alpha beta H : ℝ) : ℝ :=
  deriv (pressure A alpha beta) H/deriv (density alpha beta) H

theorem dust_branch_equations (A alpha beta H : ℝ) (ha : 0 < alpha) (hγ : beta < A)
    (hBranch : attractor A alpha beta < H) :
    0 < dust A alpha beta H ∧
      deriv (dust A alpha beta) H = 2*(A-beta)*H-alpha ∧
      deriv (density alpha beta) H = alpha+2*beta*H ∧
      hubbleRate A alpha beta H = -3*H^2*((A-beta)*H-alpha)/(2*(A-beta)*H-alpha) ∧
      hubbleRate A alpha beta H < 0 ∧
      deriv (dust A alpha beta) H*hubbleRate A alpha beta H = -3*H*dust A alpha beta H ∧
      deriv (density alpha beta) H*hubbleRate A alpha beta H =
        -3*H*(density alpha beta H+pressure A alpha beta H) := by
  sorry

theorem pressure_derivative (A alpha beta H : ℝ) (ha : 0 < alpha) (hγ : beta < A)
    (hBranch : attractor A alpha beta < H) :
    pressure A alpha beta H = -(A*alpha*H^2)/(2*(A-beta)*H-alpha) ∧
      HasDerivAt (pressure A alpha beta)
        (-(2*A*alpha*H*((A-beta)*H-alpha))/(2*(A-beta)*H-alpha)^2) H := by
  sorry

theorem density_sign_on_unbounded_branch (A alpha beta : ℝ) (ha : 0 < alpha) (hγ : beta < A) :
    (∀ H > attractor A alpha beta, 0 ≤ density alpha beta H) ↔ 0 ≤ beta := by
  sorry

theorem adiabatic_instability (A alpha beta : ℝ) (hA : 0 < A) (ha : 0 < alpha) (hγ : beta < A)
    (hDensity : ∀ H > attractor A alpha beta, 0 ≤ density alpha beta H) :
    ∀ H > attractor A alpha beta, 0 < density alpha beta H ∧ adiabaticSpeedSq A alpha beta H < 0 := by
  sorry

/-- Positive adiabatic propagation throughout a dust interval reaching the
de Sitter state bounds the earlier Hubble rate if its dark density is positive. -/
theorem stable_positive_density_interval_bound (A alpha beta Hstart : ℝ)
    (hA : 0 < A) (ha : 0 < alpha) (hγ : beta < A)
    (hStart : attractor A alpha beta < Hstart)
    (hDensityStart : 0 < density alpha beta Hstart)
    (hStable : ∀ H, attractor A alpha beta < H → H < Hstart →
      0 < adiabaticSpeedSq A alpha beta H) :
    beta ≤ -A ∧ Hstart < 2*attractor A alpha beta := by
  sorry

theorem stationary_response (A alpha beta Delta : ℝ) (ha : 0 < alpha) (hγ : beta < A)
    (hDelta : 0 ≤ Delta) :
    ∃ H, attractor A alpha beta ≤ H ∧ A*H^2 = Delta+density alpha beta H ∧
      H = (alpha+Real.sqrt (alpha^2+4*(A-beta)*Delta))/(2*(A-beta)) ∧
      ∀ H' ≥ attractor A alpha beta, A*H'^2 = Delta+density alpha beta H' → H' = H := by
  sorry

theorem additive_response_bounds (A alpha beta Delta H : ℝ) (hA : 0 < A) (ha : 0 < alpha)
    (hγ : beta < A) (hH : attractor A alpha beta ≤ H)
    (hConstraint : A*H^2 = Delta+density alpha beta H) :
    0 ≤ Delta ∧
      (A/(A-beta))*Delta ≤ A*H^2-A*(attractor A alpha beta)^2 ∧
      A*H^2-A*(attractor A alpha beta)^2 ≤ (2*A/(A-beta))*Delta ∧
      (0 ≤ beta → Delta ≤ A*H^2-A*(attractor A alpha beta)^2) := by
  sorry

theorem smooth_local_curvature_has_zero_linear_response (f : ℝ → ℝ) (d : ℝ)
    (hf : HasDerivAt f d 0) :
    HasDerivAt (fun H : ℝ => f (12*H^2)-f 0) 0 0 := by
  sorry

end ImaginedCosmos.Census.QcdGhostFluid
