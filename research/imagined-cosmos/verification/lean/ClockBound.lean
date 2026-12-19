import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Polynomial
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Tactic

/-! What one free-fall clock jet says about the vacuum when dust, curvature,
horizon coupling and horizon length are all unknown. -/
namespace ClockBound

noncomputable def second (m k g b a x : ℝ) := m/2+2*b*a^3-k*a+g*a*x^2
noncomputable def third (k g b a v x : ℝ) := 6*b*a^2*v-k*v+g*v*x^2-2*g*a*x^3
noncomputable def fourth (k g b a v w x : ℝ) :=
  12*b*a*v^2+6*b*a^2*w-k*w+g*w*x^2-4*g*v*x^3+6*g*a*x^4

/-- The cosmographic combination of deceleration, jerk and snap. -/
noncomputable def B (q j s : ℝ) := (s+6*j-6*q+q*j)/12

/-- Radial derivatives of the scale factor written with the observer's clock:
expansion H, deceleration q, jerk j and snap s. -/
noncomputable def radV (a H : ℝ) := -a*(a*H)
noncomputable def radW (a H q : ℝ) := a*(a*H)^2*(1-q)
noncomputable def rad3 (a H q j : ℝ) := -(a^4*H^3*(1-4*q+j))
noncomputable def rad4 (a H q j s : ℝ) := a^5*H^4*(1-11*q+4*q^2+7*j+s)

/-- Two applications of d/dχ = -a d/dτ. Multiplying the two derivatives by -a
gives the second and third radial derivatives in clock variables. -/
theorem radial_from_clock (r : ℝ) (a v w : ℝ→ℝ) (j : ℝ)
    (da : HasDerivAt a (v r) r) (dv : HasDerivAt v (w r) r) (dw : HasDerivAt w j r) :
    HasDerivAt (fun t => -(a t*v t)) (-((v r)^2+a r*w r)) r ∧
    HasDerivAt (fun t => a t*((v t)^2+a t*w t)) ((v r)^3+4*a r*v r*w r+(a r)^2*j) r := by
  constructor
  · exact (HasDerivAt.neg (da.mul dv)).congr_deriv (by ring)
  · have inner : HasDerivAt (fun t => (v t)^2+a t*w t) (2*v r*w r+(v r*w r+a r*j)) r :=
      (HasDerivAt.add (dv.pow 2) (da.mul dw)).congr_deriv (by norm_num)
    exact (da.mul inner).congr_deriv (by ring)

/-- The clock expressions are the radial jets at ȧ = aH, ä = -q a H²,
third derivative j a H³ and fourth derivative s a H⁴. -/
theorem cosmographic_substitution (a H q j s : ℝ) :
    -(a*(a*H)) = radV a H ∧
    a*((a*H)^2+a*(-q*a*H^2)) = radW a H q ∧
    -a*((a*H)^3+4*a*(a*H)*(-q*a*H^2)+a^2*(j*a*H^3)) = rad3 a H q j ∧
    a*(a*H)^4+11*a^2*(a*H)^2*(-q*a*H^2)+4*a^3*(-q*a*H^2)^2+7*a^3*(a*H)*(j*a*H^3)+a^4*(s*a*H^4)
      = rad4 a H q j s := by
  unfold radV radW rad3 rad4
  refine ⟨?_,?_,?_,?_⟩ <;> ring

/-- Dust and curvature drop out of one combination of the third and fourth
radial derivatives. -/
theorem vacuum_from_jet (k g b a v w x j3 s4 : ℝ)
    (h3 : third k g b a v x = j3) (h4 : fourth k g b a v w x = s4) :
    12*a*v^3*b = v*s4-w*j3+g*x^3*(4*v^2-2*a*w-6*a*v*x) := by
  unfold third at h3
  unfold fourth at h4
  linear_combination v*h4-w*h3

/-- The vacuum term equals the cosmographic combination minus a horizon term. -/
theorem vacuum_formula (k g b a H q j s x : ℝ) (ha : 0<a) (hH : 0<H)
    (h3 : third k g b a (radV a H) x = rad3 a H q j)
    (h4 : fourth k g b a (radV a H) (radW a H q) x = rad4 a H q j s) :
    b = H^2*B q j s-g*x^3*(a*H*(1+q)+3*x)/(6*a^4*H^2) := by
  have h := vacuum_from_jet k g b a _ _ x _ _ h3 h4
  unfold radV radW rad3 rad4 at h
  have key : 12*a^7*H^3*b = 12*a^7*H^5*B q j s-2*g*x^3*a^3*H*(a*H*(1+q)+3*x) := by
    unfold B
    linear_combination (-1)*h
  have nz : (12*a^7*H^3) ≠ 0 := by positivity
  apply mul_left_cancel₀ nz
  rw [key]
  have ha' := ha.ne'
  have hH' := hH.ne'
  field_simp
  ring

/-- For every positive horizon coupling and horizon length, and every dust and
curvature, an expanding observer with q > -1 has vacuum strictly below H² B. -/
theorem clock_bound (k g b a H q j s x : ℝ) (ha : 0<a) (hH : 0<H) (hg : 0<g) (hx : 0<x)
    (hq : -1<q)
    (h3 : third k g b a (radV a H) x = rad3 a H q j)
    (h4 : fourth k g b a (radV a H) (radW a H q) x = rad4 a H q j s) :
    b < H^2*B q j s := by
  have e := vacuum_formula k g b a H q j s x ha hH h3 h4
  have h1 : 0<1+q := by linarith
  have h2 : 0<a*H*(1+q)+3*x := by
    have := mul_pos (mul_pos ha hH) h1
    linarith
  have h5 : 0<g*x^3*(a*H*(1+q)+3*x)/(6*a^4*H^2) :=
    div_pos (mul_pos (mul_pos hg (pow_pos hx 3)) h2) (by positivity)
  linarith

noncomputable def bSol (g x a H q j s : ℝ) := H^2*B q j s-g*x^3*(a*H*(1+q)+3*x)/(6*a^4*H^2)
noncomputable def kSol (g x a H q j s : ℝ) :=
  (6*bSol g x a H q j s*a^2*radV a H+g*radV a H*x^2-2*g*a*x^3-rad3 a H q j)/radV a H
noncomputable def mSol (g x a H q j s : ℝ) :=
  2*(radW a H q-2*bSol g x a H q j s*a^3+kSol g x a H q j s*a-g*a*x^2)

/-- Any measured jet is reproduced exactly, for every coupling and horizon
length, by one choice of dust, curvature and vacuum. -/
theorem attained (g x a H q j s : ℝ) (ha : 0<a) (hH : 0<H) :
    second (mSol g x a H q j s) (kSol g x a H q j s) g (bSol g x a H q j s) a x = radW a H q ∧
    third (kSol g x a H q j s) g (bSol g x a H q j s) a (radV a H) x = rad3 a H q j ∧
    fourth (kSol g x a H q j s) g (bSol g x a H q j s) a (radV a H) (radW a H q) x
      = rad4 a H q j s := by
  have ha' := ha.ne'
  have hH' := hH.ne'
  have hv : radV a H ≠ 0 := by
    unfold radV
    exact mul_ne_zero (neg_ne_zero.mpr ha') (mul_ne_zero ha' hH')
  refine ⟨?_,?_,?_⟩
  · unfold second mSol
    ring
  · unfold third kSol
    field_simp
    ring
  · unfold fourth kSol bSol B radV radW rad3 rad4
    field_simp
    ring

/-- Every vacuum value below the bound occurs with a positive coupling and a
positive horizon length. -/
theorem every_lower_value (a H q j s β : ℝ) (ha : 0<a) (hH : 0<H) (hq : -1<q)
    (hβ : β<H^2*B q j s) :
    ∃ g x : ℝ, 0<g ∧ 0<x ∧ bSol g x a H q j s = β := by
  have h1 : 0<1+q := by linarith
  have h2 : 0<a*H*(1+q)+3 := by
    have := mul_pos (mul_pos ha hH) h1
    linarith
  refine ⟨(H^2*B q j s-β)*(6*a^4*H^2)/(a*H*(1+q)+3),1,?_,one_pos,?_⟩
  · exact div_pos (mul_pos (sub_pos.mpr hβ) (by positivity)) h2
  · have h2' := h2.ne'
    have ha' := ha.ne'
    have hH' := hH.ne'
    unfold bSol
    field_simp
    ring

/-- In flat matter-plus-constant cosmology the combination is the vacuum fraction. -/
theorem lcdm_limit (om ol : ℝ) (flat : om+ol=1) : B (om/2-ol) 1 (1-9*om/2) = ol := by
  unfold B
  linear_combination (-7/12:ℝ)*flat

/-- Exact change of the combination under measurement shifts. -/
theorem error_exact (q j s dq dj ds : ℝ) :
    B (q+dq) (j+dj) (s+ds)-B q j s = ((j-6)*dq+(q+6)*dj+ds+dq*dj)/12 := by
  unfold B
  ring

end ClockBound
#print axioms ClockBound.radial_from_clock
#print axioms ClockBound.cosmographic_substitution
#print axioms ClockBound.vacuum_from_jet
#print axioms ClockBound.vacuum_formula
#print axioms ClockBound.clock_bound
#print axioms ClockBound.attained
#print axioms ClockBound.every_lower_value
#print axioms ClockBound.lcdm_limit
#print axioms ClockBound.error_exact
