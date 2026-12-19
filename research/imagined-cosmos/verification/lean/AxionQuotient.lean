import Mathlib

/-! Component counting, harmonic rejection and acceleration for a replicated vacuum potential.
    The integer calculations for specific toric examples are separate executable certificates. -/
namespace AxionQuotient
noncomputable section
open Finset Set

section Cover
variable {A B : Type*} [AddCommGroup A] [AddCommGroup B]
def related (q : A →+ B) (j k : B) : Prop := ∃ t, k = j + q t

theorem related_refl (q : A →+ B) (k : B) : related q k k := ⟨0,by simp⟩

theorem related_symm (q : A →+ B) {j k : B} (h : related q j k) : related q k j := by
  obtain ⟨t,rfl⟩ := h
  exact ⟨-t,by simp⟩

theorem related_trans (q : A →+ B) {j k l : B} (h : related q j k)
    (g : related q k l) : related q j l := by
  obtain ⟨t,rfl⟩ := h
  obtain ⟨u,rfl⟩ := g
  exact ⟨t+u,by simp [add_assoc]⟩

theorem one_component (q : A →+ B) (hq : Function.Surjective q)
    (j k : B) : related q j k := by
  obtain ⟨t,ht⟩ := hq (k-j)
  exact ⟨t,by rw [ht]; abel⟩

theorem one_component_iff (q : A →+ B) : (∀ j k, related q j k) ↔ Function.Surjective q := by
  constructor
  · intro h b
    obtain ⟨t,ht⟩ := h 0 b
    exact ⟨t,by simpa using ht.symm⟩
  · intro h
    exact one_component q h

theorem same_sheet_iff (q : A →+ B) (k : B) (t : A) : k + q t = k ↔ q t = 0 := by simp

theorem equal_energy_ranges (q : A →+ B) (E : A → B → ℝ)
    (law : ∀ x j t, E (x+t) (j+q t) = E x j)
    {j k : B} (h : related q j k) :
    Set.range (fun x => E x j) = Set.range (fun x => E x k) := by
  obtain ⟨t,rfl⟩ := h
  ext y
  constructor
  · rintro ⟨x,rfl⟩
    exact ⟨x+t,law x j t⟩
  · rintro ⟨x,rfl⟩
    exact ⟨x-t,by simpa using (law (x-t) j t).symm⟩

theorem branch_component_character (q : A →+ B) {G : Type*} [AddCommGroup G]
    (s : B →+ G) (ann : ∀ x, s (q x) = 0) {j k : B}
    (h : related q j k) : s j = s k := by
  obtain ⟨t,rfl⟩ := h
  simp [ann]

theorem same_label_energies_can_differ : ∃ F : ℤ → ℤ → ℤ,
    (∀ x k t, F (x+t) (k+t) = F x k) ∧ F 0 0 ≠ F 0 1 := by
  exact ⟨fun x k => (x-k)^2,by intro x k t; ring,by decide⟩
end Cover

theorem cyclic_permutation {G : Type*} [Fintype G] [AddCommGroup G] (V : G → ℝ) (x : G) :
    ∑ k : G, V (k+x) = ∑ k : G, V k := Equiv.sum_comp (Equiv.addRight x) V

theorem replica_constant {I : Type*} [Fintype I] (V : I → ℝ) (C : ℝ) :
    ∑ k, (V k+C) = ∑ k, V k + (Fintype.card I : ℝ)*C := by simp [Finset.sum_add_distrib]

theorem uniform_energy_shift_cannot_cancel {I : Type*} [Fintype I] [Nonempty I]
    (V : I → ℝ) (C : ℝ) (hc : C ≠ 0) : ∑ k, (V k+C) ≠ ∑ k, V k := by
  rw [replica_constant]
  have h : (Fintype.card I : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  exact fun hh => (mul_ne_zero h hc) (by linarith)

theorem suppressed_mode (N : ℕ) (w : ℂ) (h : w^N=1) (hw : w≠1) :
    (∑ k ∈ Finset.range N, w^k) = 0 := by
  have g := geom_sum_mul w N
  rw [h, sub_self] at g
  exact (mul_eq_zero.mp g).resolve_right (sub_ne_zero.mpr hw)

theorem transmitted_mode (N : ℕ) : ∑ k ∈ Finset.range N, (1:ℂ)^k = (N:ℂ) := by simp

theorem envelope_expansion (c : ℝ) : (1-c)^3 =
    5/2-15/4*c+3/2*(2*c^2-1)-1/4*(4*c^3-3*c) := by ring

theorem filtered_envelope {I : Type*} [Fintype I] (c : I → ℝ)
    (h₁ : ∑ i, c i=0) (h₂ : ∑ i, (2*(c i)^2-1)=0)
    (h₃ : ∑ i, (4*(c i)^3-3*c i)=0) :
    ∑ i, (1-c i)^3 = (Fintype.card I : ℝ)*(5/2) := by
  simp_rw [envelope_expansion]
  simp [Finset.sum_add_distrib,Finset.sum_sub_distrib,← Finset.mul_sum,h₁,h₂,h₃]

theorem alias_amplitude {I : Type*} [Fintype I] (e : I → ℝ) (L k : ℝ)
    (he : ∑ i, e i=(Fintype.card I : ℝ)*(5/2)) :
    ∑ i, L*e i*k = (5/2)*(Fintype.card I : ℝ)*L*k := by
  rw [← Finset.sum_mul, ← Finset.mul_sum,he]
  ring

theorem cosine_probe_width (N L : ℝ) : (5/2*N*L) - (-(5/2*N*L)) = 5*N*L := by ring

theorem single_mode_needed {W N : ℝ} (hn : 0 < N) :
    2*N*(W/(2*N))=W := by field_simp

theorem independent_high_mode (N W : ℝ) (hn : 0 < N) :
    5*N*(W/(5*N))=W := by field_simp

/-- The potential change of a field on the ordinary CP branch is quadratically bounded. -/
theorem patch_excess {V D DD : ℝ → ℝ} {B θ : ℝ} (hθ : 0 ≤ θ)
    (hV : ∀ x, HasDerivAt V (D x) x) (hD : ∀ x, HasDerivAt D (DD x) x)
    (h0 : D 0=0) (cap : ∀ x ∈ Icc 0 θ, DD x ≤ B) :
    V θ-V 0 ≤ B*θ^2/2 := by
  let I := Icc (0:ℝ) θ
  have ci : Convex ℝ I := convex_Icc _ _
  have dm (x : ℝ) : HasDerivAt (fun y => B*y-D y) (B-DD x) x := by
    convert ((hasDerivAt_id x).const_mul B).sub (hD x) using 1 <;> first | (funext y; rfl) | simp
  have mon := monotoneOn_of_deriv_nonneg ci
    (fun x _ => (dm x).continuousAt.continuousWithinAt)
    (fun x _ => (dm x).differentiableAt.differentiableWithinAt)
    (fun x hx => by rw [(dm x).deriv]; exact sub_nonneg.mpr (cap x (interior_subset hx)))
  have bd (x : ℝ) (hx : x ∈ I) : D x ≤ B*x := by
    have h := mon (left_mem_Icc.mpr hθ) hx hx.1
    dsimp at h
    rw [h0] at h
    linarith
  have dp (x : ℝ) : HasDerivAt (fun y => B*y^2/2-V y) (B*x-D x) x := by
    convert ((((hasDerivAt_id x).pow 2).const_mul B).div_const 2).sub (hV x) using 1 <;> first | (funext y; rfl) | (simp; ring)
  have mon₂ := monotoneOn_of_deriv_nonneg ci
    (fun x _ => (dp x).continuousAt.continuousWithinAt)
    (fun x _ => (dp x).differentiableAt.differentiableWithinAt)
    (fun x hx => by rw [(dp x).deriv]; exact sub_nonneg.mpr (bd x (interior_subset hx)))
  have h := mon₂ (left_mem_Icc.mpr hθ) (right_mem_Icc.mpr hθ) hθ
  dsimp at h
  linarith

theorem field_range_bound (u B f H M θ δ Ω : ℝ) (h : u ≤ B*θ^2/2)
    (hB : B ≤ (H*f)^2) (hf : f^2 ≤ M^2) (hθ : θ^2 ≤ δ^2)
    (Ωpos : 0 < Ω) (HM : 0 < H^2*M^2) :
    u/(3*H^2*M^2*Ω) ≤ δ^2/(6*Ω) := by
  have s₁ := mul_le_mul_of_nonneg_right hB (sq_nonneg θ)
  have s₂ := mul_le_mul_of_nonneg_left hf (sq_nonneg H)
  have s₃ := mul_le_mul_of_nonneg_right s₂ (sq_nonneg θ)
  have s₄ := mul_le_mul_of_nonneg_left hθ HM.le
  apply (div_le_div_iff₀ (by nlinarith [mul_pos HM Ωpos]) (by positivity)).mpr
  nlinarith [mul_nonneg (show 0 ≤ H^2*M^2*δ^2-2*u by nlinarith) Ωpos.le]

theorem drift_small {x growth δ : ℝ} (hg : 0 < growth) :
    |x*growth| ≤ δ ↔ |x| ≤ δ/growth := by rw [abs_mul,abs_of_pos hg,le_div_iff₀ hg]

theorem tidal_change (ρ C M : ℝ) :
    (ρ+C)/(3*M^2)-ρ/(3*M^2)=C/(3*M^2) := by ring

theorem length_scale_invariant (l r a : ℝ) (hr : r ≠ 0) (ha : a ≠ 0) :
    (a*l)/(a*r)=l/r := by field_simp

theorem reject_subharmonic {N j : ℕ} {ζ : ℂ} (h : IsPrimitiveRoot ζ N)
    (hj : j ≠ 0) (hjN : j < N) : ∑ k ∈ Finset.range N, (ζ^j)^k = 0 := by
  apply suppressed_mode
  · rw [← pow_mul, Nat.mul_comm, pow_mul,h.pow_eq_one,one_pow]
  · exact h.pow_ne_one_of_pos_of_lt hj hjN

theorem sixth_order_invisible (L N x : ℝ) :
    |L*(1-Real.cos x)^3*Real.cos (N*x)| ≤ |L| *x^6/8 := by
  have hp : 0 ≤ 1-Real.cos x := sub_nonneg.mpr (Real.cos_le_one x)
  have hq : 1-Real.cos x ≤ x^2/2 := by linarith [Real.one_sub_sq_div_two_le_cos (x:=x)]
  have hh := pow_le_pow_left₀ hp hq 3
  rw [abs_mul,abs_mul,abs_pow,abs_of_nonneg hp]
  calc
    _ ≤ |L| *(1-Real.cos x)^3*1 :=
      mul_le_mul_of_nonneg_left (Real.abs_cos_le_one _) (mul_nonneg (abs_nonneg _) (pow_nonneg hp _))
    _ ≤ |L| *(x^2/2)^3 := by simpa using mul_le_mul_of_nonneg_left hh (abs_nonneg L)
    _ = _ := by ring

theorem vacuum_length_fourth (hc G c L u : ℝ) (hl : 0 < L) (hG : 0 < G)
    (hv : 0 < c) (hu : u=L*c^4/(8*Real.pi*G)) :
    hc/u = 8*Real.pi*(hc*G/c^4)/L := by
  rw [hu]
  field_simp [ne_of_gt hl,ne_of_gt hG,ne_of_gt hv,Real.pi_ne_zero]

theorem horizon_squared_hierarchy (H c Ω ℓ : ℝ) :
    (3*Ω*(H/c)^2)*ℓ^2 = 3*Ω*(H*ℓ/c)^2 := by ring

theorem observer_scale_cancels (R L s : ℝ) (hs : s≠0) :
    (R/s)/(L/s)=R/L := by
  by_cases h : L=0
  · simp [h]
  · field_simp

theorem exact_right_inverse {A B : Type*} [AddCommGroup A] [AddCommGroup B]
    (q : A →+ B) (lift : B → A) (cert : ∀ k, q (lift k)=k) (j k : B) :
    related q j k := one_component q (fun b => ⟨lift b,cert b⟩) j k

end
end AxionQuotient
#print axioms AxionQuotient.related_refl
#print axioms AxionQuotient.related_symm
#print axioms AxionQuotient.related_trans
#print axioms AxionQuotient.one_component
#print axioms AxionQuotient.one_component_iff
#print axioms AxionQuotient.same_sheet_iff
#print axioms AxionQuotient.equal_energy_ranges
#print axioms AxionQuotient.branch_component_character
#print axioms AxionQuotient.same_label_energies_can_differ
#print axioms AxionQuotient.cyclic_permutation
#print axioms AxionQuotient.replica_constant
#print axioms AxionQuotient.uniform_energy_shift_cannot_cancel
#print axioms AxionQuotient.suppressed_mode
#print axioms AxionQuotient.transmitted_mode
#print axioms AxionQuotient.envelope_expansion
#print axioms AxionQuotient.filtered_envelope
#print axioms AxionQuotient.alias_amplitude
#print axioms AxionQuotient.cosine_probe_width
#print axioms AxionQuotient.single_mode_needed
#print axioms AxionQuotient.independent_high_mode
#print axioms AxionQuotient.patch_excess
#print axioms AxionQuotient.field_range_bound
#print axioms AxionQuotient.drift_small
#print axioms AxionQuotient.tidal_change
#print axioms AxionQuotient.length_scale_invariant
#print axioms AxionQuotient.reject_subharmonic
#print axioms AxionQuotient.sixth_order_invisible
#print axioms AxionQuotient.vacuum_length_fourth
#print axioms AxionQuotient.horizon_squared_hierarchy
#print axioms AxionQuotient.observer_scale_cancels
#print axioms AxionQuotient.exact_right_inverse
