import SolutionQcdWickTensor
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
  sorry

theorem equation_requires_transverse_source (p : Momentum) (F S : SymmetricComponents)
    (hEq : ∀ i j, linearSymbol p F i j=S i j) (i : Fin 4) :
    momentumDivergence p S i=0 := by
  sorry

theorem algebraic_trace_subtraction_divergence (p : Momentum) (S : SymmetricComponents) (i : Fin 4) :
    momentumDivergence p (algebraicTraceFree S) i=
      momentumDivergence p S i-(tensorTrace S/4)*p i := by
  sorry

theorem conserved_stress_source_requires_zero_trace (p : Momentum) (S : SymmetricComponents)
    (hp : momentumSquared p≠0) (hDiv : ∀ i, momentumDivergence p S i=0)
    (hSol : ∃ F : SymmetricComponents, ∀ i j, linearSymbol p F i j=algebraicTraceFree S i j) :
    tensorTrace S=0 := by
  sorry

theorem scalar_stress_is_transverse (p : Momentum) (θ : ℝ) (hp : momentumSquared p≠0) :
    ∀ i, momentumDivergence p (scalarStress p θ) i=0 := by
  sorry

theorem scalar_stress_trace_exact (p : Momentum) (θ : ℝ) (hp : momentumSquared p≠0) :
    tensorTrace (scalarStress p θ)=θ := by
  sorry

set_option maxHeartbeats 2000000 in
theorem scalar_stress_retained_algebraic_norm (p : Momentum) (θ : ℝ) (hp : momentumSquared p≠0) :
    tensorSquared (algebraicTraceFree (scalarStress p θ))=θ^2/12 := by
  sorry

theorem scalar_stress_is_incompatible_with_equation (p : Momentum) (θ : ℝ)
    (hp : momentumSquared p≠0) (hθ : θ≠0) :
    ¬ ∃ F : SymmetricComponents,
      ∀ i j, linearSymbol p F i j=algebraicTraceFree (scalarStress p θ) i j := by
  sorry

theorem linear_symbol_reduces_in_fock_gauge (p : Momentum) (F : SymmetricComponents)
    (hSym : ∀ i j, F i j=F j i) (hDiv : ∀ i, momentumDivergence p F i=0)
    (i j : Fin 4) :
    linearSymbol p F i j=momentumSquared p*F i j := by
  sorry

theorem transverse_traceless_source_has_exact_fock_inverse
    (p : Momentum) (S : SymmetricComponents) (hp : momentumSquared p≠0)
    (hSym : ∀ i j, S i j=S j i) (hDiv : ∀ i, momentumDivergence p S i=0)
    (hTrace : tensorTrace S=0) :
    let F : SymmetricComponents := fun i j => S i j/momentumSquared p
    (∀ i j, F i j=F j i) ∧ (∀ i, momentumDivergence p F i=0) ∧
      tensorTrace F=0 ∧ (∀ i j, linearSymbol p F i j=S i j) := by
  sorry

end ImaginedCosmos.Census.QcdFockWard
