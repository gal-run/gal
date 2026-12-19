import SolutionTraceAnomaly
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Topology.Order.IntermediateValue
namespace ImaginedCosmos.Census.TraceAnomaly

open Set

theorem species_cutoff_bounds_anomaly_fraction (M c h N C cut : ℝ)
    (hc : 0≤c) (hh : 0≤h) (hEFT : h≤cut)
    (hCount : c≤62*N/(360*(4*Real.pi)^2))
    (hCut : cut^2*N≤C^2*M^2) (hConvention : C^2≤8*Real.pi) :
    2*c*h^2≤M^2/16 := by
  sorry

theorem regulated_stationary_vacuum_near_einstein (M c h : ℝ) (hc : 0≤c)
    (hBound : 2*c*h^2≤M^2/16) :
    (15/16)*(3*M^2*h^2)≤stationaryVacuum M c (h^2) ∧
    stationaryVacuum M c (h^2)≤3*M^2*h^2 := by
  sorry

theorem regulated_stationary_slope_bounds (M c h : ℝ) (hc : 0≤c)
    (hBound : 2*c*h^2≤M^2/16) :
    HasDerivAt (stationaryVacuum M c) (3*slopeGap M c h) (h^2) ∧
    (7/8)*(3*M^2)≤3*slopeGap M c h ∧ 3*slopeGap M c h≤3*M^2 := by
  sorry

theorem regulated_finite_vacuum_shift (M c h₀ h₁ Δ : ℝ) (hc : 0≤c)
    (hZeroNonneg : 0≤h₀) (hOrder : h₀≤h₁)
    (hBound₀ : 2*c*h₀^2≤M^2/16) (hBound₁ : 2*c*h₁^2≤M^2/16)
    (hVacuum : stationaryVacuum M c (h₁^2)-stationaryVacuum M c (h₀^2)=Δ) :
    Δ≤3*M^2*(h₁^2-h₀^2) ∧ 3*M^2*(h₁^2-h₀^2)≤(8/7)*Δ := by
  sorry

theorem regulated_positive_shift_forces_higher_rate (M c h₀ h₁ Δ : ℝ) (hc : 0≤c)
    (hZeroNonneg : 0≤h₀) (hOneNonneg : 0≤h₁)
    (hBound₀ : 2*c*h₀^2≤M^2/16) (hBound₁ : 2*c*h₁^2≤M^2/16)
    (hΔ : 0<Δ)
    (hVacuum : stationaryVacuum M c (h₁^2)-stationaryVacuum M c (h₀^2)=Δ) :
    h₀<h₁ ∧ Δ≤3*M^2*(h₁^2-h₀^2) ∧ 3*M^2*(h₁^2-h₀^2)≤(8/7)*Δ := by
  sorry

theorem low_branch_rationalized (M c V : ℝ) (hM : 0<M) (hc : 0<c) (hD : 0≤discriminant M c V) :
    lowSquaredRate M c V = (2*V)/(3*(M^2+Real.sqrt (discriminant M c V))) := by
  sorry

theorem regulated_stationary_strict_mono (M c cut : ℝ) (hM : 0<M) (hc : 0≤c)
    (hCut : 2*c*cut^2≤M^2/16) :
    StrictMonoOn (fun h => stationaryVacuum M c (h^2)) (Icc 0 cut) := by
  sorry

theorem regulated_stationary_exact_range (M c cut V : ℝ) (hM : 0<M) (hc : 0≤c) (hc₀ : 0≤cut)
    (hCut : 2*c*cut^2≤M^2/16) :
    (∃! h, h∈Icc 0 cut ∧ stationaryVacuum M c (h^2)=V) ↔
      0≤V ∧ V≤stationaryVacuum M c (cut^2) := by
  sorry

theorem regulated_cutoff_threshold_exists_iff (M c cut h Δ : ℝ)
    (hM : 0<M) (hc : 0≤c) (hh : h∈Icc 0 cut) (hΔ : 0≤Δ)
    (hCut : 2*c*cut^2≤M^2/16) :
    (∃! h', h'∈Icc 0 cut ∧ stationaryVacuum M c (h'^2)=stationaryVacuum M c (h^2)+Δ) ↔
      Δ≤stationaryVacuum M c (cut^2)-stationaryVacuum M c (h^2) := by
  sorry

theorem cutoff_compatible_spectrum_condition (M c d w h : ℝ)
    (hM : 0<M) (hd : d≠0) (hw : -1<w) (hh : 0<h)
    (hBound : 2*c*h^2≤M^2/16) :
    stableHomogeneousSpectrum M c d w h ↔ d<0 := by
  sorry

theorem species_cutoff_threshold_exists_iff (M c N C cut h Δ : ℝ)
    (hM : 0<M) (hc : 0≤c) (hh : h∈Icc 0 cut) (hΔ : 0≤Δ)
    (hCount : c≤62*N/(360*(4*Real.pi)^2))
    (hCut : cut^2*N≤C^2*M^2) (hConvention : C^2≤8*Real.pi) :
    (∃! h', h'∈Icc 0 cut ∧ stationaryVacuum M c (h'^2)=stationaryVacuum M c (h^2)+Δ) ↔
      Δ≤stationaryVacuum M c (cut^2)-stationaryVacuum M c (h^2) := by
  sorry

end ImaginedCosmos.Census.TraceAnomaly
