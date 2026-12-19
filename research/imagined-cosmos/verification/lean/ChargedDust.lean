import Mathlib

noncomputable section
open Set
namespace ChargedDust

/-- Dimensionless numerator of the scalar kinetic coefficient. The slope is with
respect to log X. N derivatives elsewhere are with respect to log a. -/
def kinetic (h z slope : ℝ) : ℝ := z^2-(h-1)*(z-2*slope)

theorem bellini_kinetic (h z slope : ℝ) (hh : h≠0) (hb : h-z≠0) :
    2*(6*(1-h)*(z-2*slope)/h^2+(3/2)*(2*z/h)^2)/(2-2*z/h)^2 =
    3*kinetic h z slope/(h-z)^2 := by
  have q : 2*h-2*z≠0 := by intro e; apply hb; linarith
  unfold kinetic
  field_simp
  ring

theorem clock_rate (h z hp zp xp W : ℝ)
    (energy : 2*h*hp= -W+2*zp*(h-1)+2*z*hp+z*xp)
    (charge : (h-1)*z*xp=2*(h-1)*zp+2*z*hp+6*z*(h-1)) :
    h*z*xp=2*h*hp+W+6*z*(h-1) := by
  linear_combination charge - energy

theorem trajectory_identity (h z slope hp zp xp W : ℝ)
    (energy : 2*h*hp= -W+2*zp*(h-1)+2*z*hp+z*xp)
    (charge : (h-1)*z*xp=2*(h-1)*zp+2*z*hp+6*z*(h-1))
    (chain : zp=slope*xp) :
    h*kinetic h z slope*xp=z*(W-6*(h-1)*(h-z)) := by
  have clock:=clock_rate h z hp zp xp W energy charge
  subst zp
  have q : kinetic h z slope*xp=z*(z*xp-2*hp-6*(h-1)) := by
    unfold kinetic
    linear_combination -charge
  linear_combination h*q+z*clock

theorem log_cutoff (h z : ℝ) (hz : 0<z) (healthy : 0<kinetic h z 0) : h<1+z := by
  have p : 0<z*(1+z-h) := by convert healthy using 1; unfold kinetic; ring
  have := (mul_pos_iff_of_pos_left hz).1 p
  linarith

theorem dust_clock (h z hp zp xp : ℝ) (hz : z≠0)
    (dust : 2*h*hp= -3*(h^2-1))
    (energy : 2*h*hp= -(3*(h^2-1))+2*zp*(h-1)+2*z*hp+z*xp)
    (charge : (h-1)*z*xp=2*(h-1)*zp+2*z*hp+6*z*(h-1)) :
    h*xp=6*(h-1) := by
  have q:=clock_rate h z hp zp xp (3*(h^2-1)) energy charge
  have t : z*(h*xp-6*(h-1))=0 := by linear_combination q+dust
  exact sub_eq_zero.mp ((mul_eq_zero.mp t).resolve_left hz)

theorem dust_slope_rate (h z hp zp xp : ℝ) (hh : h≠1)
    (dust : 2*h*hp= -3*(h^2-1)) (clock : h*xp=6*(h-1))
    (charge : (h-1)*z*xp=2*(h-1)*zp+2*z*hp+6*z*(h-1)) :
    2*h*zp=3*z*(h-1) := by
  have t : (h-1)*(2*h*zp-3*z*(h-1))=0 := by
    linear_combination -h*charge+z*(h-1)*clock-z*dust
  exact sub_eq_zero.mp ((mul_eq_zero.mp t).resolve_left (sub_ne_zero.mpr hh))

theorem dust_quarter_slope (h z slope zp xp : ℝ) (hx : h*xp≠0)
    (rate : 2*h*zp=3*z*(h-1)) (clock : h*xp=6*(h-1)) (chain : zp=slope*xp) :
    4*slope=z := by
  subst zp
  have t : (h*xp)*(4*slope-z)=0 := by linear_combination 2*rate-z*clock
  exact sub_eq_zero.mp ((mul_eq_zero.mp t).resolve_left hx)

theorem amplitude_rate (h z hp zp : ℝ) (hh : 0<h)
    (dust : 2*h*hp= -3*(h^2-1)) (rate : 2*h*zp=3*z*(h-1)) :
    zp*(h+1)+z*hp=0 := by
  have t : (2*h)*(zp*(h+1)+z*hp)=0 := by linear_combination (h+1)*rate+z*dust
  exact (mul_eq_zero.mp t).resolve_left (by positivity)

theorem integrated_amplitude (h z dh dz : ℝ → ℝ) (a b : ℝ) (hab : a<b)
    (cont : ContinuousOn (fun n => z n*(h n+1)) (Icc a b))
    (hder : ∀ n ∈ Ioo a b, HasDerivAt h (dh n) n)
    (zder : ∀ n ∈ Ioo a b, HasDerivAt z (dz n) n)
    (law : ∀ n ∈ Ioo a b, dz n*(h n+1)+z n*dh n=0) :
    z a*(h a+1)=z b*(h b+1) := by
  have deriv : ∀ n ∈ Ioo a b, HasDerivAt (fun t => z t*(h t+1)) 0 n := by
    intro n hn
    have t:=(zder n hn).fun_mul ((hder n hn).add_const 1)
    simpa [law n hn] using t
  obtain ⟨n,_,eqn⟩:=exists_hasDerivAt_eq_slope _ (fun _ => (0:ℝ)) hab cont deriv
  have q := (eq_div_iff (sub_ne_zero.mpr hab.ne')).1 eqn
  simp at q
  linarith

theorem reconstructed_kinetic (h z slope : ℝ) (quarter : 4*slope=z) :
    kinetic h z slope=z*(z-(h-1)/2) := by
  unfold kinetic
  linear_combination ((h-1)/2)*quarter

theorem dust_stability_ceiling (h z zlate : ℝ) (hh : 1<h) (hz : 0<z)
    (amplitude : z*(h+1)=2*zlate) (late : zlate<1)
    (healthy : 0<z*(z-(h-1)/2)) :
    h^2-1<4*zlate ∧ h^2<5 := by
  have u:=(mul_pos_iff_of_pos_left hz).1 healthy
  have t:=mul_pos u (show 0<h+1 by linarith)
  constructor <;> nlinarith only [t,amplitude,late]

theorem reconstructed_gradient (h z hp : ℝ) (hh : h≠1)
    (dust : 2*h*hp= -3*(h^2-1)) :
    z*(h-z-3-h*hp/(h-1))=z*((5*h-3)/2-z) := by
  have ne : h-1≠0:=sub_ne_zero.mpr hh
  field_simp
  linear_combination -z*dust

theorem fixed_charge_vacuum_unique (t u k A B q d : ℝ) (nonzero : q≠0)
    (left_charge : A*q=d) (right_charge : B*q=d)
    (left_energy : t-k+2*A=1) (right_energy : u-k+2*B=1) : t=u := by
  have same : A=B:=mul_right_cancel₀ nonzero (left_charge.trans right_charge.symm)
  linarith

theorem backward_clock (h z P xp W : ℝ) (hh : 0<h) (hz : 0<z) (healthy : 0<P)
    (identity : h*P*xp=z*(W-6*(h-1)*(h-z))) (subcritical : W<6*(h-1)*(h-z)) :
    xp<0 := by
  have neg:=mul_neg_of_pos_of_neg hz (sub_neg.mpr subcritical)
  by_contra! hn
  have pos:=mul_nonneg (mul_pos hh healthy).le hn
  linarith

theorem weak_dust_turn (h z W : ℝ) (hh : 8<h) (weak : 8*z≤h) (mass : W≤4*h^2) :
    W<6*(h-1)*(h-z) := by
  have a : 0<h-1 := by linarith
  have b := mul_nonneg (show 0≤h-8*z by linarith) a.le
  have c := mul_pos (show 0<h-8 by linarith) (show 0<h by linarith)
  nlinarith only [b,c,mass]

theorem past_incompatibility (v : ℝ → ℝ) (A : ℝ) (hA : 0<v A)
    (small : ∀ e : ℝ, 0<e → ∃ a ∈ Ioo 0 A, v a<e)
    (ct : ∀ a ∈ Ioo 0 A, ContinuousOn v (Icc a A))
    (dv : ∀ a ∈ Ioo 0 A, DifferentiableAt ℝ v a)
    (decreasing : ∀ a ∈ Ioo 0 A, deriv v a<0) : False := by
  obtain ⟨a,ha,lower⟩:=small (v A) hA
  obtain ⟨t,ht,eqn⟩:=exists_deriv_eq_slope v ha.2 (ct a ha)
    (fun n hn => (dv n ⟨lt_trans ha.1 hn.1,hn.2⟩).differentiableWithinAt)
  have s:=decreasing t ⟨lt_trans ha.1 ht.1,ht.2⟩
  rw [eqn] at s
  exact (not_lt_of_ge (div_nonneg (sub_nonneg.mpr lower.le) (sub_nonneg.mpr ha.2.le))) s

/-- In a dust-like past a^3 h^2 is bounded. If the mixing z/h tends to
zero, charge conservation forces v arbitrarily close to zero. Stability
on the same interval gives v a negative derivative: the two conflict. -/
theorem no_early_weak_mixing
    (v h z P xp W : ℝ → ℝ) (A B q : ℝ) (bound_pos : 0<B) (charge_pos : 0<q)
    (late_velocity : 0<v A)
    (small_mixing : ∀ e : ℝ, 0<e → ∃ a ∈ Ioo 0 A, z a<e*h a)
    (control : ∀ a ∈ Ioo 0 A, 8<h a ∧ 0<z a ∧ 8*z a≤h a ∧ W a≤4*(h a)^2 ∧
      a^3*(h a)^2≤B ∧ q*v a=a^3*z a*(h a-1) ∧ 0<v a)
    (flow : ∀ a ∈ Ioo 0 A, 0<P a ∧ h a*P a*xp a=z a*(W a-6*(h a-1)*(h a-z a)) ∧
      2*a*deriv v a=v a*xp a)
    (ct : ∀ a ∈ Ioo 0 A, ContinuousOn v (Icc a A))
    (dv : ∀ a ∈ Ioo 0 A, DifferentiableAt ℝ v a) : False := by
  apply past_incompatibility v A late_velocity _ ct dv
  · intro a ha
    rcases control a ha with ⟨hh,hz,hb,hw,_,_,hv⟩
    obtain ⟨hp,eqn,speed⟩:=flow a ha
    have sign:=backward_clock _ _ _ _ _ (by linarith : 0<h a) hz hp eqn
      (weak_dust_turn _ _ _ hh hb hw)
    by_contra! hn
    have left:=mul_nonneg (show 0≤2*a by linarith [ha.1]) hn
    have right:=mul_neg_of_pos_of_neg hv sign
    linarith
  · intro e he
    obtain ⟨a,ha,ratio⟩:=small_mixing (e*q/B) (by positivity)
    refine ⟨a,ha,?_⟩
    rcases control a ha with ⟨large,hz,_,_,bound,charge,_⟩
    have hh : 0<h a:=by linarith
    have mix : z a/h a<e*q/B:=(div_lt_iff₀ hh).2 ratio
    have positive : 0≤a^3*z a:=mul_nonneg (pow_nonneg ha.1.le 3) hz.le
    have t : q*v a<B*(e*q/B) := calc
        q*v a = a^3*z a*(h a-1) := charge
        _ ≤ a^3*z a*h a := mul_le_mul_of_nonneg_left (by linarith) positive
        _ = (a^3*(h a)^2)*(z a/h a) := by field_simp
        _ ≤ B*(z a/h a) := mul_le_mul_of_nonneg_right bound (div_nonneg hz.le hh.le)
        _ < B*(e*q/B) := mul_lt_mul_of_pos_left mix bound_pos
    have exactBound : B*(e*q/B)=q*e := by field_simp
    rw [exactBound] at t
    exact (mul_lt_mul_iff_right₀ charge_pos).1 t

/-- Supporting tangents at zero and at mu also cover convex cusps. -/
theorem neutral_pressure_sign (mu n p0 p : ℝ) (neutral : p0≤p)
    (support : p+n*(0-mu)≤p0) : 0≤ mu*n := by nlinarith

theorem equilibrium_medium_excluded (mu n z rho : ℝ) (positive : 0<rho)
    (law : 2*rho*z= -mu*n) (density : 0≤ mu*n) (stable : 0<z) : False := by
  nlinarith only [law,density,mul_pos positive stable]

theorem pion_condensate_sign (f m mu : ℝ) (hf : 0< f) (hm : 0< m) (onset : m< mu) :
    0< f^2*mu^2*(1-(m/mu)^4) := by
  have hu : 0< mu:=lt_trans hm onset
  have t : m/mu<1 := (div_lt_one hu).2 onset
  have s : 0≤ m/mu := div_nonneg hm.le hu.le
  have r : (m/mu)^4<1 := by simpa using pow_lt_pow_left₀ t s (by decide : (4:ℕ)≠0)
  exact mul_pos (by positivity) (sub_pos.mpr r)

/-- A fraction s of the geometrical dust term may reside in the scalar. -/
theorem mixed_clock (h z hp zp xp s : ℝ)
    (dust : 2*h*hp= -3*(h^2-1))
    (energy : 2*h*hp= -3*(1-s)*(h^2-1)+2*zp*(h-1)+2*z*hp+z*xp)
    (charge : (h-1)*z*xp=2*(h-1)*zp+2*z*hp+6*z*(h-1)) :
    h*z*xp= -3*s*(h^2-1)+6*z*(h-1) := by
  have t:=clock_rate h z hp zp xp (3*(1-s)*(h^2-1)) (by linarith only [energy]) charge
  linear_combination t+dust

theorem mixed_rate (h z hp zp xp s : ℝ) (hh : h≠1)
    (dust : 2*h*hp= -3*(h^2-1)) (clock : h*z*xp= -3*s*(h^2-1)+6*z*(h-1))
    (charge : (h-1)*z*xp=2*(h-1)*zp+2*z*hp+6*z*(h-1)) :
    2*h*zp=3*z*(h-1)-3*s*(h^2-1) := by
  have t : (h-1)*(2*h*zp-3*z*(h-1)+3*s*(h^2-1))=0 := by
    linear_combination -h*charge+(h-1)*clock-z*dust
  have u:=(mul_eq_zero.mp t).resolve_left (sub_ne_zero.mpr hh)
  linarith

theorem mixed_first_integral_rate (h z hp zp s : ℝ) (hh : 0<h)
    (dust : 2*h*hp= -3*(h^2-1)) (rate : 2*h*zp=3*z*(h-1)-3*s*(h^2-1)) :
    zp*(h+1)+z*hp-s*(h+1)*hp=0 := by
  have t : (2*h)*(zp*(h+1)+z*hp-s*(h+1)*hp)=0 := by
    linear_combination (h+1)*rate+(z-s*(h+1))*dust
  exact (mul_eq_zero.mp t).resolve_left (by positivity)

theorem mixed_velocity (h z xp s C : ℝ)
    (clock : h*z*xp= -3*s*(h^2-1)+6*z*(h-1))
    (amplitude : z*(h+1)=s*(h+1)^2/2+C) :
    h*z*(h+1)*xp=6*C*(h-1) := by
  linear_combination (h+1)*clock+6*(h-1)*amplitude

theorem mixed_kinetic (h z P xp s C : ℝ) (hh : h≠1)
    (path : h*P*xp=z*(3*(1-s)*(h^2-1)-6*(h-1)*(h-z)))
    (speed : h*z*(h+1)*xp=6*C*(h-1))
    (amplitude : z*(h+1)=s*(h+1)^2/2+C) :
    2*C*P=z^2*(2*C+1-h^2) := by
  have t : (h-1)*(2*C*P-z^2*(2*C+1-h^2))=0 := by
    linear_combination (z*(h+1)/3)*path-(P/3)*speed+2*z^2*(h-1)*amplitude
  exact sub_eq_zero.mp ((mul_eq_zero.mp t).resolve_left (sub_ne_zero.mpr hh))

theorem hidden_dust_healthy (h z P C : ℝ) (hh : 1<h) (hz : 0<z) (hc : C<0)
    (sound : 2*C*P=z^2*(2*C+1-h^2)) : 0<P := by
  have d : 2*C+1-h^2<0 := by nlinarith [mul_pos (sub_pos.mpr hh) (show 0<h+1 by linarith)]
  have t := mul_neg_of_pos_of_neg (show 0<z^2 by positivity) d
  by_contra! hn
  have q:=mul_nonneg_of_nonpos_of_nonpos (show 2*C≤0 by linarith) hn
  linarith

theorem hidden_dust_required (h z P C s zlate : ℝ) (hz : 0<z) (hp : 0<P)
    (at_density : 2*C<h^2-1) (endpt : C=2*(zlate-s))
    (sound : 2*C*P=z^2*(2*C+1-h^2)) : zlate<s := by
  have t:=mul_neg_of_pos_of_neg (show 0<z^2 by positivity) (show 2*C+1-h^2<0 by linarith)
  by_contra! fail
  have nonneg:=mul_nonneg (show 0≤2*C by linarith) hp.le
  linarith

theorem mixed_gradient_positive (h z : ℝ) (hh : 1<h) (hz : 0<z)
    (upper : z≤(h+1)/2) : 0<z*((5*h-3)/2-z) := by
  exact mul_pos hz (by linarith)

theorem subluminal_fraction (s zlate : ℝ) (hz : 0<zlate) (hidden : zlate<s)
    (limit : (1-zlate)/(3*zlate)≤1) : 1/4<s := by
  have t:=(div_le_iff₀ (show 0<3*zlate by positivity)).1 limit
  linarith

theorem growth_source_bound (s : ℝ) (lower : 1/4<s) (upper : s<1) :
    5*(1-s)/(5-s)<15/19 := by
  apply (div_lt_iff₀ (by linarith : 0<5-s)).2
  linarith

theorem scale_freedom (k g v b : ℝ) (hg : g≠0) (hv : v≠0) (hb : b≠0) :
    -k/(3*v*(b*g))=(-k/(3*v*g))/b := by field_simp
/-- On the reconstructed side t=1/(1+h) ranges from 1/2 toward zero.
A uniform vacuum at the same kinetic point requires T=1+2C-4Ct. -/
theorem one_sided_capacity (C s zlate t T : ℝ) (negative : C<0) (time : 0<t)
    (shape : C=2*(zlate-s)) (eqn : T=1+2*C-4*C*t) :
    1-T<4*(s-zlate) := by
  nlinarith only [eqn,shape,mul_neg_of_neg_of_pos negative time]

theorem pole_from_charge (b C h w : ℝ) (hh : 1<h) (hc : C<0)
    (velocity : w=b+C/(h+1)^2) : w<b := by
  have pos : 0<h+1 := by linarith
  have neg:=div_neg_of_neg_of_pos hc (pow_pos pos 2)
  linarith

theorem mixed_amplitude_constant (h z dh dz : ℝ → ℝ) (s a b : ℝ) (hab : a<b)
    (cont : ContinuousOn (fun n => z n*(h n+1)-s*(h n+1)^2/2) (Icc a b))
    (hder : ∀ n ∈ Ioo a b, HasDerivAt h (dh n) n)
    (zder : ∀ n ∈ Ioo a b, HasDerivAt z (dz n) n)
    (rate : ∀ n ∈ Ioo a b, dz n*(h n+1)+z n*dh n-s*(h n+1)*dh n=0) :
    z a*(h a+1)-s*(h a+1)^2/2 = z b*(h b+1)-s*(h b+1)^2/2 := by
  let fn := fun n => z n*(h n+1)-s*(h n+1)^2/2
  have deriv : ∀ n ∈ Ioo a b, HasDerivAt fn 0 n := by
    intro n hn
    have t := (hder n hn).add_const 1
    have left := (zder n hn).fun_mul t
    have right := ((t.pow 2).const_mul s).div_const (2:ℝ)
    have full := left.sub right
    convert full using 1
    dsimp
    nlinarith [rate n hn]
  obtain ⟨_,_,q⟩:=exists_hasDerivAt_eq_slope fn (fun _ => (0:ℝ)) hab cont deriv
  have eqn:=(eq_div_iff (sub_ne_zero.mpr hab.ne')).1 q
  dsimp [fn] at eqn
  linarith

end ChargedDust
#print axioms ChargedDust.bellini_kinetic
#print axioms ChargedDust.clock_rate
#print axioms ChargedDust.trajectory_identity
#print axioms ChargedDust.log_cutoff
#print axioms ChargedDust.dust_clock
#print axioms ChargedDust.dust_slope_rate
#print axioms ChargedDust.dust_quarter_slope
#print axioms ChargedDust.amplitude_rate
#print axioms ChargedDust.integrated_amplitude
#print axioms ChargedDust.reconstructed_kinetic
#print axioms ChargedDust.dust_stability_ceiling
#print axioms ChargedDust.reconstructed_gradient
#print axioms ChargedDust.fixed_charge_vacuum_unique
#print axioms ChargedDust.backward_clock
#print axioms ChargedDust.weak_dust_turn
#print axioms ChargedDust.past_incompatibility
#print axioms ChargedDust.no_early_weak_mixing
#print axioms ChargedDust.neutral_pressure_sign
#print axioms ChargedDust.equilibrium_medium_excluded
#print axioms ChargedDust.pion_condensate_sign
#print axioms ChargedDust.mixed_clock
#print axioms ChargedDust.mixed_rate
#print axioms ChargedDust.mixed_first_integral_rate
#print axioms ChargedDust.mixed_velocity
#print axioms ChargedDust.mixed_kinetic
#print axioms ChargedDust.hidden_dust_healthy
#print axioms ChargedDust.hidden_dust_required
#print axioms ChargedDust.mixed_gradient_positive
#print axioms ChargedDust.subluminal_fraction
#print axioms ChargedDust.growth_source_bound
#print axioms ChargedDust.scale_freedom
#print axioms ChargedDust.one_sided_capacity
#print axioms ChargedDust.pole_from_charge
#print axioms ChargedDust.mixed_amplitude_constant
