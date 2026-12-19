import SolutionMetricFR
import SolutionStab
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hCanonical : (Real.sqrt (3/2)*M)^2=(3/2)*M^2 := by
    rw [mul_pow,Real.sq_sqrt (by norm_num : (0:ℝ)≤3/2)]
  rw [hWeyl,hCanonical]
  unfold einsteinPotential
  field_simp [hD.ne'] <;> ring

theorem affine_lagrangian_actual_principal_coefficients (N U X : ℝ) :
    deriv (affineKineticLagrangian N U) X +
      2*X*deriv (deriv (affineKineticLagrangian N U)) X=N ∧
    deriv (affineKineticLagrangian N U) X=N := by
  have hAt (x : ℝ) : HasDerivAt (affineKineticLagrangian N U) N x := by
    have hId : HasDerivAt (fun y : ℝ => y) 1 x := hasDerivAt_id x
    have h := (hId.const_mul N).sub_const U
    change HasDerivAt (fun y : ℝ => N*y-U) N x
    simpa only [mul_one] using h
  have hFun : deriv (affineKineticLagrangian N U)=(fun _ => N) :=
    funext (fun x => (hAt x).deriv)
  rw [hFun]
  simp

theorem exact_curvature_coordinate_kinetic_normalization (M r s : ℝ) (D : ℝ→ℝ)
    (hM : 0<M) (hS : s≠0) (hD : HasDerivAt D s r) (hPositive : 0<D r) :
    (deriv (canonicalScalar M D) r)^2=curvatureKineticNormalization M (D r) s ∧
    0<curvatureKineticNormalization M (D r) s := by
  rw [(canonical_scalar_derivative M r s D hD hPositive).deriv]
  constructor
  · rfl
  · unfold curvatureKineticNormalization
    exact sq_pos_of_ne_zero (div_ne_zero (mul_ne_zero
      (mul_ne_zero (Real.sqrt_pos.mpr (by norm_num : (0:ℝ)<3/2)).ne' hM.ne') hS) hPositive.ne')

private theorem sqrt_six_eq_two_sqrt_three_halves :
    Real.sqrt 6=2*Real.sqrt (3/2) := by
  have h₆ := Real.sq_sqrt (by norm_num : (0:ℝ)≤6)
  have h₃ := Real.sq_sqrt (by norm_num : (0:ℝ)≤3/2)
  have h := mul_eq_zero.mp (show (Real.sqrt 6-2*Real.sqrt (3/2))*(Real.sqrt 6+2*Real.sqrt (3/2))=0
    by nlinarith only [h₆,h₃])
  exact sub_eq_zero.mp (h.resolve_right (show 0<Real.sqrt 6+2*Real.sqrt (3/2) by positivity).ne')

theorem matter_conformal_factor_inverts_metric_factor (M r : ℝ) (D : ℝ→ℝ)
    (hM : 0<M) (hD : 0<D r) :
    (matterConformalFactor M (canonicalScalar M D r))^2*D r=1 := by
  unfold matterConformalFactor canonicalScalar
  rw [pow_two,←Real.exp_add]
  have hSQ := sqrt_six_eq_two_sqrt_three_halves
  have hDen : Real.sqrt (3/2)≠0 := (show 0<Real.sqrt (3/2) by positivity).ne'
  have hExponent : -(Real.sqrt (3/2)*M*Real.log (D r))/(Real.sqrt 6*M) +
      -(Real.sqrt (3/2)*M*Real.log (D r))/(Real.sqrt 6*M) = -Real.log (D r) := by
    rw [hSQ]
    field_simp [hDen,hM.ne']
    ring
  rw [hExponent,Real.exp_neg,Real.exp_log hD]
  exact inv_mul_cancel₀ hD.ne'

theorem scalaron_mass_normalized_matter_coupling (M φ : ℝ) (hM : 0<M) :
    massNormalizedMatterCoupling M φ=-1/Real.sqrt 6 := by
  unfold massNormalizedMatterCoupling
  have hFun : (fun y => Real.log (matterConformalFactor M y))=
      (fun y => -y/(Real.sqrt 6*M)) := by
    funext y
    simp [matterConformalFactor]
  rw [hFun]
  have hId : HasDerivAt (fun y : ℝ => y) 1 φ := hasDerivAt_id φ
  have hNeg : HasDerivAt (fun y : ℝ => -y) (-1) φ := hId.neg
  have hD : deriv (fun y : ℝ => -y/(Real.sqrt 6*M)) φ=-1/(Real.sqrt 6*M) :=
    (hNeg.div_const (Real.sqrt 6*M)).deriv
  rw [hD]
  have hs : Real.sqrt 6≠0 := (show 0<Real.sqrt 6 by positivity).ne'
  field_simp [hM.ne',hs]

theorem scalaron_mass_normalized_matter_coupling_square (M φ : ℝ) (hM : 0<M) :
    (massNormalizedMatterCoupling M φ)^2=1/6 := by
  rw [scalaron_mass_normalized_matter_coupling M φ hM,div_pow,neg_sq,one_pow,Real.sq_sqrt (by norm_num)]

noncomputable def yukawaPotential (α μ r : ℝ) : ℝ :=
  -(1+2*α^2*Real.exp (-μ*r))/r

noncomputable def yukawaForceRatio (α μ r : ℝ) : ℝ :=
  1+2*α^2*(1+μ*r)*Real.exp (-μ*r)

theorem yukawa_force_ratio_is_actual_radial_derivative (α μ r : ℝ) (hr : r≠0) :
    HasDerivAt (yukawaPotential α μ) (yukawaForceRatio α μ r/r^2) r := by
  have hid : HasDerivAt (id : ℝ→ℝ) 1 r := hasDerivAt_id r
  have hE := (hid.const_mul (-μ)).exp
  have hN := ((hE.const_mul (2*α^2)).const_add 1).neg
  convert hN.div hid hr using 1
  · rfl
  · simp only [yukawaForceRatio,id_eq]
    norm_num
    ring

theorem metric_scalaron_unscreened_force_bounds (M φ μ r : ℝ) (hM : 0<M) (hμ : 0≤μ) (hr : 0<r) :
    1<yukawaForceRatio (massNormalizedMatterCoupling M φ) μ r ∧
      yukawaForceRatio (massNormalizedMatterCoupling M φ) μ r≤4/3 := by
  unfold yukawaForceRatio
  rw [scalaron_mass_normalized_matter_coupling_square M φ hM]
  have hX : 0≤μ*r := mul_nonneg hμ hr.le
  have hP : 0<(1+μ*r)*Real.exp (-μ*r) :=
    mul_pos (by linarith only [hX]) (Real.exp_pos _)
  have hU := mul_le_mul_of_nonneg_right (Real.add_one_le_exp (μ*r)) (Real.exp_pos (-μ*r)).le
  rw [←Real.exp_add] at hU
  simp only [neg_mul,add_neg_cancel,Real.exp_zero] at hU
  rw [add_comm (μ*r) (1:ℝ)] at hU
  have hUpper : (1+μ*r)*Real.exp (-μ*r)≤1 := by simpa only [neg_mul] using hU
  constructor <;> linarith only [hP,hUpper]

theorem fR_derived_principal_coefficients_satisfy_existing_A4 (M r s U X : ℝ) (D : ℝ→ℝ)
    (hM : 0<M) (hS : s≠0) (hD : HasDerivAt D s r) (hPositive : 0<D r) :
    let L := affineKineticLagrangian ((deriv (canonicalScalar M D) r)^2) U
    ImaginedCosmos.Census.Stab.Stable (deriv L X+2*X*deriv (deriv L) X) (deriv L X) ∧
      ImaginedCosmos.Census.Stab.soundSpeedSq (deriv L X+2*X*deriv (deriv L) X) (deriv L X)=1 := by
  let N := (deriv (canonicalScalar M D) r)^2
  let L := affineKineticLagrangian N U
  change ImaginedCosmos.Census.Stab.Stable (deriv L X+2*X*deriv (deriv L) X) (deriv L X) ∧
    ImaginedCosmos.Census.Stab.soundSpeedSq (deriv L X+2*X*deriv (deriv L) X) (deriv L X)=1
  obtain ⟨ha,hb⟩ := affine_lagrangian_actual_principal_coefficients N U X
  change deriv L X+2*X*deriv (deriv L) X=N at ha
  change deriv L X=N at hb
  rw [ha,hb]
  obtain ⟨hNorm,hpos⟩ := exact_curvature_coordinate_kinetic_normalization M r s D hM hS hD hPositive
  have hN : 0<N := by
    change 0<(deriv (canonicalScalar M D) r)^2
    rw [hNorm]
    exact hpos
  have hSpeed : ImaginedCosmos.Census.Stab.soundSpeedSq N N=1 := by
    unfold ImaginedCosmos.Census.Stab.soundSpeedSq
    exact div_self hN.ne'
  refine ⟨?_,hSpeed⟩
  unfold ImaginedCosmos.Census.Stab.Stable
  rw [hSpeed]
  exact ⟨hN,by norm_num⟩

theorem hs_fixed_action_positive_branch_satisfies_A4 (M c k V r U X : ℝ) (hM : 0<M)
    (hc : 1<c) (hk : 0<k) (hr : 0<r) (hV : 0≤V)
    (hStationary : stationaryVacuum M (hsAction c k) (hsFirst c k) r=V) :
    let L := affineKineticLagrangian ((deriv (canonicalScalar M (hsFirst c k)) r)^2) U
    ImaginedCosmos.Census.Stab.Stable (deriv L X+2*X*deriv (deriv L) X) (deriv L X) ∧
      ImaginedCosmos.Census.Stab.soundSpeedSq (deriv L X+2*X*deriv (deriv L) X) (deriv L X)=1 := by
  obtain ⟨r₀,⟨hr₀,hZero⟩,_⟩ := hs_positive_de_sitter_unique M c k hM hc hk
  have hRoot := (hs_zero_vacuum_branch_equation M c k r₀ hM hk hr₀).1 hZero
  have hNonnegative : 0 ≤ stationaryVacuum M (hsAction c k) (hsFirst c k) r :=
    hStationary.symm ▸ hV
  have hOrder := hs_positive_vacuum_requires_upper_branch M c k r₀ r hM hc hk hr₀ hr hRoot hNonnegative
  obtain ⟨hT,hS,_,_⟩ := hs_all_rates_above_stationary_have_positive_coefficients c k r₀ r hk hr₀ hOrder hRoot
  have hd : 1+k*r≠0 := (show 0<1+k*r by positivity).ne'
  exact fR_derived_principal_coefficients_satisfy_existing_A4 M r _ U X (hsFirst c k) hM hS.ne'
    (hs_second_derivative c k r hd) hT

theorem scalaron_massless_force_matches_existing_A4 (M φ : ℝ) (hM : 0<M) :
    ImaginedCosmos.Census.Stab.forceRatio (massNormalizedMatterCoupling M φ)=4/3 := by
  unfold ImaginedCosmos.Census.Stab.forceRatio
  rw [scalaron_mass_normalized_matter_coupling_square M φ hM]
  norm_num

end ImaginedCosmos.Census.MetricFR
