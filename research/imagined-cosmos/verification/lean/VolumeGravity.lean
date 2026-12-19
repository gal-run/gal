import Mathlib

open scoped BigOperators

noncomputable section
namespace VolumeGravity

def mean {ι : Type*} (s : Finset ι) (w f : ι → ℝ) : ℝ :=
  (∑ i ∈ s, w i * f i) / (∑ i ∈ s, w i)

theorem mean_common_factor {ι : Type*} (s : Finset ι) (w f : ι → ℝ)
    (c : ℝ) (hc : c ≠ 0) : mean s (fun i => c*w i) f = mean s w f := by
  unfold mean
  simp only [mul_assoc, ← Finset.mul_sum]
  exact mul_div_mul_left _ _ hc

theorem fixed_volume {ι : Type*} (s : Finset ι) (w f : ι → ℝ) (δ V : ℝ) :
    mean s (fun i => Real.exp (-δ*V)*w i) f = mean s w f :=
  mean_common_factor _ _ _ _ (Real.exp_ne_zero _)

theorem counterterm (w lam δ V : ℝ) :
    (w * Real.exp (δ*V))*Real.exp (-(lam+δ)*V)=w*Real.exp (-lam*V) := by
  rw [mul_assoc, ← Real.exp_add]; congr 2; ring

theorem cross_volume {wv wu : ℝ} (lam V U : ℝ) :
    (wv*Real.exp (-lam*V))/(wu*Real.exp (-lam*U))=(wv/wu)*Real.exp (-lam*(V-U)) := by
  rw [show -lam*(V-U)=-lam*V-(-lam*U) by ring, Real.exp_sub]; ring

theorem log_odds_shift (lam δ V U b : ℝ) :
    (b-(lam+δ)*(V-U))-(b-lam*(V-U))= -δ*(V-U) := by ring

theorem odds_distinguish {lam μ V U : ℝ} (h : V ≠ U)
    (e : Real.exp (-lam*(V-U))=Real.exp (-μ*(V-U))) : lam=μ := by
  have k:=Real.exp_injective e
  rcases mul_eq_zero.mp (show (lam-μ)*(V-U)=0 by linarith only [k]) with a|a
  · exact sub_eq_zero.mp a
  · exact (h (sub_eq_zero.mp a)).elim

theorem known_soft_potential (s d k v u : ℝ) :
    (s-k*(v-u)-d)+d=s-k*(v-u) := by ring

theorem proxy_information (p u v : ℝ) :
    p*u^2+(1-p)*v^2-(p*u+(1-p)*v)^2=p*(1-p)*(u-v)^2 := by ring

theorem proxy_nonzero {p u v : ℝ} (a : 0<p) (b : p<1) (h : u ≠ v) :
    0<p*(1-p)*(u-v)^2 := mul_pos (mul_pos a (by linarith)) (sq_pos_of_ne_zero (sub_ne_zero.mpr h))

theorem marked_fixed_point {f : ℝ} (g : ℝ) (h : g=f/(1+f^2)) :
    g+g*f^2=f := by
  have hz : (1+f^2)≠0 := by positivity
  have k := (eq_div_iff hz).mp h
  linarith only [k]

theorem marked_ground_weight {f g : ℝ} (h : g+g*f^2=f) (hn : 1-g*f≠0) :
    g*f/(1-g*f)=f^2 := by
  apply (div_eq_iff hn).2
  linear_combination f*h

theorem continuum_family {a : ℝ} (ha : a≠0) (lam μ : ℝ) :
    ((Real.log 2+a^2*lam/2)-(Real.log 2+a^2*μ/2))*2/a^2=lam-μ := by field_simp; ring

theorem levels_only_ratio {s : ℝ} (hs : s≠0) (k : ℝ) : (2*k*s)/(2*s)=k := by field_simp

theorem sphere_product {G Λ V : ℝ} (hv : Λ^2*V=24*Real.pi^2) :
    (G*Λ)^2*V=24*Real.pi^2*G^2 := by linear_combination G^2*hv

theorem profile_scale (w g n : ℝ) (c : ℝ) :
    (w^2*(c*g))/n = c*(w^2*g/n) := by ring

theorem trajectory_amplitude {c d n : ℝ} (hn : n≠0) :
    (c*n)/n-(d*n)/n=c-d := by field_simp

def response (A K y : ℝ) := A / Real.log (K/y)
def source (A K y : ℝ) := y*(1-response A K y)

theorem positive_vacuum_root {A K y : ℝ} (hy : y ≠ 0) (h : source A K y=0) :
    response A K y=1 := by
  unfold source at h;rcases mul_eq_zero.mp h with k|k
  · exact (hy k).elim
  · linarith

theorem vacuum_root_iff {A K y : ℝ} (ha : A≠0) (hk : 0<K) (hy : 0<y) :
    source A K y=0 ↔ y=K*Real.exp (-A) := by
  constructor
  · intro h
    have r:=positive_vacuum_root hy.ne' h
    unfold response at r
    have hd : Real.log (K/y)≠0 := by intro e;rw [e,div_zero] at r;norm_num at r
    have t : Real.log (K/y)=A := by have j := (div_eq_iff hd).mp r;linarith
    have e : Real.exp A=K/y := by rw [← t,Real.exp_log (div_pos hk hy)]
    rw [Real.exp_neg, ← div_eq_mul_inv,eq_div_iff (Real.exp_ne_zero _)]
    have j:=(eq_div_iff hy.ne').mp e
    linarith only [j]
  · intro h
    have d : K/y=Real.exp A := by
      rw [h,Real.exp_neg]
      field_simp
    unfold source response;rw [d,Real.log_exp,div_self ha];ring

theorem low_curvature_no_root {A L y : ℝ} (ha : 0<A) (hL : A<L) (hy : 0<y) :
    0<y*(1-A/L) := by
  apply mul_pos hy
  have h:= (div_lt_one (by linarith : 0<L)).2 hL
  linarith

theorem differential_response {A L : ℝ} (h : L≠0) :
    1-A/L-A/L^2=(L^2-A*L-A)/L^2 := by field_simp

theorem derivative_at_self_acceleration {A : ℝ} (h : A≠0) :
    1-A/A-A/A^2= -1/A := by field_simp; ring

theorem constant_gravity_match {ν G ρ Λ y : ℝ} (hν : 1-ν≠0)
    (h : y=G*ρ+Λ+ν*y) : y=G/(1-ν)*ρ+Λ/(1-ν) := by
  field_simp
  linarith only [h]

theorem running_pressure (ν y v ydot : ℝ) :
    (v*y+ν*ydot)-ν*ydot=v*y := by ring

theorem curvature_response {A L a : ℝ} (h : L≠0) (h2 : L-a≠0) :
    A/(L-a)-A/L=A*a/(L*(L-a)) := by field_simp; ring

theorem affine_geometry_null (s1 s2 s3 a b : ℝ) :
    ((a+b*s3)-(a+b*s1))*(s2-s1)-((a+b*s2)-(a+b*s1))*(s3-s1)=0 := by ring

theorem normalized_background {a b : ℝ} (h : a+b≠0) (s : ℝ) :
    (a+b*s)/(a+b)=1+b/(a+b)*(s-1) := by field_simp; ring

theorem einstein_response {Y T G ν : ℝ} (hν : 1-ν≠0) (h : Y=G*T+ν*Y) :
    Y=G/(1-ν)*T := by
  field_simp
  linarith only [h]

theorem early_expansion (u v : ℝ) (h : 1-v≠0) :
    (1-u)/(1-v)-1=(v-u)/(1-v) := by field_simp; ring

theorem response_derivative {A K y : ℝ} (hk : 0<K) (hy : 0<y) (hL : Real.log (K/y)≠0) :
    HasDerivAt (response A K) (A/(y*(Real.log (K/y))^2)) y := by
  have h1 := (hasDerivAt_const y K).div (hasDerivAt_id y) hy.ne'
  have h2 := h1.log (div_ne_zero hk.ne' hy.ne')
  have h3 := (hasDerivAt_const y A).div h2 hL
  convert h3 using 1
  · rfl
  · change A/(y*(Real.log (K/y))^2) =
      (0*Real.log (K/y)-A*((0*y-K*1)/y^2/(K/y)))/(Real.log (K/y))^2
    field_simp [hy.ne',hk.ne',hL]
    ring

theorem source_derivative {A K y : ℝ} (hk : 0<K) (hy : 0<y) (hL : Real.log (K/y)≠0) :
    HasDerivAt (source A K) (1-response A K y-A/(Real.log (K/y))^2) y := by
  have h := (hasDerivAt_id y).mul ((hasDerivAt_const y (1:ℝ)).sub (response_derivative hk hy hL (A:=A)))
  convert h using 1
  · rfl
  · change 1-response A K y-A/(Real.log (K/y))^2 =
      1*(1-response A K y)+y*(0-A/(y*(Real.log (K/y))^2))
    field_simp [hy.ne',hL]
    ring

theorem sphere_action_stationary {r c : ℝ} (hr : r≠0) (h : -24*r+8*c*r^3=0) :
    c*r^2=3 := by
  rcases mul_eq_zero.mp (show r*(8*(c*r^2-3))=0 by linarith only [h]) with q|q
  · exact (hr q).elim
  · linarith

theorem radius_conventions_differ {r c : ℝ} (h : c*r^2=9) :
    -24*r+8*c*r^3=48*r := by linear_combination 8*r*h

theorem conserved_running_pressure (y ydot nu nudot B : ℝ) :
    (nudot*y+nu*ydot)+3*(B+nu*y+(-B-nu*y-(nudot*y+nu*ydot)/3))=0 := by ring

theorem matter_susceptibility {a b : ℝ} (hb : 0<b) (h : 0<a-b) :
    1<a/(a-b) := (one_lt_div (by linarith)).2 (by linarith)

end VolumeGravity
#print axioms VolumeGravity.mean_common_factor
#print axioms VolumeGravity.fixed_volume
#print axioms VolumeGravity.counterterm
#print axioms VolumeGravity.cross_volume
#print axioms VolumeGravity.log_odds_shift
#print axioms VolumeGravity.odds_distinguish
#print axioms VolumeGravity.known_soft_potential
#print axioms VolumeGravity.proxy_information
#print axioms VolumeGravity.proxy_nonzero
#print axioms VolumeGravity.marked_fixed_point
#print axioms VolumeGravity.marked_ground_weight
#print axioms VolumeGravity.continuum_family
#print axioms VolumeGravity.levels_only_ratio
#print axioms VolumeGravity.sphere_product
#print axioms VolumeGravity.profile_scale
#print axioms VolumeGravity.trajectory_amplitude
#print axioms VolumeGravity.positive_vacuum_root
#print axioms VolumeGravity.vacuum_root_iff
#print axioms VolumeGravity.low_curvature_no_root
#print axioms VolumeGravity.differential_response
#print axioms VolumeGravity.derivative_at_self_acceleration
#print axioms VolumeGravity.constant_gravity_match
#print axioms VolumeGravity.running_pressure
#print axioms VolumeGravity.curvature_response
#print axioms VolumeGravity.affine_geometry_null
#print axioms VolumeGravity.normalized_background
#print axioms VolumeGravity.einstein_response
#print axioms VolumeGravity.early_expansion
#print axioms VolumeGravity.response_derivative
#print axioms VolumeGravity.source_derivative
#print axioms VolumeGravity.sphere_action_stationary
#print axioms VolumeGravity.radius_conventions_differ
#print axioms VolumeGravity.conserved_running_pressure
#print axioms VolumeGravity.matter_susceptibility
