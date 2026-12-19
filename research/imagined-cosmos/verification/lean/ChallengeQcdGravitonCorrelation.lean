import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Gaussian.GaussianIntegral
import Mathlib.MeasureTheory.Integral.Gamma
namespace ImaginedCosmos.Census.QcdGraviton

open Filter Set MeasureTheory
open scoped Topology

noncomputable def radialFunctional (L : ℝ) (D : ℝ→ℝ) : ℝ :=
  (1/(2*L^2)) * ∫ r in Ioi (0:ℝ), r*(D r)^2

noncomputable def decayProfile (p c r : ℝ) : ℝ := Real.exp (-c*r^p)

noncomputable def weightedMoment (p c : ℝ) : ℝ :=
  ∫ r in Ioi (0:ℝ), r*decayProfile p c r

theorem radial_kernel_moment (p c : ℝ) (hp : 0<p) (hc : 0<c) :
    IntegrableOn (fun r => r*decayProfile p c r) (Ioi 0) ∧
    weightedMoment p c=c^(-(2:ℝ)/p)*(1/p)*Real.Gamma (2/p) := by
  sorry

theorem difference_profile_radial_functional (L p a b : ℝ)
    (hp : 0<p) (ha : 0<a) (hb : 0<b) :
    radialFunctional L (fun r => decayProfile p a r-decayProfile p b r)=
      (1/(2*L^2))*(weightedMoment p (2*a)+weightedMoment p (2*b)-2*weightedMoment p (a+b)) := by
  sorry

theorem weighted_exponential_moment (c : ℝ) (hc : 0<c) :
    weightedMoment 1 c=1/c^2 := by
  sorry

theorem weighted_gaussian_moment (c : ℝ) (hc : 0<c) :
    weightedMoment 2 c=1/(2*c) := by
  sorry

theorem exponential_profile_width_formula (L a b : ℝ)
    (hL : 0<L) (ha : 0<a) (hb : 0<b) :
    radialFunctional L (fun r => Real.exp (-r/a)-Real.exp (-r/b))=
      (a-b)^2*(a^2+4*a*b+b^2)/(8*L^2*(a+b)^2) := by
  sorry

theorem gaussian_profile_width_formula (L a b : ℝ)
    (hL : 0<L) (ha : 0<a) (hb : 0<b) :
    radialFunctional L (fun r => Real.exp (-(r/a)^2)-Real.exp (-(r/b)^2))=
      (a^2-b^2)^2/(8*L^2*(a^2+b^2)) := by
  sorry

theorem equal_profile_width_inputs_do_not_fix_radial_functional :
    radialFunctional 1 (fun r => Real.exp (-r/1)-Real.exp (-r/2)) ≠
      radialFunctional 1 (fun r => Real.exp (-(r/1)^2)-Real.exp (-(r/2)^2)) := by
  sorry

noncomputable def slowProfile (L r : ℝ) : ℝ := Real.exp (-r/L)

noncomputable def referenceMixture (L r : ℝ) : ℝ :=
  (slowProfile L r+(slowProfile L r)^2+(slowProfile L r)^3)/3

noncomputable def shiftedMixture (L t r : ℝ) : ℝ :=
  let E := slowProfile L r
  (1/3+t)*E+(1/3-2*t)*E^2+(1/3+t)*E^3

noncomputable def mixtureDifferenceShape (L r : ℝ) : ℝ :=
  slowProfile L r*(1-slowProfile L r)^2

theorem mixture_unit_normalization_and_positive_weights (L t : ℝ) (ht : |t|<1/6) :
    referenceMixture L 0=1 ∧ shiftedMixture L t 0=1 ∧
      0<1/3+t ∧ 0<1/3-2*t := by
  sorry

theorem exact_mixture_difference (L t r : ℝ) :
    referenceMixture L r-shiftedMixture L t r = -t*mixtureDifferenceShape L r := by
  sorry

theorem normalized_mixture_energies_vary_quadratically (L t : ℝ) :
    radialFunctional L (fun r => referenceMixture L r-shiftedMixture L t r)=
      t^2*radialFunctional L (mixtureDifferenceShape L) := by
  sorry

theorem matched_mixture_exact_functional (L : ℝ) (hL : 0<L) :
    radialFunctional L (mixtureDifferenceShape L)=29/1200 := by
  sorry

theorem normalized_mixtures_share_initial_slope (L t : ℝ) :
    HasDerivAt (referenceMixture L) (-2/L) 0 ∧
      HasDerivAt (shiftedMixture L t) (-2/L) 0 := by
  sorry

theorem normalized_mixtures_share_longest_decay_scale (L t : ℝ) (hL : 0<L) :
    Tendsto (fun r => referenceMixture L r/slowProfile L r) atTop (𝓝 (1/3)) ∧
      Tendsto (fun r => shiftedMixture L t r/slowProfile L r) atTop (𝓝 (1/3+t)) := by
  sorry

theorem matched_mixture_shape_integrable_positive (L : ℝ) (hL : 0<L) :
    IntegrableOn (fun r => r*(mixtureDifferenceShape L r)^2) (Ioi 0) ∧
      0<radialFunctional L (mixtureDifferenceShape L) := by
  sorry

theorem every_positive_value_below_matched_mixture_bound (L ρ : ℝ)
    (hL : 0<L) (hρ : 0<ρ) (hUpper : ρ<radialFunctional L (mixtureDifferenceShape L)/36) :
    ∃! t : ℝ, 0<t ∧ t<1/6 ∧
      radialFunctional L (fun r => referenceMixture L r-shiftedMixture L t r)=ρ := by
  sorry

end ImaginedCosmos.Census.QcdGraviton
