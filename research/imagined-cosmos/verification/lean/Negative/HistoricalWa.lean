import Mathlib

/-!
NEGATIVE CONTROL N2 (the historical coding error). The pre-fix project mapping was wₐ = −3να (a sign error that
placed the model in DESI's preferred wₐ < 0 quadrant; see `eval/eval.mjs`, test 2). This module defines that
slope and proves its sign, so it builds. Against the canonical `Challenge` (slope derived from E²(z), sign
POSITIVE) it must be REJECTED; against its own challenge `Negative.ChallengeHistoricalWa` it is ACCEPTED.
-/

namespace ImaginedCosmos

noncomputable def waSlope (Ωm ν : ℝ) : ℝ := -(3 * ν * Ωm / (1 - Ωm))

theorem wa_sign_positive (Ωm ν : ℝ) (hΩ : 0 < Ωm) (hν : 0 < ν) (hΛ : ν < 1 - Ωm) :
    waSlope Ωm ν < 0 := by
  have hc : 0 < 1 - Ωm := by linarith
  have : 0 < 3 * ν * Ωm / (1 - Ωm) := div_pos (by positivity) hc
  unfold waSlope
  linarith

end ImaginedCosmos
