import Mathlib.Tactic

/-! With dust and curvature measured independently, one free-fall clock jet through
snap leaves at most two values of the vacuum term, and each fixes the horizon. -/
namespace ClockVacuum

noncomputable def second (m k g b a x : ℝ) := m/2+2*b*a^3-k*a+g*a*x^2
noncomputable def third (k g b a v x : ℝ) := 6*b*a^2*v-k*v+g*v*x^2-2*g*a*x^3
noncomputable def fourth (k g b a v w x : ℝ) :=
  12*b*a*v^2+6*b*a^2*w-k*w+g*w*x^2-4*g*v*x^3+6*g*a*x^4

noncomputable def radV (a H : ℝ) := -a*(a*H)
noncomputable def radW (a H q : ℝ) := a*(a*H)^2*(1-q)

/-- The elimination polynomial, written with the two horizon moments P = a γ/u² and
Q = 2a² γ/u³ as arguments. -/
noncomputable def Fpoly (a v w j3 s4 b P Q : ℝ) :=
  48*a^5*v^3*b*P-4*a^4*(v*s4-w*j3)*P-2*a^2*(4*v^2-2*a*w)*Q*P+6*a^2*v*Q^2

/-- The polynomial in the vacuum term alone, once dust and curvature are known. -/
noncomputable def Gq (a v w j3 s4 c d b : ℝ) :=
  Fpoly a v w j3 s4 b (c-2*a^3*b) (4*a^3*v*b+d)

/-- Dust and curvature give the two horizon moments as affine functions of the vacuum. -/
theorem horizon_moments (m k g b a v w x j3 : ℝ)
    (h2 : second m k g b a x = w) (h3 : third k g b a v x = j3) :
    a*(g*x^2) = w-m/2+k*a-2*a^3*b ∧
    2*a^2*(g*x^3) = 4*a^3*v*b+(v*(w-m/2+k*a)-a*k*v-a*j3) := by
  unfold second at h2
  unfold third at h3
  constructor
  · linear_combination h2
  · linear_combination (-a)*h3+v*h2

/-- Every universe with the measured jet has its vacuum term at a root. -/
theorem vacuum_is_root (m k g b a v w x j3 s4 : ℝ)
    (h2 : second m k g b a x = w) (h3 : third k g b a v x = j3)
    (h4 : fourth k g b a v w x = s4) :
    Gq a v w j3 s4 (w-m/2+k*a) (v*(w-m/2+k*a)-a*k*v-a*j3) b = 0 := by
  obtain ⟨eP,eQ⟩ := horizon_moments m k g b a v w x j3 h2 h3
  unfold Gq
  rw [← eP,← eQ]
  unfold Fpoly
  unfold third at h3
  unfold fourth at h4
  linear_combination (4*a^5*(g*x^2))*(v*h4-w*h3)

/-- The polynomial is quadratic in the vacuum term with an explicit leading coefficient. -/
theorem quadratic_form (a v w j3 s4 c d b : ℝ) :
    Gq a v w j3 s4 c d b = 32*a^8*v*(2*v^2-a*w)*b^2+
      (Gq a v w j3 s4 c d 1-Gq a v w j3 s4 c d 0-32*a^8*v*(2*v^2-a*w))*b+Gq a v w j3 s4 c d 0 := by
  unfold Gq Fpoly
  ring

theorem leading_clock (a H q : ℝ) :
    32*a^8*radV a H*(2*(radV a H)^2-a*radW a H q) = -(32*a^14*H^3*(1+q)) := by
  unfold radV radW
  ring

theorem quad_three_roots (L c1 c0 b1 b2 b3 : ℝ) (hL : L≠0)
    (f1 : L*b1^2+c1*b1+c0 = 0) (f2 : L*b2^2+c1*b2+c0 = 0) (f3 : L*b3^2+c1*b3+c0 = 0) :
    b1 = b2 ∨ b1 = b3 ∨ b2 = b3 := by
  by_contra h
  push Not at h
  obtain ⟨h12,h13,h23⟩ := h
  have e12 : L*(b1+b2)+c1 = 0 := by
    apply mul_left_cancel₀ (sub_ne_zero.mpr h12)
    linear_combination f1-f2
  have e13 : L*(b1+b3)+c1 = 0 := by
    apply mul_left_cancel₀ (sub_ne_zero.mpr h13)
    linear_combination f1-f3
  have e : L*(b2-b3) = 0 := by linear_combination e12-e13
  exact mul_ne_zero hL (sub_ne_zero.mpr h23) e

/-- Three universes with the same dust, curvature and measured clock jet cannot have
three different vacuum terms. Couplings and horizon lengths are unrestricted. -/
theorem at_most_two_vacua (m k a H q j3 s4 g1 g2 g3 x1 x2 x3 b1 b2 b3 : ℝ)
    (ha : 0<a) (hH : 0<H) (hq : q≠-1)
    (s1 : second m k g1 b1 a x1 = radW a H q) (t1 : third k g1 b1 a (radV a H) x1 = j3)
    (u1 : fourth k g1 b1 a (radV a H) (radW a H q) x1 = s4)
    (s2 : second m k g2 b2 a x2 = radW a H q) (t2 : third k g2 b2 a (radV a H) x2 = j3)
    (u2 : fourth k g2 b2 a (radV a H) (radW a H q) x2 = s4)
    (s3 : second m k g3 b3 a x3 = radW a H q) (t3 : third k g3 b3 a (radV a H) x3 = j3)
    (u3 : fourth k g3 b3 a (radV a H) (radW a H q) x3 = s4) :
    b1 = b2 ∨ b1 = b3 ∨ b2 = b3 := by
  have hL : 32*a^8*radV a H*(2*(radV a H)^2-a*radW a H q) ≠ 0 := by
    rw [leading_clock]
    have h1 : (1+q) ≠ 0 := fun h => hq (by linarith)
    have ha' := ha.ne'
    have hH' := hH.ne'
    exact neg_ne_zero.mpr (mul_ne_zero (mul_ne_zero (mul_ne_zero (by norm_num) (pow_ne_zero 14 ha'))
      (pow_ne_zero 3 hH')) h1)
  have r1 := vacuum_is_root m k g1 b1 a _ _ x1 j3 s4 s1 t1 u1
  have r2 := vacuum_is_root m k g2 b2 a _ _ x2 j3 s4 s2 t2 u2
  have r3 := vacuum_is_root m k g3 b3 a _ _ x3 j3 s4 s3 t3 u3
  exact quad_three_roots _ _ _ b1 b2 b3 hL
    ((quadratic_form _ _ _ _ _ _ _ b1).symm.trans r1)
    ((quadratic_form _ _ _ _ _ _ _ b2).symm.trans r2)
    ((quadratic_form _ _ _ _ _ _ _ b3).symm.trans r3)

/-- Positive horizon moments determine the coupling and the horizon length. -/
theorem horizon_unique (g x P Q : ℝ) (hg : 0<g) (hx : 0<x) (hP : g*x^2 = P) (hQ : g*x^3 = Q) :
    x = Q/P ∧ g = P^3/Q^2 := by
  subst hP hQ
  have h1 : g*x^2 ≠ 0 := by positivity
  have h2 : (g*x^3)^2 ≠ 0 := by positivity
  constructor
  · rw [eq_div_iff h1]
    ring
  · rw [eq_div_iff h2]
    ring

/-- Conversely, positive moments are realized by a positive coupling and length. -/
theorem horizon_exists (P Q : ℝ) (hP : 0<P) (hQ : 0<Q) :
    0<P^3/Q^2 ∧ 0<Q/P ∧ P^3/Q^2*(Q/P)^2 = P ∧ P^3/Q^2*(Q/P)^3 = Q := by
  have hP' := hP.ne'
  have hQ' := hQ.ne'
  refine ⟨by positivity,by positivity,?_,?_⟩
  · field_simp
  · field_simp

end ClockVacuum
#print axioms ClockVacuum.horizon_moments
#print axioms ClockVacuum.vacuum_is_root
#print axioms ClockVacuum.quadratic_form
#print axioms ClockVacuum.leading_clock
#print axioms ClockVacuum.quad_three_roots
#print axioms ClockVacuum.at_most_two_vacua
#print axioms ClockVacuum.horizon_unique
#print axioms ClockVacuum.horizon_exists
