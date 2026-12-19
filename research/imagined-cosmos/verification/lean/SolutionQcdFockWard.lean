import SolutionQcdWickTensor
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.QcdFockWard

open scoped BigOperators
open ImaginedCosmos.Census.QcdWickTensor (indexDelta)

abbrev Momentum := Fin 4→ℝ
abbrev SymmetricComponents := Fin 4→Fin 4→ℝ

noncomputable def momentumSquared (p : Momentum) : ℝ :=
  ∑ i : Fin 4, (p i)^2

noncomputable def momentumDivergence (p : Momentum) (F : SymmetricComponents) (i : Fin 4) : ℝ :=
  ∑ j : Fin 4, p j*F i j

noncomputable def tensorTrace (F : SymmetricComponents) : ℝ :=
  ∑ i : Fin 4, F i i

noncomputable def linearSymbol (p : Momentum) (F : SymmetricComponents) (i j : Fin 4) : ℝ :=
  momentumSquared p*F i j-p j*momentumDivergence p F i
    -p i*(∑ k : Fin 4, p k*F k j)
    +indexDelta i j*(∑ k : Fin 4, p k*momentumDivergence p F k)

noncomputable def algebraicTraceFree (F : SymmetricComponents) (i j : Fin 4) : ℝ :=
  F i j-indexDelta i j*tensorTrace F/4

noncomputable def scalarStress (p : Momentum) (θ : ℝ) (i j : Fin 4) : ℝ :=
  (θ/3)*(indexDelta i j-p i*p j/momentumSquared p)

noncomputable def tensorSquared (F : SymmetricComponents) : ℝ :=
  ∑ i : Fin 4, ∑ j : Fin 4, (F i j)^2

set_option maxHeartbeats 2000000 in
theorem linear_symbol_is_transverse (p : Momentum) (F : SymmetricComponents) (i : Fin 4) :
    momentumDivergence p (linearSymbol p F) i=0 := by
  fin_cases i <;> norm_num [momentumDivergence,linearSymbol,momentumSquared,indexDelta,
    Fin.sum_univ_four] <;> ring

theorem equation_requires_transverse_source (p : Momentum) (F S : SymmetricComponents)
    (hEq : ∀ i j, linearSymbol p F i j=S i j) (i : Fin 4) :
    momentumDivergence p S i=0 := by
  have hS : S=linearSymbol p F := funext fun i => funext fun j => (hEq i j).symm
  rw [hS]
  exact linear_symbol_is_transverse p F i

theorem algebraic_trace_subtraction_divergence (p : Momentum) (S : SymmetricComponents) (i : Fin 4) :
    momentumDivergence p (algebraicTraceFree S) i=
      momentumDivergence p S i-(tensorTrace S/4)*p i := by
  fin_cases i <;> norm_num [momentumDivergence,algebraicTraceFree,indexDelta,
    Fin.sum_univ_four] <;> ring

theorem conserved_stress_source_requires_zero_trace (p : Momentum) (S : SymmetricComponents)
    (hp : momentumSquared p≠0) (hDiv : ∀ i, momentumDivergence p S i=0)
    (hSol : ∃ F : SymmetricComponents, ∀ i j, linearSymbol p F i j=algebraicTraceFree S i j) :
    tensorTrace S=0 := by
  by_contra hTrace
  obtain ⟨F,hEq⟩ := hSol
  have hZero (i : Fin 4) : p i=0 := by
    have hComponent := equation_requires_transverse_source p F (algebraicTraceFree S) hEq i
    rw [algebraic_trace_subtraction_divergence,hDiv i,zero_sub] at hComponent
    exact (mul_eq_zero.mp (neg_eq_zero.mp hComponent)).resolve_left
      (div_ne_zero hTrace (by norm_num))
  exact hp (by simp [momentumSquared,hZero])

theorem scalar_stress_is_transverse (p : Momentum) (θ : ℝ) (hp : momentumSquared p≠0) :
    ∀ i, momentumDivergence p (scalarStress p θ) i=0 := by
  intro i
  unfold momentumSquared at hp
  simp only [Fin.sum_univ_four] at hp
  fin_cases i <;> norm_num [momentumDivergence,scalarStress,momentumSquared,
    indexDelta,Fin.sum_univ_four] <;> field_simp [hp] <;> ring

theorem scalar_stress_trace_exact (p : Momentum) (θ : ℝ) (hp : momentumSquared p≠0) :
    tensorTrace (scalarStress p θ)=θ := by
  unfold momentumSquared at hp
  simp only [Fin.sum_univ_four] at hp
  norm_num [tensorTrace,scalarStress,momentumSquared,indexDelta,Fin.sum_univ_four]
  field_simp [hp] <;> ring

set_option maxHeartbeats 2000000 in
theorem scalar_stress_retained_algebraic_norm (p : Momentum) (θ : ℝ) (hp : momentumSquared p≠0) :
    tensorSquared (algebraicTraceFree (scalarStress p θ))=θ^2/12 := by
  unfold tensorSquared algebraicTraceFree
  simp_rw [scalar_stress_trace_exact p θ hp]
  unfold momentumSquared at hp
  simp only [Fin.sum_univ_four] at hp
  norm_num [scalarStress,momentumSquared,indexDelta,Fin.sum_univ_four]
  field_simp [hp] <;> ring

theorem scalar_stress_is_incompatible_with_equation (p : Momentum) (θ : ℝ)
    (hp : momentumSquared p≠0) (hθ : θ≠0) :
    ¬ ∃ F : SymmetricComponents,
      ∀ i j, linearSymbol p F i j=algebraicTraceFree (scalarStress p θ) i j := by
  intro hSol
  have hTrace := conserved_stress_source_requires_zero_trace p (scalarStress p θ) hp
    (scalar_stress_is_transverse p θ hp) hSol
  rw [scalar_stress_trace_exact p θ hp] at hTrace
  exact hθ hTrace

theorem linear_symbol_reduces_in_fock_gauge (p : Momentum) (F : SymmetricComponents)
    (hSym : ∀ i j, F i j=F j i) (hDiv : ∀ i, momentumDivergence p F i=0)
    (i j : Fin 4) :
    linearSymbol p F i j=momentumSquared p*F i j := by
  have hLeft : (∑ k : Fin 4, p k*F k j)=0 := by
    calc
      _ = momentumDivergence p F j := by
        unfold momentumDivergence
        apply Finset.sum_congr rfl
        intro k _
        rw [hSym k j]
      _ = 0 := hDiv j
  simp [linearSymbol,hLeft,hDiv]

theorem transverse_traceless_source_has_exact_fock_inverse
    (p : Momentum) (S : SymmetricComponents) (hp : momentumSquared p≠0)
    (hSym : ∀ i j, S i j=S j i) (hDiv : ∀ i, momentumDivergence p S i=0)
    (hTrace : tensorTrace S=0) :
    let F : SymmetricComponents := fun i j => S i j/momentumSquared p
    (∀ i j, F i j=F j i) ∧ (∀ i, momentumDivergence p F i=0) ∧
      tensorTrace F=0 ∧ (∀ i j, linearSymbol p F i j=S i j) := by
  dsimp only
  let F : SymmetricComponents := fun i j => S i j/momentumSquared p
  have hFsym (i j : Fin 4) : F i j=F j i := by
    unfold F
    rw [hSym i j]
  have hFdiv (i : Fin 4) : momentumDivergence p F i=0 := by
    unfold momentumDivergence F
    simp_rw [←mul_div_assoc]
    rw [←Finset.sum_div]
    change momentumDivergence p S i / momentumSquared p=0
    rw [hDiv i,zero_div]
  have hFtrace : tensorTrace F=0 := by
    unfold tensorTrace F
    rw [←Finset.sum_div]
    change tensorTrace S / momentumSquared p=0
    rw [hTrace,zero_div]
  refine ⟨hFsym,hFdiv,hFtrace,?_⟩
  intro i j
  change linearSymbol p F i j=S i j
  rw [linear_symbol_reduces_in_fock_gauge p F hFsym hFdiv i j]
  unfold F
  field_simp [hp]

end ImaginedCosmos.Census.QcdFockWard
