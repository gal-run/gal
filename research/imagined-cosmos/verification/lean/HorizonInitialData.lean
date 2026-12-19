import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic

/-! Exact solution for c = 6 with a standard radiation bang, dust and zero
bare vacuum. s is minus the logarithm of the remaining conformal-time fraction.
V and F are the radiation and dust coefficients in the radius equation. -/
namespace HorizonInitialData
open Filter Topology
noncomputable section

def decay (s : ℝ) := Real.exp (-3*s)
def radius (V F s : ℝ) :=
  V/3+F/9 - (V/3+F/9)*decay s - F/3*(s*decay s)
def speed (V F s : ℝ) := (V+F*s)*decay s
def lateRadius (M S L : ℝ) := S*L^2/3+M*L^3/18

theorem decay_deriv (s : ℝ) : HasDerivAt decay (-3*decay s) s := by
  have h := ((hasDerivAt_id s).const_mul (-3)).exp
  convert h using 1
  · rfl
  · change -3 * Real.exp (-3*s) = Real.exp (-3*s)*(-3*1)
    ring

theorem radius_deriv (V F s : ℝ) : HasDerivAt (radius V F) (speed V F s) s := by
  have h := (((hasDerivAt_const s (V/3+F/9)).sub
    ((decay_deriv s).const_mul (V/3+F/9))).sub
    (((hasDerivAt_id s).mul (decay_deriv s)).const_mul (F/3)))
  convert h using 1
  · rfl
  · unfold speed; simp only [id_eq]; ring

theorem speed_deriv (V F s : ℝ) :
    HasDerivAt (speed V F) (F*decay s-3*speed V F s) s := by
  have h := ((((hasDerivAt_id s).const_mul F).const_add V).mul (decay_deriv s))
  convert h using 1
  · rfl
  · unfold speed; simp only [id_eq]; ring

theorem initial_conditions (V F : ℝ) : radius V F 0=0 ∧ speed V F 0=V := by
  simp [radius,speed,decay]

theorem speed_positive (V F s : ℝ) (hv : 0<V) (hf : 0 ≤ F) (hs : 0 ≤ s) :
    0<speed V F s := by
  unfold speed decay
  exact mul_pos (add_pos_of_pos_of_nonneg hv (mul_nonneg hf hs)) (Real.exp_pos _)

theorem radius_limit (V F : ℝ) : Tendsto (radius V F) atTop (𝓝 (V/3+F/9)) := by
  have e : Tendsto decay atTop (𝓝 0) := by
    change Tendsto (fun x : ℝ => Real.exp (-3*x)) atTop (𝓝 0)
    simpa only [Real.rpow_zero, one_mul] using (tendsto_rpow_mul_exp_neg_mul_atTop_nhds_zero 0 3 (by norm_num))
  have se : Tendsto (fun s : ℝ => s*decay s) atTop (𝓝 0) := by
    simpa [decay] using (tendsto_rpow_mul_exp_neg_mul_atTop_nhds_zero 1 3 (by norm_num))
  have h := ((tendsto_const_nhds (x := V/3+F/9)).sub (e.const_mul (V/3+F/9))).sub (se.const_mul (F/3))
  change Tendsto (fun s : ℝ => V/3+F/9 - (V/3+F/9)*decay s - F/3*(s*decay s)) atTop _
  simpa using h

theorem late_radius_from_bang (M S L : ℝ) :
    Tendsto (radius (S*L^2) (M*L^3/2)) atTop (𝓝 (lateRadius M S L)) := by
  convert radius_limit (S*L^2) (M*L^3/2) using 1
  unfold lateRadius
  congr 1
  ring

theorem horizon_length_order (M S A B : ℝ)
    (hm : 0<M) (hs : 0≤S) (ha : 0<A) (hab : A<B) :
    lateRadius M S A < lateRadius M S B := by
  have hb : 0<B := lt_trans ha hab
  have hsquare : A^2<B^2 := by nlinarith [mul_pos (sub_pos.mpr hab) (show 0<A+B by linarith)]
  have hcube : A^3<B^3 := by
    nlinarith [mul_pos (sub_pos.mpr hab) (show 0<B^2+A*B+A^2 by positivity)]
  unfold lateRadius
  nlinarith [mul_nonneg hs (sub_nonneg.mpr hsquare.le),mul_pos hm (sub_pos.mpr hcube)]

theorem two_distinct_acceleration_scales (M S : ℝ) (hm : 0<M) (hs : 0≤S) :
    1/lateRadius M S 2 < 1/lateRadius M S 1 := by
  have h := horizon_length_order M S 1 2 hm hs (by norm_num) (by norm_num)
  have hp : 0<lateRadius M S 1 := by unfold lateRadius;positivity
  exact one_div_lt_one_div_of_lt hp h

theorem early_measurement_identifies_length (κ A B K : ℝ) (hk : 0<κ)
    (ha : 0<A) (hb : 0<B) (h₁ : K*A^2=κ) (h₂ : K*B^2=κ) : A=B := by
  have kpos : 0<K := by by_contra! h; nlinarith [mul_nonpos_of_nonpos_of_nonneg h (sq_nonneg A)]
  have sq : A^2=B^2 := mul_left_cancel₀ kpos.ne' (h₁.trans h₂.symm)
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp sq with h | h
  · exact h
  · linarith


/-- The remaining conformal length is an initial datum. The late physical radius
achieves each positive target exactly once when matter and radiation are fixed. -/
theorem unique_span_for_radius (M S R : ℝ) (hm : 0 < M) (hs : 0 ≤ S) (hr : 0 < R) :
    ∃! L : ℝ, 0 < L ∧ lateRadius M S L = R := by
  let B : ℝ := 1 + 18 * R / M
  have hb : 1 ≤ B := by
    dsimp [B]
    linarith [div_nonneg (show 0 ≤ 18 * R by positivity) hm.le]
  have hbpos : 0 < B := by linarith
  have hlinear : M * B = M + 18 * R := by
    dsimp [B]
    field_simp
  have hcube : B ≤ B ^ 3 := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hb) (show 0 ≤ B * (B + 1) by positivity)]
  have hhi : R ≤ lateRadius M S B := by
    unfold lateRadius
    nlinarith [mul_nonneg hm.le (sub_nonneg.mpr hcube), mul_nonneg hs (sq_nonneg B)]
  have hcont : Continuous (lateRadius M S) := by unfold lateRadius; fun_prop
  have hzero : lateRadius M S 0 = 0 := by simp [lateRadius]
  have target : R ∈ Set.Icc (lateRadius M S 0) (lateRadius M S B) := ⟨by linarith, hhi⟩
  obtain ⟨L, hL, he⟩ := intermediate_value_Icc hbpos.le hcont.continuousOn target
  have hpos : 0 < L := by
    rcases lt_or_eq_of_le hL.1 with hp | heq
    · exact hp
    · subst L
      linarith
  refine ⟨L, ⟨hpos, he⟩, ?_⟩
  rintro L' ⟨hp, he'⟩
  rcases lt_trichotomy L' L with hlt | heq | hgt
  · have order := horizon_length_order M S L' L hm hs hp hlt
    linarith
  · exact heq
  · have order := horizon_length_order M S L L' hm hs hpos hgt
    linarith

theorem speed_tends_to_zero (V F : ℝ) : Tendsto (speed V F) atTop (𝓝 0) := by
  have e : Tendsto decay atTop (𝓝 0) := by
    change Tendsto (fun x : ℝ => Real.exp (-3*x)) atTop (𝓝 0)
    simpa only [Real.rpow_zero, one_mul] using
      (tendsto_rpow_mul_exp_neg_mul_atTop_nhds_zero 0 3 (by norm_num))
  have se : Tendsto (fun s : ℝ => s * decay s) atTop (𝓝 0) := by
    simpa [decay] using (tendsto_rpow_mul_exp_neg_mul_atTop_nhds_zero 1 3 (by norm_num))
  have h := (e.const_mul V).add (se.const_mul F)
  change Tendsto (fun s : ℝ => (V + F*s) * decay s) atTop (𝓝 0)
  simpa only [add_mul, mul_assoc, mul_zero, add_zero] using h

/-- H = (R + dR/ds)/R², the Hubble rate in the exact solution. -/
def hubbleRate (M S L s : ℝ) :=
  (radius (S * L^2) (M * L^3 / 2) s + speed (S * L^2) (M * L^3 / 2) s) /
    (radius (S * L^2) (M * L^3 / 2) s)^2

theorem hubble_rate_limit (M S L : ℝ) (hm : 0 < M) (hs : 0 ≤ S) (hL : 0 < L) :
    Tendsto (hubbleRate M S L) atTop (𝓝 (1 / lateRadius M S L)) := by
  have hr := late_radius_from_bang M S L
  have hv := speed_tends_to_zero (S * L^2) (M * L^3 / 2)
  have hp : 0 < lateRadius M S L := by unfold lateRadius; positivity
  have h := (hr.add hv).div (hr.pow 2) (pow_ne_zero 2 hp.ne')
  have cancel : (lateRadius M S L + 0) / (lateRadius M S L)^2 = 1 / lateRadius M S L := by
    field_simp [hp.ne']
    ring
  rw [cancel] at h
  exact h

/-- Quantification over the asymptotic rate of the actual expansion history.
No target rate or late radius is imposed as an equation of motion. -/
theorem unique_span_for_expansion_history (M S H : ℝ) (hm : 0 < M) (hs : 0 ≤ S)
    (hH : 0 < H) :
    ∃! L : ℝ, 0 < L ∧ Tendsto (hubbleRate M S L) atTop (𝓝 H) := by
  obtain ⟨L, ⟨hp, he⟩, unique⟩ :=
    unique_span_for_radius M S (1 / H) hm hs (one_div_pos.mpr hH)
  refine ⟨L, ⟨hp, ?_⟩, ?_⟩
  · simpa only [he, one_div_one_div] using hubble_rate_limit M S L hm hs hp
  · rintro L' ⟨hp', hlim⟩
    have he' := tendsto_nhds_unique (hubble_rate_limit M S L' hm hs hp') hlim
    apply unique L'
    refine ⟨hp', ?_⟩
    simpa only [one_div_one_div] using congrArg (fun x : ℝ => 1/x) he'

/-- A future-directed radial photon advances by R/a in the parameter s, because
dt/ds = R and a = R exp(s)/L. The equality applies wherever R is positive. -/
theorem comoving_null_speed (R L s : ℝ) (hR : 0 < R) (hL : 0 < L) :
    R / (R * Real.exp s / L) = L * Real.exp (-s) := by
  rw [Real.exp_neg]
  field_simp [hR.ne', hL.ne']

def comovingTravel (L start finish : ℝ) :=
  L * (Real.exp (-start) - Real.exp (-finish))

theorem comoving_travel_derivative (L start s : ℝ) :
    HasDerivAt (comovingTravel L start) (L * Real.exp (-s)) s := by
  have h := ((hasDerivAt_const s (Real.exp (-start))).sub (hasDerivAt_neg s).exp).const_mul L
  convert h using 1
  · rfl
  · ring

/-- For a light signal sent out at start, the limiting comoving range itself
is never reached at a finite future parameter. Distances are radial and c=1. -/
theorem light_arrives_iff_inside_horizon (L start D : ℝ) (hL : 0 < L) (hD : 0 ≤ D) :
    (∃ finish : ℝ, start ≤ finish ∧ comovingTravel L start finish = D) ↔
      D < L * Real.exp (-start) := by
  constructor
  · rintro ⟨finish, _, he⟩
    unfold comovingTravel at he
    nlinarith [mul_pos hL (Real.exp_pos (-finish))]
  · intro h
    let x := Real.exp (-start) - D / L
    have hx : 0 < x := by
      dsimp [x]
      apply sub_pos.mpr
      exact (div_lt_iff₀ hL).mpr (by simpa only [mul_comm] using h)
    have hle : x ≤ Real.exp (-start) := by
      dsimp [x]
      linarith [div_nonneg hD hL.le]
    have hlog : Real.log x ≤ -start := by
      simpa only [Real.log_exp] using Real.log_le_log hx hle
    refine ⟨-Real.log x, by linarith, ?_⟩
    unfold comovingTravel
    rw [neg_neg, Real.exp_log hx]
    dsimp [x]
    field_simp
    ring

end
end HorizonInitialData

#print axioms HorizonInitialData.decay_deriv
#print axioms HorizonInitialData.radius_deriv
#print axioms HorizonInitialData.speed_deriv
#print axioms HorizonInitialData.initial_conditions
#print axioms HorizonInitialData.speed_positive
#print axioms HorizonInitialData.radius_limit
#print axioms HorizonInitialData.late_radius_from_bang
#print axioms HorizonInitialData.horizon_length_order
#print axioms HorizonInitialData.two_distinct_acceleration_scales
#print axioms HorizonInitialData.early_measurement_identifies_length
#print axioms HorizonInitialData.unique_span_for_radius
#print axioms HorizonInitialData.speed_tends_to_zero
#print axioms HorizonInitialData.hubble_rate_limit
#print axioms HorizonInitialData.unique_span_for_expansion_history
#print axioms HorizonInitialData.comoving_null_speed
#print axioms HorizonInitialData.comoving_travel_derivative
#print axioms HorizonInitialData.light_arrives_iff_inside_horizon
