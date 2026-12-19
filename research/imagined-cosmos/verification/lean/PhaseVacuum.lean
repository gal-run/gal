import Mathlib
open MeasureTheory Set Filter
open scoped BigOperators Topology
noncomputable section
namespace PhaseVacuum

def coeffT (a b c : ℝ) := a+b+c
def coeffS (a b c : ℝ) := a*b+b*c+c*a
def orbit (a b : ℝ) := a^2+a*b+b^2

theorem positive_polynomial (q a b c : ℝ) :
    (q+a)*(q+b)*(q+c)=q^3+coeffT a b c*q^2+coeffS a b c*q+a*b*c := by
  unfold coeffT coeffS;ring

theorem psd_spectrum_iff (a b c : ℝ) :
    0≤a ∧ 0≤b ∧ 0≤c ↔ 0≤coeffT a b c ∧ 0≤coeffS a b c ∧ 0≤a*b*c := by
  constructor
  · rintro ⟨ha,hb,hc⟩;unfold coeffT coeffS;exact ⟨by positivity,by positivity,by positivity⟩
  · rintro ⟨ht,hs,hd⟩
    have pos : ∀ q : ℝ, 0 < q → 0 < (q+a)*(q+b)*(q+c) := by
      intro q hq;rw [positive_polynomial]
      have p:=mul_nonneg ht (sq_nonneg q)
      have r:=mul_nonneg hs hq.le
      linarith [show 0<q^3 by positivity]
    refine ⟨?_,?_,?_⟩
    · by_contra! h;have hh:=pos (-a) (by linarith);simp at hh
    · by_contra! h;have hh:=pos (-b) (by linarith);simp at hh
    · by_contra! h;have hh:=pos (-c) (by linarith);simp at hh

theorem gauge_invariance (x y z r s t : ℂ)
    (hr : r*star r=1) (hs : s*star s=1) (ht : t*star t=1) :
    (r*x*star s)*(s*y*star t)*(t*z*star r)=x*y*z := by
  calc
    _ = (r*star r)*(s*star s)*(t*star t)*(x*y*z) := by ring
    _ = _ := by rw [hr,hs,ht];ring

theorem cycle_determinant (a b c u v : ℝ) (z : ℂ) :
    Matrix.det (!![(a:ℂ), (u:ℂ), star z; (u:ℂ), (b:ℂ), (v:ℂ); z, (v:ℂ), (c:ℂ)]) =
      ((a*b*c-a*v^2-b*Complex.normSq z-c*u^2+2*u*v*z.re : ℝ):ℂ) := by
  rw [Matrix.det_fin_three];apply Complex.ext <;>
    simp [pow_two,Complex.mul_re,Complex.mul_im,Complex.normSq_apply] <;> ring

theorem threshold_product (a b c s J re : ℝ)
    (minimum : (s+a)*(s+b)*(s+c)-(2*J+2*re)=0) :
    (s+a)*(s+b)*(s+c)=2*(J+re) := by linarith

theorem oscillation_circle (x y z : ℝ) :
    orbit (y-x) (z-y)=(coeffT x y z)^2-3*coeffS x y z := by
  unfold orbit coeffT coeffS;ring

theorem clock_finite (a b c p q r : ℝ) (ht : coeffT a b c=coeffT p q r)
    (hs : coeffS a b c=coeffS p q r) :
    orbit (b-a) (c-b)=orbit (q-p) (r-q) := by rw [oscillation_circle,oscillation_circle,ht,hs]

theorem root_response (a b c da db dc : ℝ) :
    (a-b)*(a-c)*da =
       (da*b*c+a*db*c+a*b*dc)-a*((b+c)*da+(c+a)*db+(a+b)*dc)+a^2*(da+db+dc) := by ring

theorem stationary_trace_root (a b c da db dc D : ℝ)
    (h1 : da+db+dc=0) (h2 : (b+c)*da+(c+a)*db+(a+b)*dc=0)
    (h3 : da*b*c+a*db*c+a*b*dc=D) :
    (a-b)*(a-c)*da=D := by rw [root_response,h1,h2,h3];ring

theorem jarlskog_response (a b c da j : ℝ) (h1 : a≠b) (h2 : a≠c)
    (h : (a-b)*(a-c)*da= -2*j*(b-a)*(c-a)*(c-b)) :
    da= -2*j*(c-b) := by
  apply (mul_left_cancel₀ (mul_ne_zero (sub_ne_zero.mpr h1) (sub_ne_zero.mpr h2)))
  rw [h];ring

theorem clock_tangent (a b da db : ℝ) (nonzero : 2*b+a≠0)
    (h : (2*a+b)*da+(a+2*b)*db=0) :
    db= -(b+2*a)/(2*b+a)*da := by
  calc
    db = (-(b+2*a)*da)/(2*b+a) := (eq_div_iff nonzero).2 (by linarith only [h])
    _ = _ := by ring

theorem mass_sum_identity (a b c : ℝ) :
    ((a+b+c)^2-coeffT (a^2) (b^2) (c^2))^2-4*coeffS (a^2) (b^2) (c^2) =
      8*(a+b+c)*(a*b*c) := by unfold coeffT coeffS;ring

theorem three_epoch_affine (u v t C B a b c : ℝ) :
    (1-t)*(a+C+B*u)+t*(c+C+B*v)-(b+C+B*((1-t)*u+t*v)) =
    (1-t)*a+t*c-b := by ring

theorem midpoint_strict (a b : ℝ) (ha : 0<a) (hb : 0<b) (hd : a≠b) :
    0 < 2*Real.log ((a+b)/2)-Real.log a-Real.log b := by
  have hc : 0 < (a+b)/2 := by positivity
  have hh : a*b<((a+b)/2)*((a+b)/2) := by nlinarith [sq_pos_of_ne_zero (sub_ne_zero.mpr hd)]
  have h:=Real.strictMonoOn_log (show a*b∈Ioi 0 from mul_pos ha hb)
    (show ((a+b)/2)*((a+b)/2)∈Ioi 0 from mul_pos hc hc) hh
  rw [Real.log_mul ha.ne' hb.ne',Real.log_mul hc.ne' hc.ne'] at h;linarith

theorem midpoint_integrated {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (u v : X → ℝ)
    (pos : ∀ x, 0 < u x ∧ 0 < v x)
    (w : X → ℝ) (hw : ∀ x, 0 ≤ w x)
    (h : ∀ x, u x ≠ v x) :
    0 ≤ ∫ x, w x*(2*Real.log ((u x+v x)/2)-Real.log (u x)-Real.log (v x)) ∂μ := by
  exact integral_nonneg fun x => mul_nonneg (hw x) (midpoint_strict _ _ (pos x).1 (pos x).2 (h x)).le

theorem ultraviolet_tail (q δ P : ℝ) (hq : 0<q) (hd : 0≤δ) (hp : q^3≤P) :
    0 ≤ q*Real.log (1+δ/P) ∧ q*Real.log (1+δ/P) ≤ δ/q^2 := by
  have hP : 0<P := lt_of_lt_of_le (by positivity) hp
  have rat:=div_nonneg hd hP.le
  have hi:=Real.log_le_sub_one_of_pos (show 0<1+δ/P by linarith)
  have d:=div_le_div_of_nonneg_left hd (show 0<q^3 by positivity) hp
  constructor
  · exact mul_nonneg hq.le (Real.log_nonneg (by linarith))
  · calc
      _ ≤ q*(δ/q^3) := mul_le_mul_of_nonneg_left (by linarith) hq.le
      _ = _ := by field_simp [hq.ne']

theorem finite_endpoint (q δ S P : ℝ) (hq : 0<q) (hs : 0<S) (hd : 0≤δ)
    (hp : S*q≤P) : q*Real.log (1+δ/P) ≤ δ/S := by
  have hP : 0<P := lt_of_lt_of_le (mul_pos hs hq) hp
  have hi:=Real.log_le_sub_one_of_pos (show 0<1+δ/P by positivity)
  have d:=div_le_div_of_nonneg_left hd (mul_pos hs hq) hp
  calc
    _ ≤ q*(δ/(S*q)) := mul_le_mul_of_nonneg_left (by linarith) hq.le
    _ = _ := by field_simp [hq.ne',hs.ne']

theorem zero_mode_shift (ρ P C : ℝ) :
    -(ρ+C+3*(P-C))= -(ρ+3*P)+2*C := by ring

theorem quadratic_counterexample (a b x c : ℝ) :
    c*(a-a)*(a-b)=0 ∧ c*(b-a)*(b-b)=0 ∧
      c*(x-a)*(x-b)=c*(x^2-(a+b)*x+a*b) := by
  refine ⟨by simp,by simp,?_⟩
  ring

theorem canonical_potential_difference (p₁ p₂ ρ₁ ρ₂ K₁ K₂ V₁ V₂ : ℝ)
    (h1 : ρ₁=K₁+V₁) (h2 : p₁=K₁-V₁) (h3 : ρ₂=K₂+V₂) (h4 : p₂=K₂-V₂) :
    ((ρ₂-p₂)-(ρ₁-p₁))/2=V₂-V₁ := by linarith

theorem phase_force_numerator (r j z : ℝ) (h : z^2=r^2+j^2) (hr : 0<r) :
    2*(z-r) ≤ j^2/r := by
  apply (le_div_iff₀ hr).2
  nlinarith [sq_nonneg (z-r)]

theorem normal_integrand_ceiling (q P r j z : ℝ) (hq : 0≤q) (hp : 0<P)
    (hr : 0<r) (hz : r≤z) (h : z^2=r^2+j^2) :
    q*Real.log (1+2*(z-r)/P) ≤ q*(j^2/r)/P := by
  have hm:=phase_force_numerator r j z h hr
  have ht : 0≤2*(z-r)/P := div_nonneg (by linarith) hp.le
  have hlog:=Real.log_le_sub_one_of_pos (show 0<1+2*(z-r)/P by linarith)
  calc
    _ ≤ q*((j^2/r)/P) := mul_le_mul_of_nonneg_left (by linarith [div_le_div_of_nonneg_right hm hp.le]) hq
    _ = _ := by ring

theorem minimum_shift_binds (s a b r z : ℝ) (hz : r≤z)
    (psd : 2 * (z+r) ≤ s * (s+a) * (s+b)) : 4 * r ≤ s * (s+a) * (s+b) := by linarith

theorem resolvent_partial_fractions (q a b c : ℝ) (hab : a≠b) (hac : a≠c)
    (hbc : b≠c) (ha : q+a≠0) (hb : q+b≠0) (hc : q+c≠0) :
    q/((q+a)*(q+b)*(q+c)) =
    -a/((b-a)*(c-a))/(q+a)-b/((a-b)*(c-b))/(q+b)-c/((a-c)*(b-c))/(q+c) := by
  field_simp [sub_ne_zero.mpr hab,sub_ne_zero.mpr hab.symm,sub_ne_zero.mpr hac,
    sub_ne_zero.mpr hac.symm,sub_ne_zero.mpr hbc,sub_ne_zero.mpr hbc.symm,ha,hb,hc];ring

theorem finite_trace_cancellation (a b c x y z : ℝ)
    (h1 : coeffT a b c=coeffT x y z) (h2 : coeffS a b c=coeffS x y z) :
    a^2+b^2+c^2=x^2+y^2+z^2 := by
  have hi : a^2+b^2+c^2=(coeffT a b c)^2-2*coeffS a b c := by unfold coeffT coeffS;ring
  rw [hi,h1,h2];unfold coeffT coeffS;ring

theorem cubic_local_term (a b c x y z : ℝ) (h1 : coeffT a b c=coeffT x y z)
    (h2 : coeffS a b c=coeffS x y z) :
    a^3+b^3+c^3-(x^3+y^3+z^3)=3*(a*b*c-x*y*z) := by
  have hi : ∀ u v w : ℝ, u^3+v^3+w^3=(coeffT u v w)^3-3*(coeffT u v w)*coeffS u v w+3*u*v*w := by
    intro u v w;unfold coeffT coeffS;ring
  rw [hi a b c,hi x y z,h1,h2];ring

theorem threshold_light_mode {u p D h : ℝ → ℝ} {l : Filter ℝ} {j S : ℝ}
    (hS : S ≠ 0) (hd : Tendsto (fun x => D x / h x ^ 2) l (𝓝 j))
    (hp : Tendsto p l (𝓝 S))
    (factor : ∀ᶠ x in l, (D x / h x ^ 2) / p x = u x / h x ^ 2) :
    Tendsto (fun x => u x / h x ^ 2) l (𝓝 (j/S)) := (hd.div hp hS).congr' factor

theorem light_singular_coefficient {r : ℝ → ℝ} {l : Filter ℝ} {a g : ℝ}
    (hr : Tendsto r l (𝓝 a)) :
    Tendsto (fun x => -(g/(64*Real.pi^2)) * (r x)^2) l
      (𝓝 (-(g/(64*Real.pi^2))*a^2)) := tendsto_const_nhds.mul (hr.pow 2)

theorem mass_sum_monotone_numerator (a b c : ℝ) (ha : 0<a) (hb : 0<b) (hc : 0<c) :
    0 < (a*b+b*c+c*a)*(a+b+c)-a*b*c := by
  nlinarith only [show 0<a^2*b by positivity,show 0<a^2*c by positivity,
    show 0<b^2*a by positivity,show 0<b^2*c by positivity,show 0<c^2*a by positivity,
    show 0<c^2*b by positivity,show 0<a*b*c by positivity]

theorem drift_clock_uncertainty (a b k va vb cov : ℝ) :
    (va-2*k*cov+k^2*vb)+(a-k*b)^2 =
    (va+a^2)-2*k*(cov+a*b)+k^2*(vb+b^2) := by ring

theorem scalar_spectral_factor (p q x y : ℝ) (unit : x^2+y^2=1) :
    (p+q*x)^2+(q*y)^2=p^2+q^2+2*p*q*x := by
  nlinarith only [show q^2*(x^2+y^2)=q^2 by rw [unit];ring]

theorem reciprocal_factor (p q x y : ℝ) (unit : x^2+y^2=1) :
    (p+q*x)^2+(q*y)^2=(q+p*x)^2+(p*y)^2 := by
  rw [scalar_spectral_factor p q x y unit,scalar_spectral_factor q p x y unit];ring

theorem endpoint_factor_coefficients (l h : ℝ) :
    (((h+l)/2)^2+((h-l)/2)^2)+2*((h+l)/2)*((h-l)/2)=h^2 ∧
    (((h+l)/2)^2+((h-l)/2)^2)-2*((h+l)/2)*((h-l)/2)=l^2 := by constructor <;> ring

theorem schur_phase_factor (d a c u v r x : ℝ) (hd : d≠0) (hH : d*a-u^2≠0) :
    c-r^2/d-(v^2-2*v*u*r*x/d+(u*r/d)^2)/(a-u^2/d) =
    (d*a*c-d*v^2-a*r^2-c*u^2+2*u*v*r*x)/(d*a-u^2) := by
  have hp : a-u^2/d≠0 := by
    intro h;apply hH;field_simp [hd] at h;nlinarith
  field_simp [hd,hp,hH];ring

theorem logarithmic_threshold_shape {r h : ℝ → ℝ} {l : Filter ℝ} {a : ℝ}
    (ha : 0<a) (hr : Tendsto r l (𝓝 a))
    (ht : Tendsto (fun x => 1 / Real.log ((h x)^2)) l (𝓝 0))
    (regular : ∀ᶠ x in l, r x ≠ 0 ∧ h x ≠ 0 ∧ Real.log ((h x)^2) ≠ 0) :
    Tendsto (fun x => ((r x*(h x)^2)^2 * Real.log (r x*(h x)^2)) /
      ((h x)^4 * Real.log ((h x)^2))) l (𝓝 (a^2)) := by
  have hl : Tendsto (fun x => Real.log (r x)) l (𝓝 (Real.log a)) :=
    (Real.continuousAt_log ha.ne').tendsto.comp hr
  have hm := (hr.pow 2).mul (tendsto_const_nhds (x := (1:ℝ)) |>.add (hl.mul ht))
  have htgt : a^2*(1+Real.log a*0)=a^2 := by ring
  rw [htgt] at hm
  apply hm.congr'
  filter_upwards [regular] with x hx
  rw [Real.log_mul hx.1 (pow_ne_zero 2 hx.2.1)]
  obtain ⟨_,hh,hn⟩:=hx
  generalize hL : Real.log ((h x)^2) = L at hn ⊢
  field_simp [hh,hn]
  ring

end PhaseVacuum

#print axioms PhaseVacuum.positive_polynomial
#print axioms PhaseVacuum.psd_spectrum_iff
#print axioms PhaseVacuum.gauge_invariance
#print axioms PhaseVacuum.cycle_determinant
#print axioms PhaseVacuum.threshold_product
#print axioms PhaseVacuum.oscillation_circle
#print axioms PhaseVacuum.clock_finite
#print axioms PhaseVacuum.root_response
#print axioms PhaseVacuum.stationary_trace_root
#print axioms PhaseVacuum.jarlskog_response
#print axioms PhaseVacuum.clock_tangent
#print axioms PhaseVacuum.mass_sum_identity
#print axioms PhaseVacuum.three_epoch_affine
#print axioms PhaseVacuum.midpoint_strict
#print axioms PhaseVacuum.midpoint_integrated
#print axioms PhaseVacuum.ultraviolet_tail
#print axioms PhaseVacuum.finite_endpoint
#print axioms PhaseVacuum.zero_mode_shift
#print axioms PhaseVacuum.quadratic_counterexample
#print axioms PhaseVacuum.canonical_potential_difference
#print axioms PhaseVacuum.phase_force_numerator
#print axioms PhaseVacuum.normal_integrand_ceiling
#print axioms PhaseVacuum.minimum_shift_binds
#print axioms PhaseVacuum.resolvent_partial_fractions
#print axioms PhaseVacuum.finite_trace_cancellation
#print axioms PhaseVacuum.cubic_local_term
#print axioms PhaseVacuum.threshold_light_mode
#print axioms PhaseVacuum.light_singular_coefficient
#print axioms PhaseVacuum.mass_sum_monotone_numerator
#print axioms PhaseVacuum.drift_clock_uncertainty
#print axioms PhaseVacuum.scalar_spectral_factor
#print axioms PhaseVacuum.reciprocal_factor
#print axioms PhaseVacuum.endpoint_factor_coefficients
#print axioms PhaseVacuum.schur_phase_factor
#print axioms PhaseVacuum.logarithmic_threshold_shape
