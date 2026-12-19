import Mathlib

/-! A positive-sheet closed FLRW counterexample for the square-root clock rival.
The reduced dust + gravity + scalar equations are hypotheses of the calculation.
No axiom identifies this action, curvature or acceleration scale with nature. -/
namespace CollapseChart

noncomputable section

def fieldSpeed (s e t : ℝ) := 2*s-4*e*t^2
def ham (s e p A : ℝ) := 2*s*p+2*e*A+e*A^2/p
def cone (e p t h td v : ℝ) := e*(24*p*t^2+4*h*t-4*td-v)/(3*v*(p+e))
def cubic (x g : ℝ) := x^3-3*g*x+2
def witnessCurvature (e t : ℝ) := 1-2*t-4*e*t^2
def witnessCone (e s t : ℝ) := (44*e*t^2+4*t-2*s)/(9*fieldSpeed s e t)
def bump (A : ℝ) := A^2*expNegInvGlue (4*A)

theorem legendre_identity (s e p t : ℝ) (hp : p ≠ 0) :
    p*fieldSpeed s e t-ham s e p (-2*p*t) = (-2*p*t)*(-2*e+4*e*t) := by
  unfold fieldSpeed ham
  field_simp
  ring

theorem scalar_charge_velocity (s e p t : ℝ) (hp : p ≠ 0) :
    2*s-e*(-2*p*t)^2/p^2 = fieldSpeed s e t := by
  unfold fieldSpeed
  field_simp
  ring

theorem mixed_hessian (e p A : ℝ) (hp : 0 < p) (he : 0 < e) :
    2*e*A^2/p^3-(2*e*A/p^2)^2/(2+2*e/p) = 2*e*A^2/(p^2*(p+e)) := by
  have hpe : p+e ≠ 0 := by positivity
  have hmul : 2*p+2*e ≠ 0 := by positivity
  field_simp
  ring

theorem density (s e p h : ℝ) (hp : p ≠ 0) :
    ham s e p (1-h)+h*(2*e+2*e*(1-h)/p) = 2*s*p+2*e+e/p*(1-h^2) := by
  unfold ham
  field_simp
  ring

theorem bump_zero (A : ℝ) (hA : A ≤ 0) : bump A = 0 := by
  simp [bump, expNegInvGlue.zero_of_nonpos (show 4*A ≤ 0 by linarith)]

theorem bump_changes_positive_side (A : ℝ) (hA : 0 < A) : 0 < bump A := by
  exact mul_pos (sq_pos_of_pos hA) (expNegInvGlue.pos_of_pos (by positivity))

theorem bump_smooth : ∀ n : ℕ, ContDiff ℝ n bump := by
  intro n
  have hf : ContDiff ℝ (n : WithTop ℕ∞) expNegInvGlue := expNegInvGlue.contDiff (n := (n : ℕ∞))
  exact (contDiff_id.pow 2).mul (hf.comp (contDiff_const.mul contDiff_id))

theorem finite_spatial_current (e t D v : ℝ) (ht : t ≠ 0) (hv : v ≠ 0) :
    (-8*e*t*D)/(6*t*v) = -4*e*D/(3*v) := by
  field_simp
  ring

theorem contact_kinetic (p e v : ℝ) (hv : v ≠ 0) (he : e ≠ 0) :
    3*v^2*(p+e)/(e*(0-v)^2) = 3*(p+e)/e := by
  field_simp
  ring

theorem contact_cone (e p dh v : ℝ) (hp : p ≠ 0) :
    cone e p 0 1 (dh/(2*p)) v = e*(-2*dh/p-v)/(3*v*(p+e)) := by
  unfold cone
  congr 1
  field_simp
  ring

theorem contact_rejects_upward (e p dh v : ℝ) (he : 0 < e) (hp : 0 < p)
    (hv : 0 < v) (hd : 0 ≤ dh) : cone e p 0 1 (dh/(2*p)) v < 0 := by
  rw [contact_cone _ _ _ _ hp.ne']
  apply div_neg_of_neg_of_pos
  · apply mul_neg_of_pos_of_neg he
    have hh : -2*dh/p ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by nlinarith) hp.le
    linarith
  · positivity

theorem grazing_value (e p s : ℝ) (he : 0 < e) (hp : 0 < p) (hs : 0 < s) :
    cone e p 0 1 0 (2*s) = -e/(3*(p+e)) := by
  unfold cone
  field_simp
  ring

theorem contact_density_sign (e p m T s : ℝ) (he : 0 < e) (hp : 0 < p) (hs : 0 < s) :
    (0 < e*(m-2*(T-1+(2+s)*e))/(6*s*(p+e)^2)) ↔ 2*(T-1+(2+s)*e) < m := by
  rw [div_pos_iff_of_pos_right (by positivity), mul_pos_iff_of_pos_left he]
  exact sub_pos

theorem cubic_decomposition (x g : ℝ) :
    cubic x g = (x-1)^2*(x+2)+3*(1-g)*x := by unfold cubic; ring

theorem uniformly_above_contact (x g : ℝ) (hx : 0 < x) (hg : g < 1) :
    0 < cubic x g := by
  rw [cubic_decomposition]
  have h1 : 0 ≤ (x-1)^2*(x+2) := by positivity
  have h2 : 0 < 3*(1-g)*x := by have := sub_pos.mpr hg; positivity
  linarith

theorem curvature_to_background (e x g : ℝ) (hx : 0 < x) :
    4*e/x^3+2*e-6*e*g/x^2 = 2*e*cubic x g/x^3 := by
  unfold cubic
  field_simp
  ring

theorem original_sheet_global (e x g : ℝ) (he : 0 < e) (hx : 0 < x) (hg : g < 1) :
    0 < (4*e/x^3)/(4*e/x^3+2*e)*(4*e/x^3+2*e-6*e*g/x^2) := by
  rw [curvature_to_background e x g hx]
  have := uniformly_above_contact x g hx hg
  positivity

theorem witness_curvature_range (e : ℝ) (he : 0 < e) (hm : e ≤ 1/10) :
    0 < witnessCurvature e (1/40) ∧ witnessCurvature e (1/40) < 1 := by
  unfold witnessCurvature
  constructor <;> linarith

theorem witness_field_positive (e : ℝ) (hm : e ≤ 1/10) :
    0 < fieldSpeed (3/10) e (1/40) := by unfold fieldSpeed; linarith

theorem witness_cone_reduction (e s t : ℝ) (he : e ≠ 0) :
    cone e (2*e) t (1+4*e*t) (6*e*t^2) (fieldSpeed s e t) = witnessCone e s t := by
  unfold cone witnessCone fieldSpeed
  by_cases hv : 2*s-4*e*t^2 = 0
  · rw [hv]; simp
  · have h3 : 2*e+e ≠ 0 := by intro hh; apply he; linarith
    field_simp
    ring

theorem witness_satisfies_background (e t : ℝ) (_he : 0 < e) :
    (1+4*e*t)^2-1 = (4*e)/(4*e+2*e)*(4*e+2*e-6*e*witnessCurvature e t) := by
  unfold witnessCurvature
  field_simp
  ring

theorem witness_raychaudhuri (e t : ℝ) (he : 0 < e) :
    let h := 1+4*e*t
    let K := 6*e*witnessCurvature e t
    let dh := (2*K-12*e-3*(e/(2*e))*(h^2-1))/(2*(1+e/(2*e)))
    dh/(4*e)+3*h*t = 6*e*t^2 := by
  dsimp
  unfold witnessCurvature
  field_simp
  ring

theorem original_negative_speed (e : ℝ) (hm : e ≤ 1/10) :
    witnessCone e (3/10) (1/40) < 0 := by
  unfold witnessCone
  apply div_neg_of_neg_of_pos
  · linarith
  · have := witness_field_positive e hm; positivity

theorem admissible_counterexample (e : ℝ) (he : 0 < e) (hm : e ≤ 1/10) :
    ∃ g : ℝ, (0 < g ∧ g < 1) ∧
      (∀ x : ℝ, 0 < x → 0 < (4*e/x^3)/(4*e/x^3+2*e)*(4*e/x^3+2*e-6*e*g/x^2)) ∧
      (1+4*e*(1/40))^2-1 = (4*e)/(4*e+2*e)*(4*e+2*e-6*e*g) ∧
      0 < fieldSpeed (3/10) e (1/40) ∧
      cone e (2*e) (1/40) (1+4*e*(1/40)) (6*e*(1/40)^2) (fieldSpeed (3/10) e (1/40)) < 0 := by
  obtain ⟨hlo,hhi⟩ := witness_curvature_range e he hm
  refine ⟨_, ⟨hlo,hhi⟩, fun x hx => original_sheet_global e x _ he hx hhi,
    witness_satisfies_background e _ he, witness_field_positive e hm, ?_⟩
  rw [witness_cone_reduction e _ _ he.ne']
  exact original_negative_speed e hm

theorem grazing_scale (D L a : ℝ) (hD : D = 2*L*a^3) :
    (3*L*a^2)^3 = 27*D^2*L/4 := by rw [hD]; ring

theorem quartic_band (b M z : ℝ) (hM : 0 < M) (hz : 0 < z) :
    z^2 < b*M^2 ↔ -b*z^2+z^4/M^2 < 0 := by
  have hM2 : 0 < M^2 := by positivity
  constructor
  · intro hu
    have h := mul_pos (show 0 < z^2 by positivity) (sub_pos.mpr hu)
    have hd : z^4/M^2 < b*z^2 := (div_lt_iff₀ hM2).mpr (by nlinarith)
    linarith
  · intro h
    have hd := (div_lt_iff₀ hM2).mp (show z^4/M^2 < b*z^2 by linarith)
    by_contra! hn
    have := mul_nonneg (show 0 ≤ z^2 by positivity) (sub_nonneg.mpr hn)
    nlinarith

theorem quartic_peak (b M z : ℝ) (hM : M ≠ 0) :
    -b*z^2+z^4/M^2 = (z^2-b*M^2/2)^2/M^2-b^2*M^2/4 := by
  field_simp
  ring

/-! General smooth Legendre germs at fixed positive charge. F, B=F', and J=F'' can vary with z. -/
def familyRate (p z h v B J m T : ℝ) :=
  (6*h*p*z+2*h^2+m-2*T+v*p-2*B)/(2*p+J)
def familyKinetic (p z h v J : ℝ) :=
  3*v^2*(1+2*p/J)/(v+2*h*z)^2
def familyGradient (h Y Yd chi : ℝ) := h*Y+Yd-1+chi*Y^2

theorem family_constraint_slope (p h B J : ℝ) (hp : p ≠ 0) :
    2*h-p*B*(-1/p)-B-h*J*(-1/p) = h*(2+J/p) := by
  field_simp
  ring

theorem family_tangent_data (v L T B : ℝ) (hv : v ≠ 0) (hL : L = T-1+B) :
    let p := L/v
    let m := L
    1+3*L-T-m-p*v-B = 0 ∧ 2*(3*L)-3*m-3*p*v = 0 := by
  dsimp
  constructor
  · field_simp
    nlinarith
  · field_simp
    ring

theorem family_tangent_rate (p v J m B T : ℝ) (h : m+p*v = 2*(T-1+B)) :
    familyRate p 0 1 v B J m T = 0 := by
  unfold familyRate
  have hnum : 6*1*p*0+2*(1:ℝ)^2+m-2*T+v*p-2*B = 0 := by nlinarith
  rw [hnum,zero_div]

theorem family_reciprocal_derivative_at_tangent (h z v : ℝ → ℝ) (x H V Hd Vd : ℝ)
    (hz : z x = 0) (hv : v x = V) (hh : h x = H) (hn : V ≠ 0)
    (dz : HasDerivAt z 0 x) (dv : HasDerivAt v Vd x) (dh : HasDerivAt h Hd x) :
    HasDerivAt (fun t => 2*z t/(v t+2*h t*z t)) 0 x := by
  have d1 := dz.const_mul 2
  have d2 := dv.add ((dh.const_mul 2).mul dz)
  have hg : v x+2*h x*z x ≠ 0 := by simpa [hz,hv] using hn
  have dd := d1.div d2 hg
  change HasDerivAt (fun t => 2*z t/(v t+2*h t*z t)) _ x at dd
  simpa [hz,hh,hv] using dd

theorem family_tangent_gradient (h chi : ℝ) : familyGradient h 0 0 chi = -1 := by
  unfold familyGradient
  ring

theorem one_sided_negative_of_continuous (G : ℝ → ℝ) (x : ℝ) (hc : ContinuousAt G x)
    (he : G x = -1) : ∀ᶠ t in nhds x, G t < 0 := by
  exact hc.eventually_lt continuousAt_const (by rw [he]; norm_num)

theorem family_tangent_kinetic (p v J : ℝ) (hv : v ≠ 0) :
    familyKinetic p 0 1 v J = 3*(1+2*p/J) := by
  unfold familyKinetic
  simp
  field_simp

theorem family_characteristic (p v J : ℝ) (hv : 0 < v) (hJ : 0 < J) (hp : 0 < p) :
    -J*(v/(2*p+J))/(3*v) = -1/(3*(1+2*p/J)) := by
  have hd : 2*p+J ≠ 0 := by positivity
  field_simp
  ring

theorem shape_cannot_repair_tangent (p v J : ℝ) (hv : 0 < v) (hJ : 0 < J) (hp : 0 < p) :
    0 < familyKinetic p 0 1 v J ∧ familyGradient 1 0 0 0 / familyKinetic p 0 1 v J < 0 := by
  rw [family_tangent_kinetic p v J hv.ne', family_tangent_gradient]
  constructor
  · positivity
  · apply div_neg_of_neg_of_pos (by norm_num)
    positivity

theorem cold_global_optimum (u : ℝ) (hu : 0 ≤ u) :
    9*u^4 ≤ (2*u^3+1)^2 := by
  have hf : (2*u^3+1)^2-9*u^4 = (u-1)^2*(2*u+1)*(2*u^3+3*u^2+1) := by ring
  have hi : 0 ≤ (u-1)^2*(2*u+1)*(2*u^3+3*u^2+1) := by positivity
  linarith

theorem curvature_time_trade (e a g mu : ℝ) (hd : mu = 4*e*a^3) :
    (6*e*a^2*g)*a = 3*mu*g/2 := by rw [hd]; ring

theorem charge_slope_at_grazing (p v J m T B : ℝ) (hJ : 0 < J) (hp : 0 < p)
    (hm : m+p*v = 2*(T-1+B)) :
    HasDerivAt (fun u : ℝ => (2+m-2*T+u*v-2*B)/(2*u+J)) (v/(2*p+J)) p := by
  have hd : 2*p+J ≠ 0 := by positivity
  have hN : 2+m-2*T+p*v-2*B = 0 := by linarith
  have dn : HasDerivAt (fun u : ℝ => 2+m-2*T+u*v-2*B) v p := by
    convert (((hasDerivAt_id p).mul_const v).const_add (2+m-2*T)).sub_const (2*B) using 1 <;> simp
  have dg : HasDerivAt (fun u : ℝ => 2*u+J) 2 p := by
    convert ((hasDerivAt_id p).const_mul 2).add_const J using 1 <;> simp
  have dd := dn.div dg hd
  change HasDerivAt (fun u : ℝ => (2+m-2*T+u*v-2*B)/(2*u+J)) _ p at dd
  convert dd using 1
  rw [hN]
  field_simp
  ring

theorem positive_global_clock (h r : ℝ) (hh : 1 < h) (hr : 0 < r) (hroom : r < 1) :
    0 < (1-r)/(1+h) ∧ (1-r)/(1+h) < 1/2 := by
  have hd : 0 < 1+h := by linarith
  constructor
  · exact div_pos (by linarith) hd
  · apply (div_lt_iff₀ hd).mpr
    linarith

theorem positive_global_field_rate (e t : ℝ) (he : 0 < e) (hm : e ≤ 1/10)
    (ht : 0 < t) (hb : t < 1/2) : 0 < fieldSpeed (3/10) e t := by
  have hsq : t^2 < 1/4 := by nlinarith [mul_pos (sub_pos.mpr hb) (show 0 < 1/2+t by linarith)]
  have hprod := mul_lt_mul_of_pos_left hsq he
  unfold fieldSpeed
  nlinarith

end
end CollapseChart

#print axioms CollapseChart.legendre_identity
#print axioms CollapseChart.scalar_charge_velocity
#print axioms CollapseChart.mixed_hessian
#print axioms CollapseChart.density
#print axioms CollapseChart.bump_zero
#print axioms CollapseChart.bump_changes_positive_side
#print axioms CollapseChart.bump_smooth
#print axioms CollapseChart.finite_spatial_current
#print axioms CollapseChart.contact_kinetic
#print axioms CollapseChart.contact_cone
#print axioms CollapseChart.contact_rejects_upward
#print axioms CollapseChart.grazing_value
#print axioms CollapseChart.contact_density_sign
#print axioms CollapseChart.cubic_decomposition
#print axioms CollapseChart.uniformly_above_contact
#print axioms CollapseChart.curvature_to_background
#print axioms CollapseChart.original_sheet_global
#print axioms CollapseChart.witness_curvature_range
#print axioms CollapseChart.witness_field_positive
#print axioms CollapseChart.witness_cone_reduction
#print axioms CollapseChart.witness_satisfies_background
#print axioms CollapseChart.witness_raychaudhuri
#print axioms CollapseChart.original_negative_speed
#print axioms CollapseChart.admissible_counterexample
#print axioms CollapseChart.grazing_scale
#print axioms CollapseChart.quartic_band
#print axioms CollapseChart.quartic_peak
#print axioms CollapseChart.family_constraint_slope
#print axioms CollapseChart.family_tangent_data
#print axioms CollapseChart.family_tangent_rate
#print axioms CollapseChart.family_reciprocal_derivative_at_tangent
#print axioms CollapseChart.family_tangent_gradient
#print axioms CollapseChart.one_sided_negative_of_continuous
#print axioms CollapseChart.family_tangent_kinetic
#print axioms CollapseChart.family_characteristic
#print axioms CollapseChart.shape_cannot_repair_tangent
#print axioms CollapseChart.cold_global_optimum
#print axioms CollapseChart.curvature_time_trade
#print axioms CollapseChart.charge_slope_at_grazing
#print axioms CollapseChart.positive_global_clock
#print axioms CollapseChart.positive_global_field_rate
