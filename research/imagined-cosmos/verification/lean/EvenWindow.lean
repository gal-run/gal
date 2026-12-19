import Mathlib

noncomputable section
open Real Finset
open scoped BigOperators

namespace EvenWindow

/-- Positive image moments force a heavy particle's fourth-mode sum to be negative. -/
theorem heavy_fourth (t b k : ℝ) (ht : 12 ≤ t) (hb : 0 < b)
    (hk : k ≤ (1+1/(2*t))*b) :
    36*(t^2*b+2*t*k)+7*t^3*k-t^4*b < 0 := by
  have h0 : 0<t := by linarith
  have c : t^2-36 > (7*t+72/t)*(1+1/(2*t)) := by
    field_simp [h0.ne']
    nlinarith [sq_nonneg (t-12),mul_nonneg (sq_nonneg (t-12)) (sub_nonneg.mpr ht),
      mul_nonneg (sq_nonneg (t-12)) (sq_nonneg t)]
  have factor : 0 < 7*t+72/t := by positivity
  have u := mul_le_mul_of_nonneg_left hk factor.le
  have v := mul_lt_mul_of_pos_right c hb
  have j : (7*t+72/t)*k < (t^2-36)*b := by nlinarith only [u,v]
  have r := mul_lt_mul_of_pos_left j (sq_pos_of_pos h0)
  field_simp [h0.ne'] at r ⊢
  nlinarith only [mul_lt_mul_of_pos_left r h0]

theorem light_fourth_cap (b b0 l s : ℝ) (h : 4*b+l≤4*b0) (hl : 0≤l) (hs : 0 ≤ s) :
    36*b+7*l-s≤36*b0 := by linarith

theorem positive_source_upper (c d b ρ : ℝ) (hc : -4*b≤c) (hd : 0<d)
    (stat : ρ= -(c+d/2)) : ρ<4*b := by linarith

theorem physical_inverse_frequency (d l s n : ℝ) (hm : (n^2-7)*d=2*l+s)
    (hn : n≠0) : (1/n^2)*(7*d+2*l+s)=d := by
  field_simp
  linear_combination -hm

theorem stationary_depth (c d l ρ : ℝ) (df : d=4*c+l)
    (hs : ρ= -(c+d/2)) : d=(l-4*ρ)/3 := by linarith

def p2 (x : ℝ) := (x^3-x)/6
def p4 (x : ℝ) := (3*x^5-10*x^3+7*x)/30

theorem midpoint_antidifferences (x : ℝ) :
    p2 (x+2)-p2 x=(x+1)^2 ∧ p4 (x+2)-p4 x=(x+1)^4 := by
  unfold p2 p4
  constructor <;> ring

theorem shifted_sum_two (m : ℕ) (a : ℝ) :
    ∑ i ∈ range m, (2*(i:ℝ)+a+1)^2=p2 (2*(m:ℝ)+a)-p2 a := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [sum_range_succ,ih,Nat.cast_succ]
    have h:= (midpoint_antidifferences (2*(m:ℝ)+a)).1
    unfold p2 at *
    ring

theorem shifted_sum_four (m : ℕ) (a : ℝ) :
    ∑ i ∈ range m, (2*(i:ℝ)+a+1)^4=p4 (2*(m:ℝ)+a)-p4 a := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [sum_range_succ,ih,Nat.cast_succ]
    unfold p4
    ring

def z (n i : ℕ) : ℝ := (2*(i:ℝ)-(n:ℝ)+1)/(2*(n:ℝ))
def harmonic (n : ℕ) : ℝ := ∑ i ∈ range n, 1/((n:ℝ)+2*(i:ℝ)+1)

theorem z_in_range {n i : ℕ} (hi : i<n) : -(1:ℝ)/2 ≤ z n i ∧ z n i ≤ 1/2 := by
  have h : 0<(n:ℝ) := by exact_mod_cast (Nat.zero_lt_of_lt hi)
  have k : (i:ℝ)+1 ≤ (n:ℝ) := by exact_mod_cast hi
  unfold z
  constructor
  · apply (le_div_iff₀ (by positivity)).2
    linarith [Nat.cast_nonneg (α:=ℝ) i]
  · apply (div_le_iff₀ (by positivity)).2
    linarith

theorem midpoint_two (n : ℕ) (hn : 0<n) :
    ∑ i ∈ range n, (z n i)^2=(n:ℝ)*(1-1/(n:ℝ)^2)/12 := by
  have h : (n:ℝ)≠0 := by exact_mod_cast hn.ne'
  simp only [z,div_pow, ← Finset.sum_div]
  have q:=shifted_sum_two n (-(n:ℝ))
  simp only [← sub_eq_add_neg] at q
  rw [q]
  unfold p2
  field_simp
  ring

theorem midpoint_four (n : ℕ) (hn : 0<n) :
    ∑ i ∈ range n, (z n i)^4=(n:ℝ)*(3-10/(n:ℝ)^2+7/(n:ℝ)^4)/240 := by
  have h : (n:ℝ)≠0 := by exact_mod_cast hn.ne'
  simp only [z,div_pow, ← Finset.sum_div]
  have q:=shifted_sum_four n (-(n:ℝ))
  simp only [← sub_eq_add_neg] at q
  rw [q]
  unfold p4
  field_simp
  ring

theorem reciprocal_window (x : ℝ) (hl : -(1:ℝ)/2≤x) (hu : x≤1/2) :
    1+x^2+x^4 ≤ 1/(1-x^2) ∧ 1/(1-x^2) ≤ 1+x^2+4*x^4/3 := by
  have y : x^2≤1/4 := by nlinarith [mul_nonneg (by linarith : 0≤1/2-x) (by linarith : 0≤1/2+x)]
  have d : 0<1-x^2 := by linarith
  constructor
  · apply (le_div_iff₀ d).2
    nlinarith [pow_nonneg (sq_nonneg x) 3]
  · apply (div_le_iff₀ d).2
    nlinarith [mul_nonneg (by linarith : 0≤1/4-x^2) (sq_nonneg (x^2))]

theorem pair_reciprocals (n t : ℝ) (hn : 0<n) (ha : 0<n+t) (hb : 0<3*n-t) :
    1/(n+t)+1/(3*n-t)=(1/n)*(1/(1-((t-n)/(2*n))^2)) := by
  have fac : 1-((t-n)/(2*n))^2=(n+t)*(3*n-t)/(4*n^2) := by
    field_simp
    ring
  calc
    _ = (4*n)/((n+t)*(3*n-t)) := by
      rw [div_add_div _ _ ha.ne' hb.ne']
      congr 1; ring
    _ = (1/n)*(4*n^2/((n+t)*(3*n-t))) := by
      rw [← mul_div_assoc]
      congr 1
      field_simp
    _ = _ := by rw [fac,one_div_div]

theorem harmonic_pair_sum (n : ℕ) (hn : 0<n) :
    2*harmonic n=(1/(n:ℝ))*(∑ i ∈ range n, 1/(1-(z n i)^2)) := by
  let f : ℕ → ℝ := fun i => 1/((n:ℝ)+2*(i:ℝ)+1)
  have reflected : (∑ i ∈ range n, f (n-1-i))=∑ i ∈ range n, f i := Finset.sum_range_reflect f n
  change 2*(∑ i ∈ range n,f i)=_
  rw [two_mul]
  conv_lhs => arg 2; rw [← reflected]
  rw [← sum_add_distrib,Finset.mul_sum]
  apply sum_congr rfl
  intro i hi
  have hi' := mem_range.mp hi
  have hn' : 0<(n:ℝ) := by exact_mod_cast hn
  have he : ((n-1-i:ℕ):ℝ)=(n:ℝ)-1-(i:ℝ) := by
    rw [Nat.cast_sub (by omega),Nat.cast_sub (by omega),Nat.cast_one]
  dsimp [f,z]
  rw [he]
  have vk : (i:ℝ)+1 ≤ (n:ℝ) := by exact_mod_cast hi'
  have w:=pair_reciprocals (n:ℝ) (2*(i:ℝ)+1) hn' (by positivity)
    (by linarith)
  convert w using 1 <;> ring_nf

theorem harmonic_uniform (n : ℕ) (hn : 6≤n) :
    (5455:ℝ)/10000 ≤ harmonic n ∧ harmonic n ≤ 55/100 := by
  have hp : 0<n := by omega
  have hr : (6:ℝ) ≤ n := by exact_mod_cast hn
  have hn' : 0<(n:ℝ) := by positivity
  have pos : 0<(n:ℝ)^2 := by positivity
  have lo := Finset.sum_le_sum (s := range n) (f := fun i => 1+(z n i)^2+(z n i)^4)
    (g := fun i => 1/(1-(z n i)^2)) (fun i hi => (reciprocal_window _ (z_in_range (mem_range.mp hi)).1 (z_in_range (mem_range.mp hi)).2).1)
  have hi := Finset.sum_le_sum (s := range n) (f := fun i => 1/(1-(z n i)^2))
    (g := fun i => 1+(z n i)^2+4*(z n i)^4/3) (fun i h => (reciprocal_window _ (z_in_range (mem_range.mp h)).1 (z_in_range (mem_range.mp h)).2).2)
  have s2 := midpoint_two n hp
  have s4 := midpoint_four n hp
  have rel:=harmonic_pair_sum n hp
  have hsum : (∑ i ∈ range n, 1/(1-(z n i)^2))=2*harmonic n*(n:ℝ) := by
    field_simp at rel
    linarith
  simp only [sum_add_distrib,sum_const,card_range,nsmul_eq_mul,mul_one,← Finset.sum_div,← Finset.mul_sum,s2,s4,hsum] at lo hi
  have u : 1/(n:ℝ)^2 ≤ 1/36 := (div_le_div_iff₀ pos (by norm_num)).2 (by nlinarith [mul_nonneg (by linarith : 0≤(n:ℝ)-6) (by linarith : 0≤(n:ℝ)+6)])
  have v : 1/(n:ℝ)^4 ≤ 1/(n:ℝ)^2 := (div_le_div_iff₀ (by positivity) pos).2 (by nlinarith [mul_nonneg (sq_nonneg (n:ℝ)) (by nlinarith : 0≤(n:ℝ)^2-1)])
  let X : ℝ := 1/(n:ℝ)^2
  let Y : ℝ := 1/(n:ℝ)^4
  have lo' : (1+(1-X)/12+(3-10*X+7*Y)/240)*(n:ℝ) ≤ (2*harmonic n)*(n:ℝ) := by
    calc
      _ = (n:ℝ) + n*(1-1/(n:ℝ)^2)/12+n*(3-10/(n:ℝ)^2+7/(n:ℝ)^4)/240 := by dsimp [X,Y];ring
      _ ≤ _ := lo
  have hi' : (2*harmonic n)*(n:ℝ) ≤ (1+(1-X)/12+4*((3-10*X+7*Y)/240)/3)*(n:ℝ) := by
    calc
      _ ≤ (n:ℝ)+n*(1-1/(n:ℝ)^2)/12+4*(n*(3-10/(n:ℝ)^2+7/(n:ℝ)^4)/240)/3 := hi
      _ = _ := by dsimp [X,Y];ring
  have xlo := le_of_mul_le_mul_right lo' hn'
  have xhi := le_of_mul_le_mul_right hi' hn'
  have hh : X≤1/36 := u
  have vv : Y≤X := v
  have xp : 0≤X := by dsimp [X];positivity
  have yp : 0≤Y := by dsimp [Y];positivity
  constructor <;> linarith only [xlo,xhi,hh,vv,xp,yp]

theorem normalized_even_polynomial (h u v x : ℝ) :
    h/8*(12+u-(36+7*u)*x)^2+(1-x)/3-(100+14*u+v-(388+98*u+7*v)*x)/12 =
    18*h*(1-3*x)^2-8+32*x+(1-7*x)*(3*h*(1-3*x)-7/6)*u+
    h*((1-7*x)*u)^2/8-(1-7*x)*v/12 := by ring

theorem even_failed_endpoint (n p : ℝ) (hn : 0<n) (hp : 0<p) : -(π*p)/(2*n)<0 :=
  div_neg_of_neg_of_pos (neg_neg_of_pos (mul_pos Real.pi_pos hp)) (by positivity)

theorem continuous_source_regular (p lo hi : ℝ) (hl : lo<p) (hh : p<hi) :
    ∃ q ∈ Set.Ioo lo hi, q≠p := by
  refine ⟨(p+hi)/2,⟨by linarith,by linarith⟩,?_⟩
  linarith


/-- At a stationary radius the bulk and local constant terms have different slopes.
Here k=2πR, f is the five-dimensional Casimir density, f1=Df and f2=D²f. -/
theorem on_shell_counterterms (k f f1 b t ρ : ℝ)
    (val : ρ=k*(b+f)+t) (stat : k*(f1-f-b)-2*t=0) :
    t=k*f1-ρ ∧ k*b=2*ρ-k*(f1+f) := by constructor <;> nlinarith

theorem radion_invariant (k f f1 f2 b t ρ mp2m2 : ℝ)
    (val : ρ=k*(b+f)+t) (stat : k*(f1-f-b)-2*t=0)
    (mass : mp2m2=2/3*(k*(b+f-2*f1+f2)+4*t)) :
    ρ+3*mp2m2/4=k*(f2+f1)/2 := by nlinarith

theorem vacuum_scale_upper (ρ energy mass : ℝ) (hm : 0 < mass)
    (h : ρ + 3*mass/4 = energy) : ρ < energy := by linarith

theorem invariant_mass_prediction (ρ I mp2 m2 : ℝ) (h : mp2≠0)
    (eq : ρ+3*(mp2*m2)/4=I) : m2=4*(I-ρ)/(3*mp2) := by
  field_simp
  linarith

theorem two_parameter_inversion (k f f1 ρ : ℝ) (hk : k≠0) :
    let t:=k*f1-ρ
    let b:=(2*ρ-k*(f1+f))/k
    k*(b+f)+t=ρ ∧ k*(f1-f-b)-2*t=0 := by
  dsimp
  constructor <;> field_simp <;> ring

theorem fixed_radius_degeneracy (k f f1 b t db : ℝ) (stat : k*(f1-f-b)-2*t=0) :
    k*(f1-f-(b+db))-2*(t-k*db/2)=0 ∧
    k*(b+db+f)+(t-k*db/2)=(k*(b+f)+t)+k*db/2 := by
  constructor <;> nlinarith

theorem stationary_envelope (w v slope dr db dt : ℝ) (st : slope=0) :
    slope*dr+w*db+v*dt=w*db+v*dt := by rw [st];ring

theorem cubic_operator_annihilates_two_terms (a b : ℝ) :
    (a+4*b)+3*(-a-2*b)+2*(a+b)=0 := by ring

theorem physical_reference_independence (r R U : ℝ) (hr : r≠0) (hR : R≠0) :
    (r/R)^2*U/(r/R)^2=U := by field_simp

theorem dust_minimum_absent (A slope density cap : ℝ) (hA : 0<A)
    (bound : 2*slope/A≤cap) (high : cap<density) : slope-density*A/2<0 := by
  have h := (div_le_iff₀ hA).1 bound
  nlinarith [mul_lt_mul_of_pos_right high hA]

theorem unscreened_ppn : (1-(1:ℝ)/3)/(1+1/3)=1/2 := by norm_num

theorem clock_reflection_at_turn (vel fieldvel : ℝ) (h : vel=0) (hx : fieldvel=0) :
    (vel,fieldvel)=(-vel,-fieldvel) := by rw [h,hx];simp

def radiusKernel (t : ℝ) := Real.exp (-t)*(60+60*t+27*t^2+7*t^3+t^4)

theorem radius_kernel_derivative (t : ℝ) : HasDerivAt radiusKernel
    (-Real.exp (-t)*(6*t+6*t^2+3*t^3+t^4)) t := by
  unfold radiusKernel
  have d := ((hasDerivAt_neg t).exp).mul
    (((((hasDerivAt_const t (60:ℝ)).add ((hasDerivAt_id t).const_mul 60)).add
      (((hasDerivAt_id t).pow 2).const_mul 27)).add
      (((hasDerivAt_id t).pow 3).const_mul 7)).add ((hasDerivAt_id t).pow 4))
  convert d using 1
  · funext y
    rfl
  · simp [id, Pi.add_apply, Pi.pow_apply]
    ring

theorem radius_kernel_strict (t : ℝ) (ht : 0<t) : deriv radiusKernel t < 0 := by
  rw [(radius_kernel_derivative t).deriv]
  have hp : 0 < 6*t+6*t^2+3*t^3+t^4 := by positivity
  exact mul_neg_of_neg_of_pos (neg_neg_of_pos (Real.exp_pos _)) hp

theorem unique_radius_crossing (F : ℝ → ℝ) (ρ r s : ℝ) (hr : 0<r) (hs : 0<s)
    (hρ : 0≤ρ) (decreasing : StrictAntiOn F (Set.Ioi 0))
    (er : F r=ρ*r^4) (es : F s=ρ*s^4) : r=s := by
  by_contra h
  rcases lt_or_gt_of_ne h with lt|gt
  · have d:=decreasing hr hs lt
    rw [er,es] at d
    exact (not_lt_of_ge (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hr.le lt.le 4) hρ)) d
  · have d:=decreasing hs hr gt
    rw [er,es] at d
    exact (not_lt_of_ge (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hs.le gt.le 4) hρ)) d

theorem scaled_kernel_bounds_radius (F : ℝ → ℝ) (ρ r cap : ℝ) (hr : 0<r)
    (hc : 0<cap) (hρ : 0≤ρ) (decreasing : AntitoneOn F (Set.Ioi 0))
    (stable : ρ*r^4<F r) (boundary : F cap=ρ*cap^4) : r<cap := by
  by_contra! h
  have q:=decreasing hc hr h
  rw [boundary] at q
  exact (not_lt_of_ge (le_trans q (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hc.le h 4) hρ))) stable

theorem tidal_shift_response (u ρ s q : ℝ) (hu : 0 < u) (hp : 0 < ρ)
    (force : u*s=2) (frame : q=1+ρ*s) : q=1+2*ρ/u ∧ 1<q := by
  have hs : s=2/u := (eq_div_iff hu.ne').2 (by linarith [mul_comm u s])
  rw [frame,hs]
  constructor
  · ring
  · have h : 0 < ρ*(2/u) := by positivity
    linarith

theorem rod_density_shift_response (u ρ s q : ℝ) (hu : 0 < u) (hp : 0 < ρ)
    (force : s*u=2) (frame : q=1+2*ρ*s) : q=1+4*ρ/u ∧ 1<q := by
  have hs : s=2/u := (eq_div_iff hu.ne').2 force
  rw [frame,hs]
  constructor
  · ring
  · have h : 0 < 2*ρ*(2/u) := by positivity
    linarith

theorem cubic_coupling_sum (k f f1 f2 f3 b t u2 u3 : ℝ)
    (stationary : k*(f1-f-b)-2*t=0)
    (mass : u2=k*(b+f-2*f1+f2)+4*t)
    (cubic : u3=k*(-b-f+3*f1-3*f2+f3)-8*t) :
    u3+3*u2=k*(f3-f1) := by nlinarith

theorem tidal_ratio_from_radius (ρ obs response : ℝ) (h : ρ<obs)
    (eq : response=1+ρ/(obs-ρ)) : response=obs/(obs-ρ) := by
  rw [eq]
  field_simp [(sub_pos.mpr h).ne']; ring

theorem euclidean_trapped_derivative (a ap e b v u : ℝ) (ha : 0<a) (hc : ap<0)
    (hv : -b≤u) (energy : e=v^2/2-u) :
    0≤4*a^3*ap*(e-b)+a^4*(-2*ap/a*v^2) := by
  have eqn : 4*a^3*ap*(e-b)+a^4*(-2*ap/a*v^2) = -4*a^3*ap*(u+b) := by
    rw [energy]
    field_simp
    ring
  rw [eqn]
  have h : 0 ≤ u+b := by linarith
  exact mul_nonneg (by nlinarith [mul_neg_of_pos_of_neg (pow_pos ha 3) hc]) h

theorem contracting_speed_bound (a ap e : ℝ) (h : ap < 0) (he : 0 < e)
    (constraint : ap^2=1+a^2*e) : ap≤-1 := by
  nlinarith [mul_nonneg (sq_nonneg a) he.le]

theorem trapped_curvature (a B e u v c : ℝ) (ha : 0<a) (hb : -B ≤ u)
    (energy : e=v^2/2-u) (bound : c≤a^4*(e-B)) : 2*c/a^4-6*B≤v^2+6*u := by
  have u0 := (div_le_iff₀ (pow_pos ha 4)).2 (by linarith only [bound,mul_comm (e-B) (a^4)] : c≤(e-B)*a^4)
  have v0 : 2*c/a^4=2*(c/a^4) := by ring
  rw [v0]
  linarith
/-- Evaluate the Hessian with ordinary scalar-coordinate components at a stationary point.
No choice of a mass eigenbasis or inverse matrix is required. -/
def actionH {n : ℕ} (H : Fin n → Fin n → ℝ) (s : Fin n → ℝ) (i : Fin n) :=
  ∑ j, H i j*s j

def pair {n : ℕ} (a b : Fin n → ℝ) : ℝ := ∑ i, a i*b i

theorem differentiated_stationarity {n : ℕ} (H : Fin n → Fin n → ℝ) (s α : Fin n → ℝ)
    (force : ∀ i, actionH H s i= -4*α i) :
    pair s (actionH H s)= -4*pair s α := by
  unfold pair
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i _
  rw [force]
  ring

theorem stable_scalar_tidal_response {n : ℕ} (H : Fin n → Fin n → ℝ)
    (s α : Fin n → ℝ) (ρ χ : ℝ) (hρ : 0≤ρ)
    (stable : ∀ v : Fin n → ℝ, 0≤pair v (actionH H v))
    (force : ∀ i, actionH H s i= -4*α i)
    (tide : χ=1-2*ρ*pair s α) :
    χ=1+ρ/2*pair s (actionH H s) ∧ 1≤χ := by
  have q:=differentiated_stationarity H s α force
  have pos:=mul_nonneg hρ (stable s)
  constructor <;> nlinarith [congrArg (fun k : ℝ => ρ*k) q]

theorem stable_scalar_rod_response {n : ℕ} (H : Fin n → Fin n → ℝ)
    (s α : Fin n → ℝ) (ρ χ : ℝ) (hρ : 0≤ρ)
    (stable : ∀ v : Fin n → ℝ, 0≤pair v (actionH H v))
    (force : ∀ i, actionH H s i= -4*α i)
    (rods : χ=1-4*ρ*pair s α) :
    χ=1+ρ*pair s (actionH H s) ∧ 1≤χ := by
  have q:=differentiated_stationarity H s α force
  have pos:=mul_nonneg hρ (stable s)
  constructor <;> nlinarith [congrArg (fun k : ℝ => ρ*k) q]

theorem unsourced_null_direction {n : ℕ} (H : Fin n → Fin n → ℝ) (s z α : Fin n → ℝ)
    (force : ∀ i, actionH H s i= -4*α i)
    (null : ∀ v, pair z (actionH H v)=0) : pair z α=0 := by
  have q : pair z (actionH H s)= -4*pair z α := by
    unfold pair
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    rw [force]
    ring
  rw [null] at q
  linarith

theorem branch_energy_derivative {v A : ℝ → ℝ} {t slope : ℝ}
    (hA : HasDerivAt A slope t) (unit : A t=1) (hs : HasDerivAt v (-4*t*slope) t) :
    HasDerivAt (fun z => v z + z*(A z)^4) 1 t := by
  have d:=hs.add ((hasDerivAt_id t).mul (hA.pow 4))
  convert d using 1
  · funext z
    rfl
  · simp [unit,id]
    ring

theorem branch_tide_derivative {u A : ℝ → ℝ} {t ρ slope : ℝ}
    (hu : HasDerivAt u 1 t) (hA : HasDerivAt A slope t) (unit : A t=1) (val : u t=ρ) :
    HasDerivAt (fun z => u z/(A z)^2) (1-2*ρ*slope) t := by
  have d:=hu.div (hA.pow 2) (by simp [unit])
  convert d using 1; simp [unit,val]; ring

theorem branch_rod_derivative {u A : ℝ → ℝ} {t ρ slope : ℝ}
    (hu : HasDerivAt u 1 t) (hA : HasDerivAt A slope t) (unit : A t=1) (val : u t=ρ) :
    HasDerivAt (fun z => u z/(A z)^4) (1-4*ρ*slope) t := by
  have d:=hu.div (hA.pow 4) (by simp [unit])
  convert d using 1; simp [unit,val]; ring

theorem metric_fr_response (F F2 R m : ℝ) (h2 : 0<F2) (hR : 0<R)
    (hm : 0 < m) (traceMass : 3*m*F2=F-R*F2) :
    F/(F-R*F2)=1+R/(3*m) ∧ 1<F/(F-R*F2) := by
  have den : 0<F-R*F2 := by rw [← traceMass];positivity
  have eqn : F/(F-R*F2)=1+R/(3*m) := by
    field_simp [den.ne',hm.ne']
    nlinarith [congrArg (fun k : ℝ => R*k) traceMass]
  rw [eqn]
  exact ⟨rfl,by have h : 0 < R/(3*m) := by positivity
                linarith⟩
/-- A constant shift, a matter-frame Ricci coefficient F, and an Euler-density
coupling share one vector b = ∇F + 8 H²∇f in the constraint and field equation. -/
theorem constrained_stiffness (F H b g k pos vel acc dh dhdot : ℝ) (hF : F≠0)
    (ham : dh=(H*b*pos-b*vel)/(2*F)) (evol : dhdot=(H*b*vel-b*acc)/(2*F)) :
    g*(acc+3*H*vel)+k*pos-3*b*(dhdot+4*H*dh) =
    (g+3*b^2/(2*F))*(acc+3*H*vel)+(k-6*H^2*b^2/F)*pos := by
  rw [ham,evol]
  field_simp
  ring

theorem static_curvature_response {n : ℕ} (K M : Fin n → Fin n → ℝ)
    (s b : Fin n → ℝ) (F h hp : ℝ) (hF : 0<F) (hh : 0<h)
    (friedmann : 3*F*hp=1+3*h*pair s b)
    (stationary : ∀ i, actionH K s i=6*b i*hp)
    (stiffness : ∀ i, actionH M s i=actionH K s i-(6*h/F)*b i*pair s b)
    (stable : ∀ v : Fin n → ℝ, 0≤pair v (actionH M v)) :
    3*F*hp=1+(3*F*h/2)*pair s (actionH M s) ∧ 1≤3*F*hp := by
  have force : ∀ i, F*actionH M s i=2*b i := by
    intro i
    rw [stiffness,stationary]
    field_simp [hF.ne']
    linear_combination 2*b i*friedmann
  have dots : F*pair s (actionH M s)=2*pair s b := by
    unfold pair
    rw [Finset.mul_sum,Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    calc
      _ = s i*(F*actionH M s i) := by ring
      _ = _ := by rw [force];ring
  have eqn : 3*F*hp=1+(3*F*h/2)*pair s (actionH M s) := by
    rw [friedmann]
    linear_combination -(3*h/2)*dots
  refine ⟨eqn,?_⟩
  rw [eqn]
  have nonneg := mul_nonneg (by positivity : 0≤3*F*h/2) (stable s)
  linarith

theorem screened_scalar_is_unstable (h F fp : ℝ) (hh : 0 < h) (hF : 0<F) (hf : fp≠0) :
    0-384*h^3*fp^2/F < 0 := by
  have p : 0<384*h^3*fp^2/F := by positivity
  linarith

theorem quadratic_instability (H k d : ℝ) (hk : 0<k) (hd : d<0) :
    ∃ r : ℝ, 0<r ∧ k*(r^2+3*H*r)+d=0 := by
  let a := 9*H^2-4*d/k
  have h : (3*H)^2<a := by
    have negative : 4*d/k<0 := div_neg_of_neg_of_pos (by linarith) hk
    dsimp [a]
    nlinarith
  have ha : 0≤a := le_trans (sq_nonneg _) h.le
  have sq := Real.sq_sqrt ha
  have pos := Real.sqrt_nonneg a
  have l : 3*H<Real.sqrt a := by nlinarith
  refine ⟨(Real.sqrt a-3*H)/2,by linarith,?_⟩
  have sa : k*a=9*H^2*k-4*d := by
    dsimp [a]
    field_simp
  have rel : k*(Real.sqrt a)^2=9*H^2*k-4*d := by rw [sq,sa]
  nlinarith only [rel]

end EvenWindow

#print axioms EvenWindow.heavy_fourth
#print axioms EvenWindow.light_fourth_cap
#print axioms EvenWindow.positive_source_upper
#print axioms EvenWindow.physical_inverse_frequency
#print axioms EvenWindow.stationary_depth
#print axioms EvenWindow.midpoint_antidifferences
#print axioms EvenWindow.shifted_sum_two
#print axioms EvenWindow.shifted_sum_four
#print axioms EvenWindow.z_in_range
#print axioms EvenWindow.midpoint_two
#print axioms EvenWindow.midpoint_four
#print axioms EvenWindow.reciprocal_window
#print axioms EvenWindow.pair_reciprocals
#print axioms EvenWindow.harmonic_pair_sum
#print axioms EvenWindow.harmonic_uniform
#print axioms EvenWindow.normalized_even_polynomial
#print axioms EvenWindow.even_failed_endpoint
#print axioms EvenWindow.continuous_source_regular
#print axioms EvenWindow.on_shell_counterterms
#print axioms EvenWindow.radion_invariant
#print axioms EvenWindow.vacuum_scale_upper
#print axioms EvenWindow.invariant_mass_prediction
#print axioms EvenWindow.two_parameter_inversion
#print axioms EvenWindow.fixed_radius_degeneracy
#print axioms EvenWindow.stationary_envelope
#print axioms EvenWindow.cubic_operator_annihilates_two_terms
#print axioms EvenWindow.physical_reference_independence
#print axioms EvenWindow.dust_minimum_absent
#print axioms EvenWindow.unscreened_ppn
#print axioms EvenWindow.clock_reflection_at_turn
#print axioms EvenWindow.radius_kernel_derivative
#print axioms EvenWindow.radius_kernel_strict
#print axioms EvenWindow.unique_radius_crossing
#print axioms EvenWindow.scaled_kernel_bounds_radius
#print axioms EvenWindow.tidal_shift_response
#print axioms EvenWindow.rod_density_shift_response
#print axioms EvenWindow.cubic_coupling_sum
#print axioms EvenWindow.tidal_ratio_from_radius
#print axioms EvenWindow.euclidean_trapped_derivative
#print axioms EvenWindow.contracting_speed_bound
#print axioms EvenWindow.trapped_curvature
#print axioms EvenWindow.differentiated_stationarity
#print axioms EvenWindow.stable_scalar_tidal_response
#print axioms EvenWindow.stable_scalar_rod_response
#print axioms EvenWindow.unsourced_null_direction
#print axioms EvenWindow.branch_energy_derivative
#print axioms EvenWindow.branch_tide_derivative
#print axioms EvenWindow.branch_rod_derivative
#print axioms EvenWindow.metric_fr_response
#print axioms EvenWindow.constrained_stiffness
#print axioms EvenWindow.static_curvature_response
#print axioms EvenWindow.screened_scalar_is_unstable
#print axioms EvenWindow.quadratic_instability
