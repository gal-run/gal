import Mathlib

/-!
# Imagined Cosmos: candidate solution for `ChallengeCC.lean` (definitions and statements verbatim; proofs new).
-/

namespace ImaginedCosmos.CC

/-- A perfect fluid: energy density and pressure. -/
structure Fluid where
  ρ : ℝ
  p : ℝ

/-- Vacuum stress T_{μν} = −ρ_vac g_{μν} read as a perfect fluid: ρ = ρ_vac, p = −ρ_vac. -/
def vacuumFluid (ρv : ℝ) : Fluid := ⟨ρv, -ρv⟩

/-- 00 component of G_{μν} + Λ g_{μν} = κ T_{μν} in flat FRW: 3H² = κ ρ + Λ. -/
def friedmannRHS (κ Λ ρ : ℝ) : ℝ := κ * ρ + Λ

/-- ii component (Raychaudhuri): 3 ä/a = −(κ/2)(ρ + 3p) + Λ. -/
noncomputable def accel3 (κ Λ ρ p : ℝ) : ℝ := -(κ / 2) * (ρ + 3 * p) + Λ

/-- Effective cosmological constant once the vacuum stress is moved to the geometric side. -/
def lambdaEff (κ Λbare ρvac : ℝ) : ℝ := Λbare + κ * ρvac

/-- The running-vacuum density of the candidate, ρ_Λ(H) = ρ_Λ0 + 3ν (H² − H₀²)/κ. -/
noncomputable def rvmVacuum (κ ν ρΛ0 H0sq H2 : ℝ) : ℝ := ρΛ0 + 3 * ν * (H2 - H0sq) / κ

/-- w = −1: the vacuum fluid has p = −ρ. -/
theorem vacuum_eos (ρv : ℝ) : (vacuumFluid ρv).p = -(vacuumFluid ρv).ρ := by
  unfold vacuumFluid
  rfl

/-- Einstein equation (00) with matter + vacuum stress equals the one with Λ_eff and matter only. -/
theorem vacuum_stress_is_cc (κ Λ ρm ρv : ℝ) :
    friedmannRHS κ Λ (ρm + (vacuumFluid ρv).ρ) = friedmannRHS κ (lambdaEff κ Λ ρv) ρm := by
  unfold friedmannRHS lambdaEff vacuumFluid
  ring

/-- Same for the ii component, with the vacuum pressure p = −ρ_vac. -/
theorem vacuum_stress_is_cc_accel (κ Λ ρm pm ρv : ℝ) :
    accel3 κ Λ (ρm + (vacuumFluid ρv).ρ) (pm + (vacuumFluid ρv).p)
      = accel3 κ (lambdaEff κ Λ ρv) ρm pm := by
  unfold accel3 lambdaEff vacuumFluid
  ring

/-- Sensitivity to a quantum correction Δ of the vacuum energy: Λ_eff moves by exactly κ Δ. -/
theorem radiative_shift (κ Λ ρ Δ : ℝ) :
    lambdaEff κ Λ (ρ + Δ) - lambdaEff κ Λ ρ = κ * Δ := by
  unfold lambdaEff
  ring

/-- Radiative (in)stability: two corrected values both compatible with |Λ_eff| ≤ τ force |κ Δ| ≤ 2τ.
A correction beyond that cannot be absorbed without re-tuning the bare Λ. -/
theorem radiative_instability (κ Λ ρ Δ τ : ℝ)
    (h1 : |lambdaEff κ Λ ρ| ≤ τ) (h2 : |lambdaEff κ Λ (ρ + Δ)| ≤ τ) :
    |κ * Δ| ≤ 2 * τ := by
  have h : lambdaEff κ Λ (ρ + Δ) - lambdaEff κ Λ ρ = κ * Δ := radiative_shift κ Λ ρ Δ
  rw [← h]
  calc |lambdaEff κ Λ (ρ + Δ) - lambdaEff κ Λ ρ|
      ≤ |lambdaEff κ Λ (ρ + Δ)| + |lambdaEff κ Λ ρ| := abs_sub _ _
    _ ≤ τ + τ := add_le_add h2 h1
    _ = 2 * τ := by ring

/-- The candidate's value today is its free input ρ_Λ0. -/
theorem rvm_vacuum_today (κ ν ρΛ0 H0sq : ℝ) : rvmVacuum κ ν ρΛ0 H0sq H0sq = ρΛ0 := by
  unfold rvmVacuum
  simp

/-- NO MECHANISM: every target value L of the present vacuum density is realised by the candidate family. -/
theorem rvm_family_realises_any_lambda (κ ν H0sq L : ℝ) :
    ∃ ρΛ0 : ℝ, rvmVacuum κ ν ρΛ0 H0sq H0sq = L := by
  refine ⟨L, ?_⟩
  exact rvm_vacuum_today κ ν L H0sq

/-- The running term does not depend on ρ_Λ0: two members of the family differ by their constants at every H. -/
theorem rvm_running_independent_of_constant (κ ν a b H0sq H2 : ℝ) :
    rvmVacuum κ ν a H0sq H2 - rvmVacuum κ ν b H0sq H2 = a - b := by
  unfold rvmVacuum
  ring

end ImaginedCosmos.CC
