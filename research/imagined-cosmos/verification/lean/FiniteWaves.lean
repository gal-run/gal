import Mathlib

noncomputable section
open Set Filter
open scoped Topology BigOperators
namespace FiniteWaves

theorem constraint_determinant (B K : ℝ) :
    3*(2-B)*(-B)-2*(-(K+3*B))=2*(K+3*B^2/2) := by ring

theorem constraint_pivot (B R eta k2 ph V U delta p u : ℝ) (K : ℝ)
    (ham : 3*(2-B)*p+(6-K-6*B+2*k2)*ph-(K+3*B)*u-
      (B*k2-3*eta*B+3*(2*eta+R))*U= -R*delta)
    (mom : 2*p+(2-B)*ph-B*u-(2*eta+R)*U= -R*V) :
    (K+3*B^2/2)*(u+ph)=k2*(2*ph-B*U)+R*(delta-3*V)-3*B*R*(U-V)/2 := by
  linear_combination -ham+(3*(2-B)/2)*mom

theorem potential_from_momentum (B R eta ph V U p u : ℝ)
    (mom : 2*p+(2-B)*ph-B*u-(2*eta+R)*U= -R*V) :
    p=eta*V-ph+(B*(u+ph)+(2*eta+R)*(U-V))/2 := by
  linear_combination mom/2

theorem rest_density_evolution (B S k2 V p vp dp u ph entropy : ℝ)
    (continuity : dp=k2*V+3*p) (relative : p=vp+(B*(u+ph)+S*entropy)/2) :
    dp-3*vp=k2*V+3*(B*(u+ph)+S*entropy)/2 := by
  linear_combination continuity+3*relative

theorem adiabatic_zero_mode (D R B w density entropy p vp : ℝ) (hd : D≠0)
    (initial_density : density=0) (initial_entropy : entropy=0)
    (pivot : D*w=R*density-3*B*R*entropy/2) (momentum : p=vp+B*w/2) :
    w=0 ∧ p=vp := by
  have h : D*w=0:=by rw [initial_density,initial_entropy] at pivot; linarith only [pivot]
  have zero:=(mul_eq_zero.mp h).resolve_left hd
  exact ⟨zero,by simpa [zero] using momentum⟩

theorem radiation_response (m C r t h : ℝ) (current : h=1+m*t)
    (density : (m-2*C)*(m*t^2+2*t-1)=r) :
    (m-2*C)*(h^2-1-m)=m*r := by
  rw [current]
  linear_combination m*density

theorem radiation_suppression (m C : ℝ) (hm : 0< m) (hc : C<0) :
    0< m/(m-2*C) ∧ m/(m-2*C)<1 := by
  have d : 0< m-2*C := by linarith
  exact ⟨div_pos hm d,(div_lt_one d).2 (by linarith)⟩

theorem full_source_deficit (h z s C : ℝ) (hh : 1≤h) (hs : 0<s) (hc : C<0)
    (amp : z*(h+1)=s*(h+1)^2/2+C) :
    (1-s)*(5*h-3)<5*h-3-2*z := by
  have nh : 0≤(h-1)*(h+1):=mul_nonneg (sub_nonneg.mpr hh) (by linarith)
  have t : 0<4*s*((h-1)*(h+1))-2*C := by nlinarith [mul_nonneg hs.le nh]
  have eqn : ((5*h-3-2*z)-(1-s)*(5*h-3))*(h+1)=4*s*((h-1)*(h+1))-2*C := by
    linear_combination -2*amp
  have pos : 0<((5*h-3-2*z)-(1-s)*(5*h-3))*(h+1) := by linarith
  have := (mul_pos_iff_of_pos_right (show 0<h+1 by linarith)).mp pos
  linarith

theorem distinct_common_growth (A f L : ℝ) (hA : 0<A) (lower : f<1)
    (gr : L=A) (scalar : L=f*A) : False := by
  have := mul_lt_mul_of_pos_right lower hA
  linarith

theorem growing_index (n F : ℝ) (ng : 0≤n) (upper : F<1)
    (eqn : 2*n^2+n=3*F) : n<1 := by
  by_contra! hn
  nlinarith [mul_nonneg (sub_nonneg.mpr hn) ng]

theorem neutral_current_jacobian (k b : ℝ → ℝ) (H v kv bv : ℝ)
    (hk : HasDerivAt k kv v) (hb : HasDerivAt b bv v)
    (current : (fun x => k x+3*H*b x) =ᶠ[𝓝 v] (fun _ => (0:ℝ))) :
    kv+3*H*bv=0 := by
  have d:=hk.add (hb.const_mul (3*H))
  have eqn:=current.deriv_eq
  have dd : HasDerivAt (fun x => k x+3*H*b x) (kv+3*H*bv) v := d
  rw [dd.deriv] at eqn
  simpa using eqn

theorem metric_elimination (M e beta : ℝ) (hm : 0<M) (conjugate : -6*M*e+3*beta=0) :
    -6*M*e^2+6*e*beta=3*beta^2/(2*M) := by
  have t : beta=2*M*e := by linarith
  rw [t];field_simp;ring

theorem independent_orthogonal_null (n : ℕ) (b : Fin n → ℝ) (i j : Fin n) (ij : i≠j)
    (active : b i≠0) :
    ∃ u : Fin n → ℝ, u≠0 ∧ ∑ k, b k*u k=0 := by
  classical
  let u : Fin n → ℝ:=fun k => (if k=i then b j else 0)-(if k=j then b i else 0)
  refine ⟨u,?_,?_⟩
  · intro eqn
    have h:=congrFun eqn j
    simp [u,Ne.symm ij,active] at h
  · simp [u,mul_sub,Finset.sum_sub_distrib,mul_ite,mul_comm]

theorem no_full_kinetic_form (n : ℕ) (b : Fin n → ℝ) (i j : Fin n) (ij : i≠j)
    (active : b i≠0) (gamma : ℝ) :
    ¬(∀ u : Fin n → ℝ, u≠0 → 0<gamma*(∑ k, b k*u k)^2) := by
  obtain ⟨u,un,rad⟩:=independent_orthogonal_null n b i j ij active
  intro positive
  simpa [rad] using positive u un

theorem spectator_determinant (g d b c : ℝ) :
    (g*b^2+d)*(g*c^2+d)-(g*b*c-d)^2=g*d*(b+c)^2 := by ring

theorem spectator_positive (g d b c : ℝ) (hg : 0<g) (hd : 0<d) (nz : b+c≠0) :
    0<(g*b^2+d)*(g*c^2+d)-(g*b*c-d)^2 := by
  rw [spectator_determinant]
  exact mul_pos (mul_pos hg hd) (sq_pos_of_ne_zero nz)

theorem synchronized_width (weights widths : Fin n → ℝ) (w : ℝ)
    (unit : ∑ i, weights i=1) (same : ∀ i, widths i=w) :
    ∑ i, weights i*widths i=w := by
  simp_rw [same];rw [← Finset.sum_mul,unit,one_mul]

theorem field_units (b v v0 scale : ℝ) (hs : scale≠0) (den : b-v0≠0) :
    (scale*b-scale*v)/(scale*b-scale*v0)=(b-v)/(b-v0) := by
  rw [← mul_sub,← mul_sub];field_simp

theorem independent_rate (k g v b : ℝ) (hg : g≠0) (hv : v≠0) (hb : b≠0) :
    -k/(3*v*(b*g))=(-k/(3*v*g))/b := by field_simp

theorem flat_screened_lagrangian (K B dK dB : ℝ → ℝ) (H a b : ℝ) (hab : a<b)
    (cont : ContinuousOn (fun v => K v+3*H*B v) (Icc a b))
    (dk : ∀ v ∈ Ioo a b, HasDerivAt K (dK v) v)
    (db : ∀ v ∈ Ioo a b, HasDerivAt B (dB v) v)
    (current : ∀ v ∈ Ioo a b, dK v+3*H*dB v=0) :
    K a+3*H*B a=K b+3*H*B b := by
  have deriv : ∀ v ∈ Ioo a b, HasDerivAt (fun t => K t+3*H*B t) 0 v := by
    intro v hv
    have q : HasDerivAt (fun t => K t+3*H*B t) (dK v+3*H*dB v) v :=
      (dk v hv).add ((db v hv).const_mul (3*H))
    rwa [current v hv] at q
  obtain ⟨_,_,eqn⟩:=exists_hasDerivAt_eq_slope _ (fun _ => (0:ℝ)) hab cont deriv
  have t:=(eq_div_iff (sub_ne_zero.mpr hab.ne')).1 eqn
  linarith

theorem homogeneous_factor (K B c H Hstar : ℝ) (hs : Hstar≠0)
    (vacuum : K+3*Hstar*B=c) :
    K+3*H*B=(1-H/Hstar)*K+(H/Hstar)*c := by
  field_simp
  linear_combination H*vacuum

theorem hamiltonian_cancellation (M H B K current T v : ℝ) :
    H*(-6*M*H+3*B)+v*current-(-3*M*H^2+K+3*H*B-T) =
      -3*M*H^2+v*current-K+T := by ring

theorem gravity_tangent_kernel (b1 b2 d11 d12 d22 u v g : ℝ)
    (left : d11*u+d12*v=0) (right : d12*u+d22*v=0)
    (invisible : b1*u+b2*v=0) :
    (d11+g*b1^2)*u+(d12+g*b1*b2)*v=0 ∧
    (d12+g*b1*b2)*u+(d22+g*b2^2)*v=0 := by
  constructor
  · linear_combination left+g*b1*invisible
  · linear_combination right+g*b2*invisible

theorem cold_inverse_kinetic (Z g eps : ℝ) (hg : 0<g) (he : 0<eps) (hz : Z≠0) :
    (3*Z^2*g/eps+3*(2*Z)^2/2)*(eps/(3*Z^2*(g+2*eps)))=1 := by
  have hd : g+2*eps≠0 := by positivity
  field_simp

theorem compact_response_bound (D lower eps A w T : ℝ)
    (lo : 0<lower) (ld : lower≤D) (he : 0≤eps)
    (forcing : |A|≤T) (pivot : D*w=eps*A) :
    |w|≤eps*T/lower := by
  apply (le_div_iff₀ lo).2
  have p := congrArg abs pivot
  rw [abs_mul,abs_mul,abs_of_pos (lt_of_lt_of_le lo ld),abs_of_nonneg he] at p
  calc
    abs w * lower ≤ abs w * D := mul_le_mul_of_nonneg_left ld (abs_nonneg w)
    _ = eps * abs A := by rw [mul_comm (abs w) D]; exact p
    _ ≤ eps*T := mul_le_mul_of_nonneg_left forcing he

theorem cold_adiabatic_rates (B S eta phi v k2 : ℝ) :
    (eta*v-phi+(B*0+S*0)/2, eta*0+0, k2*v+3*(B*0+S*0)/2) =
    (eta*v-phi,0,k2*v) := by simp

theorem pole_capacity (eps : ℝ) (lo : 0≤eps) :
    |(-2*eps:ℝ)-0|=2*eps := by
  rw [sub_zero,abs_of_nonpos (by linarith)]
  ring

theorem radiation_capacity_identity (r g width : ℝ) (d : g+width≠0) :
    r-r*g/(g+width)=r*width/(g+width) := by field_simp;ring

theorem radiation_capacity_inverse (r g width gap : ℝ)
    (den : r-gap≠0) (balance : (g+width)*gap=r*width) :
    width=g*gap/(r-gap) := by
  apply (eq_div_iff den).2
  linear_combination -balance

end FiniteWaves
#print axioms FiniteWaves.constraint_determinant
#print axioms FiniteWaves.constraint_pivot
#print axioms FiniteWaves.potential_from_momentum
#print axioms FiniteWaves.rest_density_evolution
#print axioms FiniteWaves.adiabatic_zero_mode
#print axioms FiniteWaves.radiation_response
#print axioms FiniteWaves.radiation_suppression
#print axioms FiniteWaves.full_source_deficit
#print axioms FiniteWaves.distinct_common_growth
#print axioms FiniteWaves.growing_index
#print axioms FiniteWaves.neutral_current_jacobian
#print axioms FiniteWaves.metric_elimination
#print axioms FiniteWaves.independent_orthogonal_null
#print axioms FiniteWaves.no_full_kinetic_form
#print axioms FiniteWaves.spectator_determinant
#print axioms FiniteWaves.spectator_positive
#print axioms FiniteWaves.synchronized_width
#print axioms FiniteWaves.field_units
#print axioms FiniteWaves.independent_rate
#print axioms FiniteWaves.flat_screened_lagrangian
#print axioms FiniteWaves.homogeneous_factor
#print axioms FiniteWaves.hamiltonian_cancellation
#print axioms FiniteWaves.gravity_tangent_kernel
#print axioms FiniteWaves.cold_inverse_kinetic
#print axioms FiniteWaves.compact_response_bound
#print axioms FiniteWaves.cold_adiabatic_rates
#print axioms FiniteWaves.pole_capacity
#print axioms FiniteWaves.radiation_capacity_identity
#print axioms FiniteWaves.radiation_capacity_inverse
