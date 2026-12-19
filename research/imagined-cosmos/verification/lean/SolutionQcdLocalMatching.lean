import SolutionQcdFockWard
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.QcdLocalMatching

open scoped BigOperators
open MeasureTheory intervalIntegral
open ImaginedCosmos.Census.QcdWickTensor (indexDelta)
open ImaginedCosmos.Census.QcdFockWard (Momentum momentumSquared)

noncomputable def transversePolynomial (p : Momentum) (i j : Fin 4) : ℝ :=
  momentumSquared p*indexDelta i j-p i*p j

noncomputable def spinTwoContact (p : Momentum) (i j k l : Fin 4) : ℝ :=
  (transversePolynomial p i k*transversePolynomial p j l+
    transversePolynomial p i l*transversePolynomial p j k)/2-
    transversePolynomial p i j*transversePolynomial p k l/3

noncomputable def sharpContactShift (c R : ℝ) : ℝ :=
  (1/(8*Real.pi^2))*∫ r in (0:ℝ)..R, 5*c*r^5

noncomputable def shiftedCutoff (base c R : ℝ) : ℝ :=
  base+sharpContactShift c R

noncomputable def cutoffContrast (baseR baseS R S : ℝ) : ℝ :=
  baseR*S^6-baseS*R^6

theorem transverse_polynomial_annihilates_momentum (p : Momentum) (j : Fin 4) :
    (∑ i : Fin 4, p i*transversePolynomial p i j)=0 := by
  fin_cases j <;> norm_num [transversePolynomial,momentumSquared,indexDelta,Fin.sum_univ_four] <;> ring

theorem transverse_polynomial_trace (p : Momentum) :
    (∑ i : Fin 4, transversePolynomial p i i)=3*momentumSquared p := by
  norm_num [transversePolynomial,momentumSquared,indexDelta,Fin.sum_univ_four] <;> ring

set_option maxHeartbeats 2000000 in
theorem transverse_polynomial_scaled_idempotence (p : Momentum) (j k : Fin 4) :
    (∑ i : Fin 4, transversePolynomial p i j*transversePolynomial p i k)=
      momentumSquared p*transversePolynomial p j k := by
  fin_cases j <;> fin_cases k <;>
    norm_num [transversePolynomial,momentumSquared,indexDelta,Fin.sum_univ_four] <;> ring

theorem spin_two_contact_is_transverse (p : Momentum) (j k l : Fin 4) :
    (∑ i : Fin 4, p i*spinTwoContact p i j k l)=0 := by
  calc
    _ =
        ((∑ i : Fin 4, p i*transversePolynomial p i k)*transversePolynomial p j l+
          (∑ i : Fin 4, p i*transversePolynomial p i l)*transversePolynomial p j k)/2-
          (∑ i : Fin 4, p i*transversePolynomial p i j)*transversePolynomial p k l/3 := by
      norm_num [spinTwoContact,Fin.sum_univ_four] <;> ring
    _ = 0 := by simp [transverse_polynomial_annihilates_momentum]

theorem spin_two_contact_has_zero_pair_trace (p : Momentum) (k l : Fin 4) :
    (∑ i : Fin 4, spinTwoContact p i i k l)=0 := by
  calc
    _ = (∑ i : Fin 4, transversePolynomial p i k*transversePolynomial p i l)-
        (∑ i : Fin 4, transversePolynomial p i i)*transversePolynomial p k l/3 := by
      norm_num [spinTwoContact,Fin.sum_univ_four] <;> ring
    _ = 0 := by
      rw [transverse_polynomial_scaled_idempotence,transverse_polynomial_trace]
      ring

set_option maxHeartbeats 2000000 in
theorem spin_two_contact_contraction (p : Momentum) :
    (∑ i : Fin 4, ∑ j : Fin 4, spinTwoContact p i j i j)=5*(momentumSquared p)^2 := by
  norm_num [spinTwoContact,transversePolynomial,momentumSquared,indexDelta,Fin.sum_univ_four] <;> ring

theorem sharp_contact_shift_exact (c R : ℝ) :
    sharpContactShift c R=5*c*R^6/(48*Real.pi^2) := by
  unfold sharpContactShift
  rw [intervalIntegral.integral_const_mul,integral_pow]
  norm_num
  field_simp [Real.pi_ne_zero] <;> ring

theorem sharp_contact_can_set_any_unmatched_value (base target R : ℝ) (hR : 0<R) :
    ∃ c, shiftedCutoff base c R=target := by
  refine ⟨(target-base)*(48*Real.pi^2)/(5*R^6),?_⟩
  unfold shiftedCutoff
  rw [sharp_contact_shift_exact]
  field_simp [hR.ne',Real.pi_ne_zero] <;> ring

theorem two_cutoffs_cancel_same_contact (baseR baseS c R S : ℝ) :
    cutoffContrast (shiftedCutoff baseR c R) (shiftedCutoff baseS c S) R S=
      cutoffContrast baseR baseS R S := by
  unfold cutoffContrast shiftedCutoff
  simp only [sharp_contact_shift_exact]
  field_simp [Real.pi_ne_zero] <;> ring

end ImaginedCosmos.Census.QcdLocalMatching
