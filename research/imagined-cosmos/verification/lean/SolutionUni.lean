import Mathlib

namespace ImaginedCosmos.Census.Uni

def unimodularLambda (Λint ρ : ℝ) : ℝ := Λint

theorem unimodular_correction_decoupled (Λint ρ Δ : ℝ) :
    unimodularLambda Λint (ρ + Δ) = unimodularLambda Λint ρ := by
  rfl

theorem unimodular_scale_free (ρ L : ℝ) :
    ∃ Λint : ℝ, unimodularLambda Λint ρ = L := by
  exact ⟨L, rfl⟩

end ImaginedCosmos.Census.Uni
