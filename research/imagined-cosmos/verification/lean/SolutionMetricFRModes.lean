import SolutionTraceAnomalyNonlinear
import SolutionMetricFR
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Tactic.FunProp
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hl := (hasDerivAt_id t).const_mul (-2*h)
  convert hl.exp.const_mul (k^2) using 1
  · rfl
  · simp only [physicalMomentumSquared,id_eq,mul_one]
    ring

theorem exact_linear_mode_energy_balance (h m k ε t : ℝ) (X S : ℝ→ℝ) (a : ℝ)
    (hX : HasDerivAt X (S t) t) (hS : HasDerivAt S a t)
    (hMode : a+3*h*S t+(m+physicalMomentumSquared h k t)*X t=0) :
    HasDerivAt (fun u => modeLyapunov h m k ε u (X u) (S u))
      (modeLyapunovRate h m k ε t (X t) (S t)) t := by
  have hP := (physical_momentum_squared_derivative h k t).const_add m
  have hE := ((hS.pow 2).add (hP.mul (hX.pow 2))).div_const 2
  have hC := ((hX.mul hS).add ((hX.pow 2).const_mul (3*h/2))).const_mul ε
  convert hE.add hC using 1
  · funext u
    simp only [modeLyapunov,modeEnergy,Pi.add_apply,Pi.mul_apply,Pi.pow_apply]
  · simp only [modeLyapunovRate,Pi.pow_apply]
    norm_num
    linear_combination -(S t+ε*X t)*hMode

theorem mode_lyapunov_controls_energy (h m k ε t x v : ℝ) (hh : 0<h) (hm : 0<m)
    (hε : 0≤ε) (hεOne : ε≤1/2) (hεMass : ε≤m/2) :
    modeEnergy h m k t x v/2≤modeLyapunov h m k ε t x v ∧
    modeLyapunov h m k ε t x v≤(1+ε+ε*(1+3*h)/m)*modeEnergy h m k t x v := by
  let p := physicalMomentumSquared h k t
  have hp : 0≤p := by unfold p physicalMomentumSquared; positivity
  have ev : 0≤v^2 := sq_nonneg v
  have ex : 0≤x^2 := sq_nonneg x
  have hP := mul_nonneg hp ex
  have hc : 0≤ε*(3*h/2)*x^2 := by positivity
  have hMixUp : ε*(x*v)≤ε*((x^2+v^2)/2) :=
    mul_le_mul_of_nonneg_left (by nlinarith only [sq_nonneg (x-v)]) hε
  have hMixDown : ε*(-(x^2+v^2)/2)≤ε*(x*v) :=
    mul_le_mul_of_nonneg_left (by nlinarith only [sq_nonneg (x+v)]) hε
  unfold modeLyapunov
  constructor
  · have hV0 := mul_le_mul_of_nonneg_right hεOne ev
    have hX0 := mul_le_mul_of_nonneg_right hεMass ex
    unfold modeEnergy
    change (v^2+(m+p)*x^2)/2/2≤(v^2+(m+p)*x^2)/2+ε*(x*v+3*h/2*x^2)
    linarith only [hMixDown,hV0,hX0,hc,hP]
  · have hV : v^2/2≤modeEnergy h m k t x v := by
      unfold modeEnergy
      exact div_le_div_of_nonneg_right (le_add_of_nonneg_right (mul_nonneg (add_nonneg hm.le hp) ex))
        (by norm_num)
    have hX : m*x^2/2≤modeEnergy h m k t x v := by
      unfold modeEnergy
      change m*x^2/2≤(v^2+(m+p)*x^2)/2
      linarith only [ev,hP]
    have hRatio : 0≤ε*(1+3*h)/m := by positivity
    have hV' := mul_le_mul_of_nonneg_left hV hε
    have hX' := mul_le_mul_of_nonneg_left hX hRatio
    have hCancel : ε*(1+3*h)/m*(m*x^2/2)=ε*(1+3*h)*x^2/2 := by
      field_simp [hm.ne']
    rw [hCancel] at hX'
    linarith only [hMixUp,hV',hX']

theorem mode_lyapunov_strict_dissipation (h m k ε t x v : ℝ) (hh : 0<h) (hm : 0<m) :
    modeLyapunovRate h m k ε t x v≤
      -(2*min (3*h-ε) ε)*modeEnergy h m k t x v := by
  let p := physicalMomentumSquared h k t
  have hp : 0≤p := by unfold p physicalMomentumSquared; positivity
  have hGrad := mul_nonneg (mul_nonneg hh.le hp) (sq_nonneg x)
  have hV := mul_le_mul_of_nonneg_right (min_le_left (3*h-ε) ε) (sq_nonneg v)
  have hX := mul_le_mul_of_nonneg_right (min_le_right (3*h-ε) ε)
    (mul_nonneg (add_nonneg hm.le hp) (sq_nonneg x))
  unfold modeLyapunovRate modeEnergy
  change -(3*h-ε)*v^2-ε*(m+p)*x^2-h*p*x^2≤
    -(2*min (3*h-ε) ε)*((v^2+(m+p)*x^2)/2)
  linarith only [hGrad,hV,hX]

theorem linear_modes_decay_uniformly_in_wave_number (h m : ℝ) (hh : 0<h) (hm : 0<m) :
    ∃ C rate : ℝ, 0<C ∧ 0<rate ∧
      ∀ (k t₀ : ℝ) (X S A : ℝ→ℝ),
        (∀ t≥t₀, HasDerivAt X (S t) t) →
        (∀ t≥t₀, HasDerivAt S (A t) t) →
        (∀ t≥t₀, A t+3*h*S t+(m+physicalMomentumSquared h k t)*X t=0) →
        ∀ t≥t₀, modeEnergy h m k t (X t) (S t)≤
          C*modeEnergy h m k t₀ (X t₀) (S t₀)*Real.exp (-rate*(t-t₀)) := by
  let ε : ℝ := min (1/2) (min (m/2) (3*h/2))
  have hε : 0<ε := lt_min (by norm_num) (lt_min (by positivity) (by positivity))
  have hεOne : ε≤1/2 := min_le_left _ _
  have hεMass : ε≤m/2 := (min_le_right _ _).trans (min_le_left _ _)
  have hεDamp : ε≤3*h/2 := (min_le_right _ _).trans (min_le_right _ _)
  let B := 1+ε+ε*(1+3*h)/m
  let γ := 2*min (3*h-ε) ε
  let rate := γ/B
  have hB : 0<B := by unfold B; positivity
  have hRest : 0<3*h-ε := by linarith only [hh,hεDamp]
  have hγ : 0<γ := mul_pos (by norm_num) (lt_min hRest hε)
  have hRate : 0<rate := div_pos hγ hB
  have hRateB : rate*B=γ := div_mul_cancel₀ _ hB.ne'
  refine ⟨2*B,rate,by positivity,hRate,?_⟩
  intro k t₀ X S A hX hS hDyn
  let E := fun t => modeEnergy h m k t (X t) (S t)
  let L := fun t => modeLyapunov h m k ε t (X t) (S t)
  let G := fun t => modeLyapunovRate h m k ε t (X t) (S t)
  have hBounds (t : ℝ) : E t/2≤L t ∧ L t≤B*E t :=
    mode_lyapunov_controls_energy h m k ε t (X t) (S t) hh hm hε.le hεOne hεMass
  have hDeriv (t : ℝ) (ht : t₀≤t) : HasDerivAt L (G t) t :=
    exact_linear_mode_energy_balance h m k ε t X S (A t) (hX t ht) (hS t ht) (hDyn t ht)
  have hDissipate (t : ℝ) (_ht : t₀≤t) : G t≤-rate*L t := by
    have hg : G t≤-γ*E t := mode_lyapunov_strict_dissipation h m k ε t (X t) (S t) hh hm
    calc
      G t ≤ -γ*E t := hg
      _ = -(rate*(B*E t)) := by rw [←mul_assoc,hRateB,neg_mul]
      _ ≤ -rate*L t := by
        rw [neg_mul]
        exact neg_le_neg (mul_le_mul_of_nonneg_left (hBounds t).2 hRate.le)
  intro t ht
  have hCompar := ImaginedCosmos.Census.TraceAnomaly.energy_exponential_comparison
    L G rate t₀ hDeriv hDissipate t ht
  have hScaled : E t≤2*L t := by linarith only [(hBounds t).1]
  change E t≤(2*B)*E t₀*Real.exp (-rate*(t-t₀))
  calc
    E t ≤ 2*L t := hScaled
    _ ≤ 2*(L t₀*Real.exp (-rate*(t-t₀))) :=
      mul_le_mul_of_nonneg_left hCompar (by norm_num)
    _ ≤ 2*((B*E t₀)*Real.exp (-rate*(t-t₀))) :=
      mul_le_mul_of_nonneg_left
        (mul_le_mul_of_nonneg_right (hBounds t₀).2 (Real.exp_pos _).le) (by norm_num)
    _ = _ := by ring

def SolvesLinearMode (h m k t₀ : ℝ) (X S A : ℝ→ℝ) : Prop :=
  (∀ t≥t₀, HasDerivAt X (S t) t) ∧
  (∀ t≥t₀, HasDerivAt S (A t) t) ∧
  (∀ t≥t₀, A t+3*h*S t+(m+physicalMomentumSquared h k t)*X t=0)

theorem linear_mode_zero_initial_unique (h m k t₀ : ℝ) (X S A : ℝ→ℝ) (hh : 0≤h) (hm : 0≤m)
    (hSolution : SolvesLinearMode h m k t₀ X S A) (hX0 : X t₀=0) (hS0 : S t₀=0) :
    ∀ t≥t₀, X t=0 ∧ S t=0 := by
  let E := fun t => modeEnergy h m k t (X t) (S t)+(X t)^2/2
  let G := fun t => -3*h*(S t)^2-h*physicalMomentumSquared h k t*(X t)^2+X t*S t
  have hDeriv (t : ℝ) (ht : t₀≤t) : HasDerivAt E (G t) t := by
    have hOriginal := exact_linear_mode_energy_balance h m k 0 t X S (A t)
      (hSolution.1 t ht) (hSolution.2.1 t ht) (hSolution.2.2 t ht)
    have hExtra := ((hSolution.1 t ht).pow 2).div_const 2
    convert hOriginal.add hExtra using 1
    · funext u
      simp [E,modeLyapunov,Pi.add_apply,Pi.pow_apply]
    · simp only [G,modeLyapunovRate,zero_mul,sub_zero]
      norm_num
      ring
  have hPos (t : ℝ) : 0≤physicalMomentumSquared h k t := by
    unfold physicalMomentumSquared
    positivity
  have hDissipate (t : ℝ) (_ht : t₀≤t) : G t≤ -(-1:ℝ)*E t := by
    have hMix : X t*S t≤((X t)^2+(S t)^2)/2 := by nlinarith only [sq_nonneg (X t-S t)]
    have hDamp : 0≤3*h*(S t)^2 := by positivity
    have hW : 0≤h*physicalMomentumSquared h k t*(X t)^2 :=
      mul_nonneg (mul_nonneg hh (hPos t)) (sq_nonneg _)
    have hMass : 0≤(m+physicalMomentumSquared h k t)*(X t)^2 :=
      mul_nonneg (add_nonneg hm (hPos t)) (sq_nonneg _)
    unfold G E modeEnergy
    linarith only [hMix,hDamp,hW,hMass]
  have hInitial : E t₀=0 := by simp [E,modeEnergy,hX0,hS0]
  intro t ht
  have hCompare := ImaginedCosmos.Census.TraceAnomaly.energy_exponential_comparison
    E G (-1) t₀ hDeriv hDissipate t ht
  have hUpper : E t≤0 := by simpa only [hInitial,zero_mul] using hCompare
  unfold E modeEnergy at hUpper
  have hMass : 0≤(m+physicalMomentumSquared h k t)*(X t)^2 :=
    mul_nonneg (add_nonneg hm (hPos t)) (sq_nonneg _)
  constructor
  · by_contra h
    linarith only [hUpper,hMass,sq_nonneg (S t),sq_pos_of_ne_zero h]
  · by_contra h
    linarith only [hUpper,hMass,sq_nonneg (X t),sq_pos_of_ne_zero h]

theorem linear_mode_equal_initial_data (h m k t₀ : ℝ) (X S A Y V B : ℝ→ℝ)
    (hh : 0≤h) (hm : 0≤m) (hFirst : SolvesLinearMode h m k t₀ X S A)
    (hSecond : SolvesLinearMode h m k t₀ Y V B) (hX0 : X t₀=Y t₀) (hS0 : S t₀=V t₀) :
    ∀ t≥t₀, X t=Y t ∧ S t=V t := by
  have hSub : SolvesLinearMode h m k t₀ (X-Y) (S-V) (A-B) := by
    refine ⟨?_,?_,?_⟩
    · intro t ht
      exact (hFirst.1 t ht).sub (hSecond.1 t ht)
    · intro t ht
      exact (hFirst.2.1 t ht).sub (hSecond.2.1 t ht)
    · intro t ht
      simp only [Pi.sub_apply]
      linear_combination hFirst.2.2 t ht - hSecond.2.2 t ht
  have hZero := linear_mode_zero_initial_unique h m k t₀ (X-Y) (S-V) (A-B) hh hm hSub
    (sub_eq_zero.mpr hX0) (sub_eq_zero.mpr hS0)
  intro t ht
  exact ⟨sub_eq_zero.mp (hZero t ht).1,sub_eq_zero.mp (hZero t ht).2⟩

noncomputable def tensorPhase (h k t : ℝ) : ℝ := (k/h)*Real.exp (-h*t)

noncomputable def tensorAmplitudeA (s : ℝ) : ℝ := Real.cos s+s*Real.sin s
noncomputable def tensorAmplitudeB (s : ℝ) : ℝ := Real.sin s-s*Real.cos s
noncomputable def tensorVelocityA (h s : ℝ) : ℝ := -h*s^2*Real.cos s
noncomputable def tensorVelocityB (h s : ℝ) : ℝ := -h*s^2*Real.sin s

noncomputable def tensorAccelerationA (h s : ℝ) : ℝ := h^2*(2*s^2*Real.cos s-s^3*Real.sin s)
noncomputable def tensorAccelerationB (h s : ℝ) : ℝ := h^2*(2*s^2*Real.sin s+s^3*Real.cos s)

theorem tensor_phase_derivative (h k t : ℝ) :
    HasDerivAt (tensorPhase h k) (-h*tensorPhase h k t) t := by
  have hInner := (hasDerivAt_id t).const_mul (-h)
  convert hInner.exp.const_mul (k/h) using 1
  · rfl
  · simp only [tensorPhase,id_eq,mul_one]
    ring

theorem tensor_phase_squares_to_physical_momentum (h k t : ℝ) (hh : h≠0) :
    h^2*(tensorPhase h k t)^2=physicalMomentumSquared h k t := by
  unfold tensorPhase physicalMomentumSquared
  have hExp : (Real.exp (-h*t))^2=Real.exp (-2*h*t) := by
    rw [pow_two,←Real.exp_add]
    congr 1
    ring
  rw [mul_pow,hExp]
  field_simp [hh]

theorem tensor_amplitudes_have_exact_time_derivatives (h k t : ℝ) :
    HasDerivAt (fun u => tensorAmplitudeA (tensorPhase h k u))
      (tensorVelocityA h (tensorPhase h k t)) t ∧
    HasDerivAt (fun u => tensorAmplitudeB (tensorPhase h k u))
      (tensorVelocityB h (tensorPhase h k t)) t := by
  have hP := tensor_phase_derivative h k t
  have hC := hP.cos
  have hS := hP.sin
  constructor
  · convert hC.add (hP.mul hS) using 1
    · rfl
    · unfold tensorVelocityA
      ring
  · convert hS.sub (hP.mul hC) using 1
    · rfl
    · unfold tensorVelocityB
      ring

theorem tensor_velocities_have_exact_time_derivatives (h k t : ℝ) :
    HasDerivAt (fun u => tensorVelocityA h (tensorPhase h k u))
      (tensorAccelerationA h (tensorPhase h k t)) t ∧
    HasDerivAt (fun u => tensorVelocityB h (tensorPhase h k u))
      (tensorAccelerationB h (tensorPhase h k t)) t := by
  have hP := tensor_phase_derivative h k t
  constructor
  · convert ((hP.pow 2).mul hP.cos).const_mul (-h) using 1
    · funext u
      simp only [tensorVelocityA,Pi.mul_apply,Pi.pow_apply,mul_assoc]
    · simp only [tensorAccelerationA,Pi.pow_apply]
      norm_num
      ring
  · convert ((hP.pow 2).mul hP.sin).const_mul (-h) using 1
    · funext u
      simp only [tensorVelocityB,Pi.mul_apply,Pi.pow_apply,mul_assoc]
    · simp only [tensorAccelerationB,Pi.pow_apply]
      norm_num
      ring

theorem tensor_basis_satisfies_massless_equation (h k t : ℝ) (hh : h≠0) :
    tensorAccelerationA h (tensorPhase h k t)+3*h*tensorVelocityA h (tensorPhase h k t)+
        physicalMomentumSquared h k t*tensorAmplitudeA (tensorPhase h k t)=0 ∧
    tensorAccelerationB h (tensorPhase h k t)+3*h*tensorVelocityB h (tensorPhase h k t)+
        physicalMomentumSquared h k t*tensorAmplitudeB (tensorPhase h k t)=0 := by
  rw [←tensor_phase_squares_to_physical_momentum h k t hh]
  constructor <;>
    simp only [tensorVelocityA,tensorVelocityB,tensorAmplitudeA,tensorAmplitudeB,
      tensorAccelerationA,tensorAccelerationB] <;> ring

theorem tensor_wronskian (h s : ℝ) :
    tensorAmplitudeA s*tensorVelocityB h s-tensorAmplitudeB s*tensorVelocityA h s=-h*s^3 := by
  unfold tensorAmplitudeA tensorAmplitudeB tensorVelocityA tensorVelocityB
  calc
    _ = (-h*s^3)*((Real.sin s)^2+(Real.cos s)^2) := by ring
    _ = _ := by rw [Real.sin_sq_add_cos_sq,mul_one]

theorem tensor_basis_matches_arbitrary_initial_data (a b c d x v : ℝ) (hW : a*d-b*c≠0) :
    ((x*d-b*v)/(a*d-b*c))*a+((a*v-x*c)/(a*d-b*c))*b=x ∧
    ((x*d-b*v)/(a*d-b*c))*c+((a*v-x*c)/(a*d-b*c))*d=v := by
  let W := a*d-b*c
  have hW' : W≠0 := hW
  change ((x*d-b*v)/W)*a+((a*v-x*c)/W)*b=x ∧
    ((x*d-b*v)/W)*c+((a*v-x*c)/W)*d=v
  constructor <;> field_simp [hW'] <;> unfold W <;> ring

theorem tensor_nonzero_mode_closed_form (h k t₀ : ℝ) (X S A : ℝ→ℝ)
    (hh : 0<h) (hk : k≠0) (hSolution : SolvesLinearMode h 0 k t₀ X S A) :
    ∃ a b : ℝ, ∀ t≥t₀,
      X t=a*tensorAmplitudeA (tensorPhase h k t)+b*tensorAmplitudeB (tensorPhase h k t) ∧
      S t=a*tensorVelocityA h (tensorPhase h k t)+b*tensorVelocityB h (tensorPhase h k t) := by
  let P := tensorPhase h k
  have hNonzero (t : ℝ) : P t≠0 :=
    mul_ne_zero (div_ne_zero hk hh.ne') (Real.exp_pos _).ne'
  let u := tensorAmplitudeA (P t₀)
  let v := tensorAmplitudeB (P t₀)
  let u' := tensorVelocityA h (P t₀)
  let v' := tensorVelocityB h (P t₀)
  let W := u*v'-v*u'
  have hW : W≠0 := by
    unfold W u v u' v'
    rw [tensor_wronskian]
    exact mul_ne_zero (neg_ne_zero.mpr hh.ne') (pow_ne_zero 3 (hNonzero t₀))
  let a := (X t₀*v'-v*S t₀)/W
  let b := (u*S t₀-X t₀*u')/W
  let Y := fun t => a*tensorAmplitudeA (P t)+b*tensorAmplitudeB (P t)
  let T := fun t => a*tensorVelocityA h (P t)+b*tensorVelocityB h (P t)
  let B := fun t => a*tensorAccelerationA h (P t)+b*tensorAccelerationB h (P t)
  have hMode : SolvesLinearMode h 0 k t₀ Y T B := by
    refine ⟨?_,?_,?_⟩
    · intro t _ht
      obtain ⟨hFirst,hSecond⟩ := tensor_amplitudes_have_exact_time_derivatives h k t
      exact (hFirst.const_mul a).add (hSecond.const_mul b)
    · intro t _ht
      obtain ⟨hFirst,hSecond⟩ := tensor_velocities_have_exact_time_derivatives h k t
      exact (hFirst.const_mul a).add (hSecond.const_mul b)
    · intro t _ht
      obtain ⟨hFirst,hSecond⟩ := tensor_basis_satisfies_massless_equation h k t hh.ne'
      unfold T Y B P
      rw [zero_add]
      linear_combination a*hFirst+b*hSecond
  obtain ⟨hX0,hS0⟩ := tensor_basis_matches_arbitrary_initial_data u v u' v' (X t₀) (S t₀) hW
  exact ⟨a,b,linear_mode_equal_initial_data h 0 k t₀ X S A Y T B hh.le le_rfl hSolution hMode
    (show Y t₀=X t₀ from hX0).symm (show T t₀=S t₀ from hS0).symm⟩

theorem tensor_zero_mode_closed_form (h t₀ : ℝ) (X S A : ℝ→ℝ) (hh : 0<h)
    (hSolution : SolvesLinearMode h 0 0 t₀ X S A) :
    ∀ t≥t₀,
      X t=X t₀+S t₀/(3*h)*(1-Real.exp (-3*h*(t-t₀))) ∧
      S t=S t₀*Real.exp (-3*h*(t-t₀)) := by
  let q := fun t => Real.exp (-3*h*(t-t₀))
  let Y := fun t => X t₀+S t₀/(3*h)*(1-q t)
  let T := fun t => S t₀*q t
  let B := fun t => (-3*h)*T t
  have hQ (t : ℝ) : HasDerivAt q (-3*h*q t) t := by
    have hLin : HasDerivAt (fun y : ℝ => -3*h*(y-t₀)) (-3*h) t := by
      simpa only [id_eq,mul_one] using ((hasDerivAt_id t).sub_const t₀).const_mul (-3*h)
    change HasDerivAt (fun y : ℝ => Real.exp (-3*h*(y-t₀)))
      (-3*h*Real.exp (-3*h*(t-t₀))) t
    simpa only [mul_comm] using hLin.exp
  have hMode : SolvesLinearMode h 0 0 t₀ Y T B := by
    refine ⟨?_,?_,?_⟩
    · intro t _ht
      have hSub := (hasDerivAt_const t (1:ℝ)).sub (hQ t)
      have hDer := (hasDerivAt_const t (X t₀)).add (hSub.const_mul (S t₀/(3*h)))
      convert hDer using 1
      simp only [T,zero_add,zero_sub]
      field_simp [hh.ne']
    · intro t _ht
      convert (hQ t).const_mul (S t₀) using 1
      unfold B T
      ring
    · intro t _ht
      simp [B,physicalMomentumSquared]
  have hX0 : X t₀=Y t₀ := by simp [Y,q]
  have hS0 : S t₀=T t₀ := by simp [T,q]
  exact linear_mode_equal_initial_data h 0 0 t₀ X S A Y T B hh.le le_rfl hSolution hMode hX0 hS0

private theorem decreasing_exp_tends_zero (r : ℝ) (hr : 0<r) :
    Tendsto (fun t : ℝ => Real.exp (-(r*t))) atTop (𝓝 0) := by
  have hScale := (tendsto_const_mul_atTop_of_pos hr).2 (tendsto_id : Tendsto (id : ℝ→ℝ) atTop atTop)
  simpa only [Function.comp_def,id_eq] using
    Real.tendsto_exp_atBot.comp (tendsto_neg_atTop_atBot.comp hScale)

theorem tensor_basis_future_limits (h k : ℝ) (hh : 0<h) :
    Tendsto (fun t => tensorAmplitudeA (tensorPhase h k t)) atTop (𝓝 1) ∧
    Tendsto (fun t => tensorAmplitudeB (tensorPhase h k t)) atTop (𝓝 0) ∧
    Tendsto (fun t => tensorVelocityA h (tensorPhase h k t)) atTop (𝓝 0) ∧
    Tendsto (fun t => tensorVelocityB h (tensorPhase h k t)) atTop (𝓝 0) := by
  have hP : Tendsto (tensorPhase h k) atTop (𝓝 0) := by
    have hEq : tensorPhase h k=(fun t : ℝ => (k/h)*Real.exp (-(h*t))) := by
      funext t
      simp only [tensorPhase,neg_mul]
    rw [hEq]
    simpa only [mul_zero] using (decreasing_exp_tends_zero h hh).const_mul (k/h)
  have hA : ContinuousAt tensorAmplitudeA 0 := by unfold tensorAmplitudeA; fun_prop
  have hB : ContinuousAt tensorAmplitudeB 0 := by unfold tensorAmplitudeB; fun_prop
  have hVA : ContinuousAt (tensorVelocityA h) 0 := by unfold tensorVelocityA; fun_prop
  have hVB : ContinuousAt (tensorVelocityB h) 0 := by unfold tensorVelocityB; fun_prop
  exact ⟨by simpa [Function.comp_def,tensorAmplitudeA] using hA.tendsto.comp hP,
    by simpa [Function.comp_def,tensorAmplitudeB] using hB.tendsto.comp hP,
    by simpa [Function.comp_def,tensorVelocityA] using hVA.tendsto.comp hP,
    by simpa [Function.comp_def,tensorVelocityB] using hVB.tendsto.comp hP⟩

theorem tensor_modes_freeze_to_finite_amplitude (h k t₀ : ℝ) (X S A : ℝ→ℝ)
    (hh : 0<h) (hSolution : SolvesLinearMode h 0 k t₀ X S A) :
    ∃ ℓ : ℝ, Tendsto X atTop (𝓝 ℓ) ∧ Tendsto S atTop (𝓝 0) := by
  by_cases hk : k=0
  · subst k
    let q := fun t => Real.exp (-3*h*(t-t₀))
    have hq : Tendsto q atTop (𝓝 0) := by
      have hLimit := (decreasing_exp_tends_zero (3*h) (by positivity)).const_mul (Real.exp (3*h*t₀))
      have hqEq : q=(fun t : ℝ => Real.exp (3*h*t₀)*Real.exp (-(3*h*t))) := by
        funext t
        unfold q
        rw [←Real.exp_add]
        congr 1
        ring
      rw [hqEq]
      simpa only [mul_zero] using hLimit
    have hAmplitude : Tendsto (fun t => X t₀+S t₀/(3*h)*(1-q t)) atTop (𝓝 (X t₀+S t₀/(3*h))) := by
      have h := (((tendsto_const_nhds (x:= (1:ℝ))).sub hq).const_mul (S t₀/(3*h))).const_add (X t₀)
      simpa only [sub_zero,mul_one] using h
    have hVelocity : Tendsto (fun t => S t₀*q t) atTop (𝓝 0) := by
      simpa only [mul_zero] using hq.const_mul (S t₀)
    have hF := tensor_zero_mode_closed_form h t₀ X S A hh hSolution
    refine ⟨X t₀+S t₀/(3*h),hAmplitude.congr' ?_,hVelocity.congr' ?_⟩
    · filter_upwards [eventually_ge_atTop t₀] with t ht
      exact (hF t ht).1.symm
    · filter_upwards [eventually_ge_atTop t₀] with t ht
      exact (hF t ht).2.symm
  · obtain ⟨a,b,hF⟩ := tensor_nonzero_mode_closed_form h k t₀ X S A hh hk hSolution
    obtain ⟨hA,hB,hVA,hVB⟩ := tensor_basis_future_limits h k hh
    have hAmp := (hA.const_mul a).add (hB.const_mul b)
    have hVel := (hVA.const_mul a).add (hVB.const_mul b)
    refine ⟨a,?_,?_⟩
    · have hAmp' : Tendsto (fun t => a*tensorAmplitudeA (tensorPhase h k t)+
          b*tensorAmplitudeB (tensorPhase h k t)) atTop (𝓝 a) := by
        simpa only [mul_one,mul_zero,add_zero] using hAmp
      apply hAmp'.congr'
      filter_upwards [eventually_ge_atTop t₀] with t ht
      exact (hF t ht).1.symm
    · have hVel' : Tendsto (fun t => a*tensorVelocityA h (tensorPhase h k t)+
          b*tensorVelocityB h (tensorPhase h k t)) atTop (𝓝 0) := by
        simpa only [mul_zero,add_zero] using hVel
      apply hVel'.congr'
      filter_upwards [eventually_ge_atTop t₀] with t ht
      exact (hF t ht).2.symm

noncomputable def metricTraceResidual (M V : ℝ) (F D S J : ℝ→ℝ) (r boxR gradientSq : ℝ) : ℝ :=
  3*S r*boxR+3*J r*gradientSq+r*D r-2*F r+4*V/M^2

set_option maxHeartbeats 1000000 in
private theorem affine_direction_derivative (F : ℝ→ℝ) (r u D : ℝ) (h : HasDerivAt F D r) :
    HasDerivAt (fun e : ℝ => F (r+u*e)) (D*u) 0 := by
  have hi : HasDerivAt (fun e : ℝ => e) 1 0 := hasDerivAt_id 0
  have hLine : HasDerivAt (fun e : ℝ => u*e) u 0 := by
    simpa only [mul_one] using hi.const_mul u
  have hAff : HasDerivAt (fun e : ℝ => r+u*e) u 0 := by
    have hSum := (hasDerivAt_const (0:ℝ) r).add hLine
    rw [zero_add] at hSum
    exact hSum
  have hZero : r+u*(0:ℝ)=r := by rw [mul_zero,add_zero]
  have hD : HasDerivAt F D (r+u*0) := by
    rw [hZero]
    exact h
  have hResult : HasDerivAt (F ∘ fun e : ℝ => r+u*e) (D*u) 0 := hD.comp 0 hAff
  exact hResult

set_option maxHeartbeats 1000000 in
theorem exact_constant_curvature_trace_linearization (M V r u b g j : ℝ) (F D S J : ℝ→ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D (S r) r)
    (hS : HasDerivAt S (J r) r) (hJ : HasDerivAt J j r) :
    HasDerivAt (fun e : ℝ => metricTraceResidual M V F D S J (r+u*e) (b*e) (g*e^2))
      (3*S r*b-scalaronNumerator (D r) (S r) r*u) 0 := by
  have hi : HasDerivAt (fun e : ℝ => e) 1 0 := hasDerivAt_id 0
  have hR : HasDerivAt (fun e : ℝ => r+u*e) u 0 := by
    have hz := affine_direction_derivative (fun e : ℝ => e) r u 1 (hasDerivAt_id r)
    simpa only [one_mul] using hz
  have hBox : HasDerivAt (fun e : ℝ => b*e) b 0 := by
    simpa only [mul_one] using hi.const_mul b
  have hGradient : HasDerivAt (fun e : ℝ => g*e^2) 0 0 := by
    simpa using (hi.pow 2).const_mul g
  have hA : HasDerivAt (fun e : ℝ => S (r+u*e)*(b*e)) (S r*b) 0 := by
    convert (affine_direction_derivative S r u (J r) hS).mul hBox using 1
    simp
  have hB : HasDerivAt (fun e : ℝ => J (r+u*e)*(g*e^2)) 0 0 := by
    convert (affine_direction_derivative J r u j hJ).mul hGradient using 1
    simp
  have hC : HasDerivAt (fun e : ℝ => (r+u*e)*D (r+u*e)) (u*D r+r*S r*u) 0 := by
    convert hR.mul (affine_direction_derivative D r u (S r) hD) using 1
    simp [mul_assoc]
  have hDTerm := (affine_direction_derivative F r u (D r) hF).const_mul 2
  have hTotal := ((((hA.const_mul 3).add (hB.const_mul 3)).add hC).sub hDTerm).add_const (4*V/M^2)
  convert hTotal using 1
  · funext e
    simp only [metricTraceResidual,Pi.add_apply,Pi.sub_apply]
    ring
  · unfold scalaronNumerator
    ring

theorem trace_linear_mode_equivalence (D S r h k t x v a : ℝ) (hS : S≠0) :
    3*S*(-a-3*h*v-physicalMomentumSquared h k t*x)-scalaronNumerator D S r*x=0 ↔
      a+3*h*v+(scalaronJordanMass D S r+physicalMomentumSquared h k t)*x=0 := by
  have hFactor :
      3*S*(-a-3*h*v-physicalMomentumSquared h k t*x)-scalaronNumerator D S r*x =
      (-3*S)*(a+3*h*v+(scalaronJordanMass D S r+physicalMomentumSquared h k t)*x) := by
    unfold scalaronJordanMass
    field_simp [hS]
    ring
  have hCoeff : -3*S≠0 := mul_ne_zero (by norm_num) hS
  rw [hFactor,mul_eq_zero,or_iff_right hCoeff]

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
  let r : ℝ := 12*h^2
  have hr : 0<r := by unfold r; positivity
  obtain ⟨r₀,⟨hr₀,hZero⟩,_⟩ := hs_positive_de_sitter_unique M c k hM hc hk
  have hRoot := (hs_zero_vacuum_branch_equation M c k r₀ hM hk hr₀).1 hZero
  have hNonnegative : 0≤stationaryVacuum M (hsAction c k) (hsFirst c k) r :=
    (show stationaryVacuum M (hsAction c k) (hsFirst c k) r=V from hStationary).symm ▸ hV
  have hOrder := hs_positive_vacuum_requires_upper_branch M c k r₀ r hM hc hk hr₀ hr hRoot hNonnegative
  obtain ⟨hTensor,hS,hQ,_⟩ := hs_all_rates_above_stationary_have_positive_coefficients c k r₀ r hk hr₀ hOrder hRoot
  let m := scalaronJordanMass (hsFirst c k r) (hsSecond c k r) r
  have hMass : 0<m := (scalaron_mass_sign _ _ _ hS).2 hQ
  obtain ⟨C,rate,hC,hRate,hEnergy⟩ := linear_modes_decay_uniformly_in_wave_number h m hh hMass
  refine ⟨hTensor,C,rate,hC,hRate,?_⟩
  intro wave t₀ X U A hX hU hTrace
  apply hEnergy wave t₀ X U A hX hU
  intro t ht
  exact (trace_linear_mode_equivalence (hsFirst c k r) (hsSecond c k r) r h wave t
    (X t) (U t) (A t) hS.ne').1 (hTrace t ht)

noncomputable def tensorDampingFactor (F h t : ℝ) : ℝ := Real.sqrt F*Real.exp (h*t)

theorem constant_curvature_tensor_friction (F h t : ℝ) (hF : 0<F) :
    3*deriv (tensorDampingFactor F h) t/tensorDampingFactor F h t=3*h := by
  have hR := (hasDerivAt_id t).const_mul h
  have hD : HasDerivAt (tensorDampingFactor F h) (h*tensorDampingFactor F h t) t := by
    convert hR.exp.const_mul (Real.sqrt F) using 1
    · rfl
    · simp only [tensorDampingFactor,id_eq,mul_one]
      ring
  rw [hD.deriv]
  have hp : 0<tensorDampingFactor F h t := by unfold tensorDampingFactor; positivity
  field_simp [hp.ne']

end ImaginedCosmos.Census.MetricFR
