import Mathlib

namespace RollingVacuum
noncomputable section

/-- All lengths are positive and compared multiplicatively, in common units. -/
theorem closer_to_outer {l x h : ℝ} (hl : 0 < l) (hx : 0 < x) :
    h / x < x / l ↔ h*l < x^2 := by
  rw [div_lt_div_iff₀ hx hl]
  ring_nf

theorem midpoint (l h : ℝ) (hl : 0 ≤ l) (hh : 0 ≤ h) :
    Real.sqrt (l*h)^2 = l*h := Real.sq_sqrt (mul_nonneg hl hh)

theorem midpoint_unit_invariance (l h u : ℝ) (hu : u ≠ 0) :
    (u*l)*(u*h)/u^2 = l*h := by field_simp

theorem horizon_density_ratio {s t l R L : ℝ} (ht : t ≠ 0)
    (hs : s^2 = l*R) (hd : t^4*L = 8*Real.pi*l^2) :
    (s/t)^4 = R^2*L/(8*Real.pi) := by
  have h4 : s^4 = l^2*R^2 := by calc
    s^4 = (s^2)^2 := by ring
    _ = _ := by rw [hs]; ring
  field_simp [ht, Real.pi_ne_zero]
  linear_combination 8*Real.pi*h4 - R^2*hd

theorem particle_horizon_grows {H r c : ℝ} (hH : 0 < H) (hr : 0 < r) (hc : 0 < c) :
    0 < H*r+c := by positivity

theorem equality_at_most_once {D : ℝ → ℝ} (hD : StrictMono D)
    {a b l ell : ℝ} (hl : l ≠ 0) (ha : l*D a = ell^2) (hb : l*D b = ell^2) :
    a = b := hD.injective (mul_left_cancel₀ hl (ha.trans hb.symm))

theorem oscillation_mass_identity (m₁ m₂ m₃ : ℝ) :
    (m₂^2-m₁^2)+(m₃^2-m₂^2) = m₃^2-m₁^2 := by ring

theorem square_roots_add_spurious_term (s a : ℝ) (hs : 0 < s) (ha : 0 < a) :
    s+a < (Real.sqrt s + Real.sqrt a)^2 := by
  have h := mul_pos (Real.sqrt_pos.2 hs) (Real.sqrt_pos.2 ha)
  nlinarith [Real.sq_sqrt hs.le,Real.sq_sqrt ha.le]

/-- Write B,T,C for the radius-dependent bulk, brane and winding factors;
    q, q1, q2 are value and log derivatives of the dimensionless spectrum. -/
def energy (B T C q : ℝ) := B + T + C*q
def slope (B T C q q1 : ℝ) := -B-2*T+C*(q1-6*q)
def curvature (B T C q q1 q2 : ℝ) := B+4*T+C*(q2-12*q1+36*q)

theorem stationary_energy {B T C q q1 : ℝ} (s : slope B T C q q1=0) :
    energy B T C q = C*(q1-5*q)-T := by unfold slope at s; unfold energy; linarith
theorem stationary_curvature {B T C q q1 q2 : ℝ} (s : slope B T C q q1=0) :
    curvature B T C q q1 q2 = C*(q2-11*q1+30*q)+2*T := by
  unfold slope at s; unfold curvature; linarith
theorem off_shell_counterterm_annihilator (B T C q q1 q2 : ℝ) :
    curvature B T C q q1 q2 + 3*slope B T C q q1 + 2*energy B T C q =
    C*(q2-9*q1+20*q) := by unfold curvature slope energy; ring
theorem stationary_mass_sum_rule {B T C q q1 q2 : ℝ} (s : slope B T C q q1=0) :
    curvature B T C q q1 q2 + 2*energy B T C q = C*(q2-9*q1+20*q) := by
  simpa only [s,mul_zero,add_zero] using off_shell_counterterm_annihilator B T C q q1 q2
theorem brane_frame_mass_identity {B T C q q1 q2 R M m2 rho : ℝ}
    (s : slope B T C q q1=0) (v : rho=R^2*energy B T C q)
    (mass : 3*M^2*m2/2=R^2*curvature B T C q q1 q2) :
    2*rho+3*M^2*m2/2=R^2*C*(q2-9*q1+20*q) := by
  rw [v,mass]
  linear_combination R^2 * stationary_mass_sum_rule (q2:=q2) s
theorem local_power_response (p : ℝ) : p^2-3*p+2=(p-1)*(p-2) := by ring
theorem same_radius_different_energy (B T C q t : ℝ) :
    energy (B-2*t) (T+t) C q=energy B T C q-t := by unfold energy;ring
theorem same_radius_same_slope (B T C q q1 t : ℝ) :
    slope (B-2*t) (T+t) C q q1=slope B T C q q1 := by unfold slope;ring
theorem same_radius_different_mass (B T C q q1 q2 t : ℝ) :
    curvature (B-2*t) (T+t) C q q1 q2=curvature B T C q q1 q2+2*t := by unfold curvature;ring
theorem distinguish_counterterm_with_mass {v w k j : ℝ} (h : 2*v+k=2*w+j) (hm : k=j) :
    v=w := by linarith
theorem independent_extra_term (A p : ℝ) : p^2*A+3*(-p*A)+2*A=(p-1)*(p-2)*A := by ring

def mode (y : ℝ) := Real.exp (-y)*(20+20*y+9*y^2+7*y^3/3+y^4/3)
def modeSlope (y : ℝ) := -Real.exp (-y)*(2*y+2*y^2+y^3+y^4/3)

theorem mode_derivative (y : ℝ) : HasDerivAt mode (modeSlope y) y := by
  have v := hasDerivAt_id y
  have e := v.neg.exp
  have p := (((((v.const_mul 20).const_add 20).add ((v.pow 2).const_mul 9)).add
      (((v.pow 3).const_mul 7).div_const 3)).add ((v.pow 4).div_const 3))
  convert e.mul p using 1
  · rfl
  · simp [modeSlope,id]; ring
theorem mode_slope_nonpositive {y : ℝ} (hy : 0 ≤ y) : modeSlope y ≤ 0 := by
  unfold modeSlope
  have hp : 0 ≤ 2*y+2*y^2+y^3+y^4/3 := by positivity
  nlinarith [mul_nonneg (Real.exp_pos (-y)).le hp]
theorem mode_antitone : AntitoneOn mode (Set.Ici 0) := by
  apply antitoneOn_of_deriv_nonpos (convex_Ici 0)
  · exact fun y _ => (mode_derivative y).continuousAt.continuousWithinAt
  · exact fun y _ => (mode_derivative y).differentiableAt.differentiableWithinAt
  · intro y hy
    rw [(mode_derivative y).deriv]
    exact mode_slope_nonpositive (interior_subset hy)
theorem mode_bound {y : ℝ} (hy : 0 ≤ y) : mode y ≤ 20 := by
  have h := mode_antitone (le_refl (0:ℝ)) hy hy
  simpa [mode] using h
theorem mode_nonnegative {y : ℝ} (hy : 0 ≤ y) : 0 ≤ mode y := by unfold mode;positivity
theorem winding_series_bound (w x : ℕ → ℝ) (hw : ∀ n, 0 ≤ w n) (hx : ∀ n, 0 ≤ x n)
    (hs : Summable fun n => w n * mode (x n)) (ht : Summable fun n => w n * 20) :
    (∑' n, w n * mode (x n)) ≤ ∑' n, w n * 20 := by
  exact hs.tsum_le_tsum (fun n => mul_le_mul_of_nonneg_left (mode_bound (hx n)) (hw n)) ht
theorem degree_count_bound {w₁ w₂ w₃ z : ℝ} (h₁ : w₁≤20*z) (h₂ : w₂≤20*z) (h₃ : w₃≤20*z) :
    -160*z+4*(w₁+w₂+w₃) ≤ 80*z := by linarith
theorem stable_radius_limit {K rho c w z R : ℝ} (hR : 0<R) (hK : 0<K) (hc : 0<c)
    (bound : w≤80*z) (sumrule : (K+2*rho)*R^4=c*w) : 2*rho*R^4 < c*(80*z) := by
  have hr : 0<R^4 := by positivity
  nlinarith [mul_pos hK hr,mul_le_mul_of_nonneg_left bound hc.le]
theorem mass_ceiling {K rho c w z R : ℝ} (hR : 0<R) (hv : 0<rho) (hc : 0<c)
    (bound : w≤80*z) (sumrule : (K+2*rho)*R^4=c*w) : K*R^4 < c*(80*z) := by
  have hr : 0<R^4 := by positivity
  nlinarith [mul_pos hv hr,mul_le_mul_of_nonneg_left bound hc.le]
theorem response_at_stable_vacuum {U K : ℝ} (hU : 0<U) (hK : 0<K) : 1 < 1+2*U/K := by
  have h : 0<2*U/K := by positivity
  linarith
theorem de_sitter_mass_response {U K : ℝ} (hK : K ≠ 0) :
    1+2*U/K=1+4/(2*K/U) := by field_simp [hK]; ring
theorem high_density_removes_root {Vd A density bound : ℝ} (hA : 0<A)
    (hbound : 2*Vd/A ≤ bound) (hi : bound<density) : Vd-density*A/2<0 := by
  have h := (div_le_iff₀ hA).mp hbound
  nlinarith [mul_lt_mul_of_pos_right hi hA]
theorem unscreened_ppn (alpha : ℝ) (h : alpha=1/3) : (1-alpha)/(1+alpha)=1/2 := by rw [h]; norm_num
theorem ppn_cap {a g : ℝ} (ha : 0 ≤ a) (hg : 0 < 1+g)
    (obs : g ≤ (1-a)/(1+a)) : a ≤ (1-g)/(1+g) := by
  have hp : 0 < 1+a := by linarith
  have h := (le_div_iff₀ hp).mp obs
  apply (le_div_iff₀ hg).mpr
  nlinarith
theorem rolling_rate_freedom {k a h : ℝ} (ha : a ≠ 0) : (k/a)*(a*h)=k*h := by field_simp
theorem conserved_instantaneous_response {P W u h : ℝ} (hp : 0<P) (hw : W ≠ 0) (hh : 0<h) :
    (-h*W/(P*h+(u-1)^2))/(-W/P) = 1/(1+(u-1)^2/(P*h)) := by
  have hd : 0<P*h+(u-1)^2 := by positivity
  field_simp [ne_of_gt hp,ne_of_gt hh,ne_of_gt hd,hw]
theorem impulse_bounded {x : ℝ} (hx : 0 ≤ x) : 0 < 1/(1+x) ∧ 1/(1+x) ≤ 1 := by
  constructor
  · positivity
  · apply (div_le_iff₀ (by linarith : 0<1+x)).mpr;linarith
theorem positive_kinetic {h b u mu : ℝ} (hh : 0<h) (hb : 0<b) (hu : 0<u) (hm : 0 < mu) :
    0 < 3*h*b/u^2+3*b^2*(1-1/u)^2/(2*mu) := by positivity
theorem rolling_gradient_polynomial (A u : ℝ) :
    (4*u-1)-A*(u-1)^2 = -A*u^2+(4+2*A)*u-(1+A) := by ring
theorem instability_at_large_speed {A u : ℝ} (hA : 0<A) (hu : 2≤u) (hi : 16≤A*u) :
    (4*u-1)-A*(u-1)^2<0 := by
  have sq : (u/2)^2 ≤ (u-1)^2 := by nlinarith [sq_nonneg (u-2)]
  have hp := mul_le_mul_of_nonneg_left sq hA.le
  have hq := mul_le_mul_of_nonneg_right hi (show 0≤u by linarith)
  nlinarith
theorem same_velocity_different_impulse (x : ℝ) (hx : x=1) : 1/(1+x)=1/2 := by rw [hx]; norm_num
/-- Differentiating rho*D^2 = const and imposing local energy conservation. -/
theorem horizon_continuity {H d rho w j : ℝ} (hh : 0 < H) (hd : 0 < d) (hv : 0 < rho)
    (dilution : (-3*H*rho*(1+w))*d + 2*rho*(H*d+j)=0) :
    w = -1/3+2*j/(3*H*d) := by
  field_simp [hh.ne',hd.ne']
  apply (mul_left_cancel₀ hv.ne')
  linear_combination -dilution

theorem particle_horizon_active_mass {H d c rho : ℝ} (hh : 0 < H) (hd : 0 < d)
    (hc : 0 < c) (hv : 0 < rho) :
    0 < rho*(1+3*(-1/3+2*c/(3*H*d))) := by
  have h : rho*(1+3*(-1/3+2*c/(3*H*d)))=2*rho*c/(H*d) := by field_simp;ring
  rw [h];positivity

theorem event_horizon_pressure {H d c : ℝ} (hh : 0 < H) (hd : 0 < d) (hc : 0 < c) :
    -1/3+2*(-c)/(3*H*d) < -1/3 := by
  have h : 0 < 2*c/(3*H*d) := by positivity
  linarith [show 2*(-c)/(3*H*d) = -(2*c/(3*H*d)) by ring]

theorem positive_active_components_decelerate {a G matter radiation component : ℝ}
    (ha : 0 < a) (hg : 0 < G) (hm : 0 ≤ matter) (hr : 0 ≤ radiation)
    (hc : 0 < component) : -(4*Real.pi*G/3)*a*(matter+2*radiation+component) < 0 := by
  have h : 0 < (4*Real.pi*G/3)*a*(matter+2*radiation+component) := by positivity
  linarith

theorem ordered_average_append {I J x y b : ℝ} (hx : 0 < x) (hy : 0 < y)
    (h₁ : b ≤ I/x) (h₂ : J/y ≤ b) : (I+J)/(x+y) ≤ I/x := by
  have hi := (le_div_iff₀ hx).mp h₁
  have hj := (div_le_iff₀ hy).mp h₂
  apply (div_le_div_iff₀ (add_pos hx hy) hx).mpr
  nlinarith [mul_le_mul_of_nonneg_right hi hy.le,mul_le_mul_of_nonneg_right hj hx.le]

theorem calibration_cancels (mH mL z : ℝ) : (mH+z)-(mL+z)=mH-mL := by ring

/-- In logarithmic redshift x, f=(1+z)H0/H. Deceleration makes f antitone.
    The observed comoving distance relative to coasting is its running average. -/
theorem coasting_distance_ratio_antitone (f : ℝ → ℝ) (hf : Continuous f) (hm : Antitone f)
    {x y : ℝ} (hx : 0 < x) (hxy : x < y) :
    (∫ t in (0:ℝ)..y, f t)/y ≤ (∫ t in (0:ℝ)..x, f t)/x := by
  have sa := hf.intervalIntegrable 0 x (μ := MeasureTheory.volume)
  have sb := hf.intervalIntegrable x y (μ := MeasureTheory.volume)
  have hlo : (∫ _ in (0:ℝ)..x, f x) ≤ ∫ t in (0:ℝ)..x, f t :=
    intervalIntegral.integral_mono_on hx.le intervalIntegrable_const sa (fun _ h => hm h.2)
  have hhi : (∫ t in x..y, f t) ≤ ∫ _ in x..y, f x :=
    intervalIntegral.integral_mono_on hxy.le sb intervalIntegrable_const (fun _ h => hm h.1)
  simp only [intervalIntegral.integral_const,sub_zero,smul_eq_mul] at hlo hhi
  have ha : f x ≤ (∫ t in (0:ℝ)..x, f t)/x :=
    (le_div_iff₀ hx).mpr (by linarith)
  have hb : (∫ t in x..y, f t)/(y-x) ≤ f x :=
    (div_le_iff₀ (sub_pos.mpr hxy)).mpr (by linarith)
  have h := ordered_average_append hx (sub_pos.mpr hxy) ha hb
  rwa [intervalIntegral.integral_add_adjacent_intervals sa sb, show x+(y-x)=y by ring] at h

/-- The exact equality with the unreduced Planck length fixes the dimensionless
    event-horizon amplitude. 8 pi is the conversion to reduced Planck units. -/
theorem exact_event_coefficient : (Real.sqrt (8*Real.pi/3))^2 = 8*Real.pi/3 := by
  exact Real.sq_sqrt (by positivity)

theorem future_midpoint_deceleration_floor {o s r g : ℝ} (ho : 0 ≤ o) (h1 : o ≤ 1)
    (hs : s ≤ 1) (hr : 0 ≤ r) (hg : 0 ≤ g) :
    -g ≤ (1+r)/2-o/2-g*o*s := by
  have ht := mul_le_mul_of_nonneg_left hs ho
  have hu : 0 ≤ 1-o*s := by linarith
  nlinarith [mul_nonneg hg hu]

theorem event_fraction_pressure {H R c g s : ℝ} (hh : H ≠ 0) (hr : R ≠ 0)
    (hf : c=g*s*(H*R)) : -1/3-2*c/(3*H*R) = -1/3-2*g*s/3 := by
  rw [hf];field_simp

end
end RollingVacuum

#print axioms RollingVacuum.closer_to_outer
#print axioms RollingVacuum.midpoint
#print axioms RollingVacuum.midpoint_unit_invariance
#print axioms RollingVacuum.horizon_density_ratio
#print axioms RollingVacuum.particle_horizon_grows
#print axioms RollingVacuum.equality_at_most_once
#print axioms RollingVacuum.oscillation_mass_identity
#print axioms RollingVacuum.square_roots_add_spurious_term
#print axioms RollingVacuum.stationary_energy
#print axioms RollingVacuum.stationary_curvature
#print axioms RollingVacuum.off_shell_counterterm_annihilator
#print axioms RollingVacuum.stationary_mass_sum_rule
#print axioms RollingVacuum.brane_frame_mass_identity
#print axioms RollingVacuum.local_power_response
#print axioms RollingVacuum.same_radius_different_energy
#print axioms RollingVacuum.same_radius_same_slope
#print axioms RollingVacuum.same_radius_different_mass
#print axioms RollingVacuum.distinguish_counterterm_with_mass
#print axioms RollingVacuum.independent_extra_term
#print axioms RollingVacuum.mode_derivative
#print axioms RollingVacuum.mode_slope_nonpositive
#print axioms RollingVacuum.mode_antitone
#print axioms RollingVacuum.mode_bound
#print axioms RollingVacuum.mode_nonnegative
#print axioms RollingVacuum.winding_series_bound
#print axioms RollingVacuum.degree_count_bound
#print axioms RollingVacuum.stable_radius_limit
#print axioms RollingVacuum.mass_ceiling
#print axioms RollingVacuum.response_at_stable_vacuum
#print axioms RollingVacuum.de_sitter_mass_response
#print axioms RollingVacuum.high_density_removes_root
#print axioms RollingVacuum.unscreened_ppn
#print axioms RollingVacuum.ppn_cap
#print axioms RollingVacuum.rolling_rate_freedom
#print axioms RollingVacuum.conserved_instantaneous_response
#print axioms RollingVacuum.impulse_bounded
#print axioms RollingVacuum.positive_kinetic
#print axioms RollingVacuum.rolling_gradient_polynomial
#print axioms RollingVacuum.instability_at_large_speed
#print axioms RollingVacuum.same_velocity_different_impulse
#print axioms RollingVacuum.horizon_continuity
#print axioms RollingVacuum.particle_horizon_active_mass
#print axioms RollingVacuum.event_horizon_pressure
#print axioms RollingVacuum.positive_active_components_decelerate
#print axioms RollingVacuum.ordered_average_append
#print axioms RollingVacuum.calibration_cancels
#print axioms RollingVacuum.coasting_distance_ratio_antitone
#print axioms RollingVacuum.exact_event_coefficient
#print axioms RollingVacuum.future_midpoint_deceleration_floor
#print axioms RollingVacuum.event_fraction_pressure
