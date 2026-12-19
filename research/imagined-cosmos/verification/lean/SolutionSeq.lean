import Mathlib

namespace ImaginedCosmos.Census.Seq

def sequesteredLambda (κ Λres ρ Δ : ℝ) : ℝ := Λres + κ * (ρ + Δ) - κ * (ρ + Δ)

theorem sequester_cancels_correction (κ Λres ρ Δ : ℝ) :
    sequesteredLambda κ Λres ρ Δ = Λres := by
  unfold sequesteredLambda
  ring

theorem sequester_residual_free (κ ρ Δ L : ℝ) :
    ∃ Λres : ℝ, sequesteredLambda κ Λres ρ Δ = L := by
  exact ⟨L, by unfold sequesteredLambda; ring⟩

end ImaginedCosmos.Census.Seq
