import SolutionQcdFockWard
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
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
  sorry

theorem transverse_polynomial_trace (p : Momentum) :
    (∑ i : Fin 4, transversePolynomial p i i)=3*momentumSquared p := by
  sorry

set_option maxHeartbeats 2000000 in
theorem transverse_polynomial_scaled_idempotence (p : Momentum) (j k : Fin 4) :
    (∑ i : Fin 4, transversePolynomial p i j*transversePolynomial p i k)=
      momentumSquared p*transversePolynomial p j k := by
  sorry

theorem spin_two_contact_is_transverse (p : Momentum) (j k l : Fin 4) :
    (∑ i : Fin 4, p i*spinTwoContact p i j k l)=0 := by
  sorry

theorem spin_two_contact_has_zero_pair_trace (p : Momentum) (k l : Fin 4) :
    (∑ i : Fin 4, spinTwoContact p i i k l)=0 := by
  sorry

set_option maxHeartbeats 2000000 in
theorem spin_two_contact_contraction (p : Momentum) :
    (∑ i : Fin 4, ∑ j : Fin 4, spinTwoContact p i j i j)=5*(momentumSquared p)^2 := by
  sorry

theorem sharp_contact_shift_exact (c R : ℝ) :
    sharpContactShift c R=5*c*R^6/(48*Real.pi^2) := by
  sorry

theorem sharp_contact_can_set_any_unmatched_value (base target R : ℝ) (hR : 0<R) :
    ∃ c, shiftedCutoff base c R=target := by
  sorry

theorem two_cutoffs_cancel_same_contact (baseR baseS c R S : ℝ) :
    cutoffContrast (shiftedCutoff baseR c R) (shiftedCutoff baseS c S) R S=
      cutoffContrast baseR baseS R S := by
  sorry

end ImaginedCosmos.Census.QcdLocalMatching
