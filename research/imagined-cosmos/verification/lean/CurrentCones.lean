import Mathlib

open Set MeasureTheory
open scoped Interval

noncomputable section
namespace CurrentCones

theorem harmonic_clock {a E N : ℝ} (hE : E≠0) (h : E*N=a^3) : N=a^3/E :=
  (eq_div_iff hE).2 (by simpa [mul_comm] using h)

theorem coordinate_light {a E : ℝ} (ha : a≠0) : (a^3/E)/a=a^2/E := by field_simp

theorem physical_speed {a E : ℝ} (ha : a≠0) (hE : E≠0) (v : ℝ) :
    v/((a^3/E)/a)=E*v/a^2 := by field_simp

theorem metric_kinetic_match {E P Z : ℝ} (he : E≠0) (hz : Z≠0) :
    (Z*P)/(Z*E)=P/E := by field_simp

theorem sign_orientations {P E J : ℝ} (a : -E<J) (b : J<P) :
    0<(E+J)*(P-J) := mul_pos (by linarith) (by linarith)

theorem vacuum_action (v U J : ℝ) :
    v^2/2+(U+J)=(v^2/2+U)+J ∧ v^2/2-(U+J)=(v^2/2-U)-J := by
  constructor <;> ring

theorem vacuum_volume (E P J : ℝ) :
    (E+J)*(P-J)-E*P=J*(P-E)-J^2 := by ring

def decel (P p1 p2 : ℝ) : ℝ := 6-4*P*p2/p1^2

theorem tidal_conversion {P N p1 p2 : ℝ} (hp : P≠0) (hn : N≠0) :
    ((p2/(4*P)-3*p1^2/(16*P^2))-(p1/(4*P))*(3*p1/(4*P)))/N^2 =
      (2*P*p2-3*p1^2)/(8*P^2*N^2) := by field_simp; ring

theorem tidal_deceleration {P N p1 p2 : ℝ} (hp : P≠0) (hn : N≠0) (h1 : p1≠0) :
    -((2*P*p2-3*p1^2)/(8*P^2*N^2))/(p1/(4*P*N))^2=decel P p1 p2 := by
  unfold decel; field_simp; ring

theorem vacuum_tide_shift (P p1 p2 J : ℝ) :
    decel (P-J) p1 p2-decel P p1 p2=4*J*p2/p1^2 := by unfold decel; ring

theorem improvement_tide_shift (P p1 p2 u : ℝ) :
    decel P p1 (p2+u)-decel P p1 p2= -4*P*u/p1^2 := by unfold decel; ring

theorem prescribe_tide {P p1 : ℝ} (hp : P≠0) (h1 : p1≠0) (p2 target : ℝ) :
    decel P p1 (p2+(6-target)*p1^2/(4*P)-p2)=target := by
  unfold decel; field_simp; ring

theorem same_clock_opposite_tides : decel 1 1 (3/2+1/4) = -1 ∧ decel 1 1 (3/2-1/4)=1 := by
  norm_num [decel]

theorem euclidean_improvement_divergence (ftzz fttz : ℝ) :
    -ftzz+ftzz=0 ∧ fttz-fttz=0 := by constructor <;> ring

theorem conserved_cell (left right : ℝ) (hp : left=right) : right-left=0 := by linarith

theorem weyl_potential (ftt fzz : ℝ) :
    3/4*(ftt+fzz)-ftt-ftt/2+(fzz-ftt)/4=fzz-ftt := by ring

theorem improved_electric_weyl (fzzzz fttzz : ℝ) :
    ((fzzzz-fttzz)-(fzzzz-fttzz)/3)/2=(fzzzz-fttzz)/3 := by ring

theorem on_shell_shear (k beta : ℝ) :
    (beta*k^4-(-beta*k^4))/3=2*beta*k^4/3 := by ring

theorem tensor_projector (p_x p_y q_x q_y : ℝ) (equal : p_x=q_x) (equal' : p_y=q_y) :
    (p_x-q_x)/2=0 ∧ (p_y-q_y)/2=0 := by constructor <;> linarith

/-- The determinant of a two-field pencil is covariant under field redefinition. -/
theorem pencil_basis (a b h u v w k : ℝ) :
    (a*u^2+2*h*u*w+b*w^2)*(a*v^2+2*h*v*k+b*k^2)-
    (a*u*v+h*(u*k+v*w)+b*w*k)^2 = (u*k-v*w)^2*(a*b-h^2) := by ring

/-- A symmetric positive time kinetic form leaves no hidden anisotropic
two-field component when both characteristic roots agree with the metric cone. -/
theorem two_luminal_roots {a b h u v w : ℝ} (ha : 0<a) (hp : 0<a*b-h^2)
    (trace : b*u+a*v-2*h*w=0) (det : u*v-w^2=0) :
    u=0 ∧ v=0 ∧ w=0 := by
  have cert : (a*w-h*u)^2+(a*b-h^2)*u^2=0 := by
    linear_combination a*u*trace-a^2*det
  have hu : u=0 := by
    by_contra hn
    have t := mul_pos hp (sq_pos_of_ne_zero hn)
    nlinarith [sq_nonneg (a*w-h*u)]
  subst u
  have hw : w=0 := by nlinarith [sq_nonneg w]
  subst w
  simp at trace
  exact ⟨rfl,trace.resolve_left ha.ne',rfl⟩

theorem factorized_shared_cone (a b h s x : ℝ) :
    (s*a-x*a)*(s*b-x*b)-(s*h-x*h)^2=(s-x)^2*(a*b-h^2) := by ring

theorem wave_clock_redshift {a : ℝ} (ha : a≠0) (C : ℝ) : (C/a)/(a^2)=C/a^3 := by field_simp

theorem radiative_coupling {C G R : ℝ} (hc : C≠0) (h : G/C=R) : G=R*C :=
  (div_eq_iff hc).1 h

theorem rate_reparam {C G : ℝ} (hc : C≠0) : (G/C^2)/C=G/C^3 := by field_simp

theorem ray_order {L M A B v : ℝ} (hL : 0<L) (hM : 0<M)
    (old : A/L<v) (newer : v<B/M) : A/L<(A+B)/(L+M) := by
  have t := lt_trans old newer
  have u := (div_lt_div_iff₀ hL hM).1 t
  apply (div_lt_div_iff₀ hL (add_pos hL hM)).2
  nlinarith

/-- General path-average theorem. Positivity and monotonicity need only hold
on the observed interval; no Friedmann model is used. -/
theorem increasing_path_average (w r : ℝ → ℝ) (hw : Continuous w) (hr : Continuous r)
    {a b : ℝ} (ha : 0<a) (hb : a<b) (pos : ∀ x∈Icc 0 b, 0<w x)
    (mono : StrictMonoOn r (Icc 0 b)) :
    (∫ x in (0:ℝ)..a, r x*w x)/(∫ x in (0:ℝ)..a, w x) <
    (∫ x in (0:ℝ)..b, r x*w x)/(∫ x in (0:ℝ)..b, w x) := by
  have lo : Icc 0 a ⊆ Icc 0 b := Icc_subset_Icc_right hb.le
  have hi : Icc a b ⊆ Icc 0 b := Icc_subset_Icc_left ha.le
  have ma : a∈Icc (0:ℝ) b := ⟨ha.le,hb.le⟩
  have iz : (0:ℝ)∈Icc 0 b := ⟨le_rfl,(ha.trans hb).le⟩
  have ib : b∈Icc (0:ℝ) b := ⟨(ha.trans hb).le,le_rfl⟩
  have wl : 0<∫ x in (0:ℝ)..a, w x :=
    intervalIntegral.integral_pos ha hw.continuousOn
      (fun x hx => (pos x (lo ⟨hx.1.le,hx.2⟩)).le)
      ⟨a,right_mem_Icc.mpr ha.le,pos a ma⟩
  have wh : 0<∫ x in a..b, w x :=
    intervalIntegral.integral_pos hb hw.continuousOn
      (fun x hx => (pos x (hi ⟨hx.1.le,hx.2⟩)).le)
      ⟨b,right_mem_Icc.mpr hb.le,pos b ib⟩
  have H₁ : (∫ x in (0:ℝ)..a, r x*w x)<r a*(∫ x in (0:ℝ)..a, w x) := by
    rw [← intervalIntegral.integral_const_mul]
    apply intervalIntegral.integral_lt_integral_of_continuousOn_of_le_of_exists_lt ha
      (hr.mul hw).continuousOn (continuous_const.mul hw).continuousOn
    · intro x hx
      exact mul_le_mul_of_nonneg_right (mono.monotoneOn (lo ⟨hx.1.le,hx.2⟩) ma hx.2) (pos x (lo ⟨hx.1.le,hx.2⟩)).le
    · exact ⟨0,left_mem_Icc.mpr ha.le,mul_lt_mul_of_pos_right (mono iz ma ha) (pos 0 iz)⟩
  have H₂ : r a*(∫ x in a..b, w x)<(∫ x in a..b, r x*w x) := by
    rw [← intervalIntegral.integral_const_mul]
    apply intervalIntegral.integral_lt_integral_of_continuousOn_of_le_of_exists_lt hb
      (continuous_const.mul hw).continuousOn (hr.mul hw).continuousOn
    · intro x hx
      exact mul_le_mul_of_nonneg_right (mono.monotoneOn ma (hi ⟨hx.1.le,hx.2⟩) hx.1.le) (pos x (hi ⟨hx.1.le,hx.2⟩)).le
    · exact ⟨b,right_mem_Icc.mpr hb.le,mul_lt_mul_of_pos_right (mono ma ib hb) (pos b ib)⟩
  have upper := ray_order wl wh ((div_lt_iff₀ wl).2 H₁) ((lt_div_iff₀ wh).2 H₂)
  have sa : IntervalIntegrable (fun x => r x*w x) volume 0 a := (hr.mul hw).intervalIntegrable _ _
  have sb : IntervalIntegrable (fun x => r x*w x) volume a b := (hr.mul hw).intervalIntegrable _ _
  have wa : IntervalIntegrable w volume 0 a := hw.intervalIntegrable _ _
  have wb : IntervalIntegrable w volume a b := hw.intervalIntegrable _ _
  rwa [intervalIntegral.integral_add_adjacent_intervals sa sb, intervalIntegral.integral_add_adjacent_intervals wa wb] at upper

theorem two_arrival_contradiction {W₁ W₂ I₁ I₂ C : ℝ} (h₁ : W₁≠0) (h₂ : W₂≠0) (hC : C≠0)
    (order : I₁/W₁<I₂/W₂) (first : C*I₁=W₁) : C*I₂≠W₂ := by
  intro second
  have f : I₁/W₁=1/C := (div_eq_div_iff h₁ hC).2 (by linarith [first])
  have g : I₂/W₂=1/C := (div_eq_div_iff h₂ hC).2 (by linarith [second])
  linarith

theorem flat_vacuum_subtraction (L Lref J : ℝ) : (L-J)-(Lref-J)=L-Lref := by ring

theorem TT_scalar_source {k : Fin 3 → ℝ} {e : Fin 3 → Fin 3 → ℝ}
    (trace : ∑ i, e i i=0) (transverse : ∀ i, ∑ j, e i j*k j=0) (A B : ℝ) :
    A*(∑ i, e i i)+B*(∑ i, k i*(∑ j, e i j*k j))=0 := by simp [trace,transverse]


theorem localized_fourth_jet {v : ℝ} (hv : v≠0) (b a c d : ℝ) :
    (b/v^4)*v^4+6*0*v^2*a+3*0*a^2+4*0*v*c+0*d=b := by field_simp; ring

theorem improvement_operator_bound {y : ℝ} (h0 : 0≤y) (h1 : y≤1) :
    0≤y^2*(1-y)^6 ∧ y^2*(1-y)^6≤(27/256:ℝ)^2 := by
  have cert : 27-256*y*(1-y)^3=(4*y-1)^2*((4*y-5)^2+2) := by ring
  have non : 0≤y*(1-y)^3 := mul_nonneg h0 (pow_nonneg (sub_nonneg.mpr h1) 3)
  have ub : y*(1-y)^3≤27/256 := by
    nlinarith [mul_nonneg (sq_nonneg (4*y-1)) (show 0≤(4*y-5)^2+2 by positivity)]
  have ub2 : (y*(1-y)^3)^2≤(27/256:ℝ)^2 := by gcongr
  constructor
  · positivity
  · convert ub2 using 1; ring

theorem spectroscopic_gap (a b J : ℝ) : (b+J)-(a+J)=b-a := by ring

theorem normalized_weight {ι : Type*} (s : Finset ι) (E : ι → ℝ) (i : ι) (β J : ℝ) :
    Real.exp (-β*(E i+J))/(∑ j ∈ s, Real.exp (-β*(E j+J)))=
    Real.exp (-β*E i)/(∑ j ∈ s, Real.exp (-β*E j)) := by
  have h (v : ℝ) : Real.exp (-β*(v+J))=Real.exp (-β*J)*Real.exp (-β*v) := by
    rw [← Real.exp_add]; congr 1; ring
  simp only [h]
  rw [← Finset.mul_sum]
  exact mul_div_mul_left _ _ (Real.exp_ne_zero _)

theorem effective_mixing {a b v r : ℝ} (hp : a+b≠0) (hv : v≠0) :
    ((a*v+b*r)/(a+b))/v=1+(b/(a+b))*(r/v-1) := by field_simp; ring

theorem heavy_branch_schur (A B D x : ℝ) :
    (A-x)*(D-x)-B^2=x^2-(A+D)*x+A*D-B^2 := by ring

theorem mixed_arrival_sign {f z : ℝ} (hf : 0<f) (hz : 0<z) :
    1<1+f*((1+z)^4-1) := by
  have hpow : (1:ℝ)^4<(1+z)^4 := by gcongr; linarith
  nlinarith [mul_pos hf (show 0<(1+z)^4-1 by nlinarith)]

end CurrentCones
#print axioms CurrentCones.harmonic_clock
#print axioms CurrentCones.coordinate_light
#print axioms CurrentCones.physical_speed
#print axioms CurrentCones.metric_kinetic_match
#print axioms CurrentCones.sign_orientations
#print axioms CurrentCones.vacuum_action
#print axioms CurrentCones.vacuum_volume
#print axioms CurrentCones.tidal_conversion
#print axioms CurrentCones.tidal_deceleration
#print axioms CurrentCones.vacuum_tide_shift
#print axioms CurrentCones.improvement_tide_shift
#print axioms CurrentCones.prescribe_tide
#print axioms CurrentCones.same_clock_opposite_tides
#print axioms CurrentCones.euclidean_improvement_divergence
#print axioms CurrentCones.conserved_cell
#print axioms CurrentCones.weyl_potential
#print axioms CurrentCones.improved_electric_weyl
#print axioms CurrentCones.on_shell_shear
#print axioms CurrentCones.tensor_projector
#print axioms CurrentCones.pencil_basis
#print axioms CurrentCones.two_luminal_roots
#print axioms CurrentCones.factorized_shared_cone
#print axioms CurrentCones.wave_clock_redshift
#print axioms CurrentCones.radiative_coupling
#print axioms CurrentCones.rate_reparam
#print axioms CurrentCones.ray_order
#print axioms CurrentCones.increasing_path_average
#print axioms CurrentCones.two_arrival_contradiction
#print axioms CurrentCones.flat_vacuum_subtraction
#print axioms CurrentCones.TT_scalar_source
#print axioms CurrentCones.localized_fourth_jet
#print axioms CurrentCones.improvement_operator_bound
#print axioms CurrentCones.spectroscopic_gap
#print axioms CurrentCones.normalized_weight
#print axioms CurrentCones.effective_mixing
#print axioms CurrentCones.heavy_branch_schur
#print axioms CurrentCones.mixed_arrival_sign
