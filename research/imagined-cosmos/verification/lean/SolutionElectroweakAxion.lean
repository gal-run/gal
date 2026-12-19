import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.ElectroweakAxion

open Set
open scoped BigOperators

noncomputable def amplitude (c ε m M u : ℝ) : ℝ :=
  c * ε^10 * m^3 * M * Real.exp (-2 * Real.pi * u)

noncomputable def amplitudeWithThresholds {ι : Type*} (indices : Finset ι)
    (r q z : ι → ℝ) (c ε m M u : ℝ) : ℝ :=
  amplitude c ε m M (u + (∑ i ∈ indices, q i * Real.log (r i)) / (2 * Real.pi)) *
    ∏ i ∈ indices, (r i) ^ (z i)

noncomputable def potential (B A f φ : ℝ) : ℝ :=
  B + A * (1 - Real.cos (φ / f))

noncomputable def growingExponent (H μ : ℝ) : ℝ :=
  (Real.sqrt (9 * H^2 + 4 * μ) - 3 * H) / 2

theorem threshold_residual {ι : Type*} (indices : Finset ι) (r q z : ι → ℝ)
    (c ε m M u : ℝ) (hr : ∀ i ∈ indices, 0 < r i) :
    amplitudeWithThresholds indices r q z c ε m M u =
      amplitude c ε m M u * Real.exp (∑ i ∈ indices, (z i - q i) * Real.log (r i)) := by
  have hprod : (∏ i ∈ indices, (r i) ^ z i) =
      Real.exp (∑ i ∈ indices, z i * Real.log (r i)) := by
    classical
    rw [Real.exp_sum]
    apply Finset.prod_congr rfl
    intro i hi
    rw [Real.rpow_def_of_pos (hr i hi), mul_comm (Real.log (r i))]
  let D := ∑ i ∈ indices, q i * Real.log (r i)
  let Q := ∑ i ∈ indices, z i * Real.log (r i)
  have hD : -2 * Real.pi * (u + D / (2 * Real.pi)) = -2 * Real.pi * u - D := by
    field_simp [Real.pi_ne_zero]
    ring
  have hres : (∑ i ∈ indices, (z i - q i) * Real.log (r i)) = Q - D := by
    simp only [sub_mul,Finset.sum_sub_distrib,Q,D]
  rw [amplitudeWithThresholds,hprod,hres]
  change amplitude c ε m M (u+D/(2*Real.pi))*Real.exp Q =
    amplitude c ε m M u*Real.exp (Q-D)
  unfold amplitude
  rw [hD,sub_eq_add_neg (-2 * Real.pi * u) D,Real.exp_add]
  rw [show Q-D = -D+Q by ring,Real.exp_add]
  ring

theorem matched_thresholds_cancel {ι : Type*} (indices : Finset ι) (r q : ι → ℝ)
    (c ε m M u : ℝ) (hr : ∀ i ∈ indices, 0 < r i) :
    amplitudeWithThresholds indices r q q c ε m M u = amplitude c ε m M u := by
  rw [threshold_residual indices r q q c ε m M u hr]
  simp

theorem threshold_residual_bound {ι : Type*} (indices : Finset ι) (r q z : ι → ℝ)
    (η : ℝ) (hη : ∀ i ∈ indices, |z i - q i| ≤ η) :
    |∑ i ∈ indices, (z i-q i) * Real.log (r i)| ≤
      η * ∑ i ∈ indices, |Real.log (r i)| := by
  calc
    _ ≤ ∑ i ∈ indices, |(z i-q i) * Real.log (r i)| :=
      Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i ∈ indices, η * |Real.log (r i)| := by
      apply Finset.sum_le_sum
      intro i hi
      rw [abs_mul]
      exact mul_le_mul_of_nonneg_right (hη i hi) (abs_nonneg _)
    _ = _ := (Finset.mul_sum ..).symm

theorem amplitude_log_sensitivity (c₁ ε₁ m₁ M₁ u₁ c₂ ε₂ m₂ M₂ u₂ : ℝ)
    (hc₁ : 0 < c₁) (hε₁ : 0 < ε₁) (hm₁ : 0 < m₁) (hM₁ : 0 < M₁)
    (hc₂ : 0 < c₂) (hε₂ : 0 < ε₂) (hm₂ : 0 < m₂) (hM₂ : 0 < M₂) :
    Real.log (amplitude c₂ ε₂ m₂ M₂ u₂ / amplitude c₁ ε₁ m₁ M₁ u₁) =
      Real.log (c₂/c₁) + 10*Real.log (ε₂/ε₁) + 3*Real.log (m₂/m₁) +
        Real.log (M₂/M₁) - 2*Real.pi*(u₂-u₁) := by
  have hlog (c ε m M u : ℝ) (hc : 0 < c) (hε : 0 < ε) (hm : 0 < m) (hM : 0 < M) :
      Real.log (amplitude c ε m M u) =
        Real.log c + 10*Real.log ε + 3*Real.log m + Real.log M - 2*Real.pi*u := by
    unfold amplitude
    rw [Real.log_mul (by positivity) (Real.exp_pos _).ne', Real.log_exp,
      Real.log_mul (by positivity) hM.ne', Real.log_mul (by positivity) (by positivity),
      Real.log_mul hc.ne' (by positivity), Real.log_pow, Real.log_pow]
    push_cast
    ring
  rw [Real.log_div (by unfold amplitude; positivity) (by unfold amplitude; positivity),
    hlog c₂ ε₂ m₂ M₂ u₂ hc₂ hε₂ hm₂ hM₂,hlog c₁ ε₁ m₁ M₁ u₁ hc₁ hε₁ hm₁ hM₁,
    Real.log_div hc₂.ne' hc₁.ne',Real.log_div hε₂.ne' hε₁.ne',
    Real.log_div hm₂.ne' hm₁.ne',Real.log_div hM₂.ne' hM₁.ne']
  ring

theorem matching_coefficient_unique (ε m M u f φ target : ℝ)
    (hε : 0 < ε) (hm : 0 < m) (hM : 0 < M) (hφ : 0 < 1 - Real.cos (φ/f))
    (htarget : 0 < target) : ∃! c : ℝ, 0 < c ∧ potential 0 (amplitude c ε m M u) f φ = target := by
  let D := amplitude 1 ε m M u * (1 - Real.cos (φ/f))
  have hD : 0 < D := by unfold D amplitude; positivity
  have hpot (c : ℝ) : potential 0 (amplitude c ε m M u) f φ = c*D := by
    unfold potential D amplitude
    ring
  refine ⟨target/D, ⟨div_pos htarget hD,?_⟩, ?_⟩
  · rw [hpot,div_mul_cancel₀ _ hD.ne']
  · intro c hc
    rw [hpot] at hc
    exact (eq_div_iff hD.ne').2 hc.2

theorem cosine_phase_range (B A f target : ℝ) (hA : 0 < A) (hf : 0 < f) :
    (∃ φ ∈ Icc 0 (Real.pi*f), potential B A f φ = target) ↔ B≤target ∧ target≤B+2*A := by
  constructor
  · rintro ⟨φ,_,rfl⟩
    have hLo := Real.neg_one_le_cos (φ/f)
    have hHi := Real.cos_le_one (φ/f)
    have hProductLo := mul_nonneg hA.le (sub_nonneg.mpr hHi)
    have hProductHi := mul_le_mul_of_nonneg_left (show 1 - Real.cos (φ/f) ≤ 2 by linarith only [hLo]) hA.le
    unfold potential
    constructor <;> linarith only [hProductLo,hProductHi]
  · rintro ⟨hlo,hhi⟩
    let x := 1-(target-B)/A
    have hxLo : -1 ≤ x := by
      have h : (target-B)/A ≤ 2 := (div_le_iff₀ hA).2 (by linarith only [hhi])
      dsimp [x]
      linarith only [h]
    have hxHi : x ≤ 1 := sub_le_self _ (div_nonneg (sub_nonneg.mpr hlo) hA.le)
    refine ⟨Real.arccos x*f,⟨mul_nonneg (Real.arccos_nonneg _) hf.le,
        mul_le_mul_of_nonneg_right (Real.arccos_le_pi _) hf.le⟩,?_⟩
    unfold potential
    rw [mul_div_cancel_right₀ _ hf.ne',Real.cos_arccos hxLo hxHi]
    dsimp [x]
    field_simp [hA.ne']
    ring

theorem potential_derivatives (B A f φ : ℝ) (hf : f ≠ 0) :
    HasDerivAt (potential B A f) (A/f*Real.sin (φ/f)) φ ∧
    HasDerivAt (deriv (potential B A f)) (A/f^2*Real.cos (φ/f)) φ := by
  have h₁ (x : ℝ) : HasDerivAt (potential B A f) (A/f*Real.sin (x/f)) x := by
    have h := (hasDerivAt_id x).div_const f
    convert (((hasDerivAt_const x (1:ℝ)).sub ((Real.hasDerivAt_cos (x/f)).comp x h)).const_mul A).const_add B using 1
    · rfl
    · ring
  refine ⟨h₁ φ,?_⟩
  have hDerivative : deriv (potential B A f) = fun x => A/f*Real.sin (x/f) := by
    funext x
    exact (h₁ x).deriv
  rw [hDerivative]
  have h := (hasDerivAt_id φ).div_const f
  convert ((Real.hasDerivAt_sin (φ/f)).comp φ h).const_mul (A/f) using 1 <;>
    first | rfl | field_simp [hf]

theorem stationary_nonnegative_curvature_density (B A f φ : ℝ) (hA : 0 < A) (hf : 0 < f)
    (hStationary : deriv (potential B A f) φ = 0)
    (hCurvature : 0 ≤ deriv (deriv (potential B A f)) φ) :
    potential B A f φ = B ∧ deriv (deriv (potential B A f)) φ = A/f^2 := by
  obtain ⟨hFirst, hSecond⟩ := potential_derivatives B A f φ hf.ne'
  rw [hFirst.deriv] at hStationary
  rw [hSecond.deriv] at hCurvature ⊢
  have hSin : Real.sin (φ/f) = 0 := (mul_eq_zero.mp hStationary).resolve_left (div_pos hA hf).ne'
  have hCosNonnegative : 0 ≤ Real.cos (φ/f) :=
    nonneg_of_mul_nonneg_right hCurvature (by positivity : 0 < A/f^2)
  have hNorm := Real.sin_sq_add_cos_sq (φ/f)
  rw [hSin,zero_pow (by decide : 2 ≠ 0),zero_add] at hNorm
  have hProduct : (Real.cos (φ/f)-1)*(Real.cos (φ/f)+1)=0 := by
    nlinarith only [hNorm]
  have hCos : Real.cos (φ/f) = 1 := sub_eq_zero.mp
    ((mul_eq_zero.mp hProduct).resolve_right (by positivity))
  exact ⟨by simp [potential,hCos],by simp [hCos]⟩

theorem additive_vacuum_response (B Δ A f φ : ℝ) (hf : f ≠ 0) :
    potential (B+Δ) A f φ = potential B A f φ + Δ ∧
    deriv (potential (B+Δ) A f) φ = deriv (potential B A f) φ ∧
    deriv (deriv (potential (B+Δ) A f)) φ = deriv (deriv (potential B A f)) φ := by
  obtain ⟨hFirst, hSecond⟩ := potential_derivatives B A f φ hf
  obtain ⟨hShiftFirst, hShiftSecond⟩ := potential_derivatives (B+Δ) A f φ hf
  exact ⟨by unfold potential; ring, hShiftFirst.deriv.trans hFirst.deriv.symm,
    hShiftSecond.deriv.trans hSecond.deriv.symm⟩

theorem friedmann_vacuum_response (B Δ A f φ M H Hshift : ℝ) (hf : f ≠ 0)
    (hInitial : 3*M^2*H^2 = potential B A f φ)
    (hShifted : 3*M^2*Hshift^2 = potential (B+Δ) A f φ) :
    3*M^2*(Hshift^2-H^2) = Δ := by
  rw [(additive_vacuum_response B Δ A f φ hf).1, ← hInitial] at hShifted
  linarith only [hShifted]

theorem hilltop_stationarity_and_curvature (B A f : ℝ) (hf : f ≠ 0) :
    potential B A f (Real.pi*f) = B+2*A ∧
    deriv (potential B A f) (Real.pi*f) = 0 ∧
    deriv (deriv (potential B A f)) (Real.pi*f) = -(A/f^2) := by
  obtain ⟨hFirst, hSecond⟩ := potential_derivatives B A f (Real.pi*f) hf
  rw [hFirst.deriv,hSecond.deriv]
  unfold potential
  rw [mul_div_cancel_right₀ _ hf,Real.cos_pi,Real.sin_pi,mul_zero]
  constructor
  · ring
  · exact ⟨rfl,by ring⟩

theorem growing_exponent_positive_root (H μ : ℝ) (hH : 0 ≤ H) (hμ : 0 < μ) :
    0 < growingExponent H μ ∧
    (growingExponent H μ)^2 + 3*H*growingExponent H μ = μ := by
  let D := 9*H^2+4*μ
  have hD : 0 ≤ D := by dsimp [D]; positivity
  have hSquare := Real.sq_sqrt hD
  have hS : 3*H < Real.sqrt D := by
    apply (Real.lt_sqrt (by positivity : 0 ≤ 3*H)).mpr
    dsimp [D]
    nlinarith only [hμ]
  change 0 < (Real.sqrt D-3*H)/2 ∧ ((Real.sqrt D-3*H)/2)^2 + 3*H*((Real.sqrt D-3*H)/2) = μ
  constructor
  · exact div_pos (sub_pos.mpr hS) (by norm_num)
  · dsimp [D] at hSquare ⊢
    nlinarith only [hSquare]

theorem hilltop_growing_mode (H A f : ℝ) (hH : 0 ≤ H) (hA : 0 < A) (hf : 0 < f) :
    let rate := growingExponent H (A/f^2)
    let δ := fun t : ℝ => Real.exp (rate*t)
    0 < rate ∧ ∀ t, deriv (deriv δ) t + 3*H*deriv δ t = A/f^2*δ t := by
  dsimp only
  let r := growingExponent H (A/f^2)
  obtain ⟨hR,hRoot⟩ := growing_exponent_positive_root H (A/f^2) hH (by positivity)
  refine ⟨hR,?_⟩
  have hFirst (t : ℝ) : HasDerivAt (fun x => Real.exp (r*x)) (r*Real.exp (r*t)) t := by
    convert (Real.hasDerivAt_exp (r*t)).comp t ((hasDerivAt_id t).const_mul r) using 1
    · rfl
    · rw [mul_one,mul_comm]
  have hDeriv : deriv (fun x => Real.exp (r*x)) = fun t => r*Real.exp (r*t) := by
    funext t
    exact (hFirst t).deriv
  intro t
  have hD₂ := ((hFirst t).const_mul r).deriv
  change deriv (deriv (fun x => Real.exp (r*x))) t + 3*H*deriv (fun x => Real.exp (r*x)) t = _
  rw [hDeriv,hD₂]
  change r^2 + 3*H*r = A/f^2 at hRoot
  calc
    _ = (r^2+3*H*r)*Real.exp (r*t) := by ring
    _ = _ := by rw [hRoot]

theorem stable_stationary_de_sitter_requires_positive_offset (B A f M : ℝ)
    (hA : 0 < A) (hf : 0 < f) (hM : 0 < M) :
    (∃ φ H : ℝ, 0 < H ∧ deriv (potential B A f) φ = 0 ∧
      0 ≤ deriv (deriv (potential B A f)) φ ∧ 3*M^2*H^2 = potential B A f φ) ↔ 0 < B := by
  constructor
  · rintro ⟨φ,H,hH,hStationary,hCurvature,hFriedmann⟩
    rw [(stationary_nonnegative_curvature_density B A f φ hA hf hStationary hCurvature).1] at hFriedmann
    rw [← hFriedmann]
    positivity
  · intro hB
    let F := B/(3*M^2)
    have hF : 0 < F := by unfold F; positivity
    refine ⟨0,Real.sqrt F,Real.sqrt_pos.2 hF,?_,?_,?_⟩
    · rw [(potential_derivatives B A f 0 hf.ne').1.deriv]
      simp
    · rw [(potential_derivatives B A f 0 hf.ne').2.deriv]
      simp only [zero_div,Real.cos_zero,mul_one]
      positivity
    · rw [Real.sq_sqrt hF.le]
      simp only [potential,zero_div,Real.cos_zero,sub_self,mul_zero,add_zero]
      unfold F
      field_simp [hM.ne']

theorem zero_offset_hilltop_growth_ratio (H A f M : ℝ) (hH : 0 < H) (hf : 0 < f)
    (hFriedmann : 3*M^2*H^2 = 2*A) :
    growingExponent H (A/f^2)/H = (Real.sqrt (9+6*(M/f)^2)-3)/2 := by
  have hArg : 9*H^2 + 4*(A/f^2) = H^2*(9+6*(M/f)^2) := by
    field_simp [hf.ne']
    nlinarith only [hFriedmann]
  unfold growingExponent
  rw [hArg,Real.sqrt_mul (sq_nonneg H),Real.sqrt_sq_eq_abs,abs_of_pos hH]
  field_simp [hH.ne']

theorem hilltop_growth_under_decay_constant_bound (H A f M S : ℝ)
    (hH : 0 < H) (hf : 0 < f) (hS : 0 ≤ S) (hfS : f*S ≤ M)
    (hFriedmann : 3*M^2*H^2 = 2*A) :
    (Real.sqrt (9+6*S^2)-3)/2 ≤ growingExponent H (A/f^2)/H := by
  rw [zero_offset_hilltop_growth_ratio H A f M hH hf hFriedmann]
  have hOrder : S ≤ M/f := (le_div_iff₀ hf).2 (by simpa [mul_comm] using hfS)
  have hSq := pow_le_pow_left₀ hS hOrder 2
  have hRoot : Real.sqrt (9+6*S^2) ≤ Real.sqrt (9+6*(M/f)^2) := by
    apply Real.sqrt_le_sqrt
    linarith only [hSq]
  linarith only [hRoot]

theorem growing_mode_initial_displacement (δ₀ R t rate : ℝ)
    (hWindow : |δ₀ * Real.exp (rate*t)| ≤ R) :
    |δ₀| ≤ R * Real.exp (-(rate*t)) := by
  rw [abs_mul,abs_of_pos (Real.exp_pos _)] at hWindow
  have h := mul_le_mul_of_nonneg_right hWindow (Real.exp_pos (-(rate*t))).le
  rwa [mul_assoc, ← Real.exp_add, add_neg_cancel, Real.exp_zero, mul_one] at h

end ImaginedCosmos.Census.ElectroweakAxion
