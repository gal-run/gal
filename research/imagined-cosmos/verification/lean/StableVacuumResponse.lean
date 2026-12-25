import Mathlib.Data.Matrix.Mul
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! The algebra of the bound for any finite number of fields. `A` is the matrix W_ij - 6h F_ij - 24h² f_ij, `k` is dh/dT.
`e1` and `e2` are the two equations of the vacuum, differentiated along the family.
Stated for every ordered field, the real numbers among them. -/
namespace VacuumResponse
open Matrix

variable {R : Type*} [Field R] [LinearOrder R] [IsStrictOrderedRing R] {n : ℕ} (A : Matrix (Fin n) (Fin n) R) (s b : Fin n → R) (F h k : R)

/-- The stiffness of homogeneous disturbances. -/
def stiffness : Matrix (Fin n) (Fin n) R := A - (6*h/F) • vecMulVec b b

theorem form : s ⬝ᵥ (stiffness A b F h) *ᵥ s = s ⬝ᵥ A *ᵥ s - 6*h/F * (b ⬝ᵥ s)^2 := by
  have e : vecMulVec b b *ᵥ s = (b ⬝ᵥ s) • b := by
    ext i; simp only [mulVec, vecMulVec_apply, dotProduct, Pi.smul_apply, smul_eq_mul, Finset.sum_mul]
    exact Finset.sum_congr rfl fun j _ => by ring
  rw [stiffness, sub_mulVec, smul_mulVec, e, dotProduct_sub, dotProduct_smul, dotProduct_smul, dotProduct_comm s b]
  simp only [smul_eq_mul]; ring

theorem identity (hF : 0 < F) (e1 : 3*F*k = 1 + 3*h*(b ⬝ᵥ s)) (e2 : A *ᵥ s = (6*k) • b) :
    3*F*k = 1 + 3*h*F/2 * (s ⬝ᵥ (stiffness A b F h) *ᵥ s) := by
  rw [form, e2, dotProduct_smul, dotProduct_comm s b, smul_eq_mul]
  generalize b ⬝ᵥ s = x at *
  have hk : k = (1 + 3*h*x)/(3*F) := by field_simp; linarith
  rw [hk]; field_simp; ring

theorem bound (hF : 0 < F) (hh : 0 < h) (e1 : 3*F*k = 1 + 3*h*(b ⬝ᵥ s)) (e2 : A *ᵥ s = (6*k) • b)
    (stable : ∀ v, 0 ≤ v ⬝ᵥ (stiffness A b F h) *ᵥ v) : 1 ≤ 3*F*k := by
  rw [identity A s b F h k hF e1 e2]
  have := mul_nonneg (by positivity : 0 ≤ 3*h*F/2) (stable s)
  linarith

/-- Without h > 0 the bound is false: one field, stiffness positive, no response at all. -/
theorem needs_expansion : ∃ (A : Matrix (Fin 1) (Fin 1) ℚ) (s b : Fin 1 → ℚ) (F h k : ℚ), 0 < F ∧ h < 0 ∧
    3*F*k = 1 + 3*h*(b ⬝ᵥ s) ∧ A *ᵥ s = (6*k) • b ∧ (∀ v, 0 ≤ v ⬝ᵥ (stiffness A b F h) *ᵥ v) ∧ 3*F*k < 1 := by
  refine ⟨0, fun _ => 1/3, fun _ => 1, 1, -1, 0, by norm_num, by norm_num, by simp [dotProduct], by simp, fun v => ?_, by norm_num⟩
  rw [form]; simp; positivity

#print axioms bound
#print axioms needs_expansion
end VacuumResponse
