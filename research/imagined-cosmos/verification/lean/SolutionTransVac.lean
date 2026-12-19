import Mathlib

namespace ImaginedCosmos.Census.TransVac

def Eobs : ℝ := 2.24

noncomputable def residVac (derived sCond sSM bare : ℝ) : ℝ :=
  bare + derived + sCond + sSM

noncomputable def condensateShift (α Lh : ℝ) : ℝ := -α * Lh ^ 4

theorem a3_cond_shift (α Lh κ τ : ℝ) (hα : 0 < α) (hLh : 0 < Lh)
    (hκ : 0 < κ) :
    |κ * condensateShift α Lh| ≤ τ ↔ α ≤ τ / (κ * Lh ^ 4) := by
  have e : |κ * condensateShift α Lh| = κ * α * Lh ^ 4 := by
    unfold condensateShift
    rw [abs_mul, abs_mul, abs_neg, abs_of_pos hκ, abs_of_pos hα,
      abs_of_pos (pow_pos hLh 4)]
    ring
  have e2 : κ * α * Lh ^ 4 = α * (κ * Lh ^ 4) := by ring
  rw [e, e2, le_div_iff₀ (mul_pos hκ (pow_pos hLh 4))]

theorem a3_sm_obstruction (derived sCond τ : ℝ) (sSM : ℝ)
    (h : 2 * τ < |sSM|) :
    (∀ bare : ℝ, |residVac derived sCond sSM bare| ≤ τ →
      bare ∈ Set.Icc (-derived - sCond - sSM - τ) (-derived - sCond - sSM + τ))
    ∧ ∀ δ bare : ℝ, residVac derived sCond (sSM + δ) bare =
        residVac derived sCond sSM bare + δ := by
  constructor
  · intro bare hb
    have hb2 : |bare + derived + sCond + sSM| ≤ τ := hb
    obtain ⟨h1, h2⟩ := abs_le.mp hb2
    rw [Set.mem_Icc]
    constructor <;> linarith
  · intro δ bare
    unfold residVac
    ring

theorem a3_decouple_bound {ι : Type*} (derived bare τ : ℝ)
    (S : Finset ι) (s ε : ι → ℝ) (εh sCond : ℝ)
    (hbound : |εh * sCond| + ∑ i ∈ S, |ε i * s i| ≤ τ - |bare + derived - Eobs ^ 4|) :
    |bare + derived + εh * sCond + ∑ i ∈ S, ε i * s i - Eobs ^ 4| ≤ τ := by
  have h1 : bare + derived + εh * sCond + ∑ i ∈ S, ε i * s i - Eobs ^ 4
      = (bare + derived - Eobs ^ 4) + (εh * sCond + ∑ i ∈ S, ε i * s i) := by ring
  rw [h1]
  have h2 := abs_add_le (εh * sCond) (∑ i ∈ S, ε i * s i)
  have h3 := Finset.abs_sum_le_sum_abs (fun i => ε i * s i) S
  have h4 := abs_add_le (bare + derived - Eobs ^ 4) (εh * sCond + ∑ i ∈ S, ε i * s i)
  linarith [h2, h3, h4, hbound]

theorem a3_cancel_free (derived sCond sSM : ℝ) :
    ∀ rho : ℝ, ∃ bare : ℝ, residVac derived sCond sSM bare = rho := by
  intro rho
  exact ⟨rho - derived - sCond - sSM, by unfold residVac; ring⟩

end ImaginedCosmos.Census.TransVac
