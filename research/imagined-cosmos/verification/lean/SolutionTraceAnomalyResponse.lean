import SolutionTraceAnomaly
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FunProp
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.TraceAnomaly

open Set

theorem species_cutoff_bounds_anomaly_fraction (M c h N C cut : ℝ)
    (hc : 0≤c) (hh : 0≤h) (hEFT : h≤cut)
    (hCount : c≤62*N/(360*(4*Real.pi)^2))
    (hCut : cut^2*N≤C^2*M^2) (hConvention : C^2≤8*Real.pi) :
    2*c*h^2≤M^2/16 := by
  let Q : ℝ := 360*(4*Real.pi)^2
  have hQ : 0<Q := by unfold Q; positivity
  have hCoeff : 124*C^2 ≤ Q/16 := by
    have hcPoints := mul_le_mul_of_nonneg_left hConvention (by norm_num : (0:ℝ)≤124)
    have hPiGap : 0<Real.pi*(Real.pi-3) := mul_pos Real.pi_pos (sub_pos.mpr Real.pi_gt_three)
    unfold Q
    nlinarith only [hcPoints,hPiGap,Real.pi_pos]
  have hCount' : c*Q≤62*N := (le_div_iff₀ hQ).1 hCount
  have hSq : h^2≤cut^2 := pow_le_pow_left₀ hh hEFT 2
  apply le_of_mul_le_mul_left _ hQ
  calc
    Q*(2*c*h^2) = (2*(c*Q))*h^2 := by ring
    _ ≤ (2*(c*Q))*cut^2 := mul_le_mul_of_nonneg_left hSq (by positivity)
    _ ≤ (2*(62*N))*cut^2 :=
      mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hCount' (by norm_num)) (sq_nonneg cut)
    _ = 124*(cut^2*N) := by ring
    _ ≤ 124*(C^2*M^2) := mul_le_mul_of_nonneg_left hCut (by norm_num)
    _ = (124*C^2)*M^2 := by ring
    _ ≤ (Q/16)*M^2 := mul_le_mul_of_nonneg_right hCoeff (sq_nonneg M)
    _ = Q*(M^2/16) := by ring

theorem regulated_stationary_vacuum_near_einstein (M c h : ℝ) (hc : 0≤c)
    (hBound : 2*c*h^2≤M^2/16) :
    (15/16)*(3*M^2*h^2)≤stationaryVacuum M c (h^2) ∧
    stationaryVacuum M c (h^2)≤3*M^2*h^2 := by
  unfold stationaryVacuum
  have hTimes := mul_le_mul_of_nonneg_right hBound (show 0≤3*h^2 by positivity)
  have hLoss : 0≤6*c*(h^2)^2 := by positivity
  constructor <;> linarith only [hTimes,hLoss]

theorem regulated_stationary_slope_bounds (M c h : ℝ) (hc : 0≤c)
    (hBound : 2*c*h^2≤M^2/16) :
    HasDerivAt (stationaryVacuum M c) (3*slopeGap M c h) (h^2) ∧
    (7/8)*(3*M^2)≤3*slopeGap M c h ∧ 3*slopeGap M c h≤3*M^2 := by
  constructor
  · exact stationary_vacuum_derivative M c (h^2)
  · unfold slopeGap
    have hLoss : 0≤4*c*h^2 := by positivity
    constructor <;> linarith only [hBound,hLoss]

theorem regulated_finite_vacuum_shift (M c h₀ h₁ Δ : ℝ) (hc : 0≤c)
    (hZeroNonneg : 0≤h₀) (hOrder : h₀≤h₁)
    (hBound₀ : 2*c*h₀^2≤M^2/16) (hBound₁ : 2*c*h₁^2≤M^2/16)
    (hVacuum : stationaryVacuum M c (h₁^2)-stationaryVacuum M c (h₀^2)=Δ) :
    Δ≤3*M^2*(h₁^2-h₀^2) ∧ 3*M^2*(h₁^2-h₀^2)≤(8/7)*Δ := by
  have hIncrease : 0≤h₁^2-h₀^2 := sub_nonneg.mpr (pow_le_pow_left₀ hZeroNonneg hOrder 2)
  have hLoss : 0≤2*c*(h₀^2+h₁^2) := by positivity
  have hGap₀ : (7/8)*(3*M^2)≤3*(M^2-2*c*(h₀^2+h₁^2)) := by
    linarith only [hBound₀,hBound₁]
  have hGap₁ : 3*(M^2-2*c*(h₀^2+h₁^2))≤3*M^2 := by
    linarith only [hLoss]
  have hResponse := stationary_vacuum_response M c (h₀^2) (h₁^2)
  rw [hVacuum] at hResponse
  have hLower := mul_le_mul_of_nonneg_right hGap₀ hIncrease
  have hUpper := mul_le_mul_of_nonneg_right hGap₁ hIncrease
  rw [←hResponse] at hLower hUpper
  constructor <;> linarith only [hLower,hUpper]

theorem regulated_positive_shift_forces_higher_rate (M c h₀ h₁ Δ : ℝ) (hc : 0≤c)
    (hZeroNonneg : 0≤h₀) (hOneNonneg : 0≤h₁)
    (hBound₀ : 2*c*h₀^2≤M^2/16) (hBound₁ : 2*c*h₁^2≤M^2/16)
    (hΔ : 0<Δ)
    (hVacuum : stationaryVacuum M c (h₁^2)-stationaryVacuum M c (h₀^2)=Δ) :
    h₀<h₁ ∧ Δ≤3*M^2*(h₁^2-h₀^2) ∧ 3*M^2*(h₁^2-h₀^2)≤(8/7)*Δ := by
  have hOrder : h₀<h₁ := by
    by_contra! hReverse
    have hNegative : stationaryVacuum M c (h₀^2)-stationaryVacuum M c (h₁^2)=-Δ := by
      linarith only [hVacuum]
    have hPass := (regulated_finite_vacuum_shift M c h₁ h₀ (-Δ) hc hOneNonneg hReverse
      hBound₁ hBound₀ hNegative).2
    have hPos : 0≤3*M^2*(h₀^2-h₁^2) :=
      mul_nonneg (by positivity) (sub_nonneg.mpr (pow_le_pow_left₀ hOneNonneg hReverse 2))
    linarith only [hPass,hPos,hΔ]
  exact ⟨hOrder,regulated_finite_vacuum_shift M c h₀ h₁ Δ hc hZeroNonneg hOrder.le hBound₀ hBound₁ hVacuum⟩

theorem low_branch_rationalized (M c V : ℝ) (hM : 0<M) (hc : 0<c) (hD : 0≤discriminant M c V) :
    lowSquaredRate M c V = (2*V)/(3*(M^2+Real.sqrt (discriminant M c V))) := by
  have hDen : 3*(M^2+Real.sqrt (discriminant M c V))≠0 := (by positivity :
    0<3*(M^2+Real.sqrt (discriminant M c V))).ne'
  apply (eq_div_iff hDen).2
  unfold lowSquaredRate
  field_simp [hc.ne']
  have hSq : (Real.sqrt (discriminant M c V))^2=M^4-(8/3)*c*V := Real.sq_sqrt hD
  nlinarith only [hSq]

theorem regulated_stationary_strict_mono (M c cut : ℝ) (hM : 0<M) (hc : 0≤c)
    (hCut : 2*c*cut^2≤M^2/16) :
    StrictMonoOn (fun h => stationaryVacuum M c (h^2)) (Icc 0 cut) := by
  intro h₀ hZero h₁ hOne hOrder
  have hScale : 0≤2*c := by positivity
  have hFreq₀ := (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hZero.1 hZero.2 2) hScale).trans hCut
  have hFreq₁ := (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hOne.1 hOne.2 2) hScale).trans hCut
  have hGap : 0<3*(M^2-2*c*(h₀^2+h₁^2)) := by
    nlinarith only [hFreq₀,hFreq₁,sq_pos_of_pos hM]
  have hSq : 0<h₁^2-h₀^2 := by
    have hSum : 0<h₁+h₀ := add_pos_of_pos_of_nonneg (hZero.1.trans_lt hOrder) hZero.1
    nlinarith only [mul_pos (sub_pos.mpr hOrder) hSum]
  apply sub_pos.mp
  rw [stationary_vacuum_response M c (h₀^2) (h₁^2)]
  exact mul_pos hGap hSq

theorem regulated_stationary_exact_range (M c cut V : ℝ) (hM : 0<M) (hc : 0≤c) (hc₀ : 0≤cut)
    (hCut : 2*c*cut^2≤M^2/16) :
    (∃! h, h∈Icc 0 cut ∧ stationaryVacuum M c (h^2)=V) ↔
      0≤V ∧ V≤stationaryVacuum M c (cut^2) := by
  let F := fun h : ℝ => stationaryVacuum M c (h^2)
  have hF0 : F 0=0 := by simp [F,stationaryVacuum]
  have hMono : StrictMonoOn F (Icc 0 cut) := regulated_stationary_strict_mono M c cut hM hc hCut
  have hLeft : (0:ℝ)∈Icc 0 cut := ⟨le_refl _,hc₀⟩
  have hRight : cut∈Icc 0 cut := ⟨hc₀,le_refl _⟩
  change (∃! h, h∈Icc 0 cut ∧ F h=V) ↔ 0≤V ∧ V≤F cut
  constructor
  · rintro ⟨h,⟨hh,hv⟩,_⟩
    have hlo := hMono.monotoneOn hLeft hh hh.1
    have hhi := hMono.monotoneOn hh hRight hh.2
    rw [hF0,hv] at hlo
    rw [hv] at hhi
    exact ⟨hlo,hhi⟩
  · intro hV
    have hFc : ContinuousOn F (Icc 0 cut) := by
      unfold F stationaryVacuum
      fun_prop
    have hIn : V∈Icc (F 0) (F cut) := by rw [hF0]; exact hV
    obtain ⟨x,hx,heq⟩ := intermediate_value_Icc hc₀ hFc hIn
    refine ⟨x,⟨hx,heq⟩,?_⟩
    rintro y ⟨hy,hyEq⟩
    exact hMono.injOn hy hx (hyEq.trans heq.symm)

theorem regulated_cutoff_threshold_exists_iff (M c cut h Δ : ℝ)
    (hM : 0<M) (hc : 0≤c) (hh : h∈Icc 0 cut) (hΔ : 0≤Δ)
    (hCut : 2*c*cut^2≤M^2/16) :
    (∃! h', h'∈Icc 0 cut ∧ stationaryVacuum M c (h'^2)=stationaryVacuum M c (h^2)+Δ) ↔
      Δ≤stationaryVacuum M c (cut^2)-stationaryVacuum M c (h^2) := by
  have hRange := regulated_stationary_exact_range M c cut (stationaryVacuum M c (h^2)+Δ)
    hM hc (hh.1.trans hh.2) hCut
  rw [hRange]
  have hBound := (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hh.1 hh.2 2)
    (show 0≤2*c by positivity)).trans hCut
  have hLow := (regulated_stationary_vacuum_near_einstein M c h hc hBound).1
  have hNonneg : 0≤stationaryVacuum M c (h^2)+Δ :=
    add_nonneg ((by positivity : 0≤(15/16)*(3*M^2*h^2)).trans hLow) hΔ
  exact ⟨fun h => le_sub_iff_add_le.mpr (by simpa [add_comm] using h.2),
    fun h => ⟨hNonneg,by simpa [add_comm] using le_sub_iff_add_le.mp h⟩⟩

theorem cutoff_compatible_spectrum_condition (M c d w h : ℝ)
    (hM : 0<M) (hd : d≠0) (hw : -1<w) (hh : 0<h)
    (hBound : 2*c*h^2≤M^2/16) :
    stableHomogeneousSpectrum M c d w h ↔ d<0 := by
  have hGap : 0<slopeGap M c h := by
    unfold slopeGap
    nlinarith only [hBound,sq_pos_of_pos hM]
  have hNeg := neg_neg_of_pos hGap
  rw [homogeneous_spectral_criterion M c d w h hd hw hh,div_pos_iff]
  simp only [not_lt.mpr hNeg.le,false_and,hNeg,true_and,false_or]

theorem species_cutoff_threshold_exists_iff (M c N C cut h Δ : ℝ)
    (hM : 0<M) (hc : 0≤c) (hh : h∈Icc 0 cut) (hΔ : 0≤Δ)
    (hCount : c≤62*N/(360*(4*Real.pi)^2))
    (hCut : cut^2*N≤C^2*M^2) (hConvention : C^2≤8*Real.pi) :
    (∃! h', h'∈Icc 0 cut ∧ stationaryVacuum M c (h'^2)=stationaryVacuum M c (h^2)+Δ) ↔
      Δ≤stationaryVacuum M c (cut^2)-stationaryVacuum M c (h^2) := by
  exact regulated_cutoff_threshold_exists_iff M c cut h Δ hM hc hh hΔ
    (species_cutoff_bounds_anomaly_fraction M c cut N C cut hc (hh.1.trans hh.2) (le_refl _)
      hCount hCut hConvention)

end ImaginedCosmos.Census.TraceAnomaly
