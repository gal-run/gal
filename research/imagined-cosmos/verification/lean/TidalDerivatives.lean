import Mathlib.Analysis.Calculus.Deriv.Polynomial
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic

/-! Local radial derivatives of homogeneous universes at matched expansion and tides. -/
namespace TidalDerivatives

noncomputable def second (m k g b a x : ℝ) := m/2+2*b*a^3-k*a+g*a*x^2
noncomputable def third (k g b a v x : ℝ) := 6*b*a^2*v-k*v+g*v*x^2-2*g*a*x^3
noncomputable def fourth (k g b a v w x : ℝ) :=
  12*b*a*v^2+6*b*a^2*w-k*w+g*w*x^2-4*g*v*x^3+6*g*a*x^4

/-- The inverse positive optical radius satisfies x'=-x². -/
theorem radius_derivative (R s : ℝ) (hs : s+R≠0) :
    HasDerivAt (fun u : ℝ => (u+R)⁻¹) (-((s+R)⁻¹)^2) s := by
  have h := (hasDerivAt_const s (1:ℝ)).div ((hasDerivAt_id s).add_const R) hs
  convert h using 1
  · funext z
    exact (one_div (z+R)).symm
  · dsimp
    simp [div_eq_mul_inv, inv_pow]

theorem radial_derivatives (m k g b s : ℝ) (a v x : ℝ→ℝ) (w : ℝ)
    (da : HasDerivAt a (v s) s) (dv : HasDerivAt v w s) (dx : HasDerivAt x (-(x s)^2) s) :
    HasDerivAt (fun t => second m k g b (a t) (x t)) (third k g b (a s) (v s) (x s)) s ∧
    HasDerivAt (fun t => third k g b (a t) (v t) (x t))
      (fourth k g b (a s) (v s) w (x s)) s := by
  constructor
  · have f := HasDerivAt.add (hasDerivAt_const s (m/2)) ((da.pow 3).const_mul (2*b))
    have h := HasDerivAt.add (HasDerivAt.sub f (da.const_mul k)) ((da.const_mul g).mul (dx.pow 2))
    convert h using 1
    · rfl
    · dsimp [third];ring
  · have f := HasDerivAt.sub (((da.pow 2).const_mul (6*b)).mul dv) (dv.const_mul k)
    have j := HasDerivAt.add f ((dv.const_mul g).mul (dx.pow 2))
    have h := HasDerivAt.sub j ((da.const_mul (2*g)).mul (dx.pow 3))
    convert h using 1
    · rfl
    · dsimp [fourth];ring

/-- Exact third-derivative matching fixes the local expansion in terms of the
two horizon radii. Fourth-derivative matching further fixes the deceleration. -/
theorem matched_jerk_snap (m k g b c a t q x y : ℝ) (ha : 0<a) (hg : 0<g)
    (hx : 0<x) (hy : 0<y) (bc : b≠c)
    (balance : second m k g b a x=second m k g c a y)
    (jerk : third k g b a (-a*t) x=third k g c a (-a*t) y) :
    t*(x+y)=x^2+x*y+y^2 ∧
    ∃ q₀ : ℝ, -1<q₀ ∧ q₀< -(2/3:ℝ) ∧
      fourth k g b a (-a*t) (a*t^2*(1-q)) x-
      fourth k g c a (-a*t) (a*t^2*(1-q)) y = -4*(b-c)*a^3*t^2*(q-q₀) := by
  unfold second at balance
  unfold third at jerk
  have bal : 2*(b-c)*a^2= -g*(x^2-y^2) := by
    apply mul_left_cancel₀ ha.ne'
    linear_combination balance
  have xy : x≠y := by
    rintro rfl
    have nz : 2*(b-c)*a^2≠0:=mul_ne_zero (mul_ne_zero (by norm_num) (sub_ne_zero.mpr bc)) (pow_ne_zero 2 ha.ne')
    exact nz (by simpa only [sub_self, mul_zero] using bal)
  have cubic : t*(x^2-y^2)=x^3-y^3 := by
    apply mul_left_cancel₀ (show (2:ℝ)*g*a≠0 by positivity)
    linear_combination jerk+3*a*t*bal
  have speed : t*(x+y)=x^2+x*y+y^2 := by
    apply mul_left_cancel₀ (sub_ne_zero.mpr xy)
    linear_combination cubic
  let n:=x^2+x*y+y^2
  have hn : 0<n := by dsimp [n]; positivity
  have hs : x+y≠0 := (add_pos hx hy).ne'
  have tv : t=n/(x+y) := (eq_div_iff hs).mpr speed
  have dist : 0<(x-y)^2 := sq_pos_of_ne_zero (sub_ne_zero.mpr xy)
  have small : x*y/n<1/3 := by
    apply (div_lt_iff₀ hn).mpr
    dsimp [n]
    linarith only [show 0<x^2-2*x*y+y^2 by linear_combination dist]
  have pos : 0<x*y/n := div_pos (mul_pos hx hy) hn
  let q₀:= -1+3*(x*y/n)^2
  have low : -1<q₀ := by dsimp [q₀];nlinarith only [sq_pos_of_pos pos]
  have high : q₀< -(2/3:ℝ) := by
    dsimp [q₀]
    nlinarith only [mul_pos (sub_pos.mpr small) (add_pos (by norm_num : (0:ℝ)<1/3) pos)]
  have ba : b=c-g*(x^2-y^2)/(2*a^2) := by
    field_simp [ha.ne']
    linear_combination bal
  refine ⟨speed,q₀,low,high,?_⟩
  rw [ba,tv]
  dsimp [fourth,q₀]
  field_simp [ha.ne',hn.ne',hs]
  dsimp [n]
  ring

/-- A scale-free lower bound on a fourth-derivative measurement when q is on
the high side of the exceptional band and the lower derivatives coincide. -/
theorem snap_gap (a t q q₀ b c d : ℝ) (ha : 0<a) (ht : 0<t) (bc : b≠c)
    (upper : q₀< -(2/3:ℝ)) (measured : -(2/3:ℝ)≤q)
    (eq : d= -4*(b-c)*a^3*t^2*(q-q₀)) :
    4*(abs (b-c))*a^3*t^2*(q+2/3)<(abs d) := by
  have gap : 0<q-q₀ := by linarith
  have h : 0<(4:ℝ)*(abs (b-c))*a^3*t^2 := by
    have ab:=abs_pos.mpr (sub_ne_zero.mpr bc)
    positivity
  rw [eq]
  simp only [abs_mul,abs_neg,abs_of_nonneg (by norm_num : (0:ℝ)≤4),abs_pow,abs_of_pos ha,abs_of_pos ht,abs_of_pos gap]
  apply mul_lt_mul_of_pos_left _ h
  linarith

/-- Flat, positive-dust universes can agree through the fourth derivative
at a single point strictly inside the exceptional deceleration interval. -/
theorem equal_snap_control :
    let m : ℝ := 43/9
    let v : ℝ := -7/6
    let w : ℝ := 43/18
    second m 0 1 (-1/2) 1 1=w ∧ second m 0 1 (-1/8) 1 (1/2)=w ∧
    third 0 1 (-1/2) 1 v 1=third 0 1 (-1/8) 1 v (1/2) ∧
    fourth 0 1 (-1/2) 1 v w 1=fourth 0 1 (-1/8) 1 v w (1/2) ∧
    w=(7/6:ℝ)^2*(1-(-37/49:ℝ)) := by
  norm_num [second,third,fourth]


/-- Four applications of d/dχ = -a d/dτ give a^4 times the difference of
proper-time fourth derivatives when scale, velocity, acceleration and jerk match.
This polynomial is the fourth radial derivative expressed in proper-time jets. -/
def radialFourthFromClock (a v w j s : ℝ) :=
  a*v^4+11*a^2*v^2*w+4*a^3*w^2+7*a^3*v*j+a^4*s

theorem clock_snap_conversion (a H v w j s₁ s₂ b c q q₀ : ℝ) (ha : a≠0) (hH : H≠0)
    (law : radialFourthFromClock a v w j s₁-radialFourthFromClock a v w j s₂ =
      -4*(b-c)*a^3*(a*H)^2*(q-q₀)) :
    s₁/(a*H^4)-s₂/(a*H^4) = -4*((b-c)/H^2)*(q-q₀) := by
  unfold radialFourthFromClock at law
  have jet : s₁-s₂= -4*(b-c)*a*H^2*(q-q₀) := by
    apply mul_left_cancel₀ (pow_ne_zero 4 ha)
    linear_combination law
  rw [← sub_div,jet]
  field_simp [ha,hH]


/-- Differentiate the third radial derivative with respect to the observer's
proper time. Multiplication by -a converts this into the fourth radial derivative. -/
theorem fourth_from_clock_derivatives (r : ℝ) (a v w j : ℝ→ℝ) (s : ℝ)
    (da : HasDerivAt a (v r) r) (dv : HasDerivAt v (w r) r)
    (dw : HasDerivAt w (j r) r) (dj : HasDerivAt j s r) :
    ∃ u : ℝ, HasDerivAt (fun t => -(a t*(v t)^3)-4*(a t)^2*v t*w t-(a t)^3*j t) u r ∧
      -(a r)*u=radialFourthFromClock (a r) (v r) (w r) (j r) s := by
  let u:= -((v r)^4+11*a r*(v r)^2*w r+4*(a r)^2*(w r)^2+7*(a r)^2*v r*j r+(a r)^3*s)
  refine ⟨u,?_,?_⟩
  · have left := HasDerivAt.neg (da.mul (dv.pow 3))
    have mid := ((((da.pow 2).const_mul 4).mul dv).mul dw)
    have h := HasDerivAt.sub (HasDerivAt.sub left mid) ((da.pow 3).mul dj)
    convert h using 1
    dsimp [u];ring
  · dsimp [u,radialFourthFromClock];ring

/-- Observable dimensionless proper-time snap at matched expansion, deceleration
and jerk. The two final hypotheses identify each radial fourth derivative with
its proper-time expression along the common lower-order history. -/
theorem proper_clock_prediction (m k g b c a H q v w j s₁ s₂ x y : ℝ)
    (ha : 0<a) (hH : 0<H) (hg : 0<g) (hx : 0<x) (hy : 0<y) (bc : b≠c)
    (balance : second m k g b a x=second m k g c a y)
    (jerk : third k g b a (-a*(a*H)) x=third k g c a (-a*(a*H)) y)
    (one : radialFourthFromClock a v w j s₁ =
      fourth k g b a (-a*(a*H)) (a*(a*H)^2*(1-q)) x)
    (two : radialFourthFromClock a v w j s₂ =
      fourth k g c a (-a*(a*H)) (a*(a*H)^2*(1-q)) y) :
    ∃ q₀ : ℝ, -1<q₀ ∧ q₀< -(2/3:ℝ) ∧
      s₁/(a*H^4)-s₂/(a*H^4)= -4*((b-c)/H^2)*(q-q₀) := by
  obtain ⟨_,q₀,lo,hi,d⟩ := matched_jerk_snap m k g b c a (a*H) q x y ha hg hx hy bc balance jerk
  refine ⟨q₀,lo,hi,clock_snap_conversion a H v w j s₁ s₂ b c q q₀ ha.ne' hH.ne' ?_⟩
  rwa [one,two]

end TidalDerivatives
#print axioms TidalDerivatives.radius_derivative
#print axioms TidalDerivatives.radial_derivatives
#print axioms TidalDerivatives.matched_jerk_snap
#print axioms TidalDerivatives.snap_gap
#print axioms TidalDerivatives.equal_snap_control

#print axioms TidalDerivatives.clock_snap_conversion

#print axioms TidalDerivatives.fourth_from_clock_derivatives
#print axioms TidalDerivatives.proper_clock_prediction
