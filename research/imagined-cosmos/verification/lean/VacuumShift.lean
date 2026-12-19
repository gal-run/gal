import Mathlib.Analysis.Calculus.Deriv.Polynomial
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Tactic

/-! Exact comparison of two additive vacuum energies in one homogeneous horizon action. -/
noncomputable section
namespace VacuumShift
open Polynomial Set Filter
open scoped Topology

private def radial (R : ℝ) : ℝ[X] := X+C R
private def P (N D : ℝ[X]) := derivative N*D-N*derivative D
private def Q (N D : ℝ[X]) := derivative (derivative N)*D^2-N*derivative (derivative D)*D-2*P N D*derivative D
private def E (N D U : ℝ[X]) (k b g : ℝ) :=
  U^2*(2*N*Q N D-(P N D)^2+4*C k*N^2*D^2-8*C b*N^3*D)-4*C g*N^2*D^2
private def obstruction (N D U : ℝ[X]) (m k b g : ℝ) :=
  (E N D U k b g)^2-4*C m^2*N^3*D^5*U^4

private theorem point_identity (a v w n d n₁ d₁ n₂ d₂ u m k b g : ℝ)
    (n0 : n=d*a^2) (n1 : n₁=d₁*a^2+d*(2*a*v))
    (n2 : n₂=d₂*a^2+4*d₁*a*v+2*d*(v^2+a*w))
    (eqn : 2*u^2*w=m*u^2+4*b*a^3*u^2-2*k*a*u^2+2*g*a) :
    (u^2*(2*n*(n₂*d^2-n*d₂*d-2*(n₁*d-n*d₁)*d₁)-(n₁*d-n*d₁)^2+
      4*k*n^2*d^2-8*b*n^3*d)-4*g*n^2*d^2)^2-4*m^2*n^3*d^5*u^4=0 := by
  have p : n₁*d-n*d₁=2*a*v*d^2 := by rw [n0,n1]; ring
  have q : n₂*d^2-n*d₂*d-2*(n₁*d-n*d₁)*d₁=2*(v^2+a*w)*d^3 := by rw [p,n0,n2]; ring
  rw [q,p,n0]
  have he : u^2*(2*(d*a^2)*(2*(v^2+a*w)*d^3)-(2*a*v*d^2)^2+
      4*k*(d*a^2)^2*d^2-8*b*(d*a^2)^3*d)-4*g*(d*a^2)^2*d^2=2*m*u^2*a^3*d^4 := by
    linear_combination 2*a^3*d^4*eqn
  rw [he]
  ring

/-- Differentiate the numerator relation only on the physical open interval. -/
private theorem polynomial_jets (N D : ℝ[X]) (a v w : ℝ→ℝ) (l h : ℝ)
    (av : ∀ x∈Ioo l h, HasDerivAt a (v x) x)
    (vw : ∀ x∈Ioo l h, HasDerivAt v (w x) x)
    (same : ∀ x∈Ioo l h, N.eval x=D.eval x*(a x)^2) (x : ℝ) (hx : x∈Ioo l h) :
    N.derivative.eval x=D.derivative.eval x*(a x)^2+D.eval x*(2*a x*v x) ∧
    N.derivative.derivative.eval x=D.derivative.derivative.eval x*(a x)^2+
      4*D.derivative.eval x*a x*v x+2*D.eval x*((v x)^2+a x*w x) := by
  have first (t : ℝ) (ht : t∈Ioo l h) :
      N.derivative.eval t=D.derivative.eval t*(a t)^2+D.eval t*(2*a t*v t) := by
    have equal : (fun y => N.eval y) =ᶠ[nhds t] (fun y => D.eval y*(a y)^2) :=
      Filter.eventually_of_mem (isOpen_Ioo.mem_nhds ht) same
    have d := (D.hasDerivAt t).mul ((av t ht).pow 2)
    have hh := ((N.hasDerivAt t).congr_of_eventuallyEq equal.symm).unique d
    simpa using hh
  refine ⟨first x hx,?_⟩
  have equal : (fun y => N.derivative.eval y) =ᶠ[nhds x]
      (fun y => D.derivative.eval y*(a y)^2+D.eval y*(2*a y*v y)) :=
    Filter.eventually_of_mem (isOpen_Ioo.mem_nhds hx) first
  have da := av x hx
  have dv := vw x hx
  have left := (D.derivative.hasDerivAt x).mul (da.pow 2)
  have right := (D.hasDerivAt x).mul ((da.const_mul 2).mul dv)
  have hh := ((N.derivative.hasDerivAt x).congr_of_eventuallyEq equal.symm).unique (left.add right)
  simp only [Pi.pow_apply,Pi.mul_apply] at hh
  convert hh using 1
  ring

/-- A nonzero simple numerator root away from every denominator contradicts
the optical equation. The root may lie outside the observed interval. -/
theorem no_simple_zero (N D U : ℝ[X]) (a v w : ℝ→ℝ) (l h m k b g z : ℝ) (lh : l<h)
    (av : ∀ x∈Ioo l h, HasDerivAt a (v x) x) (vw : ∀ x∈Ioo l h, HasDerivAt v (w x) x)
    (same : ∀ x∈Ioo l h, N.eval x=D.eval x*(a x)^2)
    (eqn : ∀ x∈Ioo l h, 2*(U.eval x)^2*w x=m*(U.eval x)^2+4*b*(a x)^3*(U.eval x)^2-
      2*k*a x*(U.eval x)^2+2*g*a x)
    (zero : N.eval z=0) (simple : N.derivative.eval z≠0) (den : D.eval z≠0) (rad : U.eval z≠0) : False := by
  have hp : obstruction N D U m k b g=0 := (obstruction N D U m k b g).eq_zero_of_infinite_isRoot
    ((Ioo_infinite lh).mono (by
      intro x hx
      change (obstruction N D U m k b g).eval x=0
      obtain ⟨j1,j2⟩ := polynomial_jets N D a v w l h av vw same x hx
      simpa [obstruction,E,Q,P] using point_identity (a x) (v x) (w x) _ _ _ _ _ _ _ _ _ _ _
        (same x hx) j1 j2 (eqn x hx)))
  have bad := congrArg (fun f : ℝ[X] => f.eval z) hp
  simp [obstruction,E,P,Q,zero,simple,den,rad] at bad

structure History (l h m k g b R : ℝ) (a v w : ℝ→ℝ) : Prop where
  velocity : ∀ x∈Ioo l h, HasDerivAt a (v x) x
  acceleration : ∀ x∈Ioo l h, HasDerivAt v (w x) x
  scale_pos : ∀ x∈Ioo l h, 0<a x
  radius_pos : ∀ x∈Ioo l h, 0<x+R
  optical : ∀ x∈Ioo l h, w x=m/2+2*b*(a x)^3-k*a x+g*a x/(x+R)^2

private theorem subtraction (l h m k g j b c R T : ℝ) (a v w : ℝ→ℝ)
    (one : History l h m k g b R a v w) (two : History l h m k j c T a v w)
    (x : ℝ) (hx : x∈Ioo l h) :
    j*(x+R)^2-g*(x+T)^2=2*(b-c)*(x+R)^2*(x+T)^2*(a x)^2 := by
  have h1 := one.optical x hx
  have h2 := two.optical x hx
  have ne1 := (one.radius_pos x hx).ne'
  have ne2 := (two.radius_pos x hx).ne'
  have eq := h1.symm.trans h2
  field_simp [ne1,ne2] at eq
  apply mul_left_cancel₀ (one.scale_pos x hx).ne'
  linear_combination -eq/2

/-- Even independent positive coupling choices cannot hide an additive vacuum shift
by changing the initial horizon radius. -/
theorem same_radius_of_shared_history (l h m k b c R T p q : ℝ) (a v w : ℝ→ℝ)
    (lh : l<h) (bc : b≠c) (pp : 0<p) (qq : 0<q)
    (one : History l h m k (p^2) b R a v w) (two : History l h m k (q^2) c T a v w) : R=T := by
  by_contra rt
  let U:=radial R
  let V:=radial T
  let N:ℝ[X]:=C (q^2)*U^2-C (p^2)*V^2
  let D:ℝ[X]:=C (2*(b-c))*U^2*V^2
  let z:=-(q*R+p*T)/(p+q)
  have pq : p+q≠0 := (add_pos pp qq).ne'
  have ur : z+R=p*(R-T)/(p+q) := by dsimp [z]; field_simp; ring
  have vt : z+T= -q*(R-T)/(p+q) := by dsimp [z]; field_simp; ring
  have nn : N.eval z=0 := by simp [N,U,V,radial,ur,vt]; ring
  have nu : U.eval z≠0 := by simpa [U,radial,ur] using div_ne_zero (mul_ne_zero pp.ne' (sub_ne_zero.mpr rt)) pq
  have nv : V.eval z≠0 := by simpa [V,radial,vt] using div_ne_zero (mul_ne_zero (neg_ne_zero.mpr qq.ne') (sub_ne_zero.mpr rt)) pq
  have dd : D.eval z≠0 := by simp [D,sub_ne_zero.mpr bc,nu,nv]
  have der : N.derivative.eval z=2*p*q*(R-T) := by
    simp [N,U,V,radial,derivative_pow,ur,vt]
    field_simp
    ring
  have dn : N.derivative.eval z≠0 := by rw [der]; exact mul_ne_zero (mul_ne_zero (mul_ne_zero (by norm_num) pp.ne') qq.ne') (sub_ne_zero.mpr rt)
  apply no_simple_zero N D U a v w l h m k b (p^2) z lh one.velocity one.acceleration (fun x hx => ?_) (fun x hx => ?_) nn dn dd nu
  · simpa [N,D,U,V,radial] using subtraction l h m k _ _ b c R T a v w one two x hx
  · have e:=one.optical x hx
    have nz: x+R≠0 := (one.radius_pos x hx).ne'
    simp [U,radial]
    field_simp [nz] at e
    linear_combination e

theorem fixed_gravity_detects_shift (l h m k g b c R T : ℝ) (a v w : ℝ→ℝ)
    (lh : l<h) (gg : 0<g) (bc : b≠c)
    (one : History l h m k g b R a v w) (two : History l h m k g c T a v w) : False := by
  have sq := Real.sq_sqrt gg.le
  have rr := same_radius_of_shared_history l h m k b c R T (Real.sqrt g) (Real.sqrt g) a v w lh bc
    (Real.sqrt_pos.mpr gg) (Real.sqrt_pos.mpr gg) (by simpa [sq] using one) (by simpa [sq] using two)
  subst T
  obtain ⟨x,hx⟩ := exists_between lh
  have e := subtraction l h m k g g b c R R a v w one two x hx
  have nonzero : 2*(b-c)*(x+R)^2*(x+R)^2*(a x)^2≠0 := by
    exact mul_ne_zero (mul_ne_zero (mul_ne_zero (mul_ne_zero (by norm_num) (sub_ne_zero.mpr bc))
      (pow_ne_zero _ (one.radius_pos x hx).ne')) (pow_ne_zero _ (one.radius_pos x hx).ne')) (pow_ne_zero _ (one.scale_pos x hx).ne')
  have h0 : 2*(b-c)*(x+R)^2*(x+R)^2*(a x)^2=0 := by linarith only [e]
  exact nonzero h0

private theorem constant_radius_law (l h m k g b R A : ℝ) (a v w : ℝ→ℝ)
    (lh : l<h) (hA : 0<A) (one : History l h m k g b R a v w)
    (constant : ∀ x∈Ioo l h, a x*(x+R)=A) :
    m=0 ∧ k=0 ∧ g=2-2*b*A^2 := by
  have first (t : ℝ) (ht : t∈Ioo l h) : v t*(t+R)+a t=0 := by
    have equal : (fun y : ℝ => a y*(y+R)) =ᶠ[nhds t] (fun _ => A) :=
      Filter.eventually_of_mem (isOpen_Ioo.mem_nhds ht) constant
    have d := (one.velocity t ht).mul ((hasDerivAt_id t).add_const R)
    have e := (d.congr_of_eventuallyEq equal.symm).unique (hasDerivAt_const t A)
    simpa using e
  have second (x : ℝ) (hx : x∈Ioo l h) : w x*(x+R)^2=2*a x := by
    have equal : (fun y : ℝ => v y*(y+R)+a y) =ᶠ[nhds x] (fun _ => (0:ℝ)) :=
      Filter.eventually_of_mem (isOpen_Ioo.mem_nhds hx) first
    have d := ((one.acceleration x hx).mul ((hasDerivAt_id x).add_const R)).add (one.velocity x hx)
    have e := (d.congr_of_eventuallyEq equal.symm).unique (hasDerivAt_const x (0:ℝ))
    have j : w x*(x+R)+v x+v x=0 := by simpa using e
    linear_combination (x+R)*j-2*first x hx
  let F : ℝ[X] := C m*X^3-C (2*k*A)*X^2+C (4*b*A^3+2*g*A-4*A)
  have z : F=0 := F.eq_zero_of_infinite_isRoot ((Ioo_infinite (show l+R<h+R by linarith)).mono (by
    intro t ht
    let x:=t-R
    have hx : x∈Ioo l h := ⟨by dsimp [x]; linarith [ht.1],by dsimp [x]; linarith [ht.2]⟩
    have t_eq : t=x+R := by dsimp [x];ring
    change F.eval t=0
    simp only [F,eval_add,eval_sub,eval_mul,eval_pow,eval_C,eval_X]
    rw [t_eq,← constant x hx]
    have nz:= (one.radius_pos x hx).ne'
    have e : 2*(x+R)^2*w x=m*(x+R)^2+4*b*(a x)^3*(x+R)^2-2*k*a x*(x+R)^2+2*g*a x := by
      rw [one.optical x hx]
      field_simp [nz]
      ring
    linear_combination -(x+R)*e+2*(x+R)*second x hx))
  have hm := congrArg (fun p : ℝ[X] => p.coeff 3) z
  have hk := congrArg (fun p : ℝ[X] => p.coeff 2) z
  have hg := congrArg (fun p : ℝ[X] => p.coeff 0) z
  simp only [F,coeff_add,coeff_sub,coeff_C_mul_X_pow,coeff_C,coeff_zero] at hm hk hg
  norm_num at hm hk hg
  refine ⟨hm,?_,?_⟩
  · rcases hk with h|h
    · exact h
    · exact (hA.ne' h).elim
  · apply mul_left_cancel₀ (show (2:ℝ)*A≠0 by positivity)
    linear_combination hg

/-- If gravity is allowed to change as well, the only common optical history is the
flat, dust-free de Sitter law, with the two couplings retuned to the two vacua. -/
theorem retuned_gravity_classification (l h m k g j b c R T : ℝ) (a v w : ℝ→ℝ)
    (lh : l<h) (gg : 0<g) (jj : 0<j) (bc : b≠c)
    (one : History l h m k g b R a v w) (two : History l h m k j c T a v w) :
    R=T ∧ ∃ A : ℝ, 0<A ∧ (∀ x∈Ioo l h, a x*(x+R)=A) ∧
      m=0 ∧ k=0 ∧ g=2-2*b*A^2 ∧ j=2-2*c*A^2 := by
  have rr := same_radius_of_shared_history l h m k b c R T (Real.sqrt g) (Real.sqrt j) a v w lh bc
    (Real.sqrt_pos.mpr gg) (Real.sqrt_pos.mpr jj)
    (by simpa [Real.sq_sqrt gg.le] using one) (by simpa [Real.sq_sqrt jj.le] using two)
  subst T
  obtain ⟨x₀,hx₀⟩:=exists_between lh
  let A:=a x₀*(x₀+R)
  have pos : 0<A:=mul_pos (one.scale_pos x₀ hx₀) (one.radius_pos x₀ hx₀)
  have invariant (x : ℝ) (hx : x∈Ioo l h) : 2*(b-c)*(a x*(x+R))^2=j-g := by
    apply mul_left_cancel₀ (pow_ne_zero 2 (one.radius_pos x hx).ne')
    linear_combination -(subtraction l h m k g j b c R R a v w one two x hx)
  have constant (x : ℝ) (hx : x∈Ioo l h) : a x*(x+R)=A := by
    have eq := (invariant x hx).trans (invariant x₀ hx₀).symm
    have same : (a x*(x+R))^2=A^2 := mul_left_cancel₀ (mul_ne_zero (by norm_num) (sub_ne_zero.mpr bc)) eq
    have px := mul_pos (one.scale_pos x hx) (one.radius_pos x hx)
    apply mul_left_cancel₀ (show a x*(x+R)+A≠0 from (add_pos px pos).ne')
    linear_combination same
  obtain ⟨mm,kk,hg⟩:=constant_radius_law l h m k g b R A a v w lh pos one constant
  obtain ⟨_,_,hj⟩:=constant_radius_law l h m k j c R A a v w lh pos two constant
  exact ⟨rfl,A,pos,constant,mm,kk,hg,hj⟩


/-- A directly realized expanding de Sitter profile for every chosen positive A. -/
theorem de_sitter_realization (l h b R A : ℝ) (hA : 0<A) (rad : ∀ x∈Ioo l h, 0<x+R) :
    History l h 0 0 (2-2*b*A^2) b R
      (fun x => A/(x+R)) (fun x => -A/(x+R)^2) (fun x => 2*A/(x+R)^3) := by
  constructor
  · intro x hx
    have hr := (rad x hx).ne'
    have d := (hasDerivAt_const x A).div ((hasDerivAt_id x).add_const R) hr
    convert d using 1
    · rfl
    · simp
  · intro x hx
    have hr := (rad x hx).ne'
    have d := (hasDerivAt_const x (-A)).div (((hasDerivAt_id x).add_const R).pow 2) (pow_ne_zero 2 hr)
    convert d using 1
    · rfl
    · change 2*A/(x+R)^3=(0*(x+R)^2- -A*((2:ℝ)*(x+R)^(2-1:ℕ)*1))/((x+R)^2)^2
      field_simp [hr]
      ring
  · intro x hx
    exact div_pos hA (rad x hx)
  · exact rad
  · intro x hx
    have hr := (rad x hx).ne'
    field_simp [hr]
    ring

/-- Two free-fall laboratories agree on the instantaneous acceleration and split
at the next derivative, in the dimensionless control used in the catalogue notes. -/
theorem two_observer_control :
    let acceleration := fun (b R : ℝ) => 1/2+2*b-1/12+1/R^2
    let third := fun (b R : ℝ) => 6*b*(-1/2)-(1/12)*(-1/2)+(-1/2)/R^2-2/R^3
    acceleration (-1/2) 1-1/4 = 1/6 ∧ acceleration (-1/8) 2-1/4 = 1/6 ∧
      third (-1/2) 1 = -23/24 ∧ third (-1/8) 2 = 1/24 := by
  norm_num

end VacuumShift
#print axioms VacuumShift.no_simple_zero
#print axioms VacuumShift.same_radius_of_shared_history
#print axioms VacuumShift.fixed_gravity_detects_shift

#print axioms VacuumShift.retuned_gravity_classification

#print axioms VacuumShift.de_sitter_realization
#print axioms VacuumShift.two_observer_control
