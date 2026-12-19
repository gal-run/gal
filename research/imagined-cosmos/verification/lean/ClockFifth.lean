import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Polynomial
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Tactic

/-! Whether a fifth clock derivative chooses between two vacuum energies that share
dust, curvature and the clock jet through snap. -/
namespace ClockFifth

noncomputable def second (m k g b a x : ℝ) := m/2+2*b*a^3-k*a+g*a*x^2
noncomputable def third (k g b a v x : ℝ) := 6*b*a^2*v-k*v+g*v*x^2-2*g*a*x^3
noncomputable def fourth (k g b a v w x : ℝ) :=
  12*b*a*v^2+6*b*a^2*w-k*w+g*w*x^2-4*g*v*x^3+6*g*a*x^4
noncomputable def fifth (k g b a v w j3 x : ℝ) :=
  12*b*v^3+36*b*a*v*w+6*b*a^2*j3-k*j3+g*j3*x^2-6*g*w*x^3+18*g*v*x^4-24*g*a*x^5

noncomputable def radV (a H : ℝ) := -a*(a*H)
noncomputable def radW (a H q : ℝ) := a*(a*H)^2*(1-q)
noncomputable def rad3 (a H q j : ℝ) := -(a^4*H^3*(1-4*q+j))

/-- The fifth expression is the derivative of the fourth along the light ray. -/
theorem fifth_is_derivative (k g b s j3 : ℝ) (a v w x : ℝ→ℝ)
    (da : HasDerivAt a (v s) s) (dv : HasDerivAt v (w s) s) (dw : HasDerivAt w j3 s)
    (dx : HasDerivAt x (-(x s)^2) s) :
    HasDerivAt (fun t => fourth k g b (a t) (v t) (w t) (x t))
      (fifth k g b (a s) (v s) (w s) j3 (x s)) s := by
  have h1 := (da.const_mul (12*b)).mul (dv.pow 2)
  have h2 := ((da.pow 2).const_mul (6*b)).mul dw
  have h3 := dw.const_mul k
  have h4 := (dw.const_mul g).mul (dx.pow 2)
  have h5 := (dv.const_mul (4*g)).mul (dx.pow 3)
  have h6 := (da.const_mul (6*g)).mul (dx.pow 4)
  have h := HasDerivAt.add (HasDerivAt.sub (HasDerivAt.add (HasDerivAt.sub (HasDerivAt.add h1 h2) h3) h4) h5) h6
  convert h using 1
  · rfl
  · dsimp [fifth]
    ring

/-- Moment differences forced by agreement through the fourth derivative. -/
theorem moment_differences (m k a v w j3 s4 g1 g2 x y b1 b2 : ℝ)
    (s1 : second m k g1 b1 a x = w) (t1 : third k g1 b1 a v x = j3)
    (u1 : fourth k g1 b1 a v w x = s4)
    (s2 : second m k g2 b2 a y = w) (t2 : third k g2 b2 a v y = j3)
    (u2 : fourth k g2 b2 a v w y = s4) :
    a*(g2*y^2-g1*x^2) = -2*a^3*(b2-b1) ∧
    2*a^2*(g2*y^3-g1*x^3) = 4*a^3*v*(b2-b1) ∧
    6*a^3*(g2*y^4-g1*x^4) = -4*a^3*(v^2+a*w)*(b2-b1) := by
  unfold second at s1 s2
  unfold third at t1 t2
  unfold fourth at u1 u2
  refine ⟨?_,?_,?_⟩
  · linear_combination s2-s1
  · linear_combination (-a)*(t2-t1)+v*(s2-s1)
  · linear_combination a^2*(u2-u1)-2*a*v*(t2-t1)-(a*w-2*v^2)*(s2-s1)

/-- The fifth-derivative gap between the two universes. -/
theorem fifth_gap (m k a v w j3 s4 g1 g2 x y b1 b2 : ℝ)
    (s1 : second m k g1 b1 a x = w) (t1 : third k g1 b1 a v x = j3)
    (u1 : fourth k g1 b1 a v w x = s4)
    (s2 : second m k g2 b2 a y = w) (t2 : third k g2 b2 a v y = j3)
    (u2 : fourth k g2 b2 a v w y = s4) :
    a^3*(fifth k g2 b2 a v w j3 y-fifth k g1 b1 a v w j3 x) =
      4*a^4*(3*v*w+a*j3)*(b2-b1)-24*a^4*(g2*y^5-g1*x^5) := by
  unfold second at s1 s2
  unfold third at t1 t2
  unfold fourth at u1 u2
  unfold fifth
  linear_combination 3*a^2*v*(u2-u1)+a*(3*a*w-6*v^2)*(t2-t1)+(a^2*j3-6*a*v*w+6*v^3)*(s2-s1)

/-- Agreement at the fifth derivative is one condition on the fifth moment difference. -/
theorem fifth_match_iff (m k a v w j3 s4 g1 g2 x y b1 b2 : ℝ) (ha : a≠0)
    (s1 : second m k g1 b1 a x = w) (t1 : third k g1 b1 a v x = j3)
    (u1 : fourth k g1 b1 a v w x = s4)
    (s2 : second m k g2 b2 a y = w) (t2 : third k g2 b2 a v y = j3)
    (u2 : fourth k g2 b2 a v w y = s4) :
    fifth k g2 b2 a v w j3 y = fifth k g1 b1 a v w j3 x ↔
      6*a^3*(g2*y^5-g1*x^5) = a^3*(3*v*w+a*j3)*(b2-b1) := by
  have gap := fifth_gap m k a v w j3 s4 g1 g2 x y b1 b2 s1 t1 u1 s2 t2 u2
  constructor
  · intro h
    apply mul_left_cancel₀ (mul_ne_zero (show (4:ℝ)≠0 by norm_num) ha)
    rw [h,sub_self,mul_zero] at gap
    linear_combination gap
  · intro h
    have z : a^3*(fifth k g2 b2 a v w j3 y-fifth k g1 b1 a v w j3 x) = 0 := by
      rw [gap]
      linear_combination (-4*a)*h
    have := (mul_eq_zero.mp z).resolve_left (pow_ne_zero 3 ha)
    linarith

/-- If two different vacua also agree at the fifth derivative, the sum and product of
the inverse horizon lengths satisfy two relations fixed by the lower jet. -/
theorem exceptional_relations (m k a v w j3 s4 g1 g2 x y b1 b2 : ℝ) (ha : a≠0) (hb : b1≠b2)
    (s1 : second m k g1 b1 a x = w) (t1 : third k g1 b1 a v x = j3)
    (u1 : fourth k g1 b1 a v w x = s4)
    (s2 : second m k g2 b2 a y = w) (t2 : third k g2 b2 a v y = j3)
    (u2 : fourth k g2 b2 a v w y = s4)
    (five : fifth k g2 b2 a v w j3 y = fifth k g1 b1 a v w j3 x) :
    -(2/3)*(v^2+a*w) = (x+y)*(2*a*v)+x*y*(2*a^2) ∧
    (3*v*w+a*j3)/6 = (x+y)*(-(2/3)*(v^2+a*w))-x*y*(2*a*v) := by
  obtain ⟨P2,P3,P4⟩ := moment_differences m k a v w j3 s4 g1 g2 x y b1 b2 s1 t1 u1 s2 t2 u2
  have P5 := (fifth_match_iff m k a v w j3 s4 g1 g2 x y b1 b2 ha s1 t1 u1 s2 t2 u2).mp five
  have nz : 6*a^3*(b2-b1) ≠ 0 :=
    mul_ne_zero (mul_ne_zero (by norm_num) (pow_ne_zero 3 ha)) (sub_ne_zero.mpr (Ne.symm hb))
  constructor
  · apply mul_left_cancel₀ nz
    linear_combination (-1)*P4+3*a*(x+y)*P3-6*a^2*x*y*P2
  · apply mul_left_cancel₀ nz
    linear_combination (-1)*P5+(x+y)*P4-3*a*x*y*P3

/-- The same relations in the observer's clock variables. -/
theorem exceptional_clock (a H q j x y : ℝ) (ha : 0<a) (hH : 0<H)
    (A : -(2/3)*((radV a H)^2+a*radW a H q) = (x+y)*(2*a*radV a H)+x*y*(2*a^2))
    (B : (3*radV a H*radW a H q+a*rad3 a H q j)/6 =
      (x+y)*(-(2/3)*((radV a H)^2+a*radW a H q))-x*y*(2*a*radV a H)) :
    (x+y)*(4*(1+q)) = a*H*(4+3*q-j) ∧ x*y = (x+y)*(a*H)-a^2*H^2*(2-q)/3 := by
  unfold radV radW at A
  unfold radV radW rad3 at B
  constructor
  · apply mul_left_cancel₀ (show a^5*H^2/6 ≠ 0 by positivity)
    linear_combination a^2*H*A-a*B
  · apply mul_left_cancel₀ (show 2*a^2 ≠ 0 by positivity)
    linear_combination (-1)*A

/-- The exception is realized: two flat universes with the same positive dust agree in
expansion, deceleration, jerk, snap and the fifth derivative, with different vacua. -/
theorem exceptional_pair :
    let m : ℝ := 64/81
    second m 0 1 (20/81) 1 (1/3) = 1 ∧ second m 0 (16/27) (37/162) 1 (1/2) = 1 ∧
    third 0 1 (20/81) 1 (-1) (1/3) = -5/3 ∧ third 0 (16/27) (37/162) 1 (-1) (1/2) = -5/3 ∧
    fourth 0 1 (20/81) 1 (-1) 1 (1/3) = fourth 0 (16/27) (37/162) 1 (-1) 1 (1/2) ∧
    fifth 0 1 (20/81) 1 (-1) 1 (-5/3) (1/3) = fifth 0 (16/27) (37/162) 1 (-1) 1 (-5/3) (1/2) ∧
    radV 1 1 = -1 ∧ radW 1 1 0 = 1 ∧ rad3 1 1 0 (2/3) = -5/3 ∧ (20/81:ℝ)-37/162 = 1/54 := by
  norm_num [second,third,fourth,fifth,radV,radW,rad3]

end ClockFifth
#print axioms ClockFifth.fifth_is_derivative
#print axioms ClockFifth.moment_differences
#print axioms ClockFifth.fifth_gap
#print axioms ClockFifth.fifth_match_iff
#print axioms ClockFifth.exceptional_relations
#print axioms ClockFifth.exceptional_clock
#print axioms ClockFifth.exceptional_pair
