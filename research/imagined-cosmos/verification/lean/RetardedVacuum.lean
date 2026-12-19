import Mathlib

/-! Causal homogeneous curvature response on an invariant de Sitter background.
The spectral measure and covariant quantum trace identity come from the cited
free field theory. The sign-crossing theorem below proves continuity from the
finite weighted measure and its positive gap. -/
open Set MeasureTheory Filter
namespace RetardedVacuum
noncomputable section

def exponent (p : ℝ) := p*(p+3)
def coeff (t c L : ℝ) := t+c*L
def localInverse (k a β L : ℝ) := 1+k*(a-β*L)
def inverse (k a β t c : ℝ) (K : ℝ → ℝ) (L : ℝ) :=
  localInverse k a β L-k*coeff t c L*K L
def stieltjes (μ : Measure ℝ) (L : ℝ) := ∫ s : ℝ, 1/(s+L) ∂μ
def wick (μ : Measure ℝ) (t c K₀ L : ℝ) :=
  K₀-L/3*(-c*(μ univ).toReal+(t+c*L)*stieltjes μ L)

theorem trace_from_field (m ξ grad φbox Q R : ℝ) (eq : φbox=m*Q+ξ*R*Q) :
    -(1-6*ξ)*grad-2*m*Q+6*ξ*φbox-ξ*R*Q =
    (3*ξ-1/2)*(2*φbox+2*grad)-m*Q := by rw [eq]; ring

theorem conformal_mass_vertex (t ξ L : ℝ) :
    2*t+6*(ξ-1/6)*L = 2*coeff t (3*ξ-1/2) L := by unfold coeff; ring

theorem conformal_curvature (p : ℝ) : 6*(exponent p-4)=6*(p+4)*(p-1) := by unfold exponent; ring

theorem constraint_from_trace (p E : ℝ) (hp : 0 ≤ p) (he : (p+4)*E=0) : E=0 := by
  exact (mul_eq_zero.mp he).resolve_left (by linarith)

theorem conserved_source (p ρ P : ℝ) (cons : p*ρ+3*(ρ+P)=0) : -ρ+3*P= -(4+p)*ρ := by linarith

theorem curvature_is_observable (p y : ℝ) (hp : 0 ≤ p) (hy : y≠0) : 6*(p+4)*y≠0 :=
  mul_ne_zero (by positivity) hy

theorem no_source_zero (p : ℝ) (hp : 0 ≤ p) : 0<p+4 := by linarith

theorem trace_zero (t c : ℝ) (hc : c≠0) : coeff t c (-t/c)=0 := by unfold coeff; field_simp; ring

theorem endpoint (k a β t c : ℝ) (K : ℝ → ℝ) (hc : c≠0) :
    inverse k a β t c K (-t/c)=localInverse k a β (-t/c) := by
  unfold inverse; rw [trace_zero t c hc]; ring

theorem scheme_invariance (m c h B L α H K N : ℝ) :
    B+m*α-(H-c*α)*h*L-(m+c*h*L)*(K+α)+N =
    B-H*h*L-(m+c*h*L)*K+N := by ring

theorem anomaly_linearization (R r γ : ℝ) :
    2*γ*R*r-2*R*r/(12*2880)=R*r*(2*γ-1/17280) := by ring

theorem local_threshold (k a β L : ℝ) (hk : 0<k) (hL : 0<L) :
    0<localInverse k a β L ↔ β<(1+k*a)/(k*L) := by
  rw [lt_div_iff₀ (mul_pos hk hL)];unfold localInverse;constructor <;> intro h <;> nlinarith

theorem healthy_local_sign (k a β L : ℝ) (hk : 0 ≤ k) (ha : 0 ≤ a) (hb : β ≤ 0) (hL : 0 ≤ L) :
    0<localInverse k a β L := by
  unfold localInverse; have h:=mul_nonpos_of_nonpos_of_nonneg hb hL
  have h':=mul_nonneg hk (show 0 ≤ a-β*L by linarith)
  linarith

theorem ward_subtraction (t c s L : ℝ) (hs : 0<s) (hL : 0 ≤ L) (hn : L≠4) :
    (2*(t+c*L)*L/(s*(s+L))-2*L*(t+4*c)/(s*(s+4)))/(6*(L-4)) =
    -L*(t-c*s)/(3*s*(s+L)*(s+4)) := by
  have h1 : s+L≠0 := by positivity
  have h2 : s+4≠0 := by positivity
  field_simp [hs.ne',h1,h2,sub_ne_zero.mpr hn]; ring

theorem kernel_decomposition (t c s L : ℝ) (hs : 0<s) (hL : 0 ≤ L) :
    (t-c*s)/(s+L)= -c+(t+c*L)/(s+L) := by
  have hn : s+L≠0 := by positivity
  field_simp [hn];ring

theorem stieltjes_continuous (μ : Measure ℝ) [IsFiniteMeasure μ] (g U : ℝ)
    (hg : 0<g) (gap : ∀ᵐ s ∂μ, g ≤ s) : ContinuousOn (stieltjes μ) (Icc 0 U) := by
  unfold stieltjes
  apply continuousOn_of_dominated (bound:=fun _ : ℝ => 1/g)
  · intro L _; exact (measurable_const.div (measurable_id.add measurable_const)).aestronglyMeasurable
  · intro L hL
    filter_upwards [gap] with s hs
    have h : g ≤ s+L := by linarith [hL.1]
    rw [Real.norm_eq_abs,abs_of_nonneg ((one_div_pos.mpr (lt_of_lt_of_le hg h)).le : 0 ≤ 1/(s+L))]
    exact one_div_le_one_div_of_le hg h
  · exact integrable_const _
  · filter_upwards [gap] with s hs
    apply continuousOn_const.div (continuousOn_const.add continuousOn_id)
    intro x hx; change s+x≠0; linarith [hx.1]

theorem wick_continuous (μ : Measure ℝ) [IsFiniteMeasure μ] (t c K₀ g U : ℝ)
    (hg : 0<g) (gap : ∀ᵐ s ∂μ, g ≤ s) : ContinuousOn (wick μ t c K₀) (Icc 0 U) := by
  have st:=stieltjes_continuous μ g U hg gap
  unfold wick;fun_prop

theorem determinant_continuous (μ : Measure ℝ) [IsFiniteMeasure μ] (k a β t c K₀ g U : ℝ)
    (hg : 0<g) (gap : ∀ᵐ s ∂μ, g ≤ s) :
    ContinuousOn (inverse k a β t c (wick μ t c K₀)) (Icc 0 U) := by
  have w:=wick_continuous μ t c K₀ g U hg gap
  unfold inverse localInverse coeff;fun_prop

theorem positive_real_crossing (D : ℝ → ℝ) (U : ℝ) (hU : 0<U) (hc : ContinuousOn D (Icc 0 U))
    (start : D 0<0) (finish : 0<D U) : ∃ L∈Ioo 0 U, D L=0 := by
  have hx : (0:ℝ)∈Icc (D 0) (D U) := ⟨start.le,finish.le⟩
  obtain ⟨L,hL,z⟩:=intermediate_value_Icc hU.le hc hx
  have hl : L≠0 := by intro h;subst L;linarith
  have hr : L≠U := by intro h;subst L;linarith
  exact ⟨L,⟨lt_of_le_of_ne hL.1 (Ne.symm hl),lt_of_le_of_ne hL.2 hr⟩,z⟩

theorem real_growth_rate (L : ℝ) (hl : 0<L) : ∃ p : ℝ, 0<p ∧ exponent p=L := by
  let r:=Real.sqrt (9+4*L)
  have hr : r^2=9+4*L := Real.sq_sqrt (by positivity)
  have h0 : 0 ≤ r := Real.sqrt_nonneg _
  refine ⟨(r-3)/2,by nlinarith,?_⟩
  unfold exponent;nlinarith

theorem gapped_trace_instability (μ : Measure ℝ) [IsFiniteMeasure μ] (k a β t c K₀ g : ℝ)
    (hg : 0<g) (gap : ∀ᵐ s ∂μ, g ≤ s) (ht : 0<t) (hc : c<0)
    (start : 1+k*a-k*t*K₀<0) (finish : 0<localInverse k a β (-t/c)) :
    ∃ p : ℝ, 0<p ∧ exponent p< -t/c ∧ inverse k a β t c (wick μ t c K₀) (exponent p)=0 := by
  have hU : 0< -t/c := div_pos_of_neg_of_neg (neg_lt_zero.mpr ht) hc
  have h0 : inverse k a β t c (wick μ t c K₀) 0<0 := by simpa [inverse,localInverse,wick,coeff] using start
  have h1:=endpoint k a β t c (wick μ t c K₀) hc.ne
  obtain ⟨L,hL,hz⟩:=positive_real_crossing _ _ hU (determinant_continuous μ k a β t c K₀ g _ hg gap) h0 (h1.symm ▸ finish)
  obtain ⟨p,hp,hpL⟩:=real_growth_rate L hL.1
  exact ⟨p,hp,hpL ▸ hL.2,hpL ▸ hz⟩

theorem atom_gap (D : ℝ) (h : 0<D) (h' : D<3/4) : 0<2*D*(3-2*D) ∧ 2*D*(3-2*D)<9/4 := by
  constructor
  · exact mul_pos (by positivity) (by linarith)
  · nlinarith [sq_pos_of_pos (show 0<3/2-2*D by linarith)]

theorem continuum_bound (s L t c : ℝ) (hs : 9/4 ≤ s) (hL : 0 ≤ L) (hC : 0 ≤ t+c*L) :
    -c ≤ -c+(t+c*L)/(s+L) ∧ -c+(t+c*L)/(s+L) ≤ -c+(t+c*L)/(9/4+L) := by
  have hp : 0<9/4+L := by linarith
  constructor
  · linarith [div_nonneg hC (show 0 ≤ s+L by linarith)]
  · exact add_le_add (le_refl _) (div_le_div_of_nonneg_left hC hp (by linarith))

theorem static_slope (t P dP A S : ℝ) (hS : S=t*P+A) (hs : S≠0) :
    1-(t*P-t^2*dP+2*A)/S=(t^2*dP-A)/S := by field_simp [hs];nlinarith

theorem small_mass_exclusion (d t dP S : ℝ) (hd : 0<d) (hsmall : d ≤ 1/16) (ht : t=12+d)
    (hS : 0<S) (hP : dP ≤ -6/d^2+11) : (t^2*dP+1469/15)/S<0 := by
  have hh : (d^2) ≤ (1/16:ℝ)^2 := pow_le_pow_left₀ hd.le hsmall 2
  have h1 : 6/(1/16:ℝ)^2 ≤ 6/d^2 := div_le_div_of_nonneg_left (by norm_num) (by positivity) hh
  have h2 : dP ≤ -1525 := by
    have k : (1536:ℝ) ≤ 6/d^2 := by norm_num at h1; exact h1
    calc
      dP ≤ -(6/d^2)+11 := by simpa only [neg_div] using hP
      _ ≤ -1525 := by linarith
  have h3 : 144 ≤ t^2 := by rw [ht];nlinarith [sq_nonneg d]
  apply div_neg_of_neg_of_pos _ hS
  nlinarith [mul_le_mul_of_nonpos_right h3 (show dP ≤ 0 by linarith)]

theorem sphere_edge_bound (n d : ℝ) (hn : 1 ≤ n) (hd : 0 ≤ d) :
    (n+1)*(n+2)*(n+3)*(2*n+4)^2 /
    (6*(n*(n+3)+d)^2*((n+1)*(n+4)+d)^2) ≤ 2/(3*n^3) := by
  have h : 0<n := by linarith
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith only [show 0 ≤ n*((n+1)*(n+3)*(n+4)^2-n*(n+2)^3) by
     ring_nf; positivity,
    show (n*(n+3))^2*((n+1)*(n+4))^2 ≤ (n*(n+3)+d)^2*((n+1)*(n+4)+d)^2 by gcongr <;> linarith,
    pow_nonneg h.le 2,pow_nonneg h.le 3,pow_nonneg h.le 4,pow_nonneg h.le 5,pow_nonneg h.le 6,
    pow_nonneg h.le 7,pow_nonneg h.le 8]

theorem massless_response_limit (L s b : ℝ) (hL : L≠0) :
    ((1+(1+6*b)*s)*L-24*b*s)/L=1+(1+6*b)*s-24*b*s/L := by field_simp

theorem local_feedback_limit (p : ℝ) :
    (1-p)*(p+4)=4-exponent p := by unfold exponent;ring

theorem conformal_retarded_eigenvalue (p s : ℝ) (hp : 0 ≤ p) (hs : 0<s) :
    0<exponent p+s := by unfold exponent;positivity

theorem two_retarded_rates (s p a b : ℝ) (h : a+b=3) (h' : a*b=s) :
    (p+a)*(p+b)=exponent p+s := by unfold exponent;nlinarith [congrArg (fun x:ℝ=>p*x) h]

theorem finite_window (p a b A B : ℝ) (h : b≠a) (ha : p+a≠0) (hb : p+b≠0) :
    (((1-A)/(p+a)-(1-B)/(p+b))/(b-a))*((p+a)*(p+b)) =
    1+((p+a)*B-(p+b)*A)/(b-a) := by field_simp [sub_ne_zero.mpr h,ha,hb];ring

theorem perturbation_exponential (p τ : ℝ) :
    HasDerivAt (fun t : ℝ=>Real.exp (p*t)) (p*Real.exp (p*τ)) τ := by
  simpa [mul_comm] using ((hasDerivAt_id τ).const_mul p).exp

theorem cleared_response (k a ζ t c g s A J L : ℝ) (h : s+L≠0) :
    (s+L)*(1+k*(a-(t+c*L)*(g+A/(s+L)-L*J/3))-ζ*L) =
    ((1+k*a-k*t*g)*s-k*t*A)+((1+k*a-k*t*g)-k*c*g*s-k*c*A-ζ*s)*L+
    (-ζ-k*c*g)*L^2+k*(t+c*L)*L*(s+L)*J/3 := by field_simp [h];ring

theorem comparison_polynomial_rhp (ζ A x y : ℝ) (hz : 0<ζ) (ha : 0<A)
    (realpart : -24+A*x-ζ*(x^2-y^2)=0) (imagpart : (A-2*ζ*x)*y=0) : 0<x := by
  rcases mul_eq_zero.mp imagpart with h|h
  · by_contra! hx; nlinarith [mul_nonpos_of_nonneg_of_nonpos hz.le hx]
  · subst y; by_contra! hx
    nlinarith [mul_nonpos_of_nonneg_of_nonpos ha.le hx,mul_nonneg hz.le (sq_nonneg x)]

theorem right_half_laplacian_grows (u v : ℝ) (principal : -3/2 ≤ u) (h : 0<u*(u+3)-v^2) : 0<u := by
  by_contra! hu
  nlinarith [mul_nonpos_of_nonpos_of_nonneg hu (show 0 ≤ u+3 by linarith),sq_nonneg v]

theorem imaginary_axis_margin (ζ cap y : ℝ) (hz : ζ ≤ cap) (cut : cap*y^2 ≤ 12) :
    -24+ζ*y^2 ≤ -12 := by linarith [mul_le_mul_of_nonneg_right hz (sq_nonneg y)]

theorem outer_radius_margin (ζ a R : ℝ) (hz : 1/4 ≤ ζ) (ha : a ≤ 8) (hr : 40 ≤ R) :
    56 ≤ ζ*R^2-a*R-24 := by
  have r0 : 0 ≤ R := by linarith
  have pa:=mul_le_mul_of_nonneg_right ha r0
  have pz:=mul_le_mul_of_nonneg_right hz (sq_nonneg R)
  nlinarith [mul_nonneg (show 0 ≤ R-40 by linarith) (show 0 ≤ R+8 by linarith)]

theorem tailored_contour_slope (ζ s : ℝ) (hs : 0<s) (h : ζ ≤ 7/s) : 1 ≤ 8-ζ*s := by
  have v:= (le_div_iff₀ hs).mp h
  linarith

theorem double_pole_limit (L : ℝ) : 8*L-24-(2/3:ℝ)*L^2 = -(2/3:ℝ)*(L-6)^2 := by ring

theorem contact_scale (κ s : ℝ) (hk : 0<κ) (hs : 0<s) : (7/s)/κ=7/(κ*s) := by
  field_simp [hk.ne',hs.ne']

/-- Finite two-particle measure normalized by its two inverse powers of mass. -/
def flatWick (μ : Measure ℝ) (c z : ℝ) :=
  ((1+c*z)*((μ univ).toReal-z*stieltjes μ z)-(μ univ).toReal)/3
def flatInverse (ε β c : ℝ) (K : ℝ → ℝ) (z : ℝ) :=
  1-ε*(β*z+(1+c*z)*K z)

theorem flat_determinant_continuous (μ : Measure ℝ) [IsFiniteMeasure μ] (ε β c g U : ℝ)
    (hg : 0<g) (gap : ∀ᵐ s ∂μ, g ≤ s) :
    ContinuousOn (flatInverse ε β c (flatWick μ c)) (Icc 0 U) := by
  have st:=stieltjes_continuous μ g U hg gap
  unfold flatInverse flatWick;fun_prop

theorem flat_constraint (Ω E : ℝ) (h : 0<Ω) (cons : Ω*E=0) : E=0 :=
  (mul_eq_zero.mp cons).resolve_left h.ne'

theorem flat_curvature (Ω σ : ℝ) (h : 0<Ω) (hσ : σ≠0) : 6*Ω^2*σ≠0 :=
  mul_ne_zero (by positivity) hσ

theorem flat_static (μ : Measure ℝ) (ε β c : ℝ) :
    flatInverse ε β c (flatWick μ c) 0=1 := by simp [flatInverse,flatWick]

theorem flat_endpoint (K : ℝ → ℝ) (ε β c : ℝ) (hc : c≠0) :
    flatInverse ε β c K (-1/c)=1-ε*β*(-1/c) := by
  have h : 1+c*(-1/c)=0 := by field_simp [hc];ring
  unfold flatInverse;rw [h];ring

theorem shared_squared_frequency (H2 m2 t c : ℝ) (hm : m2=H2*t) :
    H2*(-t/c)=m2*(-1/c) := by rw [hm];ring

theorem endpoint_difference (D M : ℝ → ℝ) (k a β t c : ℝ) (hc : c≠0) :
    inverse k a β t c D (-t/c)-flatInverse (k*t) β c M (-1/c)=k*a := by
  rw [endpoint _ _ _ _ _ _ hc,flat_endpoint _ _ _ _ hc];unfold localInverse;ring

theorem two_background_crossing (D M : ℝ → ℝ) (U W : ℝ) (hu : 0<U) (hw : 0<W)
    (cd : ContinuousOn D (Icc 0 U)) (cm : ContinuousOn M (Icc 0 W))
    (d0 : D 0<0) (m0 : 0<M 0) (gap : M W<D U) :
    (∃ L∈Ioo 0 U, D L=0) ∨ (∃ z∈Ioo 0 W, M z=0) := by
  by_cases h : 0≤M W
  · exact Or.inl (positive_real_crossing D U hu cd d0 (lt_of_le_of_lt h gap))
  · obtain ⟨z,hz,eq⟩:=positive_real_crossing (fun x => -M x) W hw cm.neg (by simpa using m0) (by simpa using lt_of_not_ge h)
    exact Or.inr ⟨z,hz,by simpa using eq⟩

/-- One of two matched exact vacua has a positive real growing curvature mode,
for any single real local coefficient. The de Sitter static sign is a hypothesis. -/
theorem matched_pair_instability (μ ν : Measure ℝ) [IsFiniteMeasure μ] [IsFiniteMeasure ν]
    (k a β t c K₀ g f : ℝ) (hk : 0<k) (ha : 0<a) (ht : 0<t) (hc : c<0)
    (hg : 0<g) (gμ : ∀ᵐ s ∂μ, g ≤ s) (hf : 0<f) (gν : ∀ᵐ s ∂ν, f ≤ s)
    (start : 1+k*a-k*t*K₀<0) :
    (∃ p : ℝ, 0<p ∧ exponent p< -t/c ∧ inverse k a β t c (wick μ t c K₀) (exponent p)=0) ∨
    (∃ v : ℝ, 0<v ∧ v^2< -1/c ∧ flatInverse (k*t) β c (flatWick ν c) (v^2)=0) := by
  let D:=inverse k a β t c (wick μ t c K₀)
  let M:=flatInverse (k*t) β c (flatWick ν c)
  have h0 : D 0<0 := by simpa [D,inverse,localInverse,wick,coeff] using start
  have m0 : 0<M 0 := by rw [show M 0=1 from flat_static ν _ _ _];norm_num
  have sep : M (-1/c)<D (-t/c) := by
    have v:=endpoint_difference (wick μ t c K₀) (flatWick ν c) k a β t c hc.ne
    change _ < _
    exact sub_pos.mp (v.symm ▸ mul_pos hk ha)
  have hu:=div_pos_of_neg_of_neg (neg_lt_zero.mpr ht) hc
  have hw:=div_pos_of_neg_of_neg (show (-1:ℝ)<0 by norm_num) hc
  rcases two_background_crossing D M _ _ hu hw (determinant_continuous μ _ _ _ _ _ _ _ _ hg gμ)
      (flat_determinant_continuous ν _ _ _ _ _ hf gν) h0 m0 sep with ⟨L,hL,r⟩|⟨z,hz,r⟩
  · obtain ⟨p,hp,hpL⟩:=real_growth_rate L hL.1
    exact Or.inl ⟨p,hp,hpL ▸ hL.2,hpL ▸ r⟩
  · have sq:=Real.sq_sqrt hz.1.le
    exact Or.inr ⟨Real.sqrt z,Real.sqrt_pos.2 hz.1,by simpa only [sq] using hz.2,by simpa only [sq] using r⟩

theorem flat_spin_zero_projection (s z c : ℝ) (hs : 0<s) (hz : 0≤z) :
    (1+c*z)^2/(s*(s+z))-(1+c*z)/s^2 =
    z*(c/s^2-1/s^3)+z^2*(1-c*s)^2/(s^3*(s+z)) := by
  have hp : s+z≠0 := by positivity
  field_simp [hs.ne',hp];ring

end
end RetardedVacuum
#print axioms RetardedVacuum.trace_from_field
#print axioms RetardedVacuum.conformal_mass_vertex
#print axioms RetardedVacuum.conformal_curvature
#print axioms RetardedVacuum.constraint_from_trace
#print axioms RetardedVacuum.conserved_source
#print axioms RetardedVacuum.curvature_is_observable
#print axioms RetardedVacuum.no_source_zero
#print axioms RetardedVacuum.trace_zero
#print axioms RetardedVacuum.endpoint
#print axioms RetardedVacuum.scheme_invariance
#print axioms RetardedVacuum.anomaly_linearization
#print axioms RetardedVacuum.local_threshold
#print axioms RetardedVacuum.healthy_local_sign
#print axioms RetardedVacuum.ward_subtraction
#print axioms RetardedVacuum.kernel_decomposition
#print axioms RetardedVacuum.stieltjes_continuous
#print axioms RetardedVacuum.wick_continuous
#print axioms RetardedVacuum.determinant_continuous
#print axioms RetardedVacuum.positive_real_crossing
#print axioms RetardedVacuum.real_growth_rate
#print axioms RetardedVacuum.gapped_trace_instability
#print axioms RetardedVacuum.atom_gap
#print axioms RetardedVacuum.continuum_bound
#print axioms RetardedVacuum.static_slope
#print axioms RetardedVacuum.small_mass_exclusion
#print axioms RetardedVacuum.sphere_edge_bound
#print axioms RetardedVacuum.massless_response_limit
#print axioms RetardedVacuum.local_feedback_limit
#print axioms RetardedVacuum.conformal_retarded_eigenvalue
#print axioms RetardedVacuum.two_retarded_rates
#print axioms RetardedVacuum.finite_window
#print axioms RetardedVacuum.perturbation_exponential
#print axioms RetardedVacuum.cleared_response
#print axioms RetardedVacuum.comparison_polynomial_rhp
#print axioms RetardedVacuum.right_half_laplacian_grows
#print axioms RetardedVacuum.imaginary_axis_margin
#print axioms RetardedVacuum.outer_radius_margin
#print axioms RetardedVacuum.tailored_contour_slope
#print axioms RetardedVacuum.double_pole_limit
#print axioms RetardedVacuum.contact_scale
#print axioms RetardedVacuum.flat_determinant_continuous
#print axioms RetardedVacuum.flat_constraint
#print axioms RetardedVacuum.flat_curvature
#print axioms RetardedVacuum.flat_static
#print axioms RetardedVacuum.flat_endpoint
#print axioms RetardedVacuum.shared_squared_frequency
#print axioms RetardedVacuum.endpoint_difference
#print axioms RetardedVacuum.two_background_crossing
#print axioms RetardedVacuum.matched_pair_instability
#print axioms RetardedVacuum.flat_spin_zero_projection
