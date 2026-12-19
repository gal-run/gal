import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.DerivativeTest
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Topology.Order.IntermediateValue
namespace ImaginedCosmos.Census.NeutrinoCW

open Filter Set
open scoped Topology

noncomputable def normalPotential (δ x : ℝ) : ℝ :=
  (x-1+δ)^2/δ-x^4*Real.log (x^2)

noncomputable def normalFirst (δ x : ℝ) : ℝ :=
  2*(x-1+δ)/δ-x^3*(4*Real.log (x^2)+2)

noncomputable def normalSecond (δ x : ℝ) : ℝ :=
  2/δ-x^2*(12*Real.log (x^2)+14)

noncomputable def publishedPotential (C m2 y v0 v φ : ℝ) : ℝ :=
  C+m2*(φ-v0)^2/2-(y*φ)^4*Real.log ((φ/v)^2)/(32*Real.pi^2)

noncomputable def loopNormalization (y v : ℝ) : ℝ :=
  (y*v)^4/(32*Real.pi^2)

noncomputable def loopMassScale (y v : ℝ) : ℝ :=
  y^4*v^2/(16*Real.pi^2)

theorem normal_potential_first_derivative (δ x : ℝ) (hx : 0<x) :
    HasDerivAt (normalPotential δ) (normalFirst δ x) x := by
  sorry

theorem normal_potential_second_derivative (δ x : ℝ) (hx : 0<x) :
    HasDerivAt (normalFirst δ) (normalSecond δ x) x := by
  sorry

theorem normal_potential_third_derivative (δ x : ℝ) (hx : 0<x) :
    HasDerivAt (normalSecond δ) (-x*(24*Real.log (x^2)+52)) x := by
  sorry

theorem normal_stationary_jet (δ : ℝ) (hδ : 0<δ) :
    normalPotential δ 1=δ ∧
    HasDerivAt (normalPotential δ) 0 1 ∧
    HasDerivAt (deriv (normalPotential δ)) (2/δ-14) 1 ∧
    HasDerivAt (deriv (deriv (normalPotential δ))) (-52) 1 := by
  sorry

theorem normalized_positive_curvature_iff (δ : ℝ) (hδ : 0<δ) :
    0<normalSecond δ 1 ↔ δ<1/7 := by
  sorry

theorem normalized_no_minimum_above_threshold (δ : ℝ) (hδ : 0<δ) (hBound : 1/7≤δ) :
    ¬IsLocalMin (normalPotential δ) 1 := by
  sorry

theorem cold_neutrino_interval_stiffness (δ x : ℝ)
    (hδ : 0<δ) (hStable : δ<1/7) (hx : x∈Icc (1-δ) 1) :
    0<2/δ-14 ∧ 2/δ-14≤normalSecond δ x := by
  sorry

theorem cold_neutrino_load_capacity_positive (δ : ℝ)
    (hδ : 0<δ) (hStable : δ<1/7) :
    0< -normalFirst δ (1-δ) := by
  sorry

theorem cold_neutrino_source_has_unique_stationary_response (δ ℓ : ℝ)
    (hδ : 0<δ) (hStable : δ<1/7) (hℓ : 0≤ℓ) (hCap : ℓ≤ -normalFirst δ (1-δ)) :
    ∃! x : ℝ, x∈Icc (1-δ) 1 ∧ HasDerivAt (fun y => normalPotential δ y+ℓ*y) 0 x ∧
      (2/δ-14)*(1-x)≤ℓ := by
  sorry

theorem published_potential_normalization (C y v δ φ : ℝ)
    (hv : 0<v) (hδ : 0<δ) :
    publishedPotential C (loopMassScale y v/δ) y ((1-δ)*v) v φ =
      C+loopNormalization y v*normalPotential δ (φ/v) := by
  sorry

theorem physical_potential_derivative_jet (C y v δ : ℝ)
    (hv : 0<v) (hδ : 0<δ) :
    let V := publishedPotential C (loopMassScale y v/δ) y ((1-δ)*v) v
    V v=C+loopNormalization y v*δ ∧
    HasDerivAt V 0 v ∧
    HasDerivAt (deriv V) (loopMassScale y v/δ*(1-7*δ)) v := by
  sorry

theorem positive_physical_curvature_region (y v δ : ℝ)
    (hy : 0<y) (hv : 0<v) (hδ : 0<δ) :
    0<loopMassScale y v/δ*(1-7*δ) ↔ δ<1/7 := by
  sorry

theorem positive_physical_curvature_gives_local_minimum (C y v δ : ℝ)
    (hy : 0<y) (hv : 0<v) (hδ : 0<δ) (hStable : δ<1/7) :
    IsLocalMin (publishedPotential C (loopMassScale y v/δ) y ((1-δ)*v) v) v := by
  sorry

theorem physical_curvature_exact_density (y v δ : ℝ) (hy : 0<y) (hv : 0<v) (hδ : 0<δ) :
    let κ := loopMassScale y v/δ*(1-7*δ)
    loopNormalization y v*δ =
      y^2*(y*v)^6/(512*Real.pi^4*(κ+7*loopMassScale y v)) := by
  sorry

theorem physical_mass_approximation_overestimate (y v δ : ℝ) (hy : 0<y) (hv : 0<v)
    (hδ : 0<δ) (hStable : δ<1/7) :
    let κ := loopMassScale y v/δ*(1-7*δ)
    y^2*(y*v)^6/(512*Real.pi^4*κ) =
      loopNormalization y v*δ/(1-7*δ) := by
  sorry

theorem fixed_neutrino_mass_admits_every_stable_density (y v ρ : ℝ)
    (hy : 0<y) (hv : 0<v) (hρ : 0<ρ) (hUpper : ρ<loopNormalization y v/7) :
    ∃ δ, 0<δ ∧ δ<1/7 ∧
      let V := publishedPotential 0 (loopMassScale y v/δ) y ((1-δ)*v) v
      V v=ρ ∧ HasDerivAt V 0 v ∧
      HasDerivAt (deriv V) (loopMassScale y v/δ*(1-7*δ)) v ∧
      0<loopMassScale y v/δ*(1-7*δ) := by
  sorry

theorem finite_constant_transmits_to_stationary_curvature (C D m2 y v0 v M H J : ℝ)
    (hV : 3*M^2*H^2=publishedPotential C m2 y v0 v v)
    (hW : 3*M^2*J^2=publishedPotential (C+D) m2 y v0 v v) :
    3*M^2*J^2-3*M^2*H^2=D ∧
    deriv (publishedPotential (C+D) m2 y v0 v)=deriv (publishedPotential C m2 y v0 v) := by
  sorry

noncomputable def massCalibratedScalePotential (δ s x : ℝ) : ℝ :=
  (1-4*s)*(x-1+δ)^2/δ-x^4*Real.log ((x/Real.exp s)^2)

noncomputable def scalePotentialCorrection (δ s x : ℝ) : ℝ :=
  2*s*x^4-4*s*(x-1+δ)^2/δ

theorem mass_calibration_leaves_quartic_scale_shift (δ s x : ℝ) (hx : x≠0) :
    massCalibratedScalePotential δ s x=normalPotential δ x+scalePotentialCorrection δ s x := by
  sorry

theorem quartic_running_cancels_explicit_scale_dependence (δ s x : ℝ) (hx : x≠0) :
    (x-1+δ)^2/δ-x^4*(Real.log ((x/Real.exp s)^2)+2*s)=normalPotential δ x := by
  sorry

theorem mass_calibrated_scale_changes_energy_and_curvature (δ s : ℝ) (hδ : 0<δ) :
    massCalibratedScalePotential δ s 1=δ+2*s*(1-2*δ) ∧
    HasDerivAt (massCalibratedScalePotential δ s) 0 1 ∧
    HasDerivAt (deriv (massCalibratedScalePotential δ s))
      (2/δ-14+8*s*(3-1/δ)) 1 := by
  sorry

end ImaginedCosmos.Census.NeutrinoCW
