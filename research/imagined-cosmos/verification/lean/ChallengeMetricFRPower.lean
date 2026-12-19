import SolutionMetricFR
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
namespace ImaginedCosmos.Census.MetricFR

open Filter Set
open scoped Topology

noncomputable def powerShape (n k r : ℝ) : ℝ := k*Real.exp (n*Real.log r)

noncomputable def powerAction (n q k r : ℝ) : ℝ :=
  r-q*powerShape n k r/(1+powerShape n k r)

noncomputable def publishedPowerAction (n m2 c₁ c₂ r : ℝ) : ℝ :=
  r-m2*c₁*Real.exp (n*Real.log (r/m2))/(1+c₂*Real.exp (n*Real.log (r/m2)))

noncomputable def powerFirst (n q k r : ℝ) : ℝ :=
  1-q*n*powerShape n k r/(r*(1+powerShape n k r)^2)

noncomputable def powerSecond (n q k r : ℝ) : ℝ :=
  q*n*powerShape n k r*((n+1)*(1+powerShape n k r)-2*n)/
    (r^2*(1+powerShape n k r)^3)

noncomputable def vacuumResponsePolynomial (n w : ℝ) : ℝ := 2*w^2-(n^2+3*n)*w+2*n^2

theorem published_power_action_matches (n m2 c₁ c₂ r : ℝ)
    (hm : 0<m2) (hc : c₂≠0) (hr : 0<r) :
    publishedPowerAction n m2 c₁ c₂ r =
      powerAction n (m2*c₁/c₂) (c₂/Real.exp (n*Real.log m2)) r := by
  sorry

theorem power_shape_derivative (n k r : ℝ) (hr : 0<r) :
    HasDerivAt (powerShape n k) (n*powerShape n k r/r) r := by
  sorry

theorem power_action_first_derivative (n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    HasDerivAt (powerAction n q k) (powerFirst n q k r) r := by
  sorry

theorem power_action_second_derivative (n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    HasDerivAt (powerFirst n q k) (powerSecond n q k r) r := by
  sorry

theorem power_stationary_vacuum_exact (M n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    stationaryVacuum M (powerAction n q k) (powerFirst n q k) r =
      M^2/4*(r-q*powerShape n k r*(2*(1+powerShape n k r)-n)/(1+powerShape n k r)^2) := by
  sorry

theorem power_zero_vacuum_forces_positive_denominator (M n q k r : ℝ)
    (hM : 0<M) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hV : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    0<2*(1+powerShape n k r)-n := by
  sorry

theorem power_zero_vacuum_amplitude (M n q k r : ℝ)
    (hM : 0<M) (hk : 0<k) (hr : 0<r) (hDen : 0<2*(1+powerShape n k r)-n) :
    stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0 ↔
      q=r*(1+powerShape n k r)^2/(powerShape n k r*(2*(1+powerShape n k r)-n)) := by
  sorry

theorem power_zero_vacuum_coefficients (M n q k r : ℝ)
    (hM : 0<M) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    let w := 1+powerShape n k r
    powerFirst n q k r=2*(w-n)/(2*w-n) ∧
    r*powerSecond n q k r=n*((n+1)*w-2*n)/(w*(2*w-n)) ∧
    scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r=
      vacuumResponsePolynomial n w/(w*(2*w-n)) := by
  sorry

theorem power_scalar_second_positive_on_tensor_branch (n w : ℝ)
    (hn : 0<n) (hw : 1<w) (hT : n<w) :
    0<(n+1)*w-2*n := by
  sorry

theorem power_zero_vacuum_stability_equivalence (M n q k r : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    (0<powerFirst n q k r ∧ 0<powerSecond n q k r ∧
      0<scalaronJordanMass (powerFirst n q k r) (powerSecond n q k r) r) ↔
    (n<1+powerShape n k r ∧ 0<vacuumResponsePolynomial n (1+powerShape n k r)) := by
  sorry

theorem vacuum_response_positive_for_small_exponents (n w : ℝ)
    (hn₀ : 0<n) (hn : n≤1) (hw : 1<w) : 0<vacuumResponsePolynomial n w := by
  sorry

noncomputable def vacuumResponseUpperThreshold (n : ℝ) : ℝ :=
  n*((n+3)+Real.sqrt ((n-1)*(n+7)))/4

noncomputable def vacuumResponseLowerThreshold (n : ℝ) : ℝ :=
  n*((n+3)-Real.sqrt ((n-1)*(n+7)))/4

theorem vacuum_response_factor_large_exponents (n w : ℝ) (hn : 1<n) :
    vacuumResponsePolynomial n w =
      2*(w-vacuumResponseLowerThreshold n)*(w-vacuumResponseUpperThreshold n) := by
  sorry

theorem vacuum_response_threshold_bounds (n : ℝ) (hn : 1<n) :
    vacuumResponseLowerThreshold n<n ∧ n<vacuumResponseUpperThreshold n := by
  sorry

theorem vacuum_response_exact_large_exponent_threshold (n w : ℝ) (hn : 1<n) (hw : n<w) :
    0<vacuumResponsePolynomial n w ↔ vacuumResponseUpperThreshold n<w := by
  sorry

theorem power_zero_vacuum_exact_stability_classification (M n q k r : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    (0<powerFirst n q k r ∧ 0<powerSecond n q k r ∧
      0<scalaronJordanMass (powerFirst n q k r) (powerSecond n q k r) r) ↔
    (n≤1 ∨ (1<n ∧ vacuumResponseUpperThreshold n<1+powerShape n k r)) := by
  sorry

theorem published_power_derivative_jet (n m2 c₁ c₂ r : ℝ)
    (hm : 0<m2) (hc₂ : 0<c₂) (hr : 0<r) :
    let F := publishedPowerAction n m2 c₁ c₂
    let q := m2*c₁/c₂
    let k := c₂/Real.exp (n*Real.log m2)
    HasDerivAt F (powerFirst n q k r) r ∧ HasDerivAt (deriv F) (powerSecond n q k r) r := by
  sorry

theorem published_power_every_curvature_with_near_einstein_tensor (M n m2 r δ : ℝ)
    (hM : 0<M) (hn : 0<n) (hm : 0<m2) (hr : 0<r) (hδ : 0<δ) :
    ∃ c₁ c₂ : ℝ, 0<c₁ ∧ 0<c₂ ∧
      let F := publishedPowerAction n m2 c₁ c₂
      stationaryVacuum M F (deriv F) r=0 ∧
      0<deriv F r ∧ 1-δ<deriv F r ∧ deriv F r≤1 ∧
      0<deriv (deriv F) r ∧
      0<scalaronJordanMass (deriv F r) (deriv (deriv F) r) r := by
  sorry

theorem power_shape_strictly_increases (n k : ℝ) (hn : 0<n) (hk : 0<k) :
    StrictMonoOn (powerShape n k) (Ioi 0) := by
  sorry

noncomputable def powerResponseCorrection (n y : ℝ) : ℝ :=
  y*((n+2)*y+2-n)/(1+y)^3

theorem power_response_numerator_exact (n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r =
      1-(q*n/r)*powerResponseCorrection n (powerShape n k r) := by
  sorry

theorem power_response_correction_derivative (n y : ℝ) (hy : 0<y) :
    HasDerivAt (powerResponseCorrection n) ( (-(n+2)*y^2+4*n*y+2-n)/(1+y)^4 ) y := by
  sorry

theorem power_response_correction_nonnegative (n y : ℝ) (hn : 0<n) (hy : 4≤y) :
    0≤powerResponseCorrection n y := by
  sorry

theorem power_response_correction_antitone (n : ℝ) (hn : 0<n) :
    AntitoneOn (powerResponseCorrection n) (Ici 4) := by
  sorry

theorem large_power_stationary_response_numerator_nondecreasing (n q k a r : ℝ)
    (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a) (har : a≤r)
    (hShape : 4≤powerShape n k a) :
    scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a≤
      scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r := by
  sorry

theorem large_power_positive_derivative_jet (n q k a r : ℝ)
    (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a) (har : a≤r)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a) :
    0<powerFirst n q k r ∧ 0<powerSecond n q k r ∧
      0<scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r ∧
      powerFirst n q k r≤1 := by
  sorry

theorem power_stationary_vacuum_grows_at_least_linearly (M n q k r : ℝ)
    (hn : 0<n) (hq : 0<q) (hk : 0<k) (hr : 0<r) :
    (M^2/4)*(r-2*q)≤stationaryVacuum M (powerAction n q k) (powerFirst n q k) r := by
  sorry

theorem large_power_stationary_map_strict_mono (M n q k a b : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a) :
    StrictMonoOn (stationaryVacuum M (powerAction n q k) (powerFirst n q k)) (Icc a b) := by
  sorry

theorem large_power_stationary_ray_has_unique_response (M n q k a V : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) a≤V) :
    ∃! r, a≤r ∧ stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=V := by
  sorry

theorem large_power_positive_vacuum_shift_transmits (M n q k a b Δ : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a) (hb : a≤b)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a) (hΔ : 0<Δ)
    (hShift : stationaryVacuum M (powerAction n q k) (powerFirst n q k) b -
      stationaryVacuum M (powerAction n q k) (powerFirst n q k) a=Δ) :
    a<b ∧ Δ≤einsteinDensity M b-einsteinDensity M a ∧
      einsteinDensity M b-einsteinDensity M a≤
        Δ/scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a := by
  sorry

end ImaginedCosmos.Census.MetricFR
