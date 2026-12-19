import Mathlib
open Set Filter MeasureTheory
open scoped Topology Interval
noncomputable section
namespace WeakVacuum

/-- The oriented cyclic step and the crossing of the chosen closing edge. -/
def step (a b : Fin 3) : ℤ :=
  if (a.val+1)%3=b.val then 1 else if (b.val+1)%3=a.val then -1 else 0

def cross (a b : Fin 3) : ℤ :=
  if a=2 ∧ b=0 then 1 else if a=0 ∧ b=2 then -1 else 0

def wind (a : Fin 3) : List (Fin 3) → ℤ
  | [] => 0
  | b::xs => cross a b + wind b xs

def finish (a : Fin 3) : List (Fin 3) → Fin 3
  | [] => a
  | b::xs => finish b xs

theorem step_identity (a b : Fin 3) :
    step a b = (b.val:ℤ)-a.val+3*cross a b := by
  fin_cases a <;> fin_cases b <;> decide

theorem step_bound (a b : Fin 3) : -1 ≤ step a b ∧ step a b ≤ 1 := by
  fin_cases a <;> fin_cases b <;> decide

theorem path_bound (xs : List (Fin 3)) (a : Fin 3) :
    -(xs.length:ℤ) ≤ ((finish a xs).val:ℤ)-a.val+3*wind a xs ∧
    ((finish a xs).val:ℤ)-a.val+3*wind a xs ≤ xs.length := by
  induction xs generalizing a with
  | nil => simp [finish, wind]
  | cons b xs ih =>
    have h := ih b
    have e := step_identity a b
    have z := step_bound a b
    simp only [List.length_cons, Nat.cast_add, Nat.cast_one, finish, wind]
    omega

theorem triangle_selection (xs : List (Fin 3)) (a : Fin 3) (h : finish a xs=a) :
    3*|wind a xs| ≤ (xs.length:ℤ) := by
  have w:=path_bound xs a
  rw [h] at w
  simp only [sub_self, zero_add] at w
  rcases le_total 0 (wind a xs) with hi|hi
  · rw [abs_of_nonneg hi]; exact w.2
  · rw [abs_of_nonpos hi]; omega

theorem minimal_triangle : wind 0 [1,2,0]=1 ∧ finish 0 [1,2,0]=0 := by decide

theorem phase_needs_six_yukawas (n : ℕ) (k : ℤ) (nz : k≠0)
    (h : 3*|k|≤(n:ℤ)) : 6≤2*n := by
  by_cases s : 0≤k
  · rw [abs_of_nonneg s] at h; omega
  · rw [abs_of_neg (lt_of_not_ge s)] at h; omega

theorem signed_seesaw_roots (z m H d : ℝ) (hd : d^2=m*H) :
    z^2-(H-m)*z-d^2=(z+m)*(z-H) := by rw [hd];ring

theorem seesaw_active_fraction (m H : ℝ) (hm : 0 < m) (hH : 0 < H) :
    0 < m/(H+m) ∧ H/(H+m)+m/(H+m)=1 := by
  refine ⟨by positivity,?_⟩
  field_simp [(add_pos hH hm).ne']

theorem viete_circle (v x y z k : ℝ) (h1 : x+y+z=0)
    (h2 : x*y+y*z+z*x= -3/4) (h3 : x*y*z=k/4) :
    (1+v*x)+(1+v*y)+(1+v*z)=3 ∧
    (1+v*x)*(1+v*y)+(1+v*y)*(1+v*z)+(1+v*z)*(1+v*x)=3-3*v^2/4 ∧
    (1+v*x)*(1+v*y)*(1+v*z)=1-3*v^2/4+v^3*k/4 := by
  constructor
  · linear_combination v*h1
  constructor
  · linear_combination 2*v*h1+v^2*h2
  · linear_combination v*h1+v^2*h2+v^3*h3

theorem heavy_power_four (a b c p q r : ℝ) (h : a+b+c=p+q+r)
    (hh : a*b+b*c+c*a=p*q+q*r+r*p) : a^2+b^2+c^2=p^2+q^2+r^2 := by
  nlinarith only [congrArg (fun x:ℝ => x^2) h,hh]

theorem kernel_lower (q a b c hi : ℝ) (hq : 0≤q) (ha : 0<a) (hb : 0<b) (hc : 0<c)
    (h1 : a≤hi) (h2 : b≤hi) (h3 : c≤hi) :
    q/(q+hi)^3 ≤ q/((q+a)*(q+b)*(q+c)) := by
  have hhi : 0 < hi := lt_of_lt_of_le ha h1
  apply div_le_div_of_nonneg_left hq (by positivity)
  calc
    _ ≤ (q+hi)*(q+hi)*(q+hi) := by gcongr
    _ = _ := by ring

theorem kernel_upper (q a b c lo : ℝ) (hq : 0≤q) (hl : 0<lo)
    (h1 : lo≤a) (h2 : lo≤b) (h3 : lo≤c) :
    q/((q+a)*(q+b)*(q+c)) ≤ q/(q+lo)^3 := by
  have ha : 0 < a := lt_of_lt_of_le hl h1
  have hb : 0 < b := lt_of_lt_of_le hl h2
  apply div_le_div_of_nonneg_left hq (by positivity)
  calc
    _ = (q+lo)*(q+lo)*(q+lo) := by ring
    _ ≤ _ := by gcongr

def primitive (a t : ℝ) := t^2 / (2*a*(t+a)^2)

theorem primitive_derivative (a t : ℝ) (ha : 0<a) (ht : 0≤t) :
    HasDerivAt (primitive a) (t/(t+a)^3) t := by
  have hta : t+a≠0 := (add_pos_of_nonneg_of_pos ht ha).ne'
  have hnum : HasDerivAt (fun z : ℝ => z^2) (2*t) t := by
    simpa using (hasDerivAt_pow 2 t)
  have hp : HasDerivAt (fun z : ℝ => z+a) 1 t := (hasDerivAt_id t).add_const a
  have hden : HasDerivAt (fun z : ℝ => 2*a*(z+a)^2) (2*a*(2*(t+a))) t := by
    simpa using (hp.pow 2).const_mul (2*a)
  have H := hnum.div hden (show 2*a*(t+a)^2≠0 by positivity)
  convert H using 1
  · rfl
  · field_simp [ha.ne',hta]
    ring

theorem primitive_integral (a R : ℝ) (ha : 0<a) (hr : 0≤R) :
    (∫ t in (0:ℝ)..R, t/(t+a)^3) = primitive a R := by
  have deriv : ∀ x∈uIcc (0:ℝ) R, HasDerivAt (primitive a) (x/(x+a)^3) x := by
    intro x hx
    rw [uIcc_of_le hr] at hx
    exact primitive_derivative a x ha hx.1
  have cont : ContinuousOn (fun x : ℝ => x/(x+a)^3) (uIcc (0:ℝ) R) := by
    apply continuous_id.continuousOn.div ((continuous_id.add continuous_const).pow 3).continuousOn
    intro x hx
    rw [uIcc_of_le hr] at hx
    exact pow_ne_zero _ (add_pos_of_nonneg_of_pos hx.1 ha).ne'
  simpa [primitive] using intervalIntegral.integral_eq_sub_of_hasDerivAt deriv cont.intervalIntegrable

theorem primitive_tail (a t : ℝ) (ha : 0<a) (ht : 0≤t) :
    1/(2*a)-primitive a t=(2*t+a)/(2*(t+a)^2) := by
  unfold primitive
  field_simp [ha.ne',(add_pos_of_nonneg_of_pos ht ha).ne']
  ring

theorem primitive_tail_bound (a t : ℝ) (ha : 0<a) (ht : 0≤t) :
    0≤1/(2*a)-primitive a t ∧ 1/(2*a)-primitive a t≤1/(t+a) := by
  rw [primitive_tail a t ha ht]
  have hp:=add_pos_of_nonneg_of_pos ht ha
  refine ⟨by positivity,?_⟩
  rw [div_le_div_iff₀ (by positivity) hp]
  nlinarith only [mul_nonneg ha.le hp.le]

theorem inverse_exists_unique (f : ℝ → ℝ) (lo hi target : ℝ) (hl : lo≤hi)
    (hc : ContinuousOn f (Icc lo hi)) (hs : StrictAntiOn f (Icc lo hi))
    (h1 : f hi ≤ target) (h2 : target ≤ f lo) :
    ∃! y, y∈Icc lo hi ∧ f y=target := by
  obtain ⟨y,hy,fy⟩ := intermediate_value_Icc' hl hc ⟨h1,h2⟩
  refine ⟨y,⟨hy,fy⟩,?_⟩
  rintro z ⟨hz,fz⟩
  exact hs.injOn hz hy (fz.trans fy.symm)

theorem inverse_condition (m x y a b : ℝ) (hm : 0 < m)
    (h : m*|x-y|≤|a-b|) : |x-y| ≤ |a-b|/m := by
  apply (le_div_iff₀ hm).2
  linarith only [h, mul_comm m |x-y|]

theorem finite_multiplier (g g₀ v v₀ α : ℝ) (law : v-v₀=(α-1)*(g-g₀)) :
    (g+v)-(g₀+v₀)=α*(g-g₀) := by linarith only [law]

theorem reconstruction (x y z p q r a b c : ℝ) :
    a^2*p+b^2*q+c^2*r+2*(a*b*x+b*c*y+c*a*z) =
      (a*b+a*c-b*c)*(p+x+z)+(b*c+b*a-c*a)*(q+x+y)+(c*a+c*b-a*b)*(r+y+z)+
      (a-b)*(a-c)*p+(b-c)*(b-a)*q+(c-a)*(c-b)*r := by ring

theorem single_charged_insertion (x y z p q r a b c : ℝ) :
    a*p+b*q+c*r+(a+b)*x+(b+c)*y+(c+a)*z =
    a*(p+x+z)+b*(q+x+y)+c*(r+y+z) := by ring

theorem flavour_commutator (a b c : ℝ) (u v w : ℂ) :
    Matrix.det (!![(0:ℂ), ((a-b:ℝ):ℂ)*u, ((a-c:ℝ):ℂ)*star w;
    ((b-a:ℝ):ℂ)*star u,0,((b-c:ℝ):ℂ)*v; ((c-a:ℝ):ℂ)*w,((c-b:ℝ):ℂ)*star v,0]) =
    (( (a-b)*(b-c)*(c-a) : ℝ):ℂ)*(u*v*w-star (u*v*w)) := by
  rw [Matrix.det_fin_three]
  simp
  ring

theorem invisible_constant (f : ℝ → ℝ) (k a b : ℝ) :
    (f a+k)-(f b+k)=f a-f b := by ring

theorem coasting_or_accelerating (G ρ p C : ℝ) :
    -(4*Real.pi*G/3)*((ρ+C)+3*(p-C)) =
    -(4*Real.pi*G/3)*(ρ+3*p)+(8*Real.pi*G/3)*C := by ring

def fourth (f : ℝ → ℝ) (h : ℝ) :=
  (f (2*h)-4*f h+6*f 0-4*f (-h)+f (-2*h))/h^4

theorem fourth_polynomial (a b c d e h : ℝ) (hn : h≠0) :
    fourth (fun t => a+b*t+c*t^2+d*t^3+e*t^4) h=24*e := by
  unfold fourth
  field_simp [hn]
  ring

theorem fourth_log (h : ℝ) (hn : h≠0) :
    fourth (fun t => t^4*Real.log (t^2)) h=24*Real.log (h^2)+32*Real.log 4 := by
  have hs : h^2≠0 := pow_ne_zero _ hn
  have e : (2*h)^2=4*h^2 := by ring
  have f : (-2*h)^2=4*h^2 := by ring
  simp only [fourth]
  rw [e,f,Real.log_mul (by norm_num : (4:ℝ)≠0) hs]
  simp only [neg_sq, zero_pow (by decide : 4≠0), zero_mul, mul_zero, add_zero]
  field_simp [hn]
  ring

theorem fourth_log_running (h : ℝ) (hn : h≠0) :
    fourth (fun t => t^4*Real.log (t^2)) h -
    fourth (fun t => t^4*Real.log (t^2)) (2*h) = -24*Real.log 4 := by
  rw [fourth_log _ hn, fourth_log _ (mul_ne_zero (by norm_num) hn)]
  rw [show (2*h)^2=4*h^2 by ring, Real.log_mul (by norm_num) (pow_ne_zero _ hn)]
  ring

theorem statistics_cancellation (fermion boson : ℝ) :
    boson-fermion=0 ↔ boson=fermion := sub_eq_zero

/-- The fixed field-independent density values for which every compact radius is nonnegative form a half-line. -/
theorem circle_nonnegative_iff (F W : ℝ → ℝ) (r C : ℝ) (hmin : ∀ x, F r≤F x)
    (hw : ∀ x, 0<W x) :
    (∀ x, 0≤W x*(C+F x)) ↔ -F r≤C := by
  constructor
  · intro H
    have k:=nonneg_of_mul_nonneg_right (H r) (hw r)
    linarith
  · intro bound x
    apply mul_nonneg (hw x).le
    linarith only [hmin x,bound]

theorem critical_value_is_not_selected (F W : ℝ → ℝ) (r c₁ c₂ : ℝ) (minim : ∀ x, F r≤F x)
    (weights : ∀ x, 0<W x) (h : -F r≤c₁) (higher : c₁<c₂) :
    (∀ x, 0≤W x*(c₁+F x)) ∧ (∀ x, 0≤W x*(c₂+F x)) ∧ c₁≠c₂ :=
  ⟨(circle_nonnegative_iff F W r c₁ minim weights).2 h,
   (circle_nonnegative_iff F W r c₂ minim weights).2 (le_trans h higher.le),higher.ne⟩

theorem unique_critical_radius (D : ℝ → ℝ) (mono : StrictMonoOn D (Ioi 0))
    (a b : ℝ) (ha : 0<a) (hb : 0<b) (za : D a=0) (zb : D b=0) : a=b :=
  mono.injOn ha hb (za.trans zb.symm)

theorem casimir_derivative_sign (x B₁ B₂ A K : ℝ) (hx : 0<x) (ha : 0<A) (hk : 0<K)
    (h₁ : B₁= -x^2*A) (h₂ : B₂= -x*A+x^2*K) :
    3*B₁-x*B₂<0 := by
  rw [h₁,h₂]
  nlinarith only [show 0<x^2*A by positivity,show 0<x^3*K by positivity]

theorem circle_stationary_is_minkowski (C F r : ℝ) (h : C= -F) :
    (C+F)/r^2=0 := by rw [h];ring

theorem discrete_mode_bracket (q K P : ℝ) (hq : 0<q) (hk : 0<K) (hp : 0<P) :
    0<K*q^3/P := by positivity

theorem phase_minimum_for_every_radius {I : Type*} (U : I → ℝ → ℝ)
    (phase : ℝ) (radius : I) (mono : ∀ x t, U x phase≤U x t)
    (rad : ∀ x, U radius phase≤U x phase) :
    ∀ x t, U radius phase≤U x t := fun x t => le_trans (rad x) (mono x t)

theorem stationary_hessian_positive (r a x y : ℝ) (hr : 0<r) (ha : 0<a)
    (hn : x≠0 ∨ y≠0) : 0<r*x^2+a*y^2 := by
  rcases hn with h|h
  · exact add_pos_of_pos_of_nonneg (mul_pos hr (sq_pos_of_ne_zero h)) (mul_nonneg ha.le (sq_nonneg _))
  · exact add_pos_of_nonneg_of_pos (mul_nonneg hr.le (sq_nonneg _)) (mul_pos ha (sq_pos_of_ne_zero h))

theorem compact_momentum_tail (q w : ℝ) (hq : 0<q) (hw : 0≤w) :
    1-w/q≤Real.exp (-(w/q)) ∧ Real.exp (-(w/q))≤1 := by
  constructor
  · linarith only [Real.add_one_le_exp (-(w/q))]
  · exact Real.exp_le_one_iff.mpr (neg_nonpos.mpr (div_nonneg hw hq.le))

theorem regular_massless_scalar (B : ℝ) (hb : 0<B) : -(5*B)< -(4*B) := by linarith

theorem spectral_motion_monotone (y U V : ℝ) (hy : 0<y) (h : U<V) :
    -y*V< -y*U := by nlinarith only [mul_pos hy (sub_pos.mpr h)]

/-- Higher massive eigenvalues and opposite Majorana phases give a finite spacelike exchange. -/
theorem exchange_kernel (q m H : ℝ) (hq : 0<q) (hm : 0 < m) (hH : 0 < H) :
    q*m*H/(H+m)*(1/(q+m^2)-1/(q+H^2)) =
    q*m*H*(H-m)/((q+m^2)*(q+H^2)) := by
  have hp : H+m≠0 := (add_pos hH hm).ne'
  have h₁ : q+m^2≠0 := (add_pos_of_pos_of_nonneg hq (sq_nonneg m)).ne'
  have h₂ : q+H^2≠0 := (add_pos_of_pos_of_nonneg hq (sq_nonneg H)).ne'
  field_simp [hp,h₁,h₂]
  ring

theorem orientation_from_projector (v x y z lo hi a b c t : ℝ)
    (hl : lo≠hi) (match₁ : v=(1-t)*lo+t*hi) (match₂ : v=x*a+y*b+z*c) :
    t=(x*a+y*b+z*c-lo)/(hi-lo) := by
  apply (eq_div_iff (sub_ne_zero.mpr hl.symm)).2
  linarith only [match₁,match₂]

theorem unique_rank_one_direction (a b c : ℝ) (h : 0<a) :
    (a*b)/(a*a)=b/a ∧ (a*c)/(a*a)=c/a := by
  constructor <;> field_simp [h.ne']

theorem heavy_gap_strict (p q k1 k2 : ℝ) (hp : 0<p) (hq : 0<q) (hk : 0≤k1) (hs : k1<k2) :
    q*Real.log (1+k1*q^3/p)<q*Real.log (1+k2*q^3/p) := by
  apply mul_lt_mul_of_pos_left _ hq
  apply Real.strictMonoOn_log
  · exact show 0<1+k1*q^3/p by positivity
  · have hk2 : 0<k2 := lt_of_le_of_lt hk hs
    exact show 0<1+k2*q^3/p by positivity
  · gcongr

theorem heavy_gap_sandwich (p q k : ℝ) (hp : 0<p) (hq : 0<q) (hk : 0≤k) :
    q*((k*q^3/p)/(1+k*q^3/p)) ≤ q*Real.log (1+k*q^3/p) ∧
    q*Real.log (1+k*q^3/p) ≤ q*(k*q^3/p) := by
  let x:=k*q^3/p
  have hx : 0≤x := by dsimp [x];positivity
  have hp' : 0<1+x := by linarith
  have hi:=Real.log_le_sub_one_of_pos hp'
  have lo:=Real.log_le_sub_one_of_pos (inv_pos.mpr hp')
  rw [Real.log_inv] at lo
  have eq : 1-(1+x)⁻¹=x/(1+x) := by field_simp [hp'.ne'];ring
  constructor
  · apply mul_le_mul_of_nonneg_left _ hq.le
    change x/(1+x)≤Real.log (1+x)
    linarith only [lo,eq]
  · apply mul_le_mul_of_nonneg_left _ hq.le
    linarith only [hi]

theorem no_mass_only_acceleration {D : Type*} (observations : D) (a b : ℝ) (ne : a≠b) :
    ¬ ∃ f : D → ℝ, f observations=a ∧ f observations=b := by
  rintro ⟨f,ha,hb⟩
  exact ne (ha.symm.trans hb)

theorem common_absolute_zero (V H : ℝ → ℝ) (lab origin : ℝ)
    (same : H lab=0) :
    (V lab+H lab)-(V origin+H origin)=(V lab-V origin)-H origin ∧
    V lab+H lab=V lab := by rw [same];constructor <;> ring

theorem arbitrary_response_has_selector {I : Type*} (G : I → ℝ) (f : ℝ → ℝ)
    (lo hi : ℝ) (hl : lo≤hi) (hc : ContinuousOn f (Icc lo hi))
    (hs : StrictAntiOn f (Icc lo hi)) (α base ref : ℝ)
    (range : ∀ x, f hi≤ref+(α-1)*(G x-base) ∧ ref+(α-1)*(G x-base)≤f lo) :
    ∃ y : I → ℝ, ∀ x, y x∈Icc lo hi ∧ (G x+f (y x))-(base+ref)=α*(G x-base) := by
  have hh : ∀ x, ∃ z, z∈Icc lo hi ∧ f z=ref+(α-1)*(G x-base) := by
    intro x
    exact (inverse_exists_unique f lo hi _ hl hc hs (range x).1 (range x).2).exists
  choose selector membership law using hh
  refine ⟨selector,fun x => ⟨membership x,?_⟩⟩
  rw [law]
  ring

/-- A signed arrow matrix. The two endpoint diagonals interlace the prescribed eigenvalues. -/
theorem arrow_characteristic (z a b c d : ℝ) :
    Matrix.det (!![z-a,-b,0; -b,z,-c; 0,-c,z-d]) =
    (z-a)*z*(z-d)-b^2*(z-d)-c^2*(z-a) := by
  rw [Matrix.det_fin_three];simp;ring

theorem arrow_interpolation (z a d b c l m n : ℝ)
    (h : a+d=l+m+n) (had : a≠d)
    (hb : b*(d-a)=(a-l)*(a-m)*(a-n))
    (hc : c*(a-d)=(d-l)*(d-m)*(d-n)) :
    (z-a)*z*(z-d)-b*(z-d)-c*(z-a)=(z-l)*(z-m)*(z-n) := by
  apply (mul_left_cancel₀ (sub_ne_zero.mpr had) : (a-d)*_=(a-d)*_ → _)
  linear_combination (z-d)*hb-(z-a)*hc+((a-d)*(-z^2+(a+d)*z-a*d))*h

theorem universal_dirac_pair (q d m H : ℝ) (h : m*H=d^2) :
    (q+m^2)*(q+H^2)=(q+d^2)^2+q*(H-m)^2 := by
  linear_combination (H*m+d^2+2*q)*h

def threePairs (u v a b c : ℝ) := (u+v*a)*(u+v*b)*(u+v*c)

theorem full_phase_factor (u v a b c A B C : ℝ) (s : a+b+c=A+B+C)
    (p : a*b+b*c+c*a=A*B+B*C+C*A) :
    threePairs u v a b c-threePairs u v A B C = v^3*(a*b*c-A*B*C) := by
  unfold threePairs
  linear_combination u^2*v*s+u*v^2*p

theorem full_rank_removes_singlet_zero (d : ℝ) (hd : d≠0) (a b c : ℝ) :
    0 < threePairs ((0+d^2)^2) 0 a b c := by
  simp [threePairs]
  positivity

theorem triangle_coordinates (x t : ℝ) (hc : t^2=3*(1-x^2)) :
    let y:=(-x+t)/2; let z:=(-x-t)/2
    x+y+z=0 ∧ x*y+y*z+z*x= -3/4 ∧ x*y*z=(4*x^3-3*x)/4 := by
  dsimp
  refine ⟨by ring,?_,?_⟩
  · linear_combination -(1/4)*hc
  · linear_combination -(x/4)*hc

theorem phase_only_determinant (a b c d x : ℝ) :
    (a*c^2)^2+(b^2*d)^2+2*a*c^2*b^2*d*x -
    ((a*c^2)^2+(b^2*d)^2-2*a*c^2*b^2*d) = 2*a*d*b^2*c^2*(x+1) := by ring

theorem matched_slope_norm (h σ : ℝ) :
    ((-1/16:ℝ)^2*2+(5/4:ℝ)^2*2+(-4:ℝ)^2*2+(45/8:ℝ)^2)*σ^2/h^8 =
      (8547/128:ℝ)*σ^2/h^8 := by
  norm_num

theorem matched_reference_rigidity (G F g c : ℝ) (h : G=F) :
    (G+c)-(F+c)=0 ∧ (G+c+g)-(F+c)=g := by rw [h];constructor <;> ring

/-- A pair of opposite type-I eigenstates cancels every mass-independent nuclear term. -/
theorem signed_pair_kernel (L H W kl kh c : ℝ) (hs : H+L≠0) :
    W*L*(H/(H+L))*(kl+c)-W*H*(L/(H+L))*(kh+c) =
      W*(L*H/(H+L))*(kl-kh) := by
  field_simp [hs]
  ring

theorem same_amplitude_for_any_nucleus {I : Type*} [Fintype I]
    (w u m n : I → ℝ) (N : ℝ → ℝ) (masses : ∀ i, m i=n i)
    (weights : ∀ i, w i=u i) :
    ∑ i, w i*m i*N (m i) = ∑ i, u i*n i*N (n i) := by
  apply Finset.sum_congr rfl
  intro i _
  rw [weights,masses]

theorem response_rescaling (T s : ℝ) (hl : s≠0) :
    T/(s^2)*s^2=T := div_mul_cancel₀ T (pow_ne_zero _ hl)

theorem rejects_every_phase (T limit top : ℝ) (h : T≤top) (bound : top<limit) :
    T<limit := lt_of_le_of_lt h bound

end WeakVacuum

#print axioms WeakVacuum.step_identity
#print axioms WeakVacuum.step_bound
#print axioms WeakVacuum.path_bound
#print axioms WeakVacuum.triangle_selection
#print axioms WeakVacuum.minimal_triangle
#print axioms WeakVacuum.phase_needs_six_yukawas
#print axioms WeakVacuum.signed_seesaw_roots
#print axioms WeakVacuum.seesaw_active_fraction
#print axioms WeakVacuum.viete_circle
#print axioms WeakVacuum.heavy_power_four
#print axioms WeakVacuum.kernel_lower
#print axioms WeakVacuum.kernel_upper
#print axioms WeakVacuum.primitive_derivative
#print axioms WeakVacuum.primitive_integral
#print axioms WeakVacuum.primitive_tail
#print axioms WeakVacuum.primitive_tail_bound
#print axioms WeakVacuum.inverse_exists_unique
#print axioms WeakVacuum.inverse_condition
#print axioms WeakVacuum.finite_multiplier
#print axioms WeakVacuum.reconstruction
#print axioms WeakVacuum.single_charged_insertion
#print axioms WeakVacuum.flavour_commutator
#print axioms WeakVacuum.invisible_constant
#print axioms WeakVacuum.coasting_or_accelerating
#print axioms WeakVacuum.fourth_polynomial
#print axioms WeakVacuum.fourth_log
#print axioms WeakVacuum.fourth_log_running
#print axioms WeakVacuum.statistics_cancellation
#print axioms WeakVacuum.circle_nonnegative_iff
#print axioms WeakVacuum.critical_value_is_not_selected
#print axioms WeakVacuum.unique_critical_radius
#print axioms WeakVacuum.casimir_derivative_sign
#print axioms WeakVacuum.circle_stationary_is_minkowski
#print axioms WeakVacuum.discrete_mode_bracket
#print axioms WeakVacuum.phase_minimum_for_every_radius
#print axioms WeakVacuum.stationary_hessian_positive
#print axioms WeakVacuum.compact_momentum_tail
#print axioms WeakVacuum.regular_massless_scalar
#print axioms WeakVacuum.spectral_motion_monotone
#print axioms WeakVacuum.exchange_kernel
#print axioms WeakVacuum.orientation_from_projector
#print axioms WeakVacuum.unique_rank_one_direction
#print axioms WeakVacuum.heavy_gap_strict
#print axioms WeakVacuum.heavy_gap_sandwich
#print axioms WeakVacuum.no_mass_only_acceleration
#print axioms WeakVacuum.common_absolute_zero
#print axioms WeakVacuum.arbitrary_response_has_selector
#print axioms WeakVacuum.arrow_characteristic
#print axioms WeakVacuum.arrow_interpolation
#print axioms WeakVacuum.universal_dirac_pair
#print axioms WeakVacuum.full_phase_factor
#print axioms WeakVacuum.full_rank_removes_singlet_zero
#print axioms WeakVacuum.triangle_coordinates
#print axioms WeakVacuum.phase_only_determinant
#print axioms WeakVacuum.matched_slope_norm
#print axioms WeakVacuum.matched_reference_rigidity
#print axioms WeakVacuum.signed_pair_kernel
#print axioms WeakVacuum.same_amplitude_for_any_nucleus
#print axioms WeakVacuum.response_rescaling
#print axioms WeakVacuum.rejects_every_phase
