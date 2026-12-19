import SolutionMetricFR
import SolutionStab
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
namespace ImaginedCosmos.Census.MetricFR

open Set

noncomputable def matterConformalFactor (M φ : ℝ) : ℝ := Real.exp (-φ/(Real.sqrt 6*M))

noncomputable def massNormalizedMatterCoupling (M φ : ℝ) : ℝ :=
  M*deriv (fun y => Real.log (matterConformalFactor M y)) φ

noncomputable def affineKineticLagrangian (N U X : ℝ) : ℝ := N*X-U

noncomputable def curvatureKineticNormalization (M D S : ℝ) : ℝ :=
  (Real.sqrt (3/2)*M*S/D)^2

theorem metric_weyl_action_density_identity (M V r curvedJ curvedE divergence gradLogSq : ℝ) (F D : ℝ→ℝ)
    (hD : 0<D r)
    (hWeyl : curvedJ=D r*(curvedE+3*divergence-(3/2)*gradLogSq)) :
    (M^2*(D r*curvedJ-(r*D r-F r))/2-V)/(D r)^2 =
      M^2*curvedE/2+(3*M^2/2)*divergence-
        (Real.sqrt (3/2)*M)^2*gradLogSq/2-einsteinPotential M V F D r := by
  sorry

theorem affine_lagrangian_actual_principal_coefficients (N U X : ℝ) :
    deriv (affineKineticLagrangian N U) X +
      2*X*deriv (deriv (affineKineticLagrangian N U)) X=N ∧
    deriv (affineKineticLagrangian N U) X=N := by
  sorry

theorem exact_curvature_coordinate_kinetic_normalization (M r s : ℝ) (D : ℝ→ℝ)
    (hM : 0<M) (hS : s≠0) (hD : HasDerivAt D s r) (hPositive : 0<D r) :
    (deriv (canonicalScalar M D) r)^2=curvatureKineticNormalization M (D r) s ∧
    0<curvatureKineticNormalization M (D r) s := by
  sorry

theorem matter_conformal_factor_inverts_metric_factor (M r : ℝ) (D : ℝ→ℝ)
    (hM : 0<M) (hD : 0<D r) :
    (matterConformalFactor M (canonicalScalar M D r))^2*D r=1 := by
  sorry

theorem scalaron_mass_normalized_matter_coupling (M φ : ℝ) (hM : 0<M) :
    massNormalizedMatterCoupling M φ=-1/Real.sqrt 6 := by
  sorry

theorem scalaron_mass_normalized_matter_coupling_square (M φ : ℝ) (hM : 0<M) :
    (massNormalizedMatterCoupling M φ)^2=1/6 := by
  sorry

noncomputable def yukawaPotential (α μ r : ℝ) : ℝ :=
  -(1+2*α^2*Real.exp (-μ*r))/r

noncomputable def yukawaForceRatio (α μ r : ℝ) : ℝ :=
  1+2*α^2*(1+μ*r)*Real.exp (-μ*r)

theorem yukawa_force_ratio_is_actual_radial_derivative (α μ r : ℝ) (hr : r≠0) :
    HasDerivAt (yukawaPotential α μ) (yukawaForceRatio α μ r/r^2) r := by
  sorry

theorem metric_scalaron_unscreened_force_bounds (M φ μ r : ℝ) (hM : 0<M) (hμ : 0≤μ) (hr : 0<r) :
    1<yukawaForceRatio (massNormalizedMatterCoupling M φ) μ r ∧
      yukawaForceRatio (massNormalizedMatterCoupling M φ) μ r≤4/3 := by
  sorry

theorem fR_derived_principal_coefficients_satisfy_existing_A4 (M r s U X : ℝ) (D : ℝ→ℝ)
    (hM : 0<M) (hS : s≠0) (hD : HasDerivAt D s r) (hPositive : 0<D r) :
    let L := affineKineticLagrangian ((deriv (canonicalScalar M D) r)^2) U
    ImaginedCosmos.Census.Stab.Stable (deriv L X+2*X*deriv (deriv L) X) (deriv L X) ∧
      ImaginedCosmos.Census.Stab.soundSpeedSq (deriv L X+2*X*deriv (deriv L) X) (deriv L X)=1 := by
  sorry

theorem hs_fixed_action_positive_branch_satisfies_A4 (M c k V r U X : ℝ) (hM : 0<M)
    (hc : 1<c) (hk : 0<k) (hr : 0<r) (hV : 0≤V)
    (hStationary : stationaryVacuum M (hsAction c k) (hsFirst c k) r=V) :
    let L := affineKineticLagrangian ((deriv (canonicalScalar M (hsFirst c k)) r)^2) U
    ImaginedCosmos.Census.Stab.Stable (deriv L X+2*X*deriv (deriv L) X) (deriv L X) ∧
      ImaginedCosmos.Census.Stab.soundSpeedSq (deriv L X+2*X*deriv (deriv L) X) (deriv L X)=1 := by
  sorry

theorem scalaron_massless_force_matches_existing_A4 (M φ : ℝ) (hM : 0<M) :
    ImaginedCosmos.Census.Stab.forceRatio (massNormalizedMatterCoupling M φ)=4/3 := by
  sorry

end ImaginedCosmos.Census.MetricFR
