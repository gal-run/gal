import Mathlib
import RetardedVacuum

/-! Exceptional de Sitter scalar/tensor Ward identity and the spectral sign test.
The Ward relation and the free scalar's lifted bubble are derived in the accompanying
paper; their spectral and ordinary calculus consequences are proved here.
-/
open Set MeasureTheory
namespace TensorResidue
noncomputable section

def gapSet := Icc (-2:ℝ) 0
def ratio (s L : ℝ) := s/(s+L)
def slopeMoment (μ : Measure ℝ) (x L : ℝ) :=
  ∫ s, ratio s x * ratio s L ∂μ
def moment (μ : Measure ℝ) (L : ℝ) := ∫ s, L*ratio s L ∂μ
def tensor (μ : Measure ℝ) (A b k L : ℝ) :=
  A+(L+2)*(b+k*moment μ L)
def tensorAction (μ : Measure ℝ) (A b k L : ℝ) := L*tensor μ A b k L
def slope (μ : Measure ℝ) (A k x L : ℝ) :=
  -A/((x+2)*(L+2))+k*slopeMoment μ x L

theorem conformal_trace (p : ℝ) : (p*(p+3)-4)=(p-1)*(p+4) := by ring
theorem shear_weyl (p : ℝ) : p*(p+1)*(p+2)*(p+3)=(p*(p+3))*(p*(p+3)+2) := by ring
theorem lift_laplacian (p d : ℝ) : (p-2)*(p+d+2)+2*(d+2)=p*(p+d) := by ring
theorem lift_threshold (d : ℝ) : ((d+4)/2)^2-2*(d+2)=(d/2)^2 := by ring
theorem lifted_scalar_above_discrete (D : ℝ) (h : 0<D) : (7:ℝ)/2<2*(2+D) := by linarith
theorem missing_scalar_atom (v : ℝ) : ((6*v-4*v^2)+4*v^2)^2-36*v^2=0 := by ring
theorem bianchi_kinetic (M2 ξ Q α R : ℝ) :
    8*((M2-ξ*Q)/8+α*R/2)=M2-ξ*Q+4*α*R := by ring
theorem contact_matching (κ β L : ℝ) : 1+κ*(-β*L)=1-κ*β*L := by ring
theorem trace_projector (B f H : ℝ) : B-4*(B+3*H^2*f)= -3*(B+4*H^2*f) := by ring
theorem exceptional_normalization (M H h D : ℝ) :
    -2*M*D*(H^2*h/2)=(M/2)*H^2*(-2)*h*D := by ring
theorem geometric_endpoint (F β b k : ℝ) :
    F-4*k*β+b*((-2:ℝ)+2)=F-k*β*4 := by ring
theorem active_mass_relation (t P κ n : ℝ) (ht : t≠0) (h : κ*(t*P-n)=192) :
    κ*P/16=12/t+κ*n/(16*t) := by field_simp [ht];linarith
theorem resolved_gauge_root (u : ℝ) :
    HasDerivAt (fun x : ℝ => x*Real.exp x) ((1+u)*Real.exp u) u := by
  simpa [Pi.mul_def,id_eq,add_mul,mul_comm] using (hasDerivAt_id u).mul (Real.hasDerivAt_exp u)
theorem resonant_curvature (u : ℝ) :
    6*((2+u)*Real.exp u+3*(1+u)*Real.exp u-4*u*Real.exp u)=30*Real.exp u := by ring
theorem physical_subhiguchi (p : ℝ) (h1 : -1<p) (h2 : p<0) :
    p*(p+1)≠0 ∧ 0< -(p*(p+3)) ∧ -(p*(p+3))<2 := by
  have a : 0<p+1 := by linarith
  have b : 0<p+2 := by linarith
  exact ⟨mul_ne_zero h2.ne a.ne',by nlinarith [mul_neg_of_neg_of_pos h2 (show 0<p+3 by linarith)],by nlinarith [mul_pos a b]⟩

theorem ratio_bounds (s L : ℝ) (hs : 9/4 ≤ s) (hL : L ∈ gapSet) : 0 ≤ ratio s L ∧ ratio s L ≤ 9 := by
  obtain ⟨lo,_⟩:=hL
  have hp : 0<s+L := by linarith
  unfold ratio
  exact ⟨div_nonneg (by linarith) hp.le,(div_le_iff₀ hp).2 (by linarith)⟩

theorem ratio_measurable (L : ℝ) : Measurable (fun s => ratio s L) := by
  unfold ratio;exact measurable_id.div (measurable_id.add measurable_const)

theorem ratio_cont (s : ℝ) (hs : 9/4 ≤ s) : ContinuousOn (ratio s) gapSet := by
  unfold ratio
  apply continuousOn_const.div (continuousOn_const.add continuousOn_id)
  intro L hL;change s+L≠0;have h:=hL.1;linarith

theorem ratio_integrable (μ : Measure ℝ) [IsFiniteMeasure μ] (L : ℝ) (hL : L ∈ gapSet)
    (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) : Integrable (fun s => ratio s L) μ := by
  apply (integrable_const (μ:=μ) (9:ℝ)).mono (ratio_measurable L).aestronglyMeasurable
  filter_upwards [hg] with s hs
  have r:=ratio_bounds s L hs hL
  simp only [Real.norm_eq_abs,abs_of_nonneg r.1,abs_of_nonneg (by norm_num : 0 ≤ (9:ℝ))]
  exact r.2

theorem moment_cont (μ : Measure ℝ) [IsFiniteMeasure μ] (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    ContinuousOn (moment μ) gapSet := by
  unfold moment
  apply continuousOn_of_dominated (bound:=fun _ : ℝ => (18:ℝ))
  · intro L _;exact (measurable_const.mul (ratio_measurable L)).aestronglyMeasurable
  · intro L hL;filter_upwards [hg] with s hs
    have r:=ratio_bounds s L hs hL
    have h : |L| ≤ 2 := abs_le.2 ⟨hL.1,by linarith [hL.2]⟩
    rw [Real.norm_eq_abs,abs_mul,abs_of_nonneg r.1]
    exact (mul_le_mul h r.2 r.1 (by norm_num)).trans (by norm_num)
  · exact integrable_const _
  · filter_upwards [hg] with s hs
    exact continuousOn_id.mul (ratio_cont s hs)

theorem slope_moment_cont (μ : Measure ℝ) [IsFiniteMeasure μ] (x : ℝ) (hx : x ∈ gapSet)
    (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) : ContinuousOn (slopeMoment μ x) gapSet := by
  unfold slopeMoment
  apply continuousOn_of_dominated (bound:=fun _ : ℝ => (81:ℝ))
  · intro L _;exact ((ratio_measurable x).mul (ratio_measurable L)).aestronglyMeasurable
  · intro L hL;filter_upwards [hg] with s hs
    have u:=ratio_bounds s x hs hx;have v:=ratio_bounds s L hs hL
    rw [Real.norm_eq_abs,abs_mul,abs_of_nonneg u.1,abs_of_nonneg v.1]
    exact (mul_le_mul u.2 v.2 v.1 (by norm_num)).trans (by norm_num)
  · exact integrable_const _
  · filter_upwards [hg] with s hs
    exact continuousOn_const.mul (ratio_cont s hs)

theorem spectral_difference (μ : Measure ℝ) [IsFiniteMeasure μ] (x L : ℝ)
    (hx : x ∈ gapSet) (hL : L ∈ gapSet) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    moment μ L-moment μ x=(L-x)*slopeMoment μ x L := by
  unfold moment slopeMoment
  rw [← integral_sub ((ratio_integrable μ L hL hg).const_mul _) ((ratio_integrable μ x hx hg).const_mul _),
      ← integral_const_mul]
  apply integral_congr_ae
  filter_upwards [hg] with s hs
  have p : s+L≠0 := by linarith [hL.1]
  have q : s+x≠0 := by linarith [hx.1]
  unfold ratio;field_simp [p,q];ring

theorem positive_slope (μ : Measure ℝ) (A k x L : ℝ) (ha : A<0) (hk : 0 ≤ k)
    (hx : x ∈ Ioc (-2:ℝ) 0) (hL : L ∈ Ioc (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    0<slope μ A k x L := by
  have m : 0 ≤ slopeMoment μ x L := by
    apply integral_nonneg_of_ae
    filter_upwards [hg] with s hs
    exact mul_nonneg (ratio_bounds s x hs ⟨hx.1.le,hx.2⟩).1 (ratio_bounds s L hs ⟨hL.1.le,hL.2⟩).1
  unfold slope
  exact add_pos_of_pos_of_nonneg (div_pos (by linarith) (mul_pos (by linarith [hx.1]) (by linarith [hL.1]))) (mul_nonneg hk m)

theorem divided_difference (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k x L : ℝ)
    (hx : x ∈ Ioc (-2:ℝ) 0) (hL : L ∈ Ioc (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    tensor μ A b k L/(L+2)-tensor μ A b k x/(x+2)=(L-x)*slope μ A k x L := by
  have dx:=spectral_difference μ x L ⟨hx.1.le,hx.2⟩ ⟨hL.1.le,hL.2⟩ hg
  have v : x+2≠0 := by linarith [hx.1]
  have u : L+2≠0 := by linarith [hL.1]
  unfold tensor slope
  field_simp [v,u];linear_combination k*(x+2)*(L+2)*dx

theorem tensor_cont (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k : ℝ) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    ContinuousOn (tensor μ A b k) gapSet := by
  have w:=moment_cont μ hg
  unfold tensor;fun_prop

theorem common_endpoint (μ : Measure ℝ) (A b k : ℝ) : tensor μ A b k (-2)=A := by simp [tensor]

theorem tensor_bridge (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k : ℝ)
    (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) (ha : A<0) (endpos : 0<tensor μ A b k 0) :
    ∃ x ∈ Ioo (-2:ℝ) 0, tensor μ A b k x=0 := by
  have neg : tensor μ A b k (-2)<0 := by simpa [tensor] using ha
  obtain ⟨x,hx,z⟩:=intermediate_value_Icc (a:=(-2:ℝ)) (b:=0) (by norm_num)
     (tensor_cont μ A b k hg) (show (0:ℝ) ∈ Icc (tensor μ A b k (-2)) (tensor μ A b k 0) from ⟨neg.le,endpos.le⟩)
  exact ⟨x,⟨lt_of_le_of_ne hx.1 (by intro eq;rw [← eq] at z;linarith),lt_of_le_of_ne hx.2 (by intro eq;rw [eq] at z;linarith)⟩,z⟩

theorem negative_pole_factor (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k x L : ℝ)
    (hx : x ∈ Ioo (-2:ℝ) 0) (hL : L ∈ Ioc (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) (zero : tensor μ A b k x=0) :
    tensorAction μ A b k L=(L-x)*(L*(L+2)*slope μ A k x L) := by
  have d:=divided_difference μ A b k x L ⟨hx.1,hx.2.le⟩ hL hg
  rw [zero,zero_div,sub_zero] at d
  have u : L+2≠0 := by linarith [hL.1]
  have q:= (div_eq_iff u).mp d
  unfold tensorAction;rw [q];ring

theorem simple_negative_residue_sign (μ : Measure ℝ) (A k x : ℝ) (hk : 0 ≤ k) (ha : A<0)
    (hx : x ∈ Ioo (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    x*(x+2)*slope μ A k x x<0 := by
  exact mul_neg_of_neg_of_pos (mul_neg_of_neg_of_pos hx.2 (by linarith [hx.1]))
    (positive_slope μ A k x x ha hk ⟨hx.1,hx.2.le⟩ ⟨hx.1,hx.2.le⟩ hg)

theorem tensor_pole_unique (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k x y : ℝ) (hk : 0 ≤ k) (ha : A<0)
    (hx : x ∈ Ioo (-2:ℝ) 0) (hy : y ∈ Ioo (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s)
    (zx : tensor μ A b k x=0) (zy : tensor μ A b k y=0) : x=y := by
  have d:=divided_difference μ A b k x y ⟨hx.1,hx.2.le⟩ ⟨hy.1,hy.2.le⟩ hg
  simp only [zx,zy,zero_div,sub_self] at d
  have pos:=positive_slope μ A k x y ha hk ⟨hx.1,hx.2.le⟩ ⟨hy.1,hy.2.le⟩ hg
  linarith [((mul_eq_zero.mp d.symm).resolve_right pos.ne')]

theorem scalar_crossing_closed (D : ℝ → ℝ) (hc : ContinuousOn D (Icc 0 4)) (h0 : D 0<0)
    (h4 : 0 ≤ D 4) : ∃ p : ℝ, 0<p ∧ p ≤ 1 ∧ D (RetardedVacuum.exponent p)=0 := by
  by_cases eq : D 4=0
  · exact ⟨1,by norm_num,le_rfl,by norm_num [RetardedVacuum.exponent];exact eq⟩
  obtain ⟨L,hL,z⟩:=RetardedVacuum.positive_real_crossing D 4 (by norm_num) hc h0 (lt_of_le_of_ne h4 (Ne.symm eq))
  obtain ⟨p,hp,ep⟩:=RetardedVacuum.real_growth_rate L hL.1
  have pp : p ≤ 1 := by unfold RetardedVacuum.exponent at ep;by_contra! hyp;nlinarith [mul_pos (show 0<p-1 by linarith) (show 0<p+4 by linarith),hL.2]
  exact ⟨p,hp,pp,ep ▸ z⟩

theorem stationary_sign_exclusion (D : ℝ → ℝ) (μ : Measure ℝ) [IsFiniteMeasure μ] (b k : ℝ)
    (hD : ContinuousOn D (Icc 0 4)) (h0 : D 0<0) (hk : 0 ≤ k) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    (∃ p : ℝ, 0<p ∧ p ≤ 1 ∧ D (RetardedVacuum.exponent p)=0) ∨
    tensor μ (D 4) b k 0 ≤ 0 ∨
    (∃ x ∈ Ioo (-2:ℝ) 0, tensor μ (D 4) b k x=0 ∧ x*(x+2)*slope μ (D 4) k x x<0) := by
  by_cases e : 0 ≤ D 4
  · exact Or.inl (scalar_crossing_closed D hD h0 e)
  by_cases z : 0<tensor μ (D 4) b k 0
  · obtain ⟨x,hx,h⟩:=tensor_bridge μ _ b k hg (lt_of_not_ge e) z
    exact Or.inr (Or.inr ⟨x,hx,h,simple_negative_residue_sign μ _ k x hk (lt_of_not_ge e) hx hg⟩)
  · exact Or.inr (Or.inl (le_of_not_gt z))

theorem pole_coefficient_cont (μ : Measure ℝ) [IsFiniteMeasure μ] (A k x : ℝ)
    (hx : x ∈ Ioo (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) :
    ContinuousAt (fun L => L*(L+2)*slope μ A k x L) x := by
  have sub : Ioo (-2:ℝ) 0 ⊆ gapSet := fun _ h => ⟨h.1.le,h.2.le⟩
  have sc := ((slope_moment_cont μ x (sub hx) hg).mono sub).continuousAt (Ioo_mem_nhds hx.1 hx.2)
  have nz : (x+2)*(x+2)≠0 := mul_ne_zero (by linarith [hx.1]) (by linarith [hx.1])
  unfold slope
  fun_prop

theorem tensor_derivative_at_pole (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k x : ℝ)
    (hx : x ∈ Ioo (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) (zero : tensor μ A b k x=0) :
    HasDerivAt (tensorAction μ A b k) (x*(x+2)*slope μ A k x x) x := by
  apply hasDerivAt_iff_tendsto_slope.mpr
  apply ((pole_coefficient_cont μ A k x hx hg).tendsto.mono_left nhdsWithin_le_nhds).congr'
  have n : Ioo (-2:ℝ) 0 ∈ nhdsWithin x ({x}ᶜ) :=
    nhdsWithin_le_nhds (Ioo_mem_nhds hx.1 hx.2)
  filter_upwards [n, self_mem_nhdsWithin (a:=x) (s:={x}ᶜ)] with L hL ne
  have hn : L ≠ x := by simpa using ne
  have fact := negative_pole_factor μ A b k x L hx ⟨hL.1,hL.2.le⟩ hg zero
  rw [slope_def_field,fact,show tensorAction μ A b k x=0 by simp [tensorAction,zero],sub_zero]
  field_simp [sub_ne_zero.mpr hn]

theorem double_massless_factor (μ : Measure ℝ) [IsFiniteMeasure μ] (A b k L : ℝ)
    (hL : L ∈ Ioc (-2:ℝ) 0) (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) (zero : tensor μ A b k 0=0) :
    tensorAction μ A b k L=L^2*((L+2)*slope μ A k 0 L) := by
  have d:=divided_difference μ A b k 0 L (by constructor <;> norm_num) hL hg
  simp only [zero,zero_div,sub_zero] at d
  have t:=(div_eq_iff (show L+2≠0 by linarith [hL.1])).mp d
  unfold tensorAction;rw [t];ring

theorem critical_coefficient_positive (μ : Measure ℝ) (A k : ℝ) (hak : A<0) (hk : 0 ≤ k)
    (hg : ∀ᵐ s ∂μ, 9/4 ≤ s) : 0 < 2*slope μ A k 0 0 := by
  have z : (0:ℝ) ∈ Ioc (-2:ℝ) 0 := by constructor <;> norm_num
  exact mul_pos (by norm_num) (positive_slope μ A k 0 0 hak hk z z hg)

def window (x s : ℝ) := x/(x+s)
def spin2vac (K s : ℝ) := -2*K/(s-2*K)
def spin2trace (K x s : ℝ) := window x s*s/(3*(s-2*K))

theorem exchange_spin2_cancel (K x s : ℝ) (hK : 0<K) (hx : 0<x) (hs : 2*K<s) :
    spin2vac K s-window x s+3*(1+2*K/x)*spin2trace K x s=0 := by
  unfold spin2vac window spin2trace
  unfold window
  field_simp [hx.ne',show s-2*K≠0 by linarith,show x+s≠0 by linarith];ring

theorem exchange_spin0_remainder (K x s : ℝ) (hx : 0<x) (hs : 0<s) :
    24*K/s+3*(1+2*K/x)*(2*window x s)=24*K/s+6*(x+2*K)/(x+s) := by
  unfold window
  field_simp [hx.ne',hs.ne',show x+s≠0 by linarith];ring

theorem exchange_spin0_positive (K x s : ℝ) (hK : 0<K) (hx : 0<x) (hs : 0<s) :
    0 < 24*K/s+6*(x+2*K)/(x+s) := by positivity

theorem exchange_bound (K x G B V r : ℝ) (hG : 0<G) (hr : 0 ≤ r)
    (h : V-G+3*(1+2*K/x)*B=r) :
    1-3*(1+2*K/x)*(B/G) ≤ V/G := by
  apply (le_div_iff₀ hG).2
  field_simp [hG.ne']
  linarith only [h,hr]

theorem screened_heavy_weight (K s : ℝ) (hK : 0<K) (hs : 2*K<s) :
    0<(s-2*K)/(2*K) ∧ 1+(s-2*K)/(2*K)*spin2vac K s=0 := by
  constructor
  · exact div_pos (by linarith) (by positivity)
  · unfold spin2vac
    field_simp [hK.ne',show s-2*K≠0 by linarith];ring

/-- Scalar exchange contribution to minus δR/T after testing with P_ab u. -/
def ricciKernel (K x s : ℝ) := 6*(4*K-x)/(x+s)
def sourcedRicci (μ : Measure ℝ) (C K x : ℝ) := C+∫ s, ricciKernel K x s ∂μ

theorem ricci_single_difference (K x y s : ℝ) (hs : 0<s) (hx : 0≤x) (hy : 0≤y) :
    ricciKernel K x s-ricciKernel K y s=6*(y-x)*(s+4*K)/((x+s)*(y+s)) := by
  unfold ricciKernel;field_simp [show x+s≠0 by linarith,show y+s≠0 by linarith];ring

theorem sourced_ricci_difference (μ : Measure ℝ) (C K x y : ℝ)
    (hs : ∀ᵐ s ∂μ, 0<s) (hx : 0≤x) (hy : 0≤y)
    (ix : Integrable (ricciKernel K x) μ) (iy : Integrable (ricciKernel K y) μ) :
    sourcedRicci μ C K x-sourcedRicci μ C K y=
      ∫ s, 6*(y-x)*(s+4*K)/((x+s)*(y+s)) ∂μ := by
  unfold sourcedRicci
  rw [add_sub_add_left_eq_sub,←integral_sub ix iy]
  apply integral_congr_ae
  filter_upwards [hs] with s h
  exact ricci_single_difference K x y s h hx hy

theorem sourced_ricci_antitone (μ : Measure ℝ) (C K x y : ℝ) (hK : 0≤K)
    (hs : ∀ᵐ s ∂μ, 0<s) (hx : 0≤x) (hxy : x≤y)
    (ix : Integrable (ricciKernel K x) μ) (iy : Integrable (ricciKernel K y) μ) :
    sourcedRicci μ C K y ≤ sourcedRicci μ C K x := by
  have z:=sourced_ricci_difference μ C K x y hs hx (hx.trans hxy) ix iy
  apply sub_nonneg.mp
  rw [z]
  apply integral_nonneg_of_ae
  filter_upwards [hs] with s h
  have hy:=hx.trans hxy
  have hdiff:=sub_nonneg.mpr hxy
  positivity

theorem smeared_ricci_bound (ν : Measure ℝ) [IsProbabilityMeasure ν] (Z : ℝ → ℝ)
    (i : Integrable Z ν) (bound : ∀ᵐ x ∂ν, Z x ≤ Z 0) :
    (∫ x, Z x ∂ν) ≤ Z 0 := by
  simpa using (integral_mono_ae i (integrable_const (μ:=ν) (Z 0)) bound)

theorem ricci_scalar_action_control (K s x : ℝ) (hK : 0≤K) (hs : 0<s) (hx : 0≤x) :
    s/(s+4*K)+(s/(6*(s+4*K)))*ricciKernel K x s=s/(x+s) := by
  unfold ricciKernel
  field_simp [show x+s≠0 by positivity,show s+4*K≠0 by positivity];ring

theorem compact_static_conservation (K r ρ p dp : ℝ)
    (h : (1-K*r^2)*dp=(ρ+p)*K*r) :
    (1-K*r^2)*dp-(ρ+p)*K*r=0 := sub_eq_zero.mpr h

end
end TensorResidue
#print axioms TensorResidue.conformal_trace
#print axioms TensorResidue.shear_weyl
#print axioms TensorResidue.lift_laplacian
#print axioms TensorResidue.lift_threshold
#print axioms TensorResidue.lifted_scalar_above_discrete
#print axioms TensorResidue.missing_scalar_atom
#print axioms TensorResidue.bianchi_kinetic
#print axioms TensorResidue.contact_matching
#print axioms TensorResidue.trace_projector
#print axioms TensorResidue.exceptional_normalization
#print axioms TensorResidue.geometric_endpoint
#print axioms TensorResidue.active_mass_relation
#print axioms TensorResidue.resolved_gauge_root
#print axioms TensorResidue.resonant_curvature
#print axioms TensorResidue.physical_subhiguchi
#print axioms TensorResidue.ratio_bounds
#print axioms TensorResidue.ratio_measurable
#print axioms TensorResidue.ratio_cont
#print axioms TensorResidue.ratio_integrable
#print axioms TensorResidue.moment_cont
#print axioms TensorResidue.slope_moment_cont
#print axioms TensorResidue.spectral_difference
#print axioms TensorResidue.positive_slope
#print axioms TensorResidue.divided_difference
#print axioms TensorResidue.tensor_cont
#print axioms TensorResidue.common_endpoint
#print axioms TensorResidue.tensor_bridge
#print axioms TensorResidue.negative_pole_factor
#print axioms TensorResidue.simple_negative_residue_sign
#print axioms TensorResidue.tensor_pole_unique
#print axioms TensorResidue.scalar_crossing_closed
#print axioms TensorResidue.stationary_sign_exclusion
#print axioms TensorResidue.pole_coefficient_cont
#print axioms TensorResidue.tensor_derivative_at_pole
#print axioms TensorResidue.double_massless_factor
#print axioms TensorResidue.critical_coefficient_positive
#print axioms TensorResidue.exchange_spin2_cancel
#print axioms TensorResidue.exchange_spin0_remainder
#print axioms TensorResidue.exchange_spin0_positive
#print axioms TensorResidue.exchange_bound
#print axioms TensorResidue.screened_heavy_weight
#print axioms TensorResidue.ricci_single_difference
#print axioms TensorResidue.sourced_ricci_difference
#print axioms TensorResidue.sourced_ricci_antitone
#print axioms TensorResidue.smeared_ricci_bound
#print axioms TensorResidue.ricci_scalar_action_control
#print axioms TensorResidue.compact_static_conservation
