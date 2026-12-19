import SolutionTraceAnomalyNonlinear
import SolutionMetricFR
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
namespace ImaginedCosmos.Census.MetricFR

open Filter Set
open scoped Topology

noncomputable def physicalMomentumSquared (h k t : ℝ) : ℝ := k^2*Real.exp (-2*h*t)

noncomputable def modeEnergy (h m k t x v : ℝ) : ℝ :=
  (v^2+(m+physicalMomentumSquared h k t)*x^2)/2

noncomputable def modeLyapunov (h m k ε t x v : ℝ) : ℝ :=
  modeEnergy h m k t x v+ε*(x*v+(3*h/2)*x^2)

noncomputable def modeLyapunovRate (h m k ε t x v : ℝ) : ℝ :=
  -(3*h-ε)*v^2-ε*(m+physicalMomentumSquared h k t)*x^2-
    h*physicalMomentumSquared h k t*x^2

theorem physical_momentum_squared_derivative (h k t : ℝ) :
    HasDerivAt (physicalMomentumSquared h k) (-2*h*physicalMomentumSquared h k t) t := by
  sorry

theorem exact_linear_mode_energy_balance (h m k ε t : ℝ) (X S : ℝ→ℝ) (a : ℝ)
    (hX : HasDerivAt X (S t) t) (hS : HasDerivAt S a t)
    (hMode : a+3*h*S t+(m+physicalMomentumSquared h k t)*X t=0) :
    HasDerivAt (fun u => modeLyapunov h m k ε u (X u) (S u))
      (modeLyapunovRate h m k ε t (X t) (S t)) t := by
  sorry

theorem mode_lyapunov_controls_energy (h m k ε t x v : ℝ) (hh : 0<h) (hm : 0<m)
    (hε : 0≤ε) (hεOne : ε≤1/2) (hεMass : ε≤m/2) :
    modeEnergy h m k t x v/2≤modeLyapunov h m k ε t x v ∧
    modeLyapunov h m k ε t x v≤(1+ε+ε*(1+3*h)/m)*modeEnergy h m k t x v := by
  sorry

theorem mode_lyapunov_strict_dissipation (h m k ε t x v : ℝ) (hh : 0<h) (hm : 0<m) :
    modeLyapunovRate h m k ε t x v≤
      -(2*min (3*h-ε) ε)*modeEnergy h m k t x v := by
  sorry

theorem linear_modes_decay_uniformly_in_wave_number (h m : ℝ) (hh : 0<h) (hm : 0<m) :
    ∃ C rate : ℝ, 0<C ∧ 0<rate ∧
      ∀ (k t₀ : ℝ) (X S A : ℝ→ℝ),
        (∀ t≥t₀, HasDerivAt X (S t) t) →
        (∀ t≥t₀, HasDerivAt S (A t) t) →
        (∀ t≥t₀, A t+3*h*S t+(m+physicalMomentumSquared h k t)*X t=0) →
        ∀ t≥t₀, modeEnergy h m k t (X t) (S t)≤
          C*modeEnergy h m k t₀ (X t₀) (S t₀)*Real.exp (-rate*(t-t₀)) := by
  sorry

def SolvesLinearMode (h m k t₀ : ℝ) (X S A : ℝ→ℝ) : Prop :=
  (∀ t≥t₀, HasDerivAt X (S t) t) ∧
  (∀ t≥t₀, HasDerivAt S (A t) t) ∧
  (∀ t≥t₀, A t+3*h*S t+(m+physicalMomentumSquared h k t)*X t=0)

theorem linear_mode_zero_initial_unique (h m k t₀ : ℝ) (X S A : ℝ→ℝ) (hh : 0≤h) (hm : 0≤m)
    (hSolution : SolvesLinearMode h m k t₀ X S A) (hX0 : X t₀=0) (hS0 : S t₀=0) :
    ∀ t≥t₀, X t=0 ∧ S t=0 := by
  sorry

theorem linear_mode_equal_initial_data (h m k t₀ : ℝ) (X S A Y V B : ℝ→ℝ)
    (hh : 0≤h) (hm : 0≤m) (hFirst : SolvesLinearMode h m k t₀ X S A)
    (hSecond : SolvesLinearMode h m k t₀ Y V B) (hX0 : X t₀=Y t₀) (hS0 : S t₀=V t₀) :
    ∀ t≥t₀, X t=Y t ∧ S t=V t := by
  sorry

noncomputable def tensorPhase (h k t : ℝ) : ℝ := (k/h)*Real.exp (-h*t)

noncomputable def tensorAmplitudeA (s : ℝ) : ℝ := Real.cos s+s*Real.sin s
noncomputable def tensorAmplitudeB (s : ℝ) : ℝ := Real.sin s-s*Real.cos s
noncomputable def tensorVelocityA (h s : ℝ) : ℝ := -h*s^2*Real.cos s
noncomputable def tensorVelocityB (h s : ℝ) : ℝ := -h*s^2*Real.sin s

noncomputable def tensorAccelerationA (h s : ℝ) : ℝ := h^2*(2*s^2*Real.cos s-s^3*Real.sin s)
noncomputable def tensorAccelerationB (h s : ℝ) : ℝ := h^2*(2*s^2*Real.sin s+s^3*Real.cos s)

theorem tensor_phase_derivative (h k t : ℝ) :
    HasDerivAt (tensorPhase h k) (-h*tensorPhase h k t) t := by
  sorry

theorem tensor_phase_squares_to_physical_momentum (h k t : ℝ) (hh : h≠0) :
    h^2*(tensorPhase h k t)^2=physicalMomentumSquared h k t := by
  sorry

theorem tensor_amplitudes_have_exact_time_derivatives (h k t : ℝ) :
    HasDerivAt (fun u => tensorAmplitudeA (tensorPhase h k u))
      (tensorVelocityA h (tensorPhase h k t)) t ∧
    HasDerivAt (fun u => tensorAmplitudeB (tensorPhase h k u))
      (tensorVelocityB h (tensorPhase h k t)) t := by
  sorry

theorem tensor_velocities_have_exact_time_derivatives (h k t : ℝ) :
    HasDerivAt (fun u => tensorVelocityA h (tensorPhase h k u))
      (tensorAccelerationA h (tensorPhase h k t)) t ∧
    HasDerivAt (fun u => tensorVelocityB h (tensorPhase h k u))
      (tensorAccelerationB h (tensorPhase h k t)) t := by
  sorry

theorem tensor_basis_satisfies_massless_equation (h k t : ℝ) (hh : h≠0) :
    tensorAccelerationA h (tensorPhase h k t)+3*h*tensorVelocityA h (tensorPhase h k t)+
        physicalMomentumSquared h k t*tensorAmplitudeA (tensorPhase h k t)=0 ∧
    tensorAccelerationB h (tensorPhase h k t)+3*h*tensorVelocityB h (tensorPhase h k t)+
        physicalMomentumSquared h k t*tensorAmplitudeB (tensorPhase h k t)=0 := by
  sorry

theorem tensor_wronskian (h s : ℝ) :
    tensorAmplitudeA s*tensorVelocityB h s-tensorAmplitudeB s*tensorVelocityA h s=-h*s^3 := by
  sorry

theorem tensor_basis_matches_arbitrary_initial_data (a b c d x v : ℝ) (hW : a*d-b*c≠0) :
    ((x*d-b*v)/(a*d-b*c))*a+((a*v-x*c)/(a*d-b*c))*b=x ∧
    ((x*d-b*v)/(a*d-b*c))*c+((a*v-x*c)/(a*d-b*c))*d=v := by
  sorry

theorem tensor_nonzero_mode_closed_form (h k t₀ : ℝ) (X S A : ℝ→ℝ)
    (hh : 0<h) (hk : k≠0) (hSolution : SolvesLinearMode h 0 k t₀ X S A) :
    ∃ a b : ℝ, ∀ t≥t₀,
      X t=a*tensorAmplitudeA (tensorPhase h k t)+b*tensorAmplitudeB (tensorPhase h k t) ∧
      S t=a*tensorVelocityA h (tensorPhase h k t)+b*tensorVelocityB h (tensorPhase h k t) := by
  sorry

theorem tensor_zero_mode_closed_form (h t₀ : ℝ) (X S A : ℝ→ℝ) (hh : 0<h)
    (hSolution : SolvesLinearMode h 0 0 t₀ X S A) :
    ∀ t≥t₀,
      X t=X t₀+S t₀/(3*h)*(1-Real.exp (-3*h*(t-t₀))) ∧
      S t=S t₀*Real.exp (-3*h*(t-t₀)) := by
  sorry

theorem tensor_basis_future_limits (h k : ℝ) (hh : 0<h) :
    Tendsto (fun t => tensorAmplitudeA (tensorPhase h k t)) atTop (𝓝 1) ∧
    Tendsto (fun t => tensorAmplitudeB (tensorPhase h k t)) atTop (𝓝 0) ∧
    Tendsto (fun t => tensorVelocityA h (tensorPhase h k t)) atTop (𝓝 0) ∧
    Tendsto (fun t => tensorVelocityB h (tensorPhase h k t)) atTop (𝓝 0) := by
  sorry

theorem tensor_modes_freeze_to_finite_amplitude (h k t₀ : ℝ) (X S A : ℝ→ℝ)
    (hh : 0<h) (hSolution : SolvesLinearMode h 0 k t₀ X S A) :
    ∃ ℓ : ℝ, Tendsto X atTop (𝓝 ℓ) ∧ Tendsto S atTop (𝓝 0) := by
  sorry

noncomputable def metricTraceResidual (M V : ℝ) (F D S J : ℝ→ℝ) (r boxR gradientSq : ℝ) : ℝ :=
  3*S r*boxR+3*J r*gradientSq+r*D r-2*F r+4*V/M^2

set_option maxHeartbeats 1000000 in
set_option maxHeartbeats 1000000 in
theorem exact_constant_curvature_trace_linearization (M V r u b g j : ℝ) (F D S J : ℝ→ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D (S r) r)
    (hS : HasDerivAt S (J r) r) (hJ : HasDerivAt J j r) :
    HasDerivAt (fun e : ℝ => metricTraceResidual M V F D S J (r+u*e) (b*e) (g*e^2))
      (3*S r*b-scalaronNumerator (D r) (S r) r*u) 0 := by
  sorry

theorem trace_linear_mode_equivalence (D S r h k t x v a : ℝ) (hS : S≠0) :
    3*S*(-a-3*h*v-physicalMomentumSquared h k t*x)-scalaronNumerator D S r*x=0 ↔
      a+3*h*v+(scalaronJordanMass D S r+physicalMomentumSquared h k t)*x=0 := by
  sorry

theorem hs_positive_vacuum_scalar_mode_decays (M c k V h : ℝ) (hM : 0<M) (hc : 1<c)
    (hk : 0<k) (hV : 0≤V) (hh : 0<h)
    (hStationary : stationaryVacuum M (hsAction c k) (hsFirst c k) (12*h^2)=V) :
    0<hsFirst c k (12*h^2) ∧
    ∃ C rate : ℝ, 0<C ∧ 0<rate ∧
      ∀ (wave t₀ : ℝ) (X U A : ℝ→ℝ),
        (∀ t≥t₀, HasDerivAt X (U t) t) →
        (∀ t≥t₀, HasDerivAt U (A t) t) →
        (∀ t≥t₀, 3*hsSecond c k (12*h^2)*
          (-A t-3*h*U t-physicalMomentumSquared h wave t*X t)-
          scalaronNumerator (hsFirst c k (12*h^2)) (hsSecond c k (12*h^2)) (12*h^2)*X t=0) →
        ∀ t≥t₀, modeEnergy h (scalaronJordanMass (hsFirst c k (12*h^2)) (hsSecond c k (12*h^2)) (12*h^2))
          wave t (X t) (U t) ≤ C *
          modeEnergy h (scalaronJordanMass (hsFirst c k (12*h^2)) (hsSecond c k (12*h^2)) (12*h^2))
            wave t₀ (X t₀) (U t₀) * Real.exp (-rate*(t-t₀)) := by
  sorry

noncomputable def tensorDampingFactor (F h t : ℝ) : ℝ := Real.sqrt F*Real.exp (h*t)

theorem constant_curvature_tensor_friction (F h t : ℝ) (hF : 0<F) :
    3*deriv (tensorDampingFactor F h) t/tensorDampingFactor F h t=3*h := by
  sorry

end ImaginedCosmos.Census.MetricFR
