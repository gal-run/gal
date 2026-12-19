import Mathlib.Analysis.SpecialFunctions.Arsinh
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Tactic

/-! Critical horizon energy, positive constant vacuum, zero remaining dust. In units h=1,
u is the reciprocal of the candidate horizon radius. -/
namespace HorizonMemory
noncomputable section

def primitive (u : ℝ) := (u*Real.sqrt (1+u^2)+Real.arsinh u+u^2)/2

theorem primitive_slope (u : ℝ) : HasDerivAt primitive (Real.sqrt (1+u^2)+u) u := by
  have hp : 0 < 1+u^2 := by positivity
  have hs : 0 < Real.sqrt (1+u^2) := Real.sqrt_pos.2 hp
  have ds : HasDerivAt (fun x : ℝ => 1+x^2) (2*u) u := by
    simpa using (((hasDerivAt_id u).pow 2).const_add 1)
  have sq := Real.sq_sqrt hp.le
  convert (((((hasDerivAt_id u).mul (ds.sqrt hp.ne')).add (Real.hasDerivAt_arsinh u)).add ((hasDerivAt_id u).pow 2)).div_const 2) using 1
  · funext x; rfl
  · simp only [id_eq]
    field_simp
    norm_num
    nlinarith only [sq]

theorem positive_defect (u : ℝ) (hu : 0 < u) :
    0 < Real.exp (-(primitive u)) ∧ Real.exp (-(primitive u)) < Real.exp (-u^2) := by
  refine ⟨Real.exp_pos _,Real.exp_lt_exp.mpr ?_⟩
  unfold primitive
  have hs := Real.sq_sqrt (by positivity : 0 ≤ 1+u^2)
  have hn := Real.sqrt_nonneg (1+u^2)
  have larger : u < Real.sqrt (1+u^2) := by nlinarith
  have mul := mul_lt_mul_of_pos_left larger hu
  have aa := Real.arsinh_pos_iff.mpr hu
  linarith

theorem radius_to_tail (u : ℝ) :
    (Real.sqrt (1+u^2)+u)*(Real.sqrt (1+u^2)-u)=1 := by
  have h := Real.sq_sqrt (by positivity : 0 ≤ 1+u^2)
  nlinarith

theorem missing_boundary_term (L A C radius : ℝ) (h : L/A=radius/A+C)
    (ha : A ≠ 0) : L-radius=A*C := by
  field_simp at h
  linarith

end
end HorizonMemory

#print axioms HorizonMemory.primitive_slope
#print axioms HorizonMemory.positive_defect
#print axioms HorizonMemory.radius_to_tail
#print axioms HorizonMemory.missing_boundary_term
