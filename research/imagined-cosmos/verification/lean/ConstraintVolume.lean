import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Tactic

/-! Local orthonormal-frame identities for the curvature constraint and the ADM
kinetic supermetric, its flat scalar Fourier block, and the periodic zero mode.
The functional brackets in the accompanying text specify the smearing and boundary terms. -/
namespace ConstraintVolume
open BigOperators Matrix
noncomputable section
abbrev Tensor := Matrix (Fin 3) (Fin 3) ℝ
def tr (A : Tensor) : ℝ := ∑ i, A i i
def inner (A B : Tensor) : ℝ := ∑ i, ∑ j, A i j * B i j
def delta (i j : Fin 3) : ℝ := if i=j then 1 else 0
def square (k : Fin 3 → ℝ) : ℝ := ∑ i, k i ^ 2
def curvatureGradient (u : ℝ) (ric hess : Tensor) : Tensor := fun i j =>
  u * (delta i j * tr ric / 2 - ric i j) + hess i j - delta i j * tr hess
def kinetic (gamma : ℝ) (A B : Tensor) := inner A B - gamma * tr A * tr B
def transverse (k : Fin 3 → ℝ) : Tensor := fun i j => square k * delta i j - k i * k j

theorem curvature_trace (u : ℝ) (ric hess : Tensor) :
    tr (curvatureGradient u ric hess) = u * tr ric / 2 - 2 * tr hess := by
  simp [tr, curvatureGradient, delta, Fin.sum_univ_three]
  ring

theorem density_hessian (A : Tensor) (v : ℝ) :
    kinetic (1/2) A (fun i j => v / 2 * delta i j) = -v * tr A / 4 := by
  simp [kinetic, inner, tr, delta, Fin.sum_univ_three]
  ring

theorem nested_vacuum_bracket (n m v u : ℝ) (ric hess : Tensor) :
    -4*n*kinetic (1/2) (curvatureGradient u ric hess) (fun i j => m*v/2*delta i j)
      = n*m*v*(u*tr ric/2 - 2*tr hess) := by
  rw [density_hessian, curvature_trace]
  ring

theorem transverse_trace (k : Fin 3 → ℝ) : tr (transverse k) = 2 * square k := by
  simp [tr, transverse, square, delta, Fin.sum_univ_three]
  ring

theorem principal_symbol (g : ℝ) (k : Fin 3 → ℝ) :
    kinetic g (transverse k) (transverse k) = (2-4*g) * (square k)^2 := by
  simp [kinetic, inner, tr, transverse, square, delta, Fin.sum_univ_three]
  ring

theorem adm_scalar_symbol_null (k : Fin 3 → ℝ) :
    kinetic (1/2) (transverse k) (transverse k) = 0 := by
  rw [principal_symbol]; ring

/-- Relative signs of the two off-diagonal entries depend on the definition
of the secondary. Its sign drops out of the determinant. -/
def block (a b q : ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  !![0,a,0,q; -a,0,q,b; 0,-q,0,0; -q,-b,0,0]

theorem four_constraint_minor (a b q : ℝ) : (block a b q).det = q^4 := by
  norm_num [block, Matrix.det_succ_row_zero, Fin.sum_univ_succ, Fin.succAbove]
  ring

theorem finite_mode_regular (a b p k2 : ℝ) (hp : p ≠ 0) (hk : 0 < k2) :
    (block a b (4*p*k2)).det ≠ 0 := by
  rw [four_constraint_minor]
  exact pow_ne_zero _ (mul_ne_zero (mul_ne_zero (by norm_num) hp) hk.ne')

theorem homogeneous_minor_singular (a b p : ℝ) : (block a b (4*p*0)).det = 0 := by
  rw [four_constraint_minor];ring

theorem periodic_flux (F f : ℝ → ℝ) (period : ℝ)
    (hder : ∀ x, HasDerivAt F (f x) x) (hc : Continuous f) (hp : F period = F 0) :
    (∫ t in (0:ℝ)..period, f t) = 0 := by
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hder t)
      (hc.intervalIntegrable 0 period), hp, sub_self]

theorem constant_periodic_source (F : ℝ → ℝ) (period source : ℝ) (hlen : 0 < period)
    (hder : ∀ x, HasDerivAt F source x) (hp : F period = F 0) : source = 0 := by
  have h := periodic_flux F (fun _ => source) period hder continuous_const hp
  simpa [intervalIntegral.integral_const, hlen.ne'] using h

theorem constant_vacuum_changes_lapse (N volume e : ℝ) :
    HasDerivAt (fun n : ℝ => n * (volume*e)) (volume*e) N := by
  simpa using (hasDerivAt_id N).mul_const (volume*e)

theorem no_critical_de_sitter_after_shift (K b : ℝ) (fixed : (1-(6:ℝ)/6)*K=b) :
    b=0 := by norm_num at fixed; exact fixed.symm

theorem suppressing_branch_relative_response (c b b' K K' : ℝ)
    (hb : b ≠ 0) (hk : K ≠ 0)
    (old : (1-c/6)*K=b) (new : (1-c/6)*K'=b') : K'/K=b'/b := by
  apply (div_eq_div_iff hk hb).2
  rw [←old, ←new]
  ring

end
end ConstraintVolume

#print axioms ConstraintVolume.curvature_trace
#print axioms ConstraintVolume.density_hessian
#print axioms ConstraintVolume.nested_vacuum_bracket
#print axioms ConstraintVolume.transverse_trace
#print axioms ConstraintVolume.principal_symbol
#print axioms ConstraintVolume.adm_scalar_symbol_null
#print axioms ConstraintVolume.four_constraint_minor
#print axioms ConstraintVolume.finite_mode_regular
#print axioms ConstraintVolume.homogeneous_minor_singular
#print axioms ConstraintVolume.periodic_flux
#print axioms ConstraintVolume.constant_periodic_source
#print axioms ConstraintVolume.constant_vacuum_changes_lapse
#print axioms ConstraintVolume.no_critical_de_sitter_after_shift
#print axioms ConstraintVolume.suppressing_branch_relative_response
