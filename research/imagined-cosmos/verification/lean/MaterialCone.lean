import Mathlib

/-! Characteristic cones of the reduced, square-root kinetic-braiding clock.
The scalar is timelike, its kinetic coefficient is positive and the external material is dust. -/
namespace MaterialCone
noncomputable section

def speed (s e t : ℝ) := 2*s-4*e*t^2
def floorM (s e T : ℝ) := 2*(T-1+(2+s)*e)
def shear (x y i j k : ℝ) := x^2+y^2+(-x-y)^2+2*(i^2+j^2+k^2)
def remShear (x norm : ℝ) := (2/3)*norm-x^2
def rate (s e p t m T u norm g : ℝ) :=
 (p*t+4*p^2*t^2-s*p/2+e*p*t^2+e-2*e*t-m/4+(T-1)/2-norm/6-m*u^2/2+
  4*e*g/(3*speed s e t))/(p+e)
def flux (e v g : ℝ) := -4*e*g/(3*v)
def raw (s e p t m T u norm x gp gt : ℝ) :=
 (p+e)*(24*p*t^2+4*(1+2*p*t)*t-4*rate s e p t m T u norm (gp^2+gt^2)-speed s e t-8*x*t)+
 16*e*gp^2/(3*speed s e t)
def geometric (e p t m u norm x : ℝ) :=
 remShear x norm+(x-4*(p+e)*t)^2+m*(1+2*u^2)+12*e*t*(1-e*t)
def completed (s e p t m T u norm x jt : ℝ) :=
 geometric e p t m u norm x-floorM s e T-3*speed s e t*jt^2/e

theorem rest_time_kinetic (p e t : ℝ) (hp : 0 < p) (he : 0 < e) (ht : t ≠ 0) :
    0 < 3*(p+e)/(8*e*t^2) := by positivity

theorem transverse_flux_square (e v g : ℝ) (he : e ≠ 0) (hv : v ≠ 0) :
    3*v*(flux e v g)^2/e = 16*e*g^2/(3*v) := by
  unfold flux
  field_simp
  ring

theorem raw_equals_completed (s e p t m T u norm x gp gt : ℝ)
    (he : 0 < e) (hp : 0 < p) (hv : speed s e t ≠ 0) :
    raw s e p t m T u norm x gp gt =
      completed s e p t m T u norm x (flux e (speed s e t) gt) := by
  unfold completed
  rw [transverse_flux_square _ _ _ he.ne' hv]
  unfold raw rate geometric remShear floorM
  have hpe : p+e ≠ 0 := by positivity
  field_simp
  unfold speed
  ring

theorem arbitrary_shear_remainder (x y i j k : ℝ) :
    remShear x (shear x y i j k) = (x+2*y)^2/3+4*(i^2+j^2+k^2)/3 := by
  unfold remShear shear
  ring

theorem traceless_shear_bound (x y i j k : ℝ) : 0 ≤ remShear x (shear x y i j k) := by
  rw [arbitrary_shear_remainder]
  positivity

theorem preferred_shear_attains (e p t : ℝ) :
    geometric e p t 0 0 (shear (4*(p+e)*t) (-2*(p+e)*t) 0 0 0) (4*(p+e)*t)
    = 12*e*t*(1-e*t) := by unfold geometric remShear shear; ring

theorem timelike_implies_product (s e t : ℝ) (he : 0 < e) (ht : 0 < t)
    (hv : 0 < speed s e t) (hsmall : e*s ≤ 2) : e*t < 1 := by
  unfold speed at hv
  have h := mul_pos hv he
  by_contra! hn
  have h2 := mul_nonneg (sub_nonneg.mpr hn) (show 0 ≤ e*t+1 by positivity)
  nlinarith

theorem local_certificate (s e p t m T u x y i j k jt : ℝ)
    (he : 0 < e) (ht : 0 < t) (hm : 0 ≤ m) (het : e*t < 1)
    (hmargin : floorM s e T+3*speed s e t*jt^2/e ≤ m) :
    0 < completed s e p t m T u (shear x y i j k) x jt := by
  unfold completed geometric
  have hR := traceless_shear_bound x y i j k
  have hS := sq_nonneg (x-4*(p+e)*t)
  have hT : 0 < 12*e*t*(1-e*t) := by have := sub_pos.mpr het; positivity
  have hU : 0 ≤ m*u^2 := by positivity
  nlinarith

theorem loss_requires_transverse_flux (s e p t m T u x y i j k jt : ℝ)
    (he : 0 < e) (ht : 0 < t) (hm : 0 ≤ m) (het : e*t < 1)
    (hl : completed s e p t m T u (shear x y i j k) x jt ≤ 0) :
    m < floorM s e T+3*speed s e t*jt^2/e := by
  by_contra! safe
  exact (not_lt_of_ge hl) (local_certificate _ _ _ _ _ _ _ _ _ _ _ _ _ he ht hm het safe)

theorem radial_safe_at_any_gradient (s e p t m T u x y i j k gp : ℝ)
    (he : 0 < e) (hp : 0 < p) (ht : 0 < t) (hm : 0 ≤ m) (het : e*t < 1)
    (hv : speed s e t ≠ 0) (hfloor : floorM s e T ≤ m) :
    0 < raw s e p t m T u (shear x y i j k) x gp 0 := by
  rw [raw_equals_completed _ _ _ _ _ _ _ _ _ _ _ he hp hv]
  simp only [flux, mul_zero, zero_div]
  apply local_certificate _ _ _ _ _ _ _ _ _ _ _ _ _ he ht hm het
  simpa using hfloor

theorem isotropic_spatial_coeff (s e p t m T : ℝ) :
    geometric e p t m 0 0 0-floorM s e T =
    (16*p^2+32*p*e+4*e^2)*t^2+12*e*t+m-floorM s e T := by
  unfold geometric remShear
  ring

theorem spherical_radial (e p t m u d : ℝ) :
    geometric e p t m u (3*d^2/2) d =
    (d-4*(p+e)*t)^2+m*(1+2*u^2)+12*e*t*(1-e*t) := by
  unfold geometric remShear
  ring

theorem spherical_tangential (e p t m u d : ℝ) :
    geometric e p t m u (3*d^2/2) (-d/2) =
    (d+2*(p+e)*t)^2+12*p*(p+2*e)*t^2+12*e*t+m*(1+2*u^2) := by
  unfold geometric remShear
  ring

theorem all_direction_bound (s e t m jt total : ℝ) (he : 0 < e) (hv : 0 < speed s e t)
    (hb : jt^2 ≤ total) (hs : floorM s e 1+3*speed s e t*total/e ≤ m) :
    floorM s e 1+3*speed s e t*jt^2/e ≤ m := by
  have h := div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left hb (show 0 ≤ 3*speed s e t by positivity)) he.le
  linarith

theorem fixed_shear_minimum (s e p t m T jt : ℝ) :
    completed s e p t m T 0 (shear (4*(p+e)*t) (-2*(p+e)*t) 0 0 0) (4*(p+e)*t) jt =
      m+12*e*t*(1-e*t)-floorM s e T-3*speed s e t*jt^2/e := by
  unfold completed geometric remShear shear
  ring

theorem flux_from_lapse (e t v g : ℝ) (ht : t ≠ 0) (hv : v ≠ 0) :
    -(8*e*t*g/v)/(6*t) = flux e v g := by
  unfold flux
  field_simp
  ring

theorem angular_radial_interpolation (dR dT q : ℝ) (hq : 0 ≤ q) (hu : q ≤ 1)
    (hr : 0 < dR) (ht : 0 < dT) : 0 < q*dR+(1-q)*dT := by
  rcases eq_or_lt_of_le hq with hh|hh
  · simp [← hh, ht]
  · have h1 : 0 < q*dR := by positivity
    have h2 : 0 ≤ (1-q)*dT := by have := sub_nonneg.mpr hu; positivity
    linarith

theorem conserved_mass_shell (m b Rp gamma m0 : ℝ) (hb : b ≠ 0) (hR : Rp ≠ 0)
    (_hg : gamma ≠ 0) (hm : m=m0/(b^2*Rp)) :
    m*(Rp/gamma)*b^2 = m0/gamma := by rw [hm]; field_simp

theorem geometric_acoustic_similarity (e g a H I : ℝ) (hH : H ≠ 0) (ha : a ≠ 0) :
    (H^2*6*e*a^2*g)*(I/(H*a))^2 = 6*e*g*I^2 := by
  field_simp

theorem acoustic_ruler_selection (e D a H I R : ℝ) (hH : H ≠ 0) (ha : a ≠ 0)
    (hm : D=4*e*H^2*a^3) (hr : R=I/(H*a)) : D*H*R^3=4*e*I^3 := by
  rw [hm,hr]
  field_simp

theorem observed_duration_ruler (a x I H R A : ℝ) (ha : a ≠ 0) (hH : H ≠ 0)
    (h1 : R=I/(H*a)) (h2 : A=x*a) : H*A*R=x*I := by
  rw [h1,h2]
  field_simp

theorem same_measured_dust (e a H : ℝ) :
    4*e*(8*H)^2*(a/4)^3 = 4*e*H^2*a^3 := by ring

theorem dimensionless_window_indistinguishable (k R : ℝ) : (2*k)*(R/2)=k*R := by ring

theorem compensating_additive_constant (p z h F B T c : ℝ) (hA : p*z+h=1) :
    T-c+p*(F+c*z)+h*(B+c)=T+p*F+h*B := by
  have h1 := congrArg (fun a : ℝ => c*a) hA
  nlinarith

theorem shift_preserves_clock_speed (F B z c : ℝ) : F+c*z-z*(B+c)=F-z*B := by ring

theorem scalar_shift_in_action (T c k h : ℝ) :
    (1-h)*(k+c)-(T+c)-((1-h)*k-T)=-c*h := by ring

end
end MaterialCone

#print axioms MaterialCone.rest_time_kinetic
#print axioms MaterialCone.transverse_flux_square
#print axioms MaterialCone.raw_equals_completed
#print axioms MaterialCone.arbitrary_shear_remainder
#print axioms MaterialCone.traceless_shear_bound
#print axioms MaterialCone.preferred_shear_attains
#print axioms MaterialCone.timelike_implies_product
#print axioms MaterialCone.local_certificate
#print axioms MaterialCone.loss_requires_transverse_flux
#print axioms MaterialCone.radial_safe_at_any_gradient
#print axioms MaterialCone.isotropic_spatial_coeff
#print axioms MaterialCone.spherical_radial
#print axioms MaterialCone.spherical_tangential
#print axioms MaterialCone.all_direction_bound
#print axioms MaterialCone.fixed_shear_minimum
#print axioms MaterialCone.flux_from_lapse
#print axioms MaterialCone.angular_radial_interpolation
#print axioms MaterialCone.conserved_mass_shell
#print axioms MaterialCone.geometric_acoustic_similarity
#print axioms MaterialCone.acoustic_ruler_selection
#print axioms MaterialCone.observed_duration_ruler
#print axioms MaterialCone.same_measured_dust
#print axioms MaterialCone.dimensionless_window_indistinguishable
#print axioms MaterialCone.compensating_additive_constant
#print axioms MaterialCone.shift_preserves_clock_speed
#print axioms MaterialCone.scalar_shift_in_action
