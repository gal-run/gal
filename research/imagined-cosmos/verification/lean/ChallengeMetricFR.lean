import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Topology.Order.IntermediateValue
namespace ImaginedCosmos.Census.MetricFR

open Filter Set
open scoped Topology

noncomputable def stationaryVacuum (M : ℝ) (F D : ℝ→ℝ) (r : ℝ) : ℝ :=
  M^2*(2*F r-r*D r)/4

noncomputable def scalaronNumerator (D S r : ℝ) : ℝ := D-r*S

noncomputable def scalaronJordanMass (D S r : ℝ) : ℝ :=
  scalaronNumerator D S r/(3*S)

noncomputable def einsteinDensity (M r : ℝ) : ℝ := M^2*r/4

noncomputable def einsteinPotential (M V : ℝ) (F D : ℝ→ℝ) (r : ℝ) : ℝ :=
  (M^2*(r*D r-F r)+2*V)/(2*(D r)^2)

noncomputable def canonicalScalar (M : ℝ) (D : ℝ→ℝ) (r : ℝ) : ℝ :=
  Real.sqrt (3/2)*M*Real.log (D r)

theorem stationary_trace_equivalence (M V r : ℝ) (F D : ℝ→ℝ) (hM : M≠0) :
    r*D r-2*F r=-4*V/M^2 ↔ V=stationaryVacuum M F D r := by
  sorry

theorem stationary_vacuum_derivative (M r s : ℝ) (F D : ℝ→ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D s r) :
    HasDerivAt (stationaryVacuum M F D) (M^2*scalaronNumerator (D r) s r/4) r := by
  sorry

theorem scalaron_trace_factorization (D S r δ K : ℝ) (hS : S≠0) :
    3*S*K-scalaronNumerator D S r*δ = 3*S*(K-scalaronJordanMass D S r*δ) := by
  sorry

theorem canonical_scalar_derivative (M r s : ℝ) (D : ℝ→ℝ) (hD : HasDerivAt D s r)
    (hPos : 0<D r) :
    HasDerivAt (canonicalScalar M D) (Real.sqrt (3/2)*M*s/D r) r := by
  sorry

theorem einstein_potential_derivative (M V r s : ℝ) (F D : ℝ→ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D s r) (hPos : D r≠0) :
    HasDerivAt (einsteinPotential M V F D)
      (2*s/(D r)^3*(stationaryVacuum M F D r-V)) r := by
  sorry

theorem potential_stationary_curvature (M V r : ℝ) (F D S : ℝ→ℝ) (j : ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D (S r) r)
    (hS : HasDerivAt S j r) (hPos : D r≠0) (hStationary : V=stationaryVacuum M F D r) :
    HasDerivAt (fun x => 2*S x/(D x)^3*(stationaryVacuum M F D x-V))
      (M^2*S r*scalaronNumerator (D r) (S r) r/(2*(D r)^3)) r := by
  sorry

theorem canonical_scalar_mass (M D S r : ℝ) (hM : 0<M) (hD : 0<D) (hS : 0<S) :
    (M^2*S*scalaronNumerator D S r/(2*D^3))/((Real.sqrt (3/2)*M*S/D)^2) =
      scalaronJordanMass D S r/D := by
  sorry

theorem scalaron_mass_sign (D S r : ℝ) (hS : 0<S) :
    0<scalaronJordanMass D S r ↔ 0<scalaronNumerator D S r := by
  sorry

theorem high_curvature_einstein_limit_bounds_derivative (a : ℝ) (D S : ℝ→ℝ)
    (hDeriv : ∀ r∈Ici a, HasDerivAt D (S r) r) (hConvex : ∀ r∈Ici a, 0≤S r)
    (hLimit : Tendsto D atTop (𝓝 1)) :
    ∀ r∈Ici a, D r≤1 := by
  sorry

theorem stable_branch_stationary_vacuum_strict_mono (M a b : ℝ) (F D S : ℝ→ℝ)
    (hM : 0<M) (hF : ∀ r∈Icc a b, HasDerivAt F (D r) r)
    (hD : ∀ r∈Icc a b, HasDerivAt D (S r) r)
    (hQ : ∀ r∈Icc a b, 0<scalaronNumerator (D r) (S r) r) :
    StrictMonoOn (stationaryVacuum M F D) (Icc a b) := by
  sorry

theorem stationary_finite_shift_no_screening (M a b Δ : ℝ) (F D S : ℝ→ℝ)
    (ha : 0≤a) (hab : a≤b)
    (hF : ∀ r∈Icc a b, HasDerivAt F (D r) r)
    (hD : ∀ r∈Icc a b, HasDerivAt D (S r) r)
    (hTensor : ∀ r∈Icc a b, D r≤1) (hConvex : ∀ r∈Icc a b, 0≤S r)
    (hShift : stationaryVacuum M F D b-stationaryVacuum M F D a=Δ) :
    Δ≤einsteinDensity M b-einsteinDensity M a := by
  sorry

noncomputable def hsAction (c k r : ℝ) : ℝ := r-c*r/(1+k*r)
noncomputable def hsFirst (c k r : ℝ) : ℝ := 1-c/(1+k*r)^2
noncomputable def hsSecond (c k r : ℝ) : ℝ := 2*c*k/(1+k*r)^3

theorem hs_first_derivative (c k r : ℝ) (hd : 1+k*r≠0) :
    HasDerivAt (hsAction c k) (hsFirst c k r) r := by
  sorry

theorem hs_second_derivative (c k r : ℝ) (hd : 1+k*r≠0) :
    HasDerivAt (hsFirst c k) (hsSecond c k r) r := by
  sorry

theorem hs_stationary_vacuum_exact (M c k r : ℝ) (hd : 1+k*r≠0) :
    stationaryVacuum M (hsAction c k) (hsFirst c k) r =
      M^2*r/4*(1-c*(2*(1+k*r)-1)/(1+k*r)^2) := by
  sorry

theorem hs_mass_numerator_exact (c k r : ℝ) (hd : 1+k*r≠0) :
    scalaronNumerator (hsFirst c k r) (hsSecond c k r) r=1-c*(3*(1+k*r)-2)/(1+k*r)^3 := by
  sorry

theorem hs_zero_vacuum_branch_equation (M c k r : ℝ) (hM : 0<M) (hk : 0<k) (hr : 0<r) :
    stationaryVacuum M (hsAction c k) (hsFirst c k) r=0 ↔
      (1+k*r)^2=c*(2*(1+k*r)-1) := by
  sorry

theorem hs_branch_coefficient_exceeds_one (c y : ℝ) (hy : 1<y) (hEq : y^2=c*(2*y-1)) :
    1<c := by
  sorry

noncomputable def hsStationaryY (c : ℝ) : ℝ := c+Real.sqrt (c*(c-1))

theorem hs_y_at_stationary_root (c : ℝ) (hc : 1<c) :
    1<hsStationaryY c ∧ (hsStationaryY c)^2=c*(2*hsStationaryY c-1) := by
  sorry

theorem hs_stationary_y_unique (c y : ℝ) (hy : 1<y) (hEq : y^2=c*(2*y-1)) :
    y=hsStationaryY c := by
  sorry

theorem hs_exact_de_sitter_coefficients (c k r : ℝ) (hk : 0<k) (hr : 0<r)
    (hEq : (1+k*r)^2=c*(2*(1+k*r)-1)) :
    hsFirst c k r=2*(k*r)/(1+2*k*r) ∧
    scalaronNumerator (hsFirst c k r) (hsSecond c k r) r=2*(k*r)^2/((1+k*r)*(1+2*k*r)) ∧
    scalaronJordanMass (hsFirst c k r) (hsSecond c k r) r=k*r^2/3 := by
  sorry

theorem hs_positive_de_sitter_unique (M c k : ℝ) (hM : 0<M) (hc : 1<c) (hk : 0<k) :
    ∃! r, 0<r ∧ stationaryVacuum M (hsAction c k) (hsFirst c k) r=0 := by
  sorry

theorem hs_free_crossover_realizes_every_positive_curvature (M c m2 R : ℝ)
    (hM : 0<M) (hc : 1<c) (hm : 0<m2) (hR : 0<R) :
    ∃ C : ℝ, 0<C ∧ stationaryVacuum M (hsAction c (C/m2)) (hsFirst c (C/m2)) R=0 ∧
      0<hsFirst c (C/m2) R ∧ 0<hsSecond c (C/m2) R ∧
      0<scalaronJordanMass (hsFirst c (C/m2) R) (hsSecond c (C/m2) R) R := by
  sorry

noncomputable def hsDimensionlessSlope (c y : ℝ) : ℝ :=
  1-c*(3*y-2)/y^3

theorem hs_dimensionless_slope_derivative (c y : ℝ) (hy : y≠0) :
    HasDerivAt (hsDimensionlessSlope c) (6*c*(y-1)/y^4) y := by
  sorry

theorem hs_dimensionless_slope_mono (c : ℝ) (hc : 0≤c) :
    MonotoneOn (hsDimensionlessSlope c) (Ici 1) := by
  sorry

theorem hs_all_rates_above_stationary_have_positive_coefficients (c k r₀ r : ℝ)
    (hk : 0<k) (hr₀ : 0<r₀) (hOrder : r₀≤r)
    (hEq : (1+k*r₀)^2=c*(2*(1+k*r₀)-1)) :
    0<hsFirst c k r ∧ 0<hsSecond c k r ∧
      0<scalaronNumerator (hsFirst c k r) (hsSecond c k r) r ∧
      hsFirst c k r≤1 := by
  sorry

theorem hs_stationary_vacuum_lower_linear_bound (M c k r : ℝ) (hc : 0≤c) (hk : 0<k) (hr : 0≤r) :
    (M^2/4)*(r-2*c/k)≤stationaryVacuum M (hsAction c k) (hsFirst c k) r := by
  sorry

theorem hs_positive_vacuum_requires_upper_branch (M c k r₀ r : ℝ)
    (hM : 0<M) (hc : 1<c) (hk : 0<k) (hr₀ : 0<r₀) (hr : 0<r)
    (hEq : (1+k*r₀)^2=c*(2*(1+k*r₀)-1))
    (hV : 0≤stationaryVacuum M (hsAction c k) (hsFirst c k) r) :
    r₀≤r := by
  sorry

theorem hs_vacuum_strict_mono_above_stationary (M c k r₀ a b : ℝ)
    (hM : 0<M) (hk : 0<k) (hr₀ : 0<r₀) (ha : r₀≤a)
    (hEq : (1+k*r₀)^2=c*(2*(1+k*r₀)-1)) :
    StrictMonoOn (stationaryVacuum M (hsAction c k) (hsFirst c k)) (Icc a b) := by
  sorry

theorem hs_nonnegative_vacuum_positive_curvature_exists_unique (M c k V : ℝ)
    (hM : 0<M) (hc : 1<c) (hk : 0<k) (hV : 0≤V) :
    ∃! r, 0<r ∧ stationaryVacuum M (hsAction c k) (hsFirst c k) r=V := by
  sorry

theorem hs_fixed_action_positive_vacuum_shift (M c k a b Δ : ℝ)
    (hM : 0<M) (hc : 1<c) (hk : 0<k) (ha : 0<a) (hb : 0<b)
    (hBase : 0≤stationaryVacuum M (hsAction c k) (hsFirst c k) a)
    (hΔ : 0<Δ)
    (hShift : stationaryVacuum M (hsAction c k) (hsFirst c k) b -
      stationaryVacuum M (hsAction c k) (hsFirst c k) a=Δ) :
    a<b ∧ Δ≤einsteinDensity M b-einsteinDensity M a := by
  sorry

end ImaginedCosmos.Census.MetricFR
