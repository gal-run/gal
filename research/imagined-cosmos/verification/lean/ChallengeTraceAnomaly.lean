import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Basic.Complex.Basic
namespace ImaginedCosmos.Census.TraceAnomaly

open Filter Set
open scoped Topology

noncomputable def anomalyDensity (c d H v a : ℝ) : ℝ :=
  6*c*H^4 + d*(6*H*a+18*H^2*v-3*v^2)

noncomputable def anomalyTrace (c d H v a j : ℝ) : ℝ :=
  -24*c*(H^4+H^2*v)-6*d*(j+7*H*a+4*v^2+12*H^2*v)

noncomputable def densityDerivative (c d H v a j : ℝ) : ℝ :=
  24*c*H^3*v + d*(6*H*j+36*H*v^2+18*H^2*a)

noncomputable def matterDensity (M V c d H v a : ℝ) : ℝ :=
  3*M^2*H^2-V-anomalyDensity c d H v a

noncomputable def traceResidual (M V c d w H v a j : ℝ) : ℝ :=
  M^2*(9*(1+w)*H^2+6*v)-3*(1+w)*V+anomalyTrace c d H v a j+(1-3*w)*anomalyDensity c d H v a

noncomputable def stationaryVacuum (M c x : ℝ) : ℝ := 3*M^2*x-6*c*x^2

noncomputable def discriminant (M c V : ℝ) : ℝ := M^4-(8/3)*c*V

noncomputable def lowSquaredRate (M c V : ℝ) : ℝ :=
  (M^2-Real.sqrt (discriminant M c V))/(4*c)

noncomputable def highSquaredRate (M c V : ℝ) : ℝ :=
  (M^2+Real.sqrt (discriminant M c V))/(4*c)

theorem anomaly_conservation_identity (c d H v a j : ℝ) :
    densityDerivative c d H v a j + 4*H*anomalyDensity c d H v a + H*anomalyTrace c d H v a j=0 := by
  sorry

theorem anomaly_density_time_derivative (c d t H v a j : ℝ) (F G J : ℝ→ℝ)
    (hF₀ : F t=H) (hG₀ : G t=v) (hJ₀ : J t=a)
    (hF : HasDerivAt F v t) (hG : HasDerivAt G a t) (hJ : HasDerivAt J j t) :
    HasDerivAt (fun u => anomalyDensity c d (F u) (G u) (J u)) (densityDerivative c d H v a j) t := by
  sorry

theorem trace_residual_is_matter_conservation (M V c d w H v a j : ℝ) :
    H*traceResidual M V c d w H v a j =
      (6*M^2*H*v-densityDerivative c d H v a j) + 3*(1+w)*H*matterDensity M V c d H v a := by
  sorry

theorem stationary_friedmann_equivalence (M V c d h : ℝ) :
    (matterDensity M V c d h 0 0=0) ↔ V=stationaryVacuum M c (h^2) := by
  sorry

theorem stationary_vacuum_response (M c x y : ℝ) :
    stationaryVacuum M c y-stationaryVacuum M c x = 3*(M^2-2*c*(x+y))*(y-x) := by
  sorry

theorem stationary_vacuum_derivative (M c x : ℝ) :
    HasDerivAt (stationaryVacuum M c) (3*(M^2-4*c*x)) x := by
  sorry

theorem stationary_discriminant_square (M c x : ℝ) :
    discriminant M c (stationaryVacuum M c x) = (4*c*x-M^2)^2 := by
  sorry

theorem stationary_branches_exhaustive (M c V x : ℝ) (hc : 0<c)
    (hV : V=stationaryVacuum M c x) :
    0≤discriminant M c V ∧ (x=lowSquaredRate M c V ∨ x=highSquaredRate M c V) := by
  sorry

theorem stationary_branches_attained (M c V : ℝ) (hc : 0<c) (hD : 0≤discriminant M c V) :
    stationaryVacuum M c (lowSquaredRate M c V)=V ∧ stationaryVacuum M c (highSquaredRate M c V)=V := by
  sorry

theorem positive_branches_and_opposite_slopes (M c V : ℝ)
    (_hM : 0<M) (hc : 0<c) (hV : 0<V) (hD : 0<discriminant M c V) :
    0<lowSquaredRate M c V ∧ lowSquaredRate M c V<highSquaredRate M c V ∧
    0<M^2-4*c*lowSquaredRate M c V ∧ M^2-4*c*highSquaredRate M c V<0 := by
  sorry

theorem zero_bare_anomaly_branch (M c h : ℝ) (hc : 0<c) (hh : 0<h) :
    stationaryVacuum M c (h^2)=0 ↔ h^2=M^2/(2*c) := by
  sorry

noncomputable def slopeGap (M c h : ℝ) : ℝ := M^2-4*c*h^2

noncomputable def characteristic (M c d w h : ℝ) (z : ℂ) : ℂ :=
  (d:ℂ)*z^3 + ((d*(6+3*w)*h:ℝ):ℂ)*z^2 +
    ((9*d*(1+w)*h^2-slopeGap M c h:ℝ):ℂ)*z -
    ((3*(1+w)*h*slopeGap M c h:ℝ):ℂ)

def stableHomogeneousSpectrum (M c d w h : ℝ) : Prop :=
  ∀ z : ℂ, characteristic M c d w h z=0 → z.re<0

theorem factor_characteristic (M c d w h : ℝ) (z : ℂ) :
    characteristic M c d w h z =
      (z+((3*(1+w)*h:ℝ):ℂ))*((d:ℂ)*(z^2+3*(h:ℂ)*z)-(slopeGap M c h:ℂ)) := by
  sorry

theorem normalized_characteristic (M c d w h : ℝ) (z : ℂ) (hd : d≠0) :
    characteristic M c d w h z = (d:ℂ)*(z+((3*(1+w)*h:ℝ):ℂ))*
      (z^2+3*(h:ℂ)*z+((-slopeGap M c h/d:ℝ):ℂ)) := by
  sorry

theorem quadratic_modes_stable_iff (h q : ℝ) (hh : 0<h) :
    (∀ z : ℂ, z^2+3*(h:ℂ)*z+(q:ℂ)=0 → z.re<0) ↔ 0<q := by
  sorry

theorem homogeneous_spectral_criterion (M c d w h : ℝ) (hd : d≠0) (hw : -1<w) (hh : 0<h) :
    stableHomogeneousSpectrum M c d w h ↔ 0< -slopeGap M c h/d := by
  sorry

theorem stationary_branches_have_opposite_spectral_conditions (M c d V w : ℝ)
    (hM : 0<M) (hc : 0<c) (hV : 0<V) (hD : 0<discriminant M c V) (hd : d≠0) (hw : -1<w) :
    (stableHomogeneousSpectrum M c d w (Real.sqrt (lowSquaredRate M c V)) ↔ d<0) ∧
    (stableHomogeneousSpectrum M c d w (Real.sqrt (highSquaredRate M c V)) ↔ 0<d) := by
  sorry

theorem zero_curvature_counterterm_reduces_to_fluid_mode (M c w h : ℝ) (z : ℂ)
    (hGap : slopeGap M c h≠0) :
    characteristic M c 0 w h z=0 ↔ z=-((3*(1+w)*h:ℝ):ℂ) := by
  sorry

theorem merged_branches_have_zero_mode (M c d w h : ℝ) (hGap : slopeGap M c h=0) :
    characteristic M c d w h 0=0 := by
  sorry

theorem exact_trace_linearization (M V c d w h u v a j : ℝ) :
    HasDerivAt (fun e : ℝ => traceResidual M V c d w (h+u*e) (v*e) (a*e) (j*e))
      (-6*(d*(j+(6+3*w)*h*a+9*(1+w)*h^2*v)-slopeGap M c h*(v+3*(1+w)*h*u))) 0 := by
  sorry

theorem linearization_has_characteristic (M c d w h z : ℝ) :
    ((d*(z^3+(6+3*w)*h*z^2+9*(1+w)*h^2*z)-slopeGap M c h*(z+3*(1+w)*h):ℝ):ℂ)
      = characteristic M c d w h (z:ℂ) := by
  sorry

noncomputable def fieldAnomalyCoefficient (s f v : ℝ) : ℝ :=
  (s+(11/2)*f+62*v)/(360*(4*Real.pi)^2)

theorem free_field_coefficient_bound (s f v N : ℝ)
    (hs : 0≤s) (hf : 0≤f) (_hv : 0≤v) (hN : s+f+v≤N) :
    fieldAnomalyCoefficient s f v ≤ 62*N/(360*(4*Real.pi)^2) := by
  sorry

theorem anomaly_species_needed_for_target (M c h N : ℝ) (hc : 0<c) (hh : 0<h)
    (hCount : c≤62*N/(360*(4*Real.pi)^2)) (hBranch : h^2=M^2/(2*c)) :
    (360*(4*Real.pi)^2)*M^2/(124*h^2) ≤ N := by
  sorry

theorem high_squared_rate_lower_bound (M c V : ℝ) (hc : 0<c) :
    M^2/(4*c) ≤ highSquaredRate M c V := by
  sorry

theorem conditional_species_cutoff_bound (M c h N C cut : ℝ) (hc : 0<c)
    (hCount : c≤62*N/(360*(4*Real.pi)^2)) (hHigh : M^2≤4*c*h^2)
    (hCut : cut^2*N≤C^2*M^2) : (360*(4*Real.pi)^2)*cut^2≤248*C^2*h^2 := by
  sorry

theorem high_branch_above_assumed_species_cutoff (M c h N C cut : ℝ)
    (hc : 0<c) (hh : 0<h) (_hCutPos : 0<cut)
    (hCount : c≤62*N/(360*(4*Real.pi)^2)) (hHigh : M^2≤4*c*h^2)
    (hCut : cut^2*N≤C^2*M^2) (hConvention : C^2≤8*Real.pi) : cut<h := by
  sorry

end ImaginedCosmos.Census.TraceAnomaly
