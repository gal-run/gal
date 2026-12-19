import SolutionTraceAnomaly
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Basic.Complex.Basic
import Mathlib.Topology.Order.Compact
import Mathlib.Topology.Order.IntermediateValue
namespace ImaginedCosmos.Census.TraceAnomaly

open Filter Set
open scoped Topology

noncomputable def homogeneousPotential (M V c d x : ℝ) : ℝ :=
  (-(3/2)*M^2*x^2 - V/(2*x^2)+c*x^6)/(12*d)

noncomputable def potentialForce (M V c d x : ℝ) : ℝ :=
  (-3*M^2*x+V/x^3+6*c*x^5)/(12*d)

noncomputable def homogeneousEnergy (M V c d k x v ρ : ℝ) : ℝ :=
  v^2/2+homogeneousPotential M V c d x+(k-1/(24*d*x^2))*ρ

theorem sqrt_hubble_nonlinear_equation (M V c d x v a ρ : ℝ)
    (hd : d≠0) (hx : x≠0) (hF : matterDensity M V c d (x^2) (2*x*v) (2*v^2+2*x*a)=ρ) :
    a+3*x^2*v+potentialForce M V c d x+ρ/(12*d*x^3)=0 := by
  sorry

theorem potential_derivative (M V c d x : ℝ) (hx : x≠0) :
    HasDerivAt (homogeneousPotential M V c d) (potentialForce M V c d x) x := by
  sorry

theorem stationary_potential_curvature (M V c d x : ℝ) (hx : x≠0)
    (hV : V=stationaryVacuum M c (x^4)) :
    HasDerivAt (potentialForce M V c d) (-slopeGap M c (x^2)/d) x := by
  sorry

theorem nonlinear_energy_balance (M V c d w k t x v a ρ : ℝ) (X U R : ℝ→ℝ)
    (hd : d≠0) (hx : x≠0)
    (hX₀ : X t=x) (hU₀ : U t=v) (hR₀ : R t=ρ)
    (hX : HasDerivAt X v t) (hU : HasDerivAt U a t)
    (hR : HasDerivAt R (-3*(1+w)*x^2*ρ) t)
    (hF : matterDensity M V c d (x^2) (2*x*v) (2*v^2+2*x*a)=ρ) :
    HasDerivAt (fun u => homogeneousEnergy M V c d k (X u) (U u) (R u))
      (-3*x^2*v^2-3*(1+w)*x^2*(k-1/(24*d*x^2))*ρ) t := by
  sorry

theorem nonlinear_energy_dissipation_bound (d w k x v ρ : ℝ) (hw : -1≤w)
    (hρ : 0≤ρ) (hk : 0≤k-1/(24*d*x^2)) :
    -3*x^2*v^2-3*(1+w)*x^2*(k-1/(24*d*x^2))*ρ≤0 := by
  sorry

theorem stationary_potential_difference (M V c d x y : ℝ) (hd : d≠0) (_hx : x≠0) (hy : y≠0)
    (hV : V=stationaryVacuum M c (x^4)) :
    homogeneousPotential M V c d y-homogeneousPotential M V c d x =
      (y^2-x^2)^2/(12*y^2)*((-(3/2)*M^2+c*(y^4+2*x^2*y^2+3*x^4))/d) := by
  sorry

theorem stable_branch_strict_local_potential_minimum (M V c d x : ℝ)
    (hd : d≠0) (hx : 0<x) (hV : V=stationaryVacuum M c (x^4))
    (hGap : 0< -slopeGap M c (x^2)/d) :
    ∀ᶠ y in 𝓝 x, y≠x → homogeneousPotential M V c d x<homogeneousPotential M V c d y := by
  sorry

theorem total_energy_dominates_potential (M V c d k x v ρ : ℝ)
    (hρ : 0≤ρ) (hk : 0≤k-1/(24*d*x^2)) :
    homogeneousPotential M V c d x≤homogeneousEnergy M V c d k x v ρ := by
  sorry

theorem positive_interval_admits_matter_energy_coefficient (d L : ℝ) (hd : d≠0) (hL : 0<L) :
    ∃ k, ∀ x≥L, 0≤k-1/(24*d*x^2) := by
  sorry

theorem stable_branch_admits_energy_barrier (M V c d x : ℝ)
    (hd : d≠0) (hx : 0<x) (hV : V=stationaryVacuum M c (x^4))
    (hGap : 0< -slopeGap M c (x^2)/d) :
    ∃ L U k : ℝ, 0<L ∧ x∈Ioo L U ∧
      homogeneousPotential M V c d x<homogeneousPotential M V c d L ∧
      homogeneousPotential M V c d x<homogeneousPotential M V c d U ∧
      (∀ y∈Icc L U, 0≤k-1/(24*d*y^2)) := by
  sorry

theorem energy_barrier_traps_state (X E : ℝ→ℝ) (L U t₀ : ℝ)
    (hX : Continuous X) (hInitial : X t₀∈Ioo L U)
    (hReg : ∀ t, X t∈Icc L U → DifferentiableAt ℝ E t)
    (hDecay : ∀ t, X t∈Ioo L U → deriv E t≤0)
    (hEdge : ∀ t, (X t=L ∨ X t=U) → E t₀<E t) :
    ∀ t≥t₀, X t∈Ioo L U := by
  sorry

theorem anomaly_homogeneous_energy_trapping (M V c d w k L U t₀ : ℝ) (X S A R : ℝ→ℝ)
    (hd : d≠0) (hw : -1≤w) (hL : 0<L) (hInitial : X t₀∈Ioo L U)
    (hX : ∀ t, HasDerivAt X (S t) t) (hS : ∀ t, HasDerivAt S (A t) t)
    (hR : ∀ t, HasDerivAt R (-3*(1+w)*(X t)^2*R t) t)
    (hρ : ∀ t, 0≤R t) (hk : ∀ x∈Icc L U, 0≤k-1/(24*d*x^2))
    (hF : ∀ t, matterDensity M V c d ((X t)^2) (2*X t*S t)
      (2*(S t)^2+2*X t*A t)=R t)
    (hStartL : homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d L)
    (hStartU : homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d U) :
    ∀ t≥t₀, X t∈Ioo L U := by
  sorry

noncomputable def dampingPrimitive (z x : ℝ) : ℝ :=
  (3/4)*x^4-z*x^3+z^4/4

noncomputable def nonlinearLyapunov (M V c d k z ε x v ρ : ℝ) : ℝ :=
  homogeneousEnergy M V c d k x v ρ-homogeneousPotential M V c d z+
    ε*((x-z)*v+dampingPrimitive z x)

noncomputable def nonlinearLyapunovRate (M V c d w k z ε x v ρ : ℝ) : ℝ :=
  -(3*x^2-ε)*v^2-ε*(x-z)*potentialForce M V c d x-
    (3*(1+w)*x^2*(k-1/(24*d*x^2))+ε*(x-z)/(12*d*x^3))*ρ

noncomputable def homogeneousDeviation (z x v ρ : ℝ) : ℝ :=
  (x-z)^2+v^2+ρ

noncomputable def potentialQuotient (M c d z x : ℝ) : ℝ :=
  ((x+z)^2/(12*x^2))*((-(3/2)*M^2+c*(x^4+2*z^2*x^2+3*z^4))/d)

noncomputable def forceQuotient (M c d z x : ℝ) : ℝ :=
  (x+z)*(x^2+z^2)*(-3*M^2+6*c*(x^4+z^4))/(12*d*x^3)

theorem damping_primitive_factor (z x : ℝ) :
    dampingPrimitive z x=(x-z)^2*((3*x^2+2*x*z+z^2)/4) := by
  sorry

theorem damping_primitive_derivative (z x : ℝ) :
    HasDerivAt (dampingPrimitive z) (3*x^2*(x-z)) x := by
  sorry

theorem stationary_potential_quadratic_factor (M V c d z x : ℝ)
    (hd : d≠0) (hz : z≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4)) :
    homogeneousPotential M V c d x-homogeneousPotential M V c d z =
      (x-z)^2*potentialQuotient M c d z x := by
  sorry

theorem stationary_force_linear_factor (M V c d z x : ℝ)
    (hd : d≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4)) :
    potentialForce M V c d x=(x-z)*forceQuotient M c d z x := by
  sorry

theorem stationary_energy_quotients_at_equilibrium (M c d z : ℝ) (hd : d≠0) (hz : z≠0) :
    potentialQuotient M c d z z=(-slopeGap M c (z^2)/d)/2 ∧
    forceQuotient M c d z z=-slopeGap M c (z^2)/d := by
  sorry

theorem nonlinear_lyapunov_balance (M V c d w k z ε t : ℝ) (X S A R : ℝ→ℝ)
    (hd : d≠0) (hx : X t≠0)
    (hX : HasDerivAt X (S t) t) (hS : HasDerivAt S (A t) t)
    (hR : HasDerivAt R (-3*(1+w)*(X t)^2*R t) t)
    (hF : matterDensity M V c d ((X t)^2) (2*X t*S t)
      (2*(S t)^2+2*X t*A t)=R t) :
    HasDerivAt (fun u => nonlinearLyapunov M V c d k z ε (X u) (S u) (R u))
      (nonlinearLyapunovRate M V c d w k z ε (X t) (S t) (R t)) t := by
  sorry

theorem energy_exponential_comparison (E G : ℝ→ℝ) (decay t₀ : ℝ)
    (hDeriv : ∀ t≥t₀, HasDerivAt E (G t) t)
    (hDissipates : ∀ t≥t₀, G t≤-decay*E t) :
    ∀ t≥t₀, E t≤E t₀*Real.exp (-decay*(t-t₀)) := by
  sorry

theorem nonlinear_lyapunov_coercivity (M V c d k z ε x v ρ p P D C : ℝ)
    (hd : d≠0) (hz : z≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4))
    (hρ : 0≤ρ) (hε : 0≤ε) (hεp : ε≤p) (hεhalf : ε≤1/2)
    (hPotLower : p≤potentialQuotient M c d z x) (hPotUpper : potentialQuotient M c d z x≤P)
    (hDampLower : 0≤(3*x^2+2*x*z+z^2)/4) (hDampUpper : (3*x^2+2*x*z+z^2)/4≤D)
    (hMatterLower : 1≤k-1/(24*d*x^2)) (hMatterUpper : k-1/(24*d*x^2)≤C) :
    min (p/2) (1/4)*homogeneousDeviation z x v ρ≤nonlinearLyapunov M V c d k z ε x v ρ ∧
    nonlinearLyapunov M V c d k z ε x v ρ≤
      max (P+ε*(1/2+D)) (max (1/2+ε/2) C)*homogeneousDeviation z x v ρ := by
  sorry

theorem nonlinear_lyapunov_dissipation (M V c d w k z ε x v ρ a m f : ℝ)
    (hd : d≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4)) (hρ : 0≤ρ)
    (hε : 0≤ε) (_ha : 0≤a) (hm : 0≤m) (hεa : ε≤a/2) (hεm : ε≤m/2)
    (hDamp : a≤3*x^2) (hDilute : m≤3*(1+w)*x^2) (hForce : f≤forceQuotient M c d z x)
    (hMatter : 1≤k-1/(24*d*x^2)) (hSource : -1≤(x-z)/(12*d*x^3)) :
    nonlinearLyapunovRate M V c d w k z ε x v ρ≤
      -min (a/2) (min (ε*f) (m/2))*homogeneousDeviation z x v ρ := by
  sorry

set_option maxHeartbeats 1000000 in
theorem stable_branch_has_strict_lyapunov_neighborhood (M V c d w z : ℝ)
    (hd : d≠0) (hw : -1<w) (hz : 0<z) (hV : V=stationaryVacuum M c (z^4))
    (hGap : 0< -slopeGap M c (z^2)/d) :
    ∃ L U k ε α β γ : ℝ, 0<L ∧ z∈Ioo L U ∧ 0<ε ∧ 0<α ∧ 0<β ∧ 0<γ ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d L ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d U ∧
      (∀ x∈Icc L U, 0≤k-1/(24*d*x^2)) ∧
      ∀ x∈Icc L U, ∀ v ρ, 0≤ρ →
        α*homogeneousDeviation z x v ρ≤nonlinearLyapunov M V c d k z ε x v ρ ∧
        nonlinearLyapunov M V c d k z ε x v ρ≤β*homogeneousDeviation z x v ρ ∧
        nonlinearLyapunovRate M V c d w k z ε x v ρ≤-γ*homogeneousDeviation z x v ρ := by
  sorry

theorem nonlinear_homogeneous_exponential_stability (M V c d w z : ℝ)
    (hd : d≠0) (hw : -1<w) (hz : 0<z) (hV : V=stationaryVacuum M c (z^4))
    (hGap : 0< -slopeGap M c (z^2)/d) :
    ∃ L U k α β decay : ℝ, 0<L ∧ z∈Ioo L U ∧ 0<α ∧ 0<β ∧ 0<decay ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d L ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d U ∧
      ∀ (t₀ : ℝ) (X S A R : ℝ→ℝ),
        X t₀∈Ioo L U →
        (∀ t, HasDerivAt X (S t) t) →
        (∀ t, HasDerivAt S (A t) t) →
        (∀ t, HasDerivAt R (-3*(1+w)*(X t)^2*R t) t) →
        (∀ t, 0≤R t) →
        (∀ t, matterDensity M V c d ((X t)^2) (2*X t*S t) (2*(S t)^2+2*X t*A t)=R t) →
        homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d L →
        homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d U →
        ∀ t≥t₀, X t∈Ioo L U ∧
          α*homogeneousDeviation z (X t) (S t) (R t)≤
            β*homogeneousDeviation z (X t₀) (S t₀) (R t₀)*Real.exp (-decay*(t-t₀)) := by
  sorry

end ImaginedCosmos.Census.TraceAnomaly
